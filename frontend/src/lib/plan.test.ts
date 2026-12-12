import { describe, expect, it } from "vitest";
import { canCook, freeMeals, isOpen, mealForFood, mealsByFood, notInCart, shoppingOf, SLOTS, stepOf, weekOf } from "@/lib/plan";
import { fx } from "@/test/fixtures";
import type { ShoppingItemRead } from "@/lib/api/generated/types.gen";

const { meals } = fx.cookPlan;
const noon = new Date("2026-12-09T12:00:00");
const days = weekOf("2026-12-09");

describe("week menu data", () => {
  it("starts a week on Monday, also from a Sunday and over a year's end", () => {
    expect([days[0], days[6]]).toEqual(["2026-12-07", "2026-12-13"]);
    expect(weekOf("2026-12-13")).toEqual(days);
    expect(weekOf("2026-12-30")[6]).toBe("2027-01-03");
    expect(weekOf("2026-12-09", -1)[0]).toBe("2026-11-30");
  });

  it("knows which meals are still to come and free", () => {
    expect(SLOTS.map((s) => isOpen("2026-12-09", s, noon))).toEqual([false, true, true]);
    expect(isOpen("2026-12-08", "dinner", noon)).toBe(false);
    expect(freeMeals(meals, days, ["lunch", "dinner"], noon)).toEqual([
      { day: "2026-12-09", slot: "lunch" },
      { day: "2026-12-10", slot: "dinner" },
      { day: "2026-12-11", slot: "lunch" },
      { day: "2026-12-12", slot: "lunch" },
      { day: "2026-12-12", slot: "dinner" },
      { day: "2026-12-13", slot: "lunch" },
      { day: "2026-12-13", slot: "dinner" },
    ]);
  });

  it("finds a meal for a food up to its date, and for food to use soon only today", () => {
    expect(mealForFood(meals, days, "2026-12-13", noon)).toEqual({ day: "2026-12-09", slot: "lunch" });
    const evening = new Date("2026-12-09T18:00:00");
    expect(mealForFood(meals, days, null, evening)).toEqual({ day: "2026-12-09", slot: "dinner" }); // taken: a swap the user makes
    expect(mealForFood(meals, days, "2026-12-08", noon)).toBeNull(); // its date is over
    const cooked = meals.map((m) => ({ ...m, cooked: true }));
    expect(mealForFood(cooked, days, null, evening)).toBeNull();
  });

  it("only buys what the cart does not hold yet, bought or not", () => {
    const [salmon, dill] = shoppingOf(meals.filter((m) => m.day === "2026-12-11")); // 300 g and 50 g
    const inCart = (name: string, quantity: number | null, unit: ShoppingItemRead["unit"], is_done = false) => ({ ...fx.shoppingItems[0], name, quantity, unit, is_done }) as ShoppingItemRead;
    const left = (...cart: ShoppingItemRead[]) => notInCart([salmon, dill], cart).map((i) => [i.label, i.quantity]);
    expect(left()).toEqual([["Cá hồi", 300], ["Thì là", 50]]);
    expect(left(inCart("cá hồi ", 0.1, "kg", true), inCart("Cá hồi", 50, "g"))).toEqual([["Cá hồi", 150], ["Thì là", 50]]);
    expect(left(inCart("Cá hồi", 1, "kg"), inCart("Thì là", 1, "bunch"))).toEqual([]); // a bunch may well do
    expect(left(inCart("Cá hồi", null, null), inCart("Thì là", 49.999, "g"))).toEqual([]);
  });

  it("asks about today's dishes and yesterday's, not about notes or older ones", () => {
    const [, lunch, dinner, note] = meals;
    expect([lunch, dinner, note].map((m) => canCook(m, "2026-12-09"))).toEqual([true, true, false]);
    expect(canCook({ ...dinner, cooked: true }, "2026-12-09")).toBe(false);
    expect(canCook(note, note.day)).toBe(false);
    expect(canCook(lunch, "2026-12-10")).toBe(false);
  });

  it("links a food to the coming meal that uses it and adds up what is to buy", () => {
    const chicken = fx.entries.find((e) => e.name === "Thịt gà")!.id;
    expect(mealsByFood(meals, "2026-12-09").get(chicken)?.name).toBe("Gà xào cà tím");
    expect(mealsByFood(meals, "2026-12-10").has(chicken)).toBe(false);
    const coming = [meals[4], { ...meals[4], id: "x" }];
    expect(shoppingOf(coming).map((i) => [i.label, i.quantity])).toEqual([["Cá hồi", 600], ["Thì là", 100]]);
    const loose = { ...meals[4], ingredients: [{ ...meals[4].ingredients[0], unit: "pcs" as const }] };
    expect(shoppingOf([meals[4], loose])[0].quantity).toBe(300); // other unit: the first amount stands
    expect([stepOf("g"), stepOf("kg"), stepOf("pcs")]).toEqual([50, 0.1, 1]);
  });
});
