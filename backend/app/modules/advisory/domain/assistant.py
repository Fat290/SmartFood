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
# "[26, 28]": the model sometimes cites several sources in one bracket (2026-12-20: such figures were all dropped)
_CITATIONS = re.compile(r"\[\s*(\d+(?:\s*[,;]\s*\d+)+)\s*\]")
_UNITS_TIME = r"ngày|tuần|tháng|năm|giờ|days?|weeks?|months?|years?|hours?"
_UNITS_AMOUNT = r"kcal|calo(?:ries?)?|calories?|mg|mcg|µg|g|gam|grams?"
# Figures written as words count too ("hai tuần", "vài ngày", "a few days", 2026-12-01: they slipped past). "mấy" is
# left out (mostly a question back), and "once a day" / "2 bữa một ngày" are a frequency, not a storage time
_WORDS = (
    r"một|hai|ba|bốn|năm|sáu|bảy|tám|chín|mười|mươi|lăm|vài|dăm|nửa|"
    r"one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|"
    r"few|several|couple\s+of|half|an?"
)
_NUMBER = (
    r"(?:\d+(?:[.,]\d+)?(?:\s*[-–]\s*\d+(?:[.,]\d+)?)?\s*"
    rf"|(?<!once )(?<!twice )(?<!times )(?<!per )(?<!bữa )(?<!lần )\b(?:(?:{_WORDS})\s+)+)"
)
_DURATION = re.compile(rf"{_NUMBER}(?:{_UNITS_TIME})\b", re.IGNORECASE)
_AMOUNT = re.compile(rf"{_NUMBER}(?:{_UNITS_AMOUNT})\b", re.IGNORECASE)
_SENTENCE_END = re.compile(r"(?<=[.!?])\s+")
_PER_100_G = re.compile(r"\b100\s*(?:g|gam|grams?)\b", re.IGNORECASE)  # the reference serving, not an amount
_LIST_ITEM = re.compile(r"^\s*(?:[-•*]|\d+[.)])\s")
NEEDS: dict[str, set[SourceKind]] = {"duration": {"foodkeeper", "kitchen"}, "amount": {"nutrition"}}
_VIETNAMESE = re.compile(r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.IGNORECASE)
# Said by the app, not the model, when figures were dropped (2026-12-01: the source notes are no longer shown, and a
# reply about phở bò lost all its lines and read as broken)
NO_FIGURES = {
    "vi": "USDA chưa có số liệu được ghi nguồn cho câu hỏi này, nên tôi không đưa ra con số. Bạn có thể hỏi theo từng nguyên liệu, hoặc dùng tab Bữa ăn để app tính theo gram.",
    "en": "USDA has no cited figures for this question, so I give none. Ask about each ingredient, or use the Meals tab to count a dish by its grams.",
}
# When only storage times were dropped (2026-12-20: a storage question got the nutrition note above)
NO_STORAGE_TIME = {
    "vi": "USDA FoodKeeper chưa có thời hạn được ghi nguồn cho câu hỏi này, nên tôi không đưa ra con số. Bạn có thể hỏi riêng từng món.",
    "en": "USDA FoodKeeper has no cited storage time for this question, so I give none. Ask about one food at a time.",
}


# "Source [1]": the tools write their sources so, and the model sometimes copies the word (2026-12-30)
_SOURCE_WORD = re.compile(r"\b(?:Source|Nguồn)\s+(?=\[\d)", re.IGNORECASE)


def _split_citations(text: str) -> str:
    text = _SOURCE_WORD.sub("", text)
    return _CITATIONS.sub(lambda m: "".join(f"[{n}]" for n in re.findall(r"\d+", m[1])), text)


def _bare_marker(sentences: list[str]) -> bool:
    """Only the "1." or "-" of a list item is left (its sentence was dropped): the item goes too."""
    return not _LIST_ITEM.sub("", " ".join(sentences) + " ").strip()


def _renumber(body: str) -> str:
    """Numbered steps 1..n again after some were dropped (2026-12-30: a list started at "2.")."""
    out, n = [], 0
    for line in body.splitlines():
        m = re.match(r"(\s*)\d+([.)])\s", line)
        n = n + 1 if m else 0
        out.append(f"{m[1]}{n}{m[2]} {line[m.end():]}" if m else line)
    return "\n".join(out)


def _kinds(text: str, sources: list[Cited]) -> set[SourceKind]:
    return {sources[int(n) - 1].kind for n in _CITATION.findall(text) if 0 < int(n) <= len(sources)}


def _keeps(sentence: str, sources: list[Cited], inherited: set[SourceKind]) -> bool:
    cited = _kinds(sentence, sources) or inherited
    bare = _PER_100_G.sub("", _CITATION.sub("", sentence))
    for kind, pattern in (("duration", _DURATION), ("amount", _AMOUNT)):
        if pattern.search(bare) and not cited & NEEDS[kind]:
            return False
    return True


