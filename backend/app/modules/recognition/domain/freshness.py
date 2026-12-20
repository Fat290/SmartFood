"""The freshness tab (user decision 2026-12-16): the user photographs one piece of produce, or of meat (2026-12-18), and
one two-output model per group (notebook 03b, Freshness44; notebook 03c, FoodClass2 meat) names the food and judges it
Fresh or Rotten in a square of the photo (the middle, or where the user tapped). Nothing is stored. A food the model does not know is "other" and gets no state. Rule 4.1: the advice
comes from the state (inventory ADVICE), the square starts at GUIDE and the user may drag its corners and edges
into a rectangle, each side at least SMALLEST, and a state under LOW_CONFIDENCE is dropped, so the user judges it."""

from dataclasses import dataclass
from typing import Literal

from app.modules.recognition.domain.entities import Freshness
from app.modules.recognition.domain.rules import LOW_CONFIDENCE

# Side of the judged square, as a share of the photo's shorter side; the frontend draws the same frame, and notebook
# 03b trained on the same share (crop_share 0.7)
GUIDE = 0.7
# The shortest side the user may drag it to (user decision 2026-12-16: a rectangle, up to the whole photo): under 0.3
# the crop holds too few pixels to judge
SMALLEST = 0.3

# The tab's two groups, one model each (user decisions 2026-12-16, 2026-12-18): produce (notebook 03b) and meat (03c)
Group = Literal["produce", "meat"]
# The meat model also knows fish, but FoodClass2's fish photos let it judge the trays, not the fish, so the meat group
# names only meat and a fish is Other (user decision 2026-12-18)
MEAT = "meat"


def shown(group: Group, food: str | None) -> str | None:
    """The food the model named, as the group may show it: anything but meat is Other in the meat group."""
    return food if group == "produce" or food == MEAT else None


@dataclass(frozen=True)
class FreshnessCheck:
    food: str | None  # None: a food the model does not know ("other"), so it is not judged
    food_confidence: float  # the model's probability of the food it named
    freshness: Freshness | None  # None: other, or not sure enough
    confidence: float  # the model's probability of the most likely state
    probabilities: dict[Freshness, float]
    model: str


def judge(food: str | None, food_confidence: float, probabilities: dict[Freshness, float], model: str) -> FreshnessCheck:
    state = max(probabilities, key=probabilities.__getitem__)
    confidence = probabilities[state]
    shown = state if food is not None and confidence >= LOW_CONFIDENCE else None
    return FreshnessCheck(food, food_confidence, shown, confidence, probabilities, model)
