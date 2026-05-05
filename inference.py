"""
inference.py — Load trained model and predict fatigue from a feature dict.

Provides:
    FatigueInference.predict(features: dict) -> InferenceResult
    InferenceResult: label, score (0–1), explanation list, top_features dict
"""

import json
import logging
import numpy as np
import joblib
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).parent
MODEL_PATH = BASE_DIR / "model" / "fatigue_model.pkl"
FEATURE_NAMES_PATH = BASE_DIR / "model" / "feature_names.json"

# Human-readable feature display names for explainability
FEATURE_DISPLAY = {
    "typing_speed":          "Typing Speed (keys/sec)",
    "dwell_time_mean":       "Avg Key Dwell Time",
    "dwell_time_std":        "Key Dwell Variability",
    "flight_time_mean":      "Avg Inter-key Interval",
    "flight_time_std":       "Inter-key Variability",
    "backspace_rate":        "Backspace / Error Rate",
    "typing_speed_variance": "Typing Speed Variance",
    "total_keystrokes":      "Total Keystrokes",
    "avg_velocity":          "Mouse Avg Velocity",
    "total_distance":        "Mouse Total Distance",
    "click_frequency":       "Mouse Click Frequency",
    "movement_smoothness":   "Mouse Jerkiness",
    "session_duration":      "Session Duration (sec)",
    "active_ratio":          "Active Time Ratio",
    "idle_ratio":            "Idle Time Ratio",
    "pause_count":           "Number of Pauses",
    "total_idle_sec":        "Total Idle Time (sec)",
    "time_of_day_sin":       "Time of Day (sin)",
    "time_of_day_cos":       "Time of Day (cos)",
}

# Descriptions for the top contributing feature in each direction
FATIGUE_MESSAGES = {
    "typing_speed":          ("low typing speed", "high typing speed"),
    "dwell_time_std":        ("high keystroke variability", "steady keystroke rhythm"),
    "flight_time_std":       ("erratic inter-key timing", "consistent keystroke timing"),
    "backspace_rate":        ("elevated error/backspace rate", "low error rate"),
    "typing_speed_variance": ("high typing speed fluctuation", "consistent typing pace"),
    "idle_ratio":            ("frequent idle periods", "low idle ratio"),
    "pause_count":           ("many pauses detected", "few pauses detected"),
    "movement_smoothness":   ("jerky mouse movement", "smooth mouse movement"),
    "avg_velocity":          ("slow mouse velocity", "fast mouse velocity"),
    "active_ratio":          ("low active time", "high active time"),
}


@dataclass
class InferenceResult:
    label: str                      # Normal / Mild / High
    score: float                    # 0.0–1.0
    probabilities: dict             # {Normal: p, Mild: p, High: p}
    top_features: dict              # {feature_name: importance}
    explanation: str                # Human-readable single sentence
    contributing_factors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "label": self.label,
            "score": round(self.score, 4),
            "score_pct": round(self.score * 100, 1),
            "probabilities": {k: round(v, 4) for k, v in self.probabilities.items()},
            "top_features": {
                FEATURE_DISPLAY.get(k, k): round(v, 4)
                for k, v in self.top_features.items()
            },
            "explanation": self.explanation,
            "contributing_factors": self.contributing_factors,
        }


class FatigueInference:

    def __init__(self):
        self.model = None
        self.feature_names: list[str] = []
        self._load()

    def _load(self):
        if MODEL_PATH.exists() and FEATURE_NAMES_PATH.exists():
            self.model = joblib.load(MODEL_PATH)
            with open(FEATURE_NAMES_PATH) as f:
                self.feature_names = json.load(f)
            logger.info("FatigueInference: model loaded from disk.")
        else:
            logger.warning("FatigueInference: no saved model found. Call train first.")

    def reload(self):
        """Reload from disk (call after retraining)."""
        self._load()

    def is_ready(self) -> bool:
        return self.model is not None

    def predict(self, features: dict) -> InferenceResult:
        """
        Run inference on a feature dict produced by FeatureExtractor.extract().

        Returns InferenceResult with label, score, and explanation.
        """
        if not self.is_ready():
            raise RuntimeError("Model not loaded. Run model_trainer.py first.")

        # Build feature vector (fill missing with 0)
        X = np.array([[features.get(f, 0.0) for f in self.feature_names]])

        label = self.model.predict(X)[0]
        probas = dict(zip(self.model.classes_, self.model.predict_proba(X)[0]))

        # Fatigue score: weighted combination of Mild and High probabilities
        score = probas.get("Mild", 0.0) * 0.5 + probas.get("High", 0.0) * 1.0
        score = min(1.0, max(0.0, score))

        # Feature importances
        importances = dict(zip(self.feature_names, self.model.feature_importances_))
        sorted_feats = sorted(importances.items(), key=lambda x: x[1], reverse=True)
        top_features = dict(sorted_feats[:5])

        # Build explanation
        contributing = []
        explanation = self._build_explanation(label, top_features, features)
        for feat, _ in sorted_feats[:3]:
            desc = FATIGUE_MESSAGES.get(feat)
            if desc:
                val = features.get(feat, 0)
                # Use "bad" description for High fatigue, "good" for Normal
                threshold = 0.5
                if feat in ("typing_speed", "active_ratio", "avg_velocity"):
                    # Lower = worse for fatigue
                    direction = 0 if label in ("High", "Mild") else 1
                else:
                    direction = 1 if label in ("High", "Mild") else 0
                contributing.append(desc[direction])

        return InferenceResult(
            label=label,
            score=score,
            probabilities=probas,
            top_features=top_features,
            explanation=explanation,
            contributing_factors=contributing,
        )

    def _build_explanation(self, label: str, top_features: dict, features: dict) -> str:
        top_names = list(top_features.keys())[:2]
        readable = [FEATURE_DISPLAY.get(n, n).lower() for n in top_names]

        if label == "High":
            return (
                f"High fatigue detected — driven by {readable[0]}"
                + (f" and {readable[1]}" if len(readable) > 1 else "")
                + ". An immediate break is recommended."
            )
        elif label == "Mild":
            return (
                f"Mild fatigue building — influenced by {readable[0]}"
                + (f" and {readable[1]}" if len(readable) > 1 else "")
                + ". Consider a short pause."
            )
        else:
            return (
                f"No significant fatigue — {readable[0]}"
                + (f" and {readable[1]}" if len(readable) > 1 else "")
                + " are within normal range."
            )