def visible_so_far(text: str, sources: list[Cited]) -> str:
    """What may be shown of a reply still being written (user decision 2026-12-01): its finished sentences and lines,
    each passed by the same figure check as check_reply, so an uncited figure never reaches the screen. It only grows
    as text arrives, so the stream sends just the new part; check_reply still makes the stored reply (it also drops
    an orphan list intro, renumbers the citations and adds the no-figures note)."""
    text = _split_citations(text.lstrip())
    ends = [m.end() for m in _SENTENCE_END.finditer(text)]
    cut = max(text.rfind("\n") + 1, ends[-1] if ends else 0)
    *done, partial = text[:cut].split("\n")
    out: list[str] = []
    lead: set[SourceKind] = set()
    for i, line in enumerate([*done, partial]):
        item = bool(_LIST_ITEM.match(line))
        if not item and line.strip():
            lead = _kinds(line, sources)
        sentences = [s for s in _SENTENCE_END.split(line) if s and _keeps(s, sources, lead if item else set())]
        kept = "" if item and _bare_marker(sentences) else " ".join(sentences)
        if kept or (i < len(done) and not line.strip()):  # a blank line only once it is finished
            out.append(kept)
    return "\n".join(out)


def check_reply(text: str, sources: list[Cited]) -> Reply:
    """Drop every sentence with an uncited figure, drop citations to numbers that were never given, and renumber the
    rest 1..n with only the cited sources returned. Line breaks (one food per line) are kept. A list item without a
    citation of its own counts the citations of the line that introduces the list ("Per USDA [1], 100 g has:")."""
    text = _split_citations(text)
    removed = 0
    dropped: list[str] = []
    lines: list[str] = []
    lead: set[SourceKind] = set()
    intro: int | None = None  # the line that introduces a list ("... per 100 g:"), while its items are checked
    items = [0, 0]  # items of that list kept, dropped

    def close_list() -> None:
        """A list whose every item was dropped also loses the sentence that announced it (it would hang alone)."""
        nonlocal removed
        if intro is not None and items[1] and not items[0]:
            sentences = _SENTENCE_END.split(lines[intro])
            lines[intro] = " ".join(sentences[:-1])
            removed += 1

    for line in text.strip().splitlines():
        item = bool(_LIST_ITEM.match(line))
        if not item and line.strip():
            close_list()
            intro, items = None, [0, 0]
            lead = _kinds(line, sources)
        kept = []
        for sentence in _SENTENCE_END.split(line):
            if _keeps(sentence, sources, lead if item else set()):
                kept.append(sentence)
            else:
                removed += 1
                dropped.append(sentence)
        if item and _bare_marker(kept):
            kept = []
        if item:
            items[0 if kept else 1] += 1
        if kept or not line.strip():
            lines.append(" ".join(kept))
            if not item and kept and kept[-1].rstrip().endswith(":"):
                intro = len(lines) - 1
    close_list()
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(line for line in lines if line.strip() or not line)).strip()
    if removed and not (_AMOUNT.search(_PER_100_G.sub("", body)) or _DURATION.search(body)):  # nothing left to go on
        storage = dropped and not any(_AMOUNT.search(_PER_100_G.sub("", s)) for s in dropped)
        note = (NO_STORAGE_TIME if storage else NO_FIGURES)["vi" if _VIETNAMESE.search(text) else "en"]
        body = f"{body}\n\n{note}" if body else note
    used = sorted({int(n) for n in _CITATION.findall(body) if 0 < int(n) <= len(sources)})
    new = {old: i for i, old in enumerate(used, 1)}
    body = _CITATION.sub(lambda m: f"[{new[int(m[1])]}]" if int(m[1]) in new else "", body)
    return Reply(_renumber(re.sub(r"[ \t]+([.,;:!?])", r"\1", body)), [sources[i - 1] for i in used], removed)


# "... vào danh sách không?" / "add them to the list?" too (2026-12-30, real Gemini)
_SHOPPING_ASK = re.compile(
    r"[^.!?\n]*(?:danh sách (?:mua sắm|đi chợ)|vào danh sách|giỏ|shopping list|cart|to (?:the|your) list)[^.!?\n]*\?[ \t]*",
    re.IGNORECASE,
)


def without_shopping_question(text: str) -> str:
    """A question about the shopping list with no button under it (2026-12-20: the model asked in words and proposed
    nothing) is dropped; the app's button asks it when there is one."""
    return re.sub(r"\n{3,}", "\n\n", _SHOPPING_ASK.sub("", text)).strip()


THINKING_WORDS = 8  # enough to judge the start of a reply
_THINKING = re.compile(
    r"^(?:(?:the )?user (?:asks|asked|is asking|wants|says)\b|(?:let'?s|let me) (?:see|check|think|look|write|reply|draft|analy[sz]e)\b"
    r"|(?:wait|hmm)[,.] |i (?:need|should|will|must) (?:to )?(?:check|answer|reply|respond|call|look)\b|looking at\b)"
    r"|the (?:system )?prompt says",
    re.IGNORECASE,
)


def is_thinking(text: str, question: str) -> bool:
    """The model's own reasoning written as the reply (2026-12-20: "User asks what can be cooked... Let's see..."
    before the Vietnamese answer). Judged on the start: meta talk, or English to a Vietnamese question."""
    head = text.lstrip()
    if _THINKING.search(head[:300]):
        return True
    start = head[:160]
    english = len(re.findall(r"\b[a-z]+\b", start, re.IGNORECASE)) >= THINKING_WORDS and start.isascii()
    asked_english = re.search(r"english|tiếng anh", question, re.IGNORECASE)
    return english and bool(_VIETNAMESE.search(question)) and not asked_english


def plain_history(text: str) -> str:
    """An earlier reply as the model sees it again: its [n] pointed at that turn's sources, which are gone now."""
    return re.sub(r"\s*\[\d+\]", "", text).strip()
