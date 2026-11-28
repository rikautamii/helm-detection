"""Detection history: SQLite for records, JPEG files for the source images."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

from PIL import Image

from .detector import Detection, Result

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
IMG_DIR = DATA_DIR / "images"
DB_PATH = DATA_DIR / "history.db"

WIB = timezone(timedelta(hours=7))
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def _conn() -> sqlite3.Connection:
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """CREATE TABLE IF NOT EXISTS detections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            status TEXT NOT NULL,
            confidence REAL NOT NULL,
            source TEXT NOT NULL,
            detections TEXT NOT NULL,
            image_file TEXT NOT NULL
        )"""
    )
    return conn


def now() -> datetime:
    return datetime.now(WIB)


def format_time(dt: datetime) -> str:
    dt = dt.astimezone(WIB)
    return f"{dt.day:02d} {BULAN[dt.month - 1]} {dt.year}, {dt:%H:%M:%S} WIB"


def det_code(row_id: int, created: datetime) -> str:
    return f"DET-{created.year}-{999 + row_id}"


def _row_to_record(row: sqlite3.Row) -> dict:
    created = datetime.fromisoformat(row["created_at"])
    dets = [Detection.from_dict(d) for d in json.loads(row["detections"])]
    return {
        "id": row["id"],
        "code": det_code(row["id"], created),
        "created": created,
        "time_label": format_time(created),
        "status": row["status"],
        "confidence": row["confidence"],
        "source": row["source"],
        "detections": dets,
        "image_path": IMG_DIR / row["image_file"],
    }


def save(image: Image.Image, result: Result, source: str, created: datetime) -> dict:
    with _conn() as conn:
        cur = conn.execute(
            "INSERT INTO detections (created_at, status, confidence, source, detections, image_file)"
            " VALUES (?, ?, ?, ?, ?, '')",
            (created.isoformat(), result.status, result.confidence, source,
             json.dumps([d.to_dict() for d in result.detections])),
        )
        row_id = cur.lastrowid
        fname = f"{row_id:06d}.jpg"
        image.save(IMG_DIR / fname, "JPEG", quality=92)
        conn.execute("UPDATE detections SET image_file = ? WHERE id = ?", (fname, row_id))
        row = conn.execute("SELECT * FROM detections WHERE id = ?", (row_id,)).fetchone()
    return _row_to_record(row)


def list_all() -> list[dict]:
    with _conn() as conn:
        rows = conn.execute("SELECT * FROM detections ORDER BY id DESC").fetchall()
    return [_row_to_record(r) for r in rows]


def delete(row_id: int) -> None:
    with _conn() as conn:
        row = conn.execute("SELECT image_file FROM detections WHERE id = ?", (row_id,)).fetchone()
        conn.execute("DELETE FROM detections WHERE id = ?", (row_id,))
    if row and row["image_file"]:
        (IMG_DIR / row["image_file"]).unlink(missing_ok=True)
