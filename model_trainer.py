"""
model_trainer.py — Train a Random Forest classifier on collected + synthetic data.

Usage:
    python model_trainer.py

Reads:  data/training_data.csv
Saves:  model/fatigue_model.pkl
        model/feature_names.json
"""

import json
import logging
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent
DATA_CSV = BASE_DIR / "data" / "training_data.csv"
MODEL_DIR = BASE_DIR / "model"
MODEL_PATH = MODEL_DIR / "fatigue_model.pkl"
FEATURE_NAMES_PATH = MODEL_DIR / "feature_names.json"

FEATURE_COLS = [
    "typing_speed", "dwell_time_mean", "dwell_time_std",
    "flight_time_mean", "flight_time_std",
    "backspace_rate", "typing_speed_variance", "total_keystrokes",
    "avg_velocity", "total_distance", "click_frequency", "movement_smoothness",
    "session_duration", "active_ratio", "idle_ratio", "pause_count",
    "total_idle_sec", "time_of_day_sin", "time_of_day_cos",
]
TARGET_COL = "fatigue_label"


def train(df: pd.DataFrame | None = None) -> RandomForestClassifier:
    """
    Train a Random Forest on the provided DataFrame or on the CSV on disk.
    Returns the trained model.
    """
    if df is None:
        if not DATA_CSV.exists():
            raise FileNotFoundError(
                f"Training data not found at {DATA_CSV}. "
                "Run `python generate_synthetic.py` first."
            )
        df = pd.read_csv(DATA_CSV)

    # Only keep rows that have all feature columns and a label
    df = df.dropna(subset=FEATURE_COLS + [TARGET_COL])
    for col in FEATURE_COLS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=FEATURE_COLS)

    if len(df) < 10:
        raise ValueError(f"Not enough training data ({len(df)} rows). Need ≥ 10.")

    X = df[FEATURE_COLS].values
    y = df[TARGET_COL].values

    logger.info(f"Training on {len(df)} rows — class distribution: {dict(zip(*np.unique(y, return_counts=True)))}")

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    # If enough data, do a train/test split + report
    if len(df) >= 50:
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        logger.info("\n" + classification_report(y_test, y_pred))

        # Cross-val on full dataset
        scores = cross_val_score(model, X, y, cv=5, scoring="accuracy")
        logger.info(f"5-Fold CV Accuracy: {scores.mean():.3f} ± {scores.std():.3f}")
    else:
        model.fit(X, y)

    # Save
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    with open(FEATURE_NAMES_PATH, "w") as f:
        json.dump(FEATURE_COLS, f)

    logger.info(f"Model saved to {MODEL_PATH}")
    return model


if __name__ == "__main__":
    train()
