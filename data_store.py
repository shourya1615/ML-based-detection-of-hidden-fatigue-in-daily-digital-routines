"""
data_store.py — Persist session data to disk for future model training.

Writes:
  data/sessions/raw_<session_id>.json   — full raw event snapshot
  data/training_data.csv                — growing feature + label table
"""

import csv
import json
import os
import time
import uuid
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent / "data"
SESSIONS_DIR = BASE_DIR / "sessions"
TRAINING_CSV = BASE_DIR / "training_data.csv"

# All feature columns (must match feature_extractor output + label fields)
FEATURE_COLUMNS = [
    # Keystroke
    "typing_speed", "dwell_time_mean", "dwell_time_std",
    "flight_time_mean", "flight_time_std",
    "backspace_rate", "typing_speed_variance", "total_keystrokes",
    # Mouse
    "avg_velocity", "total_distance", "click_frequency", "movement_smoothness",
    # Session
    "session_duration", "active_ratio", "idle_ratio", "pause_count",
    "total_idle_sec", "time_of_day_sin", "time_of_day_cos",
    # Label & metadata
    "fatigue_label",        # Normal / Mild / High
    "fatigue_score_raw",    # 1–5 user-supplied
    "activity_label",       # freeform (e.g. "coding", "browsing")
    "session_id",
    "timestamp",            # ISO-8601 UTC
]


def _ensure_csv_header():
    """Create the CSV with header row if it doesn't exist."""
    TRAINING_CSV.parent.mkdir(parents=True, exist_ok=True)
    if not TRAINING_CSV.exists():
        with open(TRAINING_CSV, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FEATURE_COLUMNS)
            writer.writeheader()


def save_session(
    session_id: str,
    raw_snapshot: dict,
    features: dict,
    fatigue_score: int,      # 1–5
    activity_label: str = "general"
):
    """
    Persist a completed and labeled session.

    Args:
        session_id: unique ID for this session
        raw_snapshot: full dict from BehaviorCollector.snapshot()
        features: feature dict from FeatureExtractor.extract()
        fatigue_score: user-reported 1–5
        activity_label: freeform description e.g. 'coding', 'browsing'
    """
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

    # Map score to class label
    if fatigue_score <= 2:
        fatigue_label = "Normal"
    elif fatigue_score == 3:
        fatigue_label = "Mild"
    else:
        fatigue_label = "High"

    timestamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    # 1. Save raw JSON snapshot
    raw_path = SESSIONS_DIR / f"raw_{session_id}.json"
    with open(raw_path, "w") as f:
        json.dump({
            "session_id": session_id,
            "timestamp": timestamp,
            "fatigue_score": fatigue_score,
            "fatigue_label": fatigue_label,
            "activity_label": activity_label,
            "features": features,
            "raw": raw_snapshot,
        }, f, indent=2)
    logger.info(f"Raw session saved → {raw_path}")

    # 2. Append feature row to training CSV
    _ensure_csv_header()
    row = {**features}
    row["fatigue_label"] = fatigue_label
    row["fatigue_score_raw"] = fatigue_score
    row["activity_label"] = activity_label
    row["session_id"] = session_id
    row["timestamp"] = timestamp

    with open(TRAINING_CSV, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FEATURE_COLUMNS, extrasaction="ignore")
        writer.writerow(row)

    logger.info(f"Feature row appended to {TRAINING_CSV} — label={fatigue_label}")
    return {"session_id": session_id, "fatigue_label": fatigue_label, "timestamp": timestamp}


def load_training_data():
    """Load the training CSV as a list of dicts. Returns [] if not found."""
    if not TRAINING_CSV.exists():
        return []
    with open(TRAINING_CSV, newline="") as f:
        return list(csv.DictReader(f))


def list_sessions() -> list[dict]:
    """Return metadata for all saved sessions (reads CSV only)."""
    rows = load_training_data()
    return [
        {
            "session_id": r["session_id"],
            "timestamp": r["timestamp"],
            "fatigue_label": r["fatigue_label"],
            "fatigue_score_raw": r["fatigue_score_raw"],
            "activity_label": r["activity_label"],
            "session_duration": r.get("session_duration", ""),
        }
        for r in rows
    ]


def generate_session_id() -> str:
    return uuid.uuid4().hex[:12]
