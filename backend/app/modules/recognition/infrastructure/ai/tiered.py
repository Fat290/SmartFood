"""The tiered scan (root CLAUDE.md §1b): ONNX first (YOLO11s, then the fruit freshness classifier for the classes it was
trained on), then Gemini cross-checks every box and adds the foods ONNX missed. Only the classifier judges freshness
(user decision 2026-12-02): every other food stays unchecked. Any disagreement or a missing second opinion sends the
item to the user. When Gemini fails (quota, overload, timeout) the ONNX result is
kept and every item waits for the user, instead of the whole scan failing."""

import asyncio
import json
import logging
from dataclasses import dataclass, replace
from pathlib import Path

from app.modules.recognition.domain.entities import (
    Box,
    DetectedFood,
    Freshness,
    Opinion,
)
from app.modules.recognition.domain.ports import FreshnessClassifier, ObjectDetector
from app.modules.recognition.infrastructure.ai.gemini import (
    GeminiVisionInference,
    to_detections,
)
from app.modules.recognition.infrastructure.ai.onnx import OnnxClassifier, YoloDetector
from app.modules.recognition.infrastructure.ai.prompts import (
    NOT_ASSESSABLE,
    CrossCheck,
    GeminiScan,
)
from app.modules.recognition.infrastructure.images import crop

log = logging.getLogger(__name__)

MEAT_FISH = "meat_fish_classifier"  # branch names of tier_routing.json (notebook 01b)
PRODUCE = "produce_classifier"  # the only branch that judges freshness (2026-12-02): the 7 classes it was trained on
DETECT_CONF_ALONE, DETECT_CONF_CHECKED = 0.25, 0.15  # YOLO box threshold without / with the Gemini cross-check
SEAFOOD = {"fish", "shrimp", "seafood"}  # run 2 has fish / shrimp; round 5 (2026-11-29) one class, seafood


@dataclass(frozen=True)
class OnnxItem:
    box: Box
    label: str  # YOLO class, lowercase ("bell pepper")
    confidence: float
    branch: str  # produce_classifier | meat_fish_classifier | llm_fallback
    state: tuple[Freshness, float, bool] | None  # classifier state, confidence, under its HITL threshold


def _p(value: float) -> float:
    return min(1.0, max(0.0, value))


def merge(found: list[OnnxItem], check: CrossCheck | None) -> list[DetectedFood]:
    """Rule 4.1: the classifier's state for the foods it was trained on; no state for the rest (user decision
    2026-12-02: they stay unchecked, Gemini's guess is not used). Gemini's name wins (it is more specific than the YOLO
    class). Both opinions are kept for the review screen."""
    answers = {c.id: c for c in check.checked} if check else {}
    out = []
    for i, o in enumerate(found):
        c = answers.get(i)
        state, state_conf, under_threshold = o.state if o.state else (None, None, False)
        detector = Opinion(o.label.capitalize(), state)
        llm_state: Freshness | None = None
        llm, disagree = None, False
        if c is not None:
            # Gemini's state only as a second opinion on a classifier state
            llm_state = None if c.freshness == NOT_ASSESSABLE or state is None else c.freshness  # type: ignore[assignment]
            llm = Opinion(c.name.strip() or detector.name, llm_state)
            disagree = not c.same_food or (state is not None and llm_state is not None and state != llm_state)
        if state is not None:
            freshness, freshness_conf, source = state, state_conf, "classifier"
        else:  # not a classifier food: unchecked, the user may set a state
            freshness, freshness_conf, source = None, None, "vision_llm"
        meat_fish = o.branch == MEAT_FISH
        out.append(
            DetectedFood(
                name=llm.name if llm else detector.name,
                category=c.category if c is not None else ("Seafood" if o.label in SEAFOOD else "Meat") if meat_fish else None,
                box=o.box,
                detection_confidence=o.confidence,
                food_confidence=_p(c.confidence) if c is not None else o.confidence,
                freshness=freshness,
                freshness_confidence=freshness_conf,
                state_source=source,  # type: ignore[arg-type]
                detector=detector,
                llm=llm,
                disagree=disagree,
                needs_review=c is None or disagree or meat_fish or under_threshold or freshness is None,
            )
        )
    if check:  # foods only Gemini saw: no classifier judged them, so unchecked too
        missed = to_detections(GeminiScan(items=check.missed))
        out += [replace(d, freshness=None, freshness_confidence=None, llm=Opinion(d.name, None), needs_review=True) for d in missed]
    return out


class TieredVisionInference:
    task_type = "detection"

    def __init__(
        self,
        detector: ObjectDetector,
        version: str,
        routing: dict[str, str],
        classifiers: dict[str, FreshnessClassifier],
        checker: GeminiVisionInference | None,
        check_timeout: float,
    ) -> None:
        # shortcut: the scan records only the YOLO version (version_tag is 40 chars); record the classifier versions
        # per assessment once they get retrained
        self.model = f"yolo11s_fresh {version}"
        self._detector, self._routing, self._classifiers = detector, routing, classifiers
        self._checker, self._check_timeout = checker, check_timeout

    def _onnx(self, image: bytes) -> list[OnnxItem]:
        items = []
        for box, label, conf in self._detector.detect(image):
            branch = self._routing.get(label, "llm_fallback")
            clf = self._classifiers.get(branch) if branch == PRODUCE else None
            items.append(OnnxItem(box, label, conf, branch, clf.classify(crop(image, box)) if clf else None))
        return items

    async def analyse(self, image: bytes, mime_type: str) -> list[DetectedFood]:
        found = await asyncio.to_thread(self._onnx, image)
        check = None
        if self._checker is not None:
            try:
                check = await asyncio.wait_for(
                    self._checker.cross_check(image, mime_type, [(o.label, o.box) for o in found]), self._check_timeout
                )
            except Exception:  # quota, overload, timeout, bad JSON: keep the ONNX result, the user confirms it all
                log.warning("Gemini cross-check failed; ONNX result only", exc_info=True)
        return merge(found, check)


def load_tiered(models_dir: Path, checker: GeminiVisionInference | None, check_timeout: float) -> TieredVisionInference | None:
    """The tiered pipeline from ml/models_onnx (manifest.json, tier_routing.json, classifier_<branch>.json + ONNX).
    None when the YOLO model is not there; a missing classifier only means Gemini judges that branch's state."""
    manifest = models_dir / "manifest.json"
    if not manifest.is_file():
        log.warning("No %s: scans run on Gemini alone", manifest)
        return None
    yolo = json.loads(manifest.read_text(encoding="utf-8"))["yolo11s_fresh"]
    routing = json.loads((models_dir / yolo["routing_file"]).read_text(encoding="utf-8"))
    classifiers: dict[str, FreshnessClassifier] = {}
    for path in sorted(models_dir.glob("classifier_*.json")):
        clf = OnnxClassifier(path)
        classifiers[f"{path.stem.removeprefix('classifier_')}_classifier"] = clf
        log.info("Tier 2 classifier %s", clf.version)
    log.info("Tier 1 YOLO %s, classifiers %s, Gemini cross-check %s", yolo["version"], sorted(classifiers), checker is not None)
    # B2 (2026-11-26): with Gemini checking every box, a lower box threshold trades precision for recall (Gemini says
    # "not this food" for a wrong box); ONNX alone keeps the stricter one
    conf = DETECT_CONF_CHECKED if checker is not None else DETECT_CONF_ALONE
    return TieredVisionInference(
        YoloDetector(models_dir / yolo["file"], conf=conf), yolo["version"], routing, classifiers, checker, check_timeout
    )
