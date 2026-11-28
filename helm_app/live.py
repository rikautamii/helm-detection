"""Real-time webcam detection for streamlit-webrtc.

YOLOv8m on CPU takes ~0.5-2 s per frame, far slower than the camera's frame rate.
So inference runs in one background worker that always picks up the *newest*
frame (older ones are dropped), while every outgoing video frame is drawn with
the most recent boxes. The video stays smooth; the boxes refresh at whatever
rate the CPU allows.
"""
from __future__ import annotations

import threading
import time

import numpy as np
from PIL import Image

from . import detector


class LiveDetector:
    def __init__(self, model):
        self.model = model
        # settings, updated from the Streamlit script on every rerun
        self.conf = 0.4
        self.imgsz: int | None = 320
        self.show_box = True
        self.show_score = True

        self._lock = threading.Lock()
        self._new_frame = threading.Event()
        self._pending: np.ndarray | None = None
        self._result: detector.Result | None = None
        self._result_frame: np.ndarray | None = None
        self._result_at = 0.0
        self._last_frame_at = 0.0
        self._fps = 0.0
        self._worker: threading.Thread | None = None

    # ---- called from the webrtc thread, once per camera frame ----
    def process(self, frame_rgb: np.ndarray) -> np.ndarray:
        with self._lock:
            self._pending = frame_rgb
            self._last_frame_at = time.time()
            result = self._result
        self._new_frame.set()
        self._ensure_worker()
        if result is None or not result.detections:
            return frame_rgb
        img = detector.annotate(Image.fromarray(frame_rgb), result.detections, self.show_box, self.show_score)
        return np.asarray(img)

    def _ensure_worker(self) -> None:
        if self._worker is None or not self._worker.is_alive():
            self._worker = threading.Thread(target=self._loop, daemon=True, name="helmet-live")
            self._worker.start()

    def _loop(self) -> None:
        while True:
            if not self._new_frame.wait(timeout=10):
                return  # camera stopped; a new worker is started when frames return
            self._new_frame.clear()
            with self._lock:
                frame, self._pending = self._pending, None
            if frame is None:
                continue
            res = detector.run(self.model, Image.fromarray(frame), conf=self.conf, imgsz=self.imgsz)
            now = time.time()
            with self._lock:
                if self._result_at:
                    dt = now - self._result_at
                    self._fps = 0.7 * self._fps + 0.3 * (1 / dt) if self._fps else 1 / dt
                self._result, self._result_frame, self._result_at = res, frame, now

    # ---- read from the Streamlit script ----
    def snapshot(self):
        """(result, frame, detections-per-second, is_streaming) for the status panel."""
        with self._lock:
            streaming = time.time() - self._last_frame_at < 2
            return self._result, self._result_frame, self._fps, streaming

    def reset(self) -> None:
        with self._lock:
            self._result = self._result_frame = None
            self._result_at, self._fps = 0.0, 0.0
