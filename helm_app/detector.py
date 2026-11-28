"""YOLO inference + annotation drawing for the helmet detector (best.pt)."""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
WEIGHTS = ROOT / "best.pt"

HELMET, NO_HELMET, NONE = "helmet", "no_helmet", "none"

COLORS = {HELMET: (11, 122, 75), NO_HELMET: (196, 32, 50)}
LABELS = {HELMET: "HELMET", NO_HELMET: "NO HELMET"}


@dataclass
class Detection:
    kind: str  # HELMET | NO_HELMET
    conf: float
    box: tuple[float, float, float, float]  # x1, y1, x2, y2 in pixels

    def to_dict(self) -> dict:
        return {"kind": self.kind, "conf": self.conf, "box": list(self.box)}

    @classmethod
    def from_dict(cls, d: dict) -> "Detection":
        return cls(d["kind"], float(d["conf"]), tuple(d["box"]))


@dataclass
class Result:
    detections: list[Detection] = field(default_factory=list)
    elapsed_ms: float = 0.0
    imgsz: int = 0

    @property
    def status(self) -> str:
        """Frame-level verdict: any rider without a helmet makes it a violation."""
        kinds = {d.kind for d in self.detections}
        if NO_HELMET in kinds:
            return NO_HELMET
        if HELMET in kinds:
            return HELMET
        return NONE

    @property
    def top(self) -> Detection | None:
        """The single most confident box, whatever its class."""
        return max(self.detections, key=lambda d: d.conf, default=None)

    @property
    def confidence(self) -> float:
        """Highest confidence among all detected boxes."""
        return self.top.conf if self.top else 0.0

    def count(self, kind: str) -> int:
        return sum(d.kind == kind for d in self.detections)


def load_model():
    from ultralytics import YOLO  # imported lazily: heavy import

    return YOLO(str(WEIGHTS))


def _kind_from_name(name: str) -> str:
    n = name.lower()
    return NO_HELMET if ("without" in n or "no" in n.split()) else HELMET


def prepare(image: Image.Image) -> Image.Image:
    """Respect EXIF rotation from phone photos and force 3-channel RGB."""
    return ImageOps.exif_transpose(image).convert("RGB")


def auto_imgsz(image: Image.Image, cap: int = 960, floor: int = 320) -> int:
    """Native resolution (rounded up to a multiple of 32), clamped to [floor, cap].

    Upscaling a small photo to 960 makes the head far larger than anything in the
    training set and the confidence collapses (e.g. 0.79 at 320 vs 0.39 at 960 on a
    399x501 close-up), so small images are run near their own size instead.
    """
    side = max(image.size)
    return int(min(cap, max(floor, -(-side // 32) * 32)))


def run(model, image: Image.Image, conf: float = 0.4, imgsz: int | None = None) -> Result:
    if imgsz is None:
        imgsz = auto_imgsz(image)
    start = time.perf_counter()
    pred = model.predict(image, conf=conf, imgsz=imgsz, verbose=False)[0]
    elapsed = (time.perf_counter() - start) * 1000

    dets = []
    names = pred.names
    for xyxy, c, cls in zip(pred.boxes.xyxy.tolist(), pred.boxes.conf.tolist(), pred.boxes.cls.tolist()):
        dets.append(Detection(_kind_from_name(names[int(cls)]), float(c), tuple(xyxy)))
    dets.sort(key=lambda d: d.conf, reverse=True)
    return Result(dets, elapsed, imgsz)


def _font(size: int):
    for name in ("consolab.ttf", "consola.ttf", "DejaVuSansMono-Bold.ttf", "arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def annotate(image: Image.Image, detections: list[Detection], show_box: bool = True,
             show_score: bool = True) -> Image.Image:
    img = image.copy()
    if not show_box or not detections:
        return img
    draw = ImageDraw.Draw(img)
    w, h = img.size
    stroke = max(2, round(min(w, h) / 220))
    font = _font(max(12, round(min(w, h) / 38)))
    pad = max(3, stroke + 1)

    for d in detections:
        color = COLORS[d.kind]
        x1, y1, x2, y2 = d.box
        draw.rectangle([x1, y1, x2, y2], outline=color, width=stroke)
        text = LABELS[d.kind] + (f": {d.conf * 100:.1f}%" if show_score else "")
        l, t, r, b = draw.textbbox((0, 0), text, font=font)
        tw, th = r - l, b - t
        ty = y1 - th - 2 * pad
        if ty < 0:  # no room above the box: put the tag inside it
            ty = y1
        tx = min(max(0, x1), w - tw - 2 * pad)
        draw.rectangle([tx, ty, tx + tw + 2 * pad, ty + th + 2 * pad], fill=color)
        draw.text((tx + pad - l, ty + pad - t), text, fill=(255, 255, 255), font=font)
    return img
