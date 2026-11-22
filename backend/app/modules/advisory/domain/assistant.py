"""Kitchen assistant guardrail (user decision 2026-11-21, "two kinds" of answer): general advice on nutrition,
cooking and the kitchen may come from the model, but a FIGURE must be cited to a source of the right kind:
- a storage time (days, weeks, months...) -> a USDA FoodKeeper record or the user's kitchen (its best-before days),
- a nutrient amount (kcal, g, mg...) -> a USDA FoodData Central row.
A sentence with an uncited figure is removed before the reply is stored. The advice for spoiled and use-soon food
stays hard-coded (rule 1): the kitchen source carries it, and spoiled food also gets a fixed notice from the app.
Plain Python, tested without an LLM."""

import re
from dataclasses import dataclass
from typing import Literal

SourceKind = Literal["foodkeeper", "nutrition", "kitchen", "shopping", "recipes"]


@dataclass(frozen=True)
class Cited:
    """One numbered source the model was given in a tool result and may cite as [n]."""

    kind: SourceKind
    ref: str  # foodkeeper:248, fdc:173944, kitchen, shopping, recipes
    title: str
    content: str


@dataclass(frozen=True)
class Reply:
    text: str
    sources: list[Cited]  # only the cited ones, numbered 1..n as in `text`
    removed: int  # sentences dropped for an uncited figure


_CITATION = re.compile(r"\[(\d+)\]")
_UNITS_TIME = r"ngày|tuần|tháng|năm|giờ|days?|weeks?|months?|years?|hours?"
_UNITS_AMOUNT = r"kcal|calo(?:ries?)?|calories?|mg|mcg|µg|g|gam|grams?"
_NUMBER = r"\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*"
_DURATION = re.compile(rf"{_NUMBER}(?:{_UNITS_TIME})\b", re.IGNORECASE)
_AMOUNT = re.compile(rf"{_NUMBER}(?:{_UNITS_AMOUNT})\b", re.IGNORECASE)
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_PER_100_G = re.compile(r"\b100\s*(?:g|gam|grams?)\b", re.IGNORECASE)  # the reference serving, not an amount
_LIST_ITEM = re.compile(r"^\s*(?:[-•*]|\d+[.)])\s")
NEEDS: dict[str, set[SourceKind]] = {"duration": {"foodkeeper", "kitchen"}, "amount": {"nutrition"}}


def _kinds(text: str, sources: list[Cited]) -> set[SourceKind]:
    return {sources[int(n) - 1].kind for n in _CITATION.findall(text) if 0 < int(n) <= len(sources)}


def _keeps(sentence: str, sources: list[Cited], inherited: set[SourceKind]) -> bool:
    cited = _kinds(sentence, sources) or inherited
    bare = _PER_100_G.sub("", _CITATION.sub("", sentence))
    for kind, pattern in (("duration", _DURATION), ("amount", _AMOUNT)):
        if pattern.search(bare) and not cited & NEEDS[kind]:
            return False
    return True


def check_reply(text: str, sources: list[Cited]) -> Reply:
    """Drop every sentence with an uncited figure, drop citations to numbers that were never given, and renumber the
    rest 1..n with only the cited sources returned. Line breaks (one food per line) are kept. A list item without a
    citation of its own counts the citations of the line that introduces the list ("Per USDA [1], 100 g has:")."""
    removed = 0
    lines = []
    lead: set[SourceKind] = set()
    for line in text.strip().splitlines():
        item = bool(_LIST_ITEM.match(line))
        if not item:
            lead = _kinds(line, sources) if line.strip() else set()
        kept = []
        for sentence in _SENTENCE_END.split(line):
            if _keeps(sentence, sources, lead if item else set()):
                kept.append(sentence)
            else:
                removed += 1
        if kept or not line.strip():
            lines.append(" ".join(kept))
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    used = sorted({int(n) for n in _CITATION.findall(body) if 0 < int(n) <= len(sources)})
    new = {old: i for i, old in enumerate(used, 1)}
    body = _CITATION.sub(lambda m: f"[{new[int(m[1])]}]" if int(m[1]) in new else "", body)
    return Reply(re.sub(r"[ \t]+([.,;:!?])", r"\1", body), [sources[i - 1] for i in used], removed)


def plain_history(text: str) -> str:
    """An earlier reply as the model sees it again: its [n] pointed at that turn's sources, which are gone now."""
    return re.sub(r"\s*\[\d+\]", "", text).strip()
