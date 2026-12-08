import { daysUntil, type FoodItem } from "@/store/useFoodStore";

const SOON_DAYS = 3;

/** What to use first: use-soon food, then fresh food within 3 days of its date. Spoiled food is never here (it is
 * thrown away, not cooked: DESIGN.md food-safety rule); the list shows it with its discard action. */
export const priorityOf = (items: FoodItem[]) =>
  items
    .filter((i) => i.freshness === "Semi-Fresh" || (i.freshness !== "Rotten" && i.bestBefore !== undefined && daysUntil(i.bestBefore) <= SOON_DAYS))
    .sort((a, b) => (a.freshness === "Semi-Fresh" ? -1 : 0) - (b.freshness === "Semi-Fresh" ? -1 : 0) || daysUntil(a.bestBefore ?? "9999-12-31") - daysUntil(b.bestBefore ?? "9999-12-31"));
