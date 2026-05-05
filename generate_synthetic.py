"""
generate_synthetic.py — Bootstrap training data when no real sessions exist yet.

Generates realistic synthetic feature vectors with Normal/Mild/High labels
based on known behavioral patterns of cognitive fatigue, and writes them
to data/training_data.csv so the model can be trained immediately.

Usage:
    python generate_synthetic.py [--samples 2000]
"""

import argparse
import csv
import uuid
import math
import time
import random
import numpy as np
from pathlib import Path

TRAINING_CSV = Path(__file__).parent / "data" / "training_data.csv"

FEATURE_COLUMNS = [
    "typing_speed", "dwell_time_mean", "dwell_time_std",
    "flight_time_mean", "flight_time_std",
    "backspace_rate", "typing_speed_variance", "total_keystrokes",
    "avg_velocity", "total_distance", "click_frequency", "movement_smoothness",
    "session_duration", "active_ratio", "idle_ratio", "pause_count",
    "total_idle_sec", "time_of_day_sin", "time_of_day_cos",
    "fatigue_label", "fatigue_score_raw", "activity_label",
    "session_id", "timestamp",
]

# Mean ± noise per fatigue level
PROFILES = {
    "Normal": {
        "typing_speed": (4.0, 0.5),
        "dwell_time_mean": (0.08, 0.01),
        "dwell_time_std": (0.02, 0.005),
        "flight_time_mean": (0.12, 0.02),
        "flight_time_std": (0.04, 0.01),
        "backspace_rate": (0.03, 0.01),
        "typing_speed_variance": (1.5, 0.5),
        "total_keystrokes": (500, 100),
        "avg_velocity": (400, 80),
        "total_distance": (8000, 1500),
        "click_frequency": (0.05, 0.015),
        "movement_smoothness": (0.12, 0.03),
        "session_duration": (900, 150),
        "active_ratio": (0.85, 0.05),
        "idle_ratio": (0.15, 0.05),
        "pause_count": (3, 1),
        "total_idle_sec": (135, 30),
        "fatigue_score_raw": (1.5, 0.4),
    },
    "Mild": {
        "typing_speed": (2.8, 0.5),
        "dwell_time_mean": (0.11, 0.015),
        "dwell_time_std": (0.04, 0.01),
        "flight_time_mean": (0.18, 0.03),
        "flight_time_std": (0.08, 0.02),
        "backspace_rate": (0.08, 0.02),
        "typing_speed_variance": (4.0, 1.0),
        "total_keystrokes": (320, 80),
        "avg_velocity": (250, 70),
        "total_distance": (5000, 1200),
        "click_frequency": (0.03, 0.01),
        "movement_smoothness": (0.22, 0.05),
        "session_duration": (1200, 200),
        "active_ratio": (0.68, 0.07),
        "idle_ratio": (0.32, 0.07),
        "pause_count": (7, 2),
        "total_idle_sec": (384, 80),
        "fatigue_score_raw": (3.0, 0.3),
    },
    "High": {
        "typing_speed": (1.5, 0.4),
        "dwell_time_mean": (0.17, 0.02),
        "dwell_time_std": (0.08, 0.02),
        "flight_time_mean": (0.28, 0.05),
        "flight_time_std": (0.15, 0.04),
        "backspace_rate": (0.15, 0.04),
        "typing_speed_variance": (9.0, 2.5),
        "total_keystrokes": (160, 60),
        "avg_velocity": (120, 50),
        "total_distance": (2500, 800),
        "click_frequency": (0.015, 0.007),
        "movement_smoothness": (0.38, 0.08),
        "session_duration": (1800, 300),
        "active_ratio": (0.45, 0.1),
        "idle_ratio": (0.55, 0.1),
        "pause_count": (14, 4),
        "total_idle_sec": (990, 180),
        "fatigue_score_raw": (4.5, 0.4),
    },
}

ACTIVITIES = ["coding", "browsing", "writing", "data-entry", "reading", "meetings"]


def _sample(mean, std):
    return max(0.0, np.random.normal(mean, std))


def generate_row(label: str, hour: int | None = None) -> dict:
    prof = PROFILES[label]
    hour = hour if hour is not None else random.randint(8, 22)
    tod_sin = math.sin(2 * math.pi * hour / 24)
    tod_cos = math.cos(2 * math.pi * hour / 24)

    row = {feat: round(_sample(mu, sigma), 4) for feat, (mu, sigma) in prof.items()
           if feat != "fatigue_score_raw"}

    raw_score = min(5, max(1, round(_sample(*prof["fatigue_score_raw"]))))
    row["fatigue_score_raw"] = raw_score
    row["fatigue_label"] = label
    row["time_of_day_sin"] = round(tod_sin, 4)
    row["time_of_day_cos"] = round(tod_cos, 4)
    row["activity_label"] = random.choice(ACTIVITIES)
    row["session_id"] = uuid.uuid4().hex[:12]
    row["timestamp"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    return row


def generate(samples: int = 2000, overwrite: bool = False):
    TRAINING_CSV.parent.mkdir(parents=True, exist_ok=True)
    mode = "w" if overwrite or not TRAINING_CSV.exists() else "a"
    write_header = mode == "w" or not TRAINING_CSV.exists()

    # Balanced: 1/3 each class
    per_class = samples // 3
    labels = (
        ["Normal"] * per_class
        + ["Mild"] * per_class
        + ["High"] * (samples - 2 * per_class)
    )
    random.shuffle(labels)

    with open(TRAINING_CSV, mode, newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FEATURE_COLUMNS, extrasaction="ignore")
        if write_header:
            writer.writeheader()
        for lbl in labels:
            writer.writerow(generate_row(lbl))

    print(f"✅ Generated {samples} synthetic rows → {TRAINING_CSV}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--samples", type=int, default=2000)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()
    generate(args.samples, args.overwrite)
