"""ONNX Runtime adapters for Tier 1 (YOLO11s, notebook ml/scripts/01b_fresh_yolo.ipynb) and Tier 2 (the freshness
classifiers, ml/scripts/02_classifier.ipynb). Pre- and post-processing match the notebooks and
ml/scripts/try_fresh_yolo.py. Both are CPU-bound: call them in a thread."""

import ast
import io
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

from app.modules.recognition.domain.entities import Box, Freshness

MAX_BOXES = 30  # more boxes than this are clutter for the review screen and make the Gemini cross-check long


def _session(path: Path) -> ort.InferenceSession:
    return ort.InferenceSession(str(path), providers=["CPUExecutionProvider"])


def letterbox(img: Image.Image, size: int) -> tuple[Image.Image, float, tuple[int, int]]:
    """Keep the aspect ratio, pad with grey 114 like ultralytics. Square image, scale, padding (x, y)."""
    w, h = img.size
    r = min(size / w, size / h)
    nw, nh = round(w * r), round(h * r)
    px, py = (size - nw) // 2, (size - nh) // 2
    canvas = Image.new("RGB", (size, size), (114, 114, 114))
    canvas.paste(img.resize((nw, nh), Image.Resampling.BILINEAR), (px, py))
    return canvas, r, (px, py)


def nms(boxes: np.ndarray, scores: np.ndarray, iou_thr: float) -> list[int]:
    """boxes (n, 4) xyxy. Indices kept, highest score first."""
    order, keep = scores.argsort()[::-1], []
    area = (boxes[:, 2] - boxes[:, 0]) * (boxes[:, 3] - boxes[:, 1])
    while order.size:
        i, rest = order[0], order[1:]
        keep.append(int(i))
        w = np.clip(np.minimum(boxes[i, 2], boxes[rest, 2]) - np.maximum(boxes[i, 0], boxes[rest, 0]), 0, None)
        h = np.clip(np.minimum(boxes[i, 3], boxes[rest, 3]) - np.maximum(boxes[i, 1], boxes[rest, 1]), 0, None)
        iou = w * h / (area[i] + area[rest] - w * h + 1e-9)
        order = rest[iou < iou_thr]
    return keep


