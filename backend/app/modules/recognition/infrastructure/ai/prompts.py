"""Prompt and response schema for the Gemini tier. The model returns facts only (what, where, which state); every
piece of advice stays hard-coded in the backend (CLAUDE.md rule 1), so the prompt forbids advice and shelf lives."""

from typing import Literal

from pydantic import BaseModel, Field

CATEGORIES = ("Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods", "Other")
NOT_ASSESSABLE = "Not assessable"


class GeminiItem(BaseModel):
    name: str = Field(description="Common English name of the food, singular, e.g. 'Tomato', 'Bok choy', 'Rice'")
    category: Literal["Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods", "Other"] = Field(
        description="Closest food category"
    )
    box_2d: list[int] = Field(description="[ymin, xmin, ymax, xmax] of the item, normalized to 0-1000")
    confidence: float = Field(description="0-1: how sure you are this box is this food")
    freshness: Literal["Fresh", "Semi-Fresh", "Rotten", "Not assessable"] = Field(
        description="Visible state; 'Not assessable' for packaged, sealed, canned or dry goods"
    )
    freshness_confidence: float = Field(description="0-1: how sure you are of the freshness; 0 when not assessable")


class GeminiScan(BaseModel):
    items: list[GeminiItem] = Field(description="Every distinct food item in the photo; empty if there is none")


PROMPT = """You are the food recognition step of a kitchen inventory app. Look at the photo and list every distinct food item.

Rules:
- One entry per physical item or per tight group of the same food (a bunch of bananas is one item, three loose tomatoes are three items).
- Include fresh produce, meat, fish, eggs, dairy, bread, leftovers and packaged or dry goods. Ignore dishes, tools, appliances, furniture and non-food packaging.
- name: the common English name, singular, no brand, no adjectives about quality ("Tomato", not "Ripe red tomato").
- box_2d: [ymin, xmin, ymax, xmax] tightly around the item, normalized to 0-1000 of the image height and width.
- freshness, judged only from what is visible:
  - "Fresh": firm, even colour, no damage.
  - "Semi-Fresh": early signs such as softening, wrinkling, wilting, small bruises or brown spots, but still edible.
  - "Rotten": mould, slime, leaking, large dark or mushy areas, or clear decay.
  - "Not assessable": the food is packaged, sealed, canned, dry, frozen solid, or too small or blurry to judge.
- confidence and freshness_confidence: honest probabilities from 0 to 1. Use low values when the item is partly hidden, blurry or unusual.
- Report only what you see. Do not give advice, storage tips, recipes or how many days the food will last.
- If there is no food in the photo, return an empty list."""


class CheckedItem(BaseModel):
    id: int = Field(description="id of the detector box this answer is about")
    same_food: bool = Field(
        description="true when the detector label names the food in the box, also when it is broader ('fish' for a tilapia)"
    )
    name: str = Field(description="Common English name of the food in the box, singular")
    category: Literal["Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods", "Other"] = Field(
        description="Closest food category"
    )
    confidence: float = Field(description="0-1: how sure you are of the name")
    freshness: Literal["Fresh", "Semi-Fresh", "Rotten", "Not assessable"] = Field(description="Visible state of the item")
    freshness_confidence: float = Field(description="0-1: how sure you are of the freshness; 0 when not assessable")
    keep: bool = Field(
        default=True, description="false when the box holds no food, or the same item as a box with a lower id"
    )


class CrossCheck(BaseModel):
    checked: list[CheckedItem] = Field(description="One answer per detector box")
    missed: list[GeminiItem] = Field(description="Food items in the photo that no detector box covers; empty if none")


CHECK_PROMPT = """You are the second opinion in a kitchen inventory app. An object detector already found the food boxes listed below, each with its id, its label and its box as [ymin, xmin, ymax, xmax] normalized to 0-1000.

For every detector box, answer once in "checked":
- same_food: is the label right for what is inside the box? A broader label is right ("fish" for a tilapia, "meat" for beef); a different food is wrong.
- name: the common English name of the food in the box, singular, no brand, no adjectives about quality. Be as specific as you can see.
- freshness, judged only from what is visible, on your own (the detector gives no state):
  - "Fresh": firm, even colour, no damage.
  - "Semi-Fresh": early signs such as softening, wrinkling, wilting, small bruises or brown spots, but still edible.
  - "Rotten": mould, slime, leaking, large dark or mushy areas, or clear decay.
  - "Not assessable": packaged, sealed, canned, dry, frozen solid, not food, or too small or blurry to judge.
- confidence and freshness_confidence: honest probabilities from 0 to 1.
- keep: false when the box holds no food (background, cloth, a hand, a tool, a shelf) or covers the same item as a box with a lower id; true otherwise.

Then list in "missed" every other food item the boxes do not cover, with the same rules (box_2d as [ymin, xmin, ymax, xmax] on 0-1000). Ignore dishes, tools, appliances and furniture.

Report only what you see. Do not give advice, storage tips, recipes or how many days the food will last.

Detector boxes:
"""
