"""FoodKeeper retrieval pieces shared by the kitchen assistant (domain/assistant.py holds its guardrail): the vector
search result, the embedder port, and the line that describes one food of the user's kitchen. Plain Python."""

from dataclasses import dataclass
from typing import Protocol

MIN_SIMILARITY = 0.55  # cosine similarity below this is not a FoodKeeper match; tuned on real questions (2026-11-19)


@dataclass(frozen=True)
class Source:
    chunk_id: str
    title: str
    content: str
    similarity: float


class Embedder(Protocol):
    async def embed_query(self, text: str) -> list[float]: ...


def kitchen_line(name: str, zone: str, state: str | None, days_left: int | None, advice: str | None) -> str:
    """One food of the kitchen source. Spoiled and use-soon food carry their fixed advice (the inventory ADVICE table
    for that state) and no day count (rule 1)."""
    if state == "Rotten":
        condition = f"spoiled, advice: {advice}"
    elif state == "Semi-Fresh":
        condition = f"fairly fresh, advice: {advice} (no day count)"
    else:
        condition = "fresh" if state == "Fresh" else "not checked yet"
        if days_left is not None:
            condition += f", {days_left} days to its best-before date" if days_left >= 0 else ", past its best-before date"
    return f"{name} ({zone}): {condition}"