def candidates(out: np.ndarray, r: float, pad: tuple[int, int], conf: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """output0 (1, 4 + nc, N): cx, cy, w, h on the 640 input, then the score of each class (already sigmoid).
    Every box at or above `conf`, in the coordinates of the image that went in, before NMS."""
    p = out[0].T
    cls, score = p[:, 4:].argmax(1), p[:, 4:].max(1)
    m = score >= conf
    p, cls, score = p[m], cls[m], score[m]
    xy = np.stack([p[:, 0] - p[:, 2] / 2, p[:, 1] - p[:, 3] / 2, p[:, 0] + p[:, 2] / 2, p[:, 1] + p[:, 3] / 2], 1)
    return (xy - [pad[0], pad[1], pad[0], pad[1]]) / r, cls, score


def decode(
    out: np.ndarray, r: float, pad: tuple[int, int], conf: float, iou_thr: float
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """One view: candidates, then class-agnostic NMS: one box per physical item, whatever label it got (an inventory
    counts items)."""
    xy, cls, score = candidates(out, r, pad, conf)
    keep = nms(xy, score, iou_thr)[:MAX_BOXES]
    return xy[keep], cls[keep], score[keep]


# Tiled inference (2026-11-26): the training photos of meat and fish are close-ups, so a whole table at 640 px shows
# each tray too small to be seen (a real 480x640 photo: beef 0.003 on the full view, 0.73 on its tray cut out). The
# full photo plus four corner tiles of 60% x 60% (20% overlap) each go to the model, then the boxes are merged
TILE = 0.6
EDGE = 0.02  # a tile box this close (share of the tile) to an inner edge of its tile is a cut-off part of something


def views(w: int, h: int) -> list[tuple[int, int, int, int]]:
    """The full photo, then the four corner tiles, as (x0, y0, x1, y1)."""
    tw, th = round(w * TILE), round(h * TILE)
    return [(0, 0, w, h)] + [(x, y, x + tw, y + th) for y in (0, h - th) for x in (0, w - tw)]


def touches_inner_edge(box: np.ndarray, view: tuple[int, int, int, int], w: int, h: int) -> bool:
    """Is this box (photo coordinates) cut by a tile border that is not the photo's own border?"""
    x0, y0, x1, y1 = view
    mx, my = (x1 - x0) * EDGE, (y1 - y0) * EDGE
    return bool(
        (x0 > 0 and box[0] <= x0 + mx) or (y0 > 0 and box[1] <= y0 + my)
        or (x1 < w and box[2] >= x1 - mx) or (y1 < h and box[3] >= y1 - my)
    )  # fmt: skip


def merge_views(xy: np.ndarray, score: np.ndarray, view: np.ndarray, iou_thr: float, inside: float = 0.85) -> list[int]:
    """NMS over every view, then drop a box that lies mostly (`inside` of its area) in a higher-scoring box of another
    view: the same item seen whole in one view and in part in another. Indices kept, highest score first."""
    keep: list[int] = []
    area = (xy[:, 2] - xy[:, 0]) * (xy[:, 3] - xy[:, 1])
    for i in nms(xy, score, iou_thr):
        w = np.clip(np.minimum(xy[i, 2], xy[keep, 2]) - np.maximum(xy[i, 0], xy[keep, 0]), 0, None)
        h = np.clip(np.minimum(xy[i, 3], xy[keep, 3]) - np.maximum(xy[i, 1], xy[keep, 1]), 0, None)
        covered = (w * h) / max(area[i], 1e-9) >= inside
        if not np.any(covered & (view[keep] != view[i])):
            keep.append(i)
    return keep


class YoloDetector:
    """Tier 1. Class names and input size come from the ONNX metadata ultralytics writes."""

    def __init__(self, path: Path, conf: float = 0.25, iou: float = 0.7, tiles: bool = True) -> None:
        self._sess = _session(path)
        meta = self._sess.get_modelmeta().custom_metadata_map
        self.names: dict[int, str] = ast.literal_eval(meta["names"])
        self.size: int = ast.literal_eval(meta["imgsz"])[0]
        self.conf, self.iou, self.tiles = conf, iou, tiles
        self._input = self._sess.get_inputs()[0].name

    def detect(self, image: bytes) -> list[tuple[Box, str, float]]:
        with Image.open(io.BytesIO(image)) as raw:
            img = raw.convert("RGB")  # EXIF rotation was applied on upload (clean_image)
        w, h = img.size
        parts = []
        for v, (x0, y0, x1, y1) in enumerate(views(w, h) if self.tiles else [(0, 0, w, h)]):
            lb, r, pad = letterbox(img.crop((x0, y0, x1, y1)), self.size)
            x = (np.asarray(lb, np.float32) / 255).transpose(2, 0, 1)[None]
            pxy, pcls, pscore = candidates(self._sess.run(None, {self._input: x})[0], r, pad, self.conf)
            pxy = pxy + [x0, y0, x0, y0]
            ok = [i for i in range(len(pxy)) if v == 0 or not touches_inner_edge(pxy[i], (x0, y0, x1, y1), w, h)]
            parts.append((pxy[ok], pcls[ok], pscore[ok], np.full(len(ok), v)))
        xy, cls, score, view = (np.concatenate(a) for a in zip(*parts, strict=True))
        keep = merge_views(xy, score, view, self.iou)[:MAX_BOXES]
        xy, cls, score = xy[keep], cls[keep], score[keep]
        found = []
        for (x1, y1, x2, y2), c, s in zip(np.clip(xy, 0, [w, h, w, h]), cls, score, strict=True):
            if x2 > x1 and y2 > y1:
                found.append((Box(x1 / w, y1 / h, (x2 - x1) / w, (y2 - y1) / h), self.names[int(c)], float(s)))
        return found


def probabilities(logits: np.ndarray, output_type: str, temperature: float) -> np.ndarray:
    """Calibrated class probabilities of one crop, as get_probs in notebook 02.
    softmax: K logits. coral: K-1 threshold logits, P(y > k) = sigmoid, P(y = k) = P(y > k-1) - P(y > k)."""
    z = logits / temperature
    if output_type == "coral":
        cum = np.concatenate([[1.0], 1 / (1 + np.exp(-z)), [0.0]])
        p = np.clip(cum[:-1] - cum[1:], 0, None)
        return p / max(p.sum(), 1e-12)
    e = np.exp(z - z.max())
    return e / e.sum()


def choose(p: np.ndarray, classes: list[Freshness], fresh_threshold: float) -> int:
    """The state the app shows: the most likely one, but Fresh only at p(Fresh) >= fresh_threshold, else the next most
    likely (round 2, 2026-12-02: at 0.5 FoodClass2 rotten -> not fresh 92% as round 1, fresh -> fresh 60% vs 51%)."""
    first, second = (int(i) for i in p.argsort()[::-1][:2])
    return second if classes[first] == "Fresh" and p[first] < fresh_threshold else first


class OnnxClassifier:
    """Tier 2, one branch. Reads classifier_<branch>.json, the manifest notebook 02 writes next to the ONNX file."""

    def __init__(self, manifest: Path) -> None:
        m = json.loads(manifest.read_text(encoding="utf-8"))
        self._sess = _session(manifest.with_name(m["onnx"]))
        self.version = f"{m['branch']} {m['model']} {m['version']}"
        self.classes: list[Freshness] = m["classes"]
        self.size: int = m["input_size"]
        self.mean = np.array(m["mean"], np.float32)
        self.std = np.array(m["std"], np.float32)
        self.output_type: str = m["output_type"]
        self.temperature = float(m["temperature"])
        self.threshold = float(m["hitl_threshold"])
        self.always_confirm = bool(m.get("always_confirm", False))
        self.fresh_threshold = float(m.get("fresh_threshold", 0.0))

    def classify(self, crop: bytes) -> tuple[Freshness, float, bool]:
        with Image.open(io.BytesIO(crop)) as raw:
            img = raw.convert("RGB").resize((self.size, self.size), Image.Resampling.BILINEAR)
        x = ((np.asarray(img, np.float32) / 255 - self.mean) / self.std).transpose(2, 0, 1)[None]
        p = probabilities(self._sess.run(None, {"input": x})[0][0], self.output_type, self.temperature)
        i = choose(p, self.classes, self.fresh_threshold)
        return self.classes[i], float(p[i]), self.always_confirm or p[i] < self.threshold
