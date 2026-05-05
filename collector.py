"""
collector.py — Real-time Keyboard & Mouse Event Collector
Uses pynput to capture actual user interactions non-intrusively.
"""

import threading
import time
import logging
from collections import deque
from pynput import keyboard, mouse

logger = logging.getLogger(__name__)


class BehaviorCollector:
    """
    Background thread collector for keyboard and mouse events.
    All events are stored in memory as a deque for zero-overhead collection.
    """

    IDLE_THRESHOLD = 2.0  # seconds without activity = idle period

    def __init__(self, max_events: int = 50_000):
        # Raw event storage
        self.key_events: list[dict] = []          # {ts, key, event_type}
        self.mouse_moves: list[dict] = []         # {ts, x, y}
        self.mouse_clicks: list[dict] = []        # {ts, button, pressed}
        self.idle_periods: list[dict] = []        # {start, end, duration}

        self._lock = threading.Lock()
        self._running = False
        self._last_activity_ts = None
        self._idle_start = None

        self._kb_listener = None
        self._mouse_listener = None
        self.session_start_ts: float | None = None
        self.session_end_ts: float | None = None

    # ─────────────────────────── lifecycle ────────────────────────────── #

    def start(self):
        """Start listening for events in background threads."""
        self._running = True
        self.session_start_ts = time.time()
        self._last_activity_ts = self.session_start_ts
        self._idle_start = None

        # Clear previous events
        self.key_events.clear()
        self.mouse_moves.clear()
        self.mouse_clicks.clear()
        self.idle_periods.clear()

        self._kb_listener = keyboard.Listener(
            on_press=self._on_key_press,
            on_release=self._on_key_release
        )
        self._mouse_listener = mouse.Listener(
            on_move=self._on_mouse_move,
            on_click=self._on_mouse_click
        )

        self._kb_listener.start()
        self._mouse_listener.start()

        # Background idle monitor
        self._idle_thread = threading.Thread(target=self._idle_monitor, daemon=True)
        self._idle_thread.start()

        logger.info("BehaviorCollector started.")

    def stop(self) -> dict:
        """Stop collectors and return snapshot of all events."""
        self._running = False
        self.session_end_ts = time.time()

        if self._kb_listener:
            self._kb_listener.stop()
        if self._mouse_listener:
            self._mouse_listener.stop()

        # Close any open idle period
        with self._lock:
            if self._idle_start is not None:
                self.idle_periods.append({
                    "start": self._idle_start,
                    "end": self.session_end_ts,
                    "duration": self.session_end_ts - self._idle_start
                })
                self._idle_start = None

        logger.info(f"BehaviorCollector stopped. "
                    f"Keys={len(self.key_events)}, "
                    f"Moves={len(self.mouse_moves)}, "
                    f"Clicks={len(self.mouse_clicks)}, "
                    f"Idles={len(self.idle_periods)}")

        return self.snapshot()

    def snapshot(self) -> dict:
        """Return a copy of all collected data."""
        with self._lock:
            return {
                "session_start": self.session_start_ts,
                "session_end": self.session_end_ts or time.time(),
                "key_events": list(self.key_events),
                "mouse_moves": list(self.mouse_moves),
                "mouse_clicks": list(self.mouse_clicks),
                "idle_periods": list(self.idle_periods),
            }

    # ─────────────────────────── handlers ─────────────────────────────── #

    def _on_key_press(self, key):
        ts = time.time()
        self._register_activity(ts)
        try:
            key_name = key.char if hasattr(key, "char") and key.char else str(key)
        except Exception:
            key_name = str(key)
        with self._lock:
            self.key_events.append({
                "ts": ts,
                "key": key_name,
                "event": "press"
            })

    def _on_key_release(self, key):
        ts = time.time()
        self._register_activity(ts)
        try:
            key_name = key.char if hasattr(key, "char") and key.char else str(key)
        except Exception:
            key_name = str(key)
        with self._lock:
            self.key_events.append({
                "ts": ts,
                "key": key_name,
                "event": "release"
            })

    def _on_mouse_move(self, x, y):
        ts = time.time()
        self._register_activity(ts)
        with self._lock:
            self.mouse_moves.append({"ts": ts, "x": x, "y": y})

    def _on_mouse_click(self, x, y, button, pressed):
        ts = time.time()
        self._register_activity(ts)
        with self._lock:
            self.mouse_clicks.append({
                "ts": ts,
                "x": x, "y": y,
                "button": str(button),
                "pressed": pressed
            })

    # ─────────────────────────── idle tracking ─────────────────────────── #

    def _register_activity(self, ts: float):
        with self._lock:
            if self._idle_start is not None:
                # End idle period
                duration = ts - self._idle_start
                if duration >= self.IDLE_THRESHOLD:
                    self.idle_periods.append({
                        "start": self._idle_start,
                        "end": ts,
                        "duration": duration
                    })
                self._idle_start = None
            self._last_activity_ts = ts

    def _idle_monitor(self):
        """Polls for inactivity every 0.5s to detect idle periods."""
        while self._running:
            time.sleep(0.5)
            now = time.time()
            with self._lock:
                if self._last_activity_ts is not None:
                    gap = now - self._last_activity_ts
                    if gap >= self.IDLE_THRESHOLD and self._idle_start is None:
                        self._idle_start = self._last_activity_ts
