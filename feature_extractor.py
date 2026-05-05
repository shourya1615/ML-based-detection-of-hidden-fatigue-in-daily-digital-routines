"""
feature_extractor.py — Compute behavioral features from raw collector events.

Features extracted:
  Keystroke: typing_speed, dwell_time_mean/std, flight_time_mean/std,
             backspace_rate, typing_speed_variance
  Mouse: avg_velocity, total_distance, click_frequency, idle_ratio,
         movement_smoothness
  Session: duration, active_ratio, pause_count, time_of_day_sin/cos
"""

import math
import time
import numpy as np
from typing import Any


class FeatureExtractor:

    # ─────────────────────────── public API ───────────────────────────── #

    def extract(self, snapshot: dict) -> dict:
        """
        Given a snapshot from BehaviorCollector.snapshot(),
        return a flat feature dictionary.
        """
        session_start: float = snapshot["session_start"]
        session_end: float = snapshot["session_end"]
        duration: float = max(session_end - session_start, 1.0)

        key_feats = self._keystroke_features(snapshot["key_events"], duration)
        mouse_feats = self._mouse_features(
            snapshot["mouse_moves"],
            snapshot["mouse_clicks"],
            duration
        )
        session_feats = self._session_features(
            session_start, session_end, duration, snapshot["idle_periods"]
        )

        return {**key_feats, **mouse_feats, **session_feats}

    # ─────────────────────────── keystroke ────────────────────────────── #

    def _keystroke_features(self, key_events: list[dict], duration: float) -> dict:
        presses = [e for e in key_events if e["event"] == "press"]
        releases = [e for e in key_events if e["event"] == "release"]

        n_keys = len(presses)
        typing_speed = n_keys / duration  # keys per second

        # Dwell times (press-to-release for matching keys)
        dwell_times = []
        press_map: dict[str, float] = {}
        for e in key_events:
            k = e["key"]
            if e["event"] == "press":
                press_map[k] = e["ts"]
            elif e["event"] == "release" and k in press_map:
                dwell = e["ts"] - press_map.pop(k)
                if 0.01 < dwell < 1.0:  # sanity filter
                    dwell_times.append(dwell)

        # Flight times (between consecutive key presses)
        press_ts = sorted([e["ts"] for e in presses])
        flight_times = [
            press_ts[i + 1] - press_ts[i]
            for i in range(len(press_ts) - 1)
            if 0.01 < press_ts[i + 1] - press_ts[i] < 2.0
        ]

        # Backspace rate
        backspaces = sum(
            1 for e in presses
            if "backspace" in str(e["key"]).lower() or e["key"] == "\x08"
        )
        backspace_rate = backspaces / max(n_keys, 1)

        # Per-10-second windows → typing speed variance
        window_counts: dict[int, int] = {}
        for e in presses:
            bucket = int((e["ts"] - (presses[0]["ts"] if presses else 0)) / 10)
            window_counts[bucket] = window_counts.get(bucket, 0) + 1
        speed_variance = float(np.var(list(window_counts.values()))) if window_counts else 0.0

        return {
            "typing_speed":           round(typing_speed, 4),
            "dwell_time_mean":        round(float(np.mean(dwell_times)), 4) if dwell_times else 0.0,
            "dwell_time_std":         round(float(np.std(dwell_times)), 4) if dwell_times else 0.0,
            "flight_time_mean":       round(float(np.mean(flight_times)), 4) if flight_times else 0.0,
            "flight_time_std":        round(float(np.std(flight_times)), 4) if flight_times else 0.0,
            "backspace_rate":         round(backspace_rate, 4),
            "typing_speed_variance":  round(speed_variance, 4),
            "total_keystrokes":       n_keys,
        }

    # ─────────────────────────── mouse ────────────────────────────── #

    def _mouse_features(
        self,
        moves: list[dict],
        clicks: list[dict],
        duration: float
    ) -> dict:
        if len(moves) < 2:
            return {
                "avg_velocity": 0.0,
                "total_distance": 0.0,
                "click_frequency": 0.0,
                "movement_smoothness": 0.0,
            }

        # Sort by timestamp
        moves_sorted = sorted(moves, key=lambda e: e["ts"])

        distances: list[float] = []
        velocities: list[float] = []
        direction_changes = 0

        prev_dx, prev_dy = 0.0, 0.0

        for i in range(1, len(moves_sorted)):
            prev = moves_sorted[i - 1]
            curr = moves_sorted[i]
            dt = curr["ts"] - prev["ts"]
            dx = curr["x"] - prev["x"]
            dy = curr["y"] - prev["y"]
            dist = math.hypot(dx, dy)
            distances.append(dist)

            if dt > 0:
                velocities.append(dist / dt)

            # Direction change detection
            if i > 1 and (prev_dx != 0 or prev_dy != 0):
                dot = dx * prev_dx + dy * prev_dy
                mag_prev = math.hypot(prev_dx, prev_dy)
                mag_curr = math.hypot(dx, dy)
                if mag_prev > 0 and mag_curr > 0:
                    cos_angle = dot / (mag_prev * mag_curr)
                    cos_angle = max(-1.0, min(1.0, cos_angle))
                    if math.acos(cos_angle) > math.pi / 4:
                        direction_changes += 1

            prev_dx, prev_dy = dx, dy

        total_dist = sum(distances)
        avg_vel = float(np.mean(velocities)) if velocities else 0.0
        smoothness = direction_changes / max(len(moves_sorted), 1)

        click_freq = len(clicks) / duration  # clicks per second

        return {
            "avg_velocity":         round(avg_vel, 4),
            "total_distance":       round(total_dist, 2),
            "click_frequency":      round(click_freq, 4),
            "movement_smoothness":  round(smoothness, 4),  # higher = jerkier
        }

    # ─────────────────────────── session ──────────────────────────── #

    def _session_features(
        self,
        start: float,
        end: float,
        duration: float,
        idle_periods: list[dict]
    ) -> dict:
        total_idle = sum(p["duration"] for p in idle_periods)
        active_time = max(duration - total_idle, 0.0)
        active_ratio = active_time / duration
        pause_count = len(idle_periods)
        idle_ratio = total_idle / duration

        # Time of day encoded as sin/cos (hour in 0–23 range)
        hour = time.localtime(start).tm_hour + time.localtime(start).tm_min / 60
        tod_sin = math.sin(2 * math.pi * hour / 24)
        tod_cos = math.cos(2 * math.pi * hour / 24)

        return {
            "session_duration":  round(duration, 2),
            "active_ratio":      round(active_ratio, 4),
            "idle_ratio":        round(idle_ratio, 4),
            "pause_count":       pause_count,
            "total_idle_sec":    round(total_idle, 2),
            "time_of_day_sin":   round(tod_sin, 4),
            "time_of_day_cos":   round(tod_cos, 4),
        }
