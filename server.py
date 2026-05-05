"""
server.py — FastAPI backend for the Cognitive Fatigue Detection MVP.

Endpoints:
    POST /api/session/start         — Start a new data collection session
    POST /api/session/stop          — Stop collection, extract features
    POST /api/session/label         — Submit fatigue label (1–5) and save
    GET  /api/session/predict       — Run inference on last session
    GET  /api/sessions              — List all saved sessions
    GET  /api/model/status          — Model status + class distribution
    POST /api/model/train           — (Re)train the model
    WS   /ws/live                   — Stream live feature snapshots
    GET  /                          — Serve the dashboard
"""

import asyncio
import json
import logging
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from collector import BehaviorCollector
from feature_extractor import FeatureExtractor
from data_store import save_session, list_sessions, generate_session_id, TRAINING_CSV
from inference import FatigueInference
from model_trainer import train as train_model
import generate_synthetic

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

# ─────────────────────────── global state ──────────────────────────── #

collector = BehaviorCollector()
extractor = FeatureExtractor()
inference_engine = FatigueInference()

# Holds the last extracted features for labeling
_last_session_id: str | None = None
_last_features: dict | None = None
_last_snapshot: dict | None = None
_session_active: bool = False

# Live feature cache for WebSocket broadcasting
_live_features: dict = {}
_live_result: dict = {}


