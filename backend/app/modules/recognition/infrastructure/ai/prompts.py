"""Prompt and response schema of the shopping scan. Gemini returns facts only (what and where); it judges no freshness
(user decision 2026-12-15: only the freshness classifiers do, in their own tab), and every piece of advice stays
hard-coded in the backend (CLAUDE.md rule 1), so the prompt forbids advice and shelf lives."""

from typing import Literal

from pydantic import BaseModel, Field

CATEGORIES = ("Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods", "Other")


class GeminiItem(BaseModel):
    name: str = Field(description="Common English name of the food, singular, e.g. 'Tomato', 'Bok choy', 'Rice'")
    category: Literal["Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods", "Other"] = Field(
        description="Closest food category"
    )
    box_2d: list[int] = Field(description="[ymin, xmin, ymax, xmax] of the item, normalized to 0-1000")
    confidence: float = Field(description="0-1: how sure you are this box is this food")


class GeminiScan(BaseModel):
    items: list[GeminiItem] = Field(description="Every distinct food item in the photo; empty if there is none")


PROMPT = """You are the food recognition step of a kitchen inventory app. Look at the photo and list every distinct food item.

Rules:
- One entry per physical item or per tight group of the same food (a bunch of bananas is one item, three loose tomatoes are three items).
- Include fresh produce, meat, fish, eggs, dairy, bread, leftovers and packaged or dry goods. Ignore dishes, tools, appliances, furniture and non-food packaging.
- name: the common English name, singular, no brand, no adjectives about quality ("Tomato", not "Ripe red tomato").
- box_2d: [ymin, xmin, ymax, xmax] tightly around the item, normalized to 0-1000 of the image height and width.
- confidence: an honest probability from 0 to 1. Use a low value when the item is partly hidden, blurry or unusual.
- Report only what you see. Do not judge freshness, and do not give advice, storage tips, recipes or how many days the food will last.
- If there is no food in the photo, return an empty list."""

