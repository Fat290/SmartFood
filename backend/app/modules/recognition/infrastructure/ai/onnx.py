"""ONNX Runtime adapter for the two-output freshness model (ml/scripts/03b_freshness44_two_head.ipynb): one head names
the food, the other judges Fresh / Rotten. Pre- and post-processing match `decide` in the notebook. CPU-bound: call it
in a thread."""

import io
import json
from pathlib import Path

import numpy as np
import onnxruntime as ort
from PIL import Image

from app.modules.recognition.domain.entities import Freshness


def softmax(logits: np.ndarray, temperature: float) -> np.ndarray:
    z = logits / temperature
    e = np.exp(z - z.max())
    return e / e.sum()


class OnnxClassifier:
    """Reads classifier_<name>.json, the manifest notebook 03b writes next to the ONNX file."""

    def __init__(self, manifest: Path) -> None:
        m = json.loads(manifest.read_text(encoding="utf-8"))
        self._sess = ort.InferenceSession(str(manifest.with_name(m["onnx"])), providers=["CPUExecutionProvider"])
        self.version: str = m["version"]
        self.types: list[str] = m["types"]
        self.other: str = m["other"]
        self.foods = [t for t in self.types if t != self.other]
        self.states: list[Freshness] = m["states"]
        self.outputs = [m["outputs"]["type"], m["outputs"]["fresh"]]
        self.size: int = m["input_size"]
        self.mean = np.array(m["mean"], np.float32)
        self.std = np.array(m["std"], np.float32)
        self.t_type = float(m["temperature_type"])
        self.t_fresh = float(m["temperature_fresh"])
        self.other_threshold = float(m["other_threshold"])

    def classify(self, crop: bytes) -> tuple[str | None, float, dict[Freshness, float]]:
        with Image.open(io.BytesIO(crop)) as raw:
            img = raw.convert("RGB").resize((self.size, self.size), Image.Resampling.BILINEAR)
        x = ((np.asarray(img, np.float32) / 255 - self.mean) / self.std).transpose(2, 0, 1)[None]
        type_logits, fresh_logits = self._sess.run(self.outputs, {"input": x})
        pt, pf = softmax(type_logits[0], self.t_type), softmax(fresh_logits[0], self.t_fresh)
        i = int(pt.argmax())
        # "other" when the model names it, or is not sure enough of any known food (calibrated in the notebook)
        food = None if self.types[i] == self.other or pt[i] < self.other_threshold else self.types[i]
        return food, float(pt[i]), {s: float(v) for s, v in zip(self.states, pf, strict=True)}