# ─────────────────────────── startup ───────────────────────────────── #

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Bootstrap: generate synthetic data + train model if not already done."""
    if not (Path("model") / "fatigue_model.pkl").exists():
        logger.info("No model found — generating synthetic data and training...")
        if not TRAINING_CSV.exists():
            generate_synthetic.generate(samples=2000)
        train_model()
        inference_engine.reload()
    else:
        logger.info("Existing model loaded.")
    yield


app = FastAPI(title="Cognitive Fatigue Detection", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="static"), name="static")


# ─────────────────────────── request models ────────────────────────── #

class LabelRequest(BaseModel):
    fatigue_score: int       # 1–5
    activity_label: str = "general"


class TrainRequest(BaseModel):
    regenerate_synthetic: bool = False
    extra_samples: int = 0


# ─────────────────────────── routes ────────────────────────────────── #

@app.get("/", response_class=HTMLResponse)
async def root():
    return (Path("static") / "index.html").read_text()


@app.post("/api/session/start")
async def start_session():
    global _session_active, _last_session_id
    if _session_active:
        return JSONResponse({"status": "already_running", "session_id": _last_session_id})

    _last_session_id = generate_session_id()
    collector.start()
    _session_active = True

    logger.info(f"Session started: {_last_session_id}")
    return {"status": "started", "session_id": _last_session_id}


@app.post("/api/session/stop")
async def stop_session():
    global _session_active, _last_features, _last_snapshot
    if not _session_active:
        raise HTTPException(400, "No session is running.")

    snapshot = collector.stop()
    _session_active = False
    _last_snapshot = snapshot
    _last_features = extractor.extract(snapshot)

    duration = snapshot["session_end"] - snapshot["session_start"]
    return {
        "status": "stopped",
        "session_id": _last_session_id,
        "duration_sec": round(duration, 1),
        "keystrokes": len([e for e in snapshot["key_events"] if e["event"] == "press"]),
        "mouse_moves": len(snapshot["mouse_moves"]),
        "clicks": len(snapshot["mouse_clicks"]),
        "idle_periods": len(snapshot["idle_periods"]),
        "features": _last_features,
    }


@app.post("/api/session/label")
async def label_session(req: LabelRequest):
    if _last_features is None or _last_snapshot is None:
        raise HTTPException(400, "No session to label. Run a session first.")

    if not (1 <= req.fatigue_score <= 5):
        raise HTTPException(400, "fatigue_score must be between 1 and 5.")

    meta = save_session(
        session_id=_last_session_id,
        raw_snapshot=_last_snapshot,
        features=_last_features,
        fatigue_score=req.fatigue_score,
        activity_label=req.activity_label,
    )
    return {"status": "saved", **meta}


@app.get("/api/session/predict")
async def predict_session():
    if _last_features is None:
        raise HTTPException(400, "No features available. Run a session first.")

    if not inference_engine.is_ready():
        raise HTTPException(503, "Model not loaded. POST /api/model/train first.")

    result = inference_engine.predict(_last_features)
    return result.to_dict()


@app.get("/api/sessions")
async def get_sessions():
    return {"sessions": list_sessions()}


@app.get("/api/dataset")
async def get_dataset(page: int = 1, page_size: int = 50):
    """Return paginated rows from training_data.csv as JSON."""
    import csv as csv_mod
    if not TRAINING_CSV.exists():
        return {"total": 0, "page": page, "page_size": page_size, "rows": [], "columns": []}
    with open(TRAINING_CSV, newline="") as f:
        reader = csv_mod.DictReader(f)
        columns = reader.fieldnames or []
        all_rows = list(reader)

    total = len(all_rows)
    start = (page - 1) * page_size
    end = start + page_size
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "columns": columns,
        "rows": all_rows[start:end],
    }


@app.get("/api/dataset/download")
async def download_dataset():
    """Stream the raw training_data.csv for download."""
    from fastapi.responses import FileResponse
    if not TRAINING_CSV.exists():
        raise HTTPException(404, "No dataset found yet. Run a session first.")
    return FileResponse(
        path=str(TRAINING_CSV),
        media_type="text/csv",
        filename="neurosync_training_data.csv",
    )


@app.get("/api/model/status")
async def model_status():
    csv_exists = TRAINING_CSV.exists()
    row_count = 0
    if csv_exists:
        with open(TRAINING_CSV) as f:
            row_count = sum(1 for _ in f) - 1  # minus header
    return {
        "model_loaded": inference_engine.is_ready(),
        "training_rows": row_count,
        "model_path": str(Path("model") / "fatigue_model.pkl"),
    }


@app.post("/api/model/train")
async def retrain_model(req: TrainRequest):
    if req.regenerate_synthetic:
        generate_synthetic.generate(samples=2000, overwrite=True)
    if req.extra_samples > 0:
        generate_synthetic.generate(samples=req.extra_samples)
    train_model()
    inference_engine.reload()
    return {"status": "trained", "model_ready": inference_engine.is_ready()}


# ─────────────────────────── live WebSocket ─────────────────────────── #

@app.websocket("/ws/live")
async def live_ws(websocket: WebSocket):
    """
    Stream live feature snapshots every 2 seconds while a session is active.
    If no session is active, streams a heartbeat.
    """
    await websocket.accept()
    logger.info("WebSocket client connected.")

    try:
        while True:
            # Listen for messages from client (e.g., ping or inject command)
            try:
                msg = await asyncio.wait_for(websocket.receive_text(), timeout=0.05)
                client_data = json.loads(msg)
                # Extension point: handle client commands
            except asyncio.TimeoutError:
                pass
            except Exception:
                break

            if _session_active:
                # Get live snapshot and extract features
                snap = collector.snapshot()
                live_feats = extractor.extract(snap)

                live_result = {}
                if inference_engine.is_ready() and live_feats.get("total_keystrokes", 0) > 5:
                    try:
                        r = inference_engine.predict(live_feats)
                        live_result = r.to_dict()
                    except Exception as e:
                        logger.warning(f"Live inference error: {e}")

                payload = {
                    "session_active": True,
                    "session_id": _last_session_id,
                    "elapsed_sec": round(time.time() - (snap.get("session_start") or time.time()), 1),
                    "keystrokes": live_feats.get("total_keystrokes", 0),
                    "typing_speed": live_feats.get("typing_speed", 0),
                    "backspace_rate": live_feats.get("backspace_rate", 0),
                    "idle_ratio": live_feats.get("idle_ratio", 0),
                    "active_ratio": live_feats.get("active_ratio", 0),
                    "avg_velocity": live_feats.get("avg_velocity", 0),
                    "click_frequency": live_feats.get("click_frequency", 0),
                    "pause_count": live_feats.get("pause_count", 0),
                    "result": live_result,
                }
            else:
                payload = {
                    "session_active": False,
                    "result": _live_result,  # last known result
                }

            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(2)

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected.")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
