# NeuroSync — Cognitive Fatigue Detection MVP

> Non-intrusive behavioral fatigue detection using keyboard & mouse interaction data.

## 📁 Project Structure

```
fatigue-detection/
├── collector.py           # Real-time keyboard/mouse event capture (pynput)
├── feature_extractor.py   # 19 behavioral features from raw events
├── data_store.py          # Persist sessions + append labeled rows to CSV
├── model_trainer.py       # Train Random Forest, save model/fatigue_model.pkl
├── inference.py           # Load model, predict label + generate explanation
├── generate_synthetic.py  # Bootstrap training data (2000 synthetic rows)
├── server.py              # FastAPI backend + WebSocket live streaming
├── static/
│   ├── index.html         # Glassmorphism dashboard UI
│   ├── style.css          # Dark design system
│   └── script.js          # Chart.js, WebSocket, gauge animation
├── data/
│   ├── training_data.csv  # Growing labeled feature dataset
│   └── sessions/          # Raw JSON per session
└── model/
    ├── fatigue_model.pkl  # Trained Random Forest
    └── feature_names.json
```

## 🚀 Setup & Run

### 1. Install dependencies
```bash
cd fatigue-detection
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Generate synthetic training data (first run only)
```bash
python generate_synthetic.py --samples 2000
```

### 3. Train the model
```bash
python model_trainer.py
```

### 4. Start the server
```bash
uvicorn server:app --host 0.0.0.0 --port 8000
```

Then open **http://localhost:8000** in your browser.

> **Note:** The server auto-trains on startup if no model is found.

> **macOS:** pynput may require accessibility permissions.  
> Go to **System Preferences → Privacy & Security → Accessibility** and allow your terminal.

---

## 🖥️ How to Use

1. **Start Session** — Click in the sidebar to begin collecting your keyboard/mouse behavior
2. **Work normally** — Type, scroll, click as you would during regular computer use
3. **Stop Session** — Stops collection and runs instant feature extraction + prediction
4. **Rate your fatigue** — Use the slider (1=Fresh → 5=Exhausted) and click **Save & Analyse**
5. The labeled session is saved to `data/training_data.csv` for future model improvement

---

## 📊 Features Extracted

| Category   | Features |
|------------|---------|
| Keystroke  | typing_speed, dwell_time_mean/std, flight_time_mean/std, backspace_rate, typing_speed_variance |
| Mouse      | avg_velocity, total_distance, click_frequency, movement_smoothness |
| Session    | duration, active_ratio, idle_ratio, pause_count, total_idle_sec, time_of_day_sin/cos |

## 🏷️ Labels

| User Rating | Fatigue Label |
|------------|--------------|
| 1–2        | Normal        |
| 3          | Mild          |
| 4–5        | High          |

---

## 🔄 Retrain with New Data

As you collect more real sessions:
```bash
python model_trainer.py
```

Or use the API endpoint: `POST /api/model/train`

---

## 🌐 API Reference

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/session/start` | Start a new session |
| `POST` | `/api/session/stop` | Stop session, extract features |
| `GET`  | `/api/session/predict` | Run inference on last session |
| `POST` | `/api/session/label` | Save label `{fatigue_score: 1-5, activity_label: "coding"}` |
| `GET`  | `/api/sessions` | List all saved sessions |
| `GET`  | `/api/model/status` | Model status + training row count |
| `POST` | `/api/model/train` | Retrain model |
| `WS`   | `/ws/live` | Live feature stream (2s interval) |
