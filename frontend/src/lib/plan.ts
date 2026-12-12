// The week menu and the calendar, as data: which day, which meal, what is missing. No React here.
import { useQueries } from "@tanstack/react-query";
import { advisoryGetCalendarOptions, cookGetPlanOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import type { CalendarDay, CookIngredientRead, PlannedMealRead, ShoppingItemRead } from "@/lib/api/generated/types.gen";
import { isoDay, shiftDay } from "@/components/ui/MealLog";

export type Slot = PlannedMealRead["slot"];
export const SLOTS = ["breakfast", "lunch", "dinner"] as const satisfies readonly Slot[];
/** The hour today's meal is past (as the backend's plan.py): a food for today goes to a later one. */
const OVER: Record<Slot, number> = { breakfast: 10, lunch: 14, dinner: 24 };

/** Local noon of a YYYY-MM-DD day, for formatting (`new Date("YYYY-MM-DD")` is UTC and can shift the weekday). */
export const dayDate = (day: string) => new Date(`${day}T12:00`);
/** The seven days, Monday first, of the week `offset` weeks from the one `day` is in. */
export const weekOf = (day: string, offset = 0) => {
  const monday = shiftDay(day, offset * 7 - ((dayDate(day).getDay() + 6) % 7));
  return Array.from({ length: 7 }, (_, i) => shiftDay(monday, i));
};

/** A name typed in ("Eating out"): nothing to cook. */
export const isNote = (m: Pick<PlannedMealRead, "ingredients">) => m.ingredients.length === 0;
/** What a dish needs besides the staples every kitchen has. */
export const needed = (ingredients: CookIngredientRead[]) => ingredients.filter((i) => !i.staple || i.entry_id);
export const missing = (ingredients: CookIngredientRead[]) => ingredients.filter((i) => !i.staple && !i.entry_id);

/** Today's dish, or yesterday's nobody marked: a dinner is often confirmed the morning after (as the backend). */
export const canCook = (m: PlannedMealRead, today: string) => !m.cooked && !isNote(m) && m.day <= today && m.day >= shiftDay(today, -1);
/** GET /cook/plan from yesterday to six days from today: what Home, the reminders and "add to the menu" look at. */
export const planAhead = () => {
  const today = isoDay(new Date());
  return cookGetPlanOptions({ query: { start: shiftDay(today, -1), end: shiftDay(today, 6) } });
};

/** Everything to buy for some meals, each food once; amounts in the same unit add up. */
export function shoppingOf(meals: PlannedMealRead[]): CookIngredientRead[] {
  const out = new Map<string, CookIngredientRead>();
  for (const i of meals.flatMap((m) => missing(m.ingredients))) {
    const key = i.label.trim().toLowerCase();
    const seen = out.get(key);
    const same = seen && seen.unit === i.unit && seen.quantity !== null && i.quantity !== null;
    out.set(key, seen ? { ...seen, quantity: same ? seen.quantity! + i.quantity! : seen.quantity } : i);
  }
  return [...out.values()];
}

const SCALE: Record<string, [string, number]> = { g: ["g", 1], kg: ["g", 1000], ml: ["ml", 1], l: ["ml", 1000] };
const convert = (quantity: number, from: string | null, to: string | null) => {
  const [a, by] = SCALE[from ?? "pcs"] ?? [from ?? "pcs", 1];
  const [b, over] = SCALE[to ?? "pcs"] ?? [to ?? "pcs", 1];
  return a === b ? (quantity * by) / over : null;
};
/** What of `needs` is not in the cart yet, bought or not. A food there without an amount, or in a unit that does not
 * convert, counts as enough: the person who wrote it knows. */
export function notInCart(needs: CookIngredientRead[], cart: ShoppingItemRead[]): CookIngredientRead[] {
  return needs.flatMap((i) => {
    const there = cart.filter((c) => c.name.trim().toLowerCase() === i.label.trim().toLowerCase());
    if (!there.length) return [i];
    const amounts = there.map((c) => (c.quantity === null ? null : convert(c.quantity, c.unit, i.unit)));
    if (i.quantity === null || amounts.includes(null)) return [];
    const rest = Math.round((i.quantity - amounts.reduce<number>((sum, n) => sum + n!, 0)) * 100) / 100;
    return rest > 0 ? [{ ...i, quantity: rest }] : [];
  });
}

/** The first coming meal that uses each food of the kitchen. */
export function mealsByFood(meals: PlannedMealRead[], today: string): Map<string, PlannedMealRead> {
  const out = new Map<string, PlannedMealRead>();
  for (const m of meals) if (!m.cooked && m.day >= today) for (const i of m.ingredients) if (i.entry_id && !out.has(i.entry_id)) out.set(i.entry_id, m);
  return out;
}

export const mealAt = (meals: PlannedMealRead[], day: string, slot: Slot) => meals.find((m) => m.day === day && m.slot === slot);
/** A meal still to come: today's breakfast is not one in the afternoon. */
export const isOpen = (day: string, slot: Slot, now: Date) => day > isoDay(now) || (day === isoDay(now) && now.getHours() < OVER[slot]);
export const freeMeals = (meals: PlannedMealRead[], days: string[], slots: readonly Slot[], now: Date) =>
  days.flatMap((day) => slots.filter((slot) => isOpen(day, slot, now) && !mealAt(meals, day, slot)).map((slot) => ({ day, slot })));

/** Where a food can go among `days`: the first free meal up to its date, lunch and dinner before breakfast, else the
 * last meal that can still be swapped. Food to use soon has no date (`due` null): today only (food-safety rule 1). */
export function mealForFood(meals: PlannedMealRead[], days: string[], due: string | null, now: Date): { day: string; slot: Slot } | null {
  const until = due ?? isoDay(now);
  const inTime = days.filter((d) => d <= until);
  const free = freeMeals(meals, inTime, SLOTS, now);
  const first = free.find((f) => f.slot !== "breakfast") ?? free[0];
  if (first) return first;
  const swap = inTime.flatMap((day) => SLOTS.filter((slot) => isOpen(day, slot, now) && !mealAt(meals, day, slot)?.cooked).map((slot) => ({ day, slot })));
  return swap.at(-1) ?? null;
}

/** One press of − or + on an amount. */
export const stepOf = (unit: string | null) => (unit === "g" || unit === "ml" ? 50 : unit === "kg" || unit === "l" ? 0.1 : 1);

/** GET /advisory/calendar for every month `days` touch, by day: what reaches its date, what was used and thrown away. */
export function useCalendar(days: string[]) {
  const months = [...new Set(days.map((d) => d.slice(0, 7)))];
  return useQueries({
    queries: months.map((month) => advisoryGetCalendarOptions({ query: { month } })),
    combine: (all) => ({
      pending: all.some((q) => q.isPending),
      byDay: new Map<string, CalendarDay>(all.flatMap((q) => q.data?.days ?? []).map((d) => [d.day, d])),
    }),
  });
}
