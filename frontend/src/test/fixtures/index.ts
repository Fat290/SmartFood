// Real API answers of the seeded demo account (backend scripts/seed_demo.py), captured on 2026-12-09. Tests that show
// dates pin the clock to FIXTURE_DAY with pinDay(), so "today" matches the data.
import { vi } from "vitest";
import type { CookIngredientRead, PlannedMealRead, PlanRead } from "@/lib/api/generated/types.gen";
import activity from "./activity.json";
import calendar from "./calendar.json";
import catalog from "./catalog.json";
import categories from "./categories.json";
import conversation from "./conversation.json";
import conversations from "./conversations.json";
import capturedCookIdeas from "./cook_ideas.json";
import entries from "./entries.json";
import history from "./history.json";
import household from "./household.json";
import kitchenProfile from "./kitchen_profile.json";
import locations from "./locations.json";
import me from "./me.json";
import mealFoods from "./meal_foods.json";
import mealSummary from "./meal_summary.json";
import meals from "./meals.json";
import notifications from "./notifications.json";
import push from "./push.json";
import report from "./report.json";
import scan from "./scan.json";
import scans from "./scans.json";
import shoppingIdeas from "./shopping_ideas.json";
import shoppingItems from "./shopping_items.json";
import shoppingSuggestions from "./shopping_suggestions.json";
import storageAdvice from "./storage_advice.json";
import summary from "./summary.json";

/** One Gemini dish idea (the demo capture had none: ideas need a live Gemini call); its first ingredient is a stored food. */
const cookDish = {
  id: "c0000000-0000-4000-8000-000000000001",
  name: "Canh bí đỏ",
  style: "soup" as const,
  minutes: 25,
  servings: 2,
  summary: "A light pumpkin soup.",
  ingredients: [
    { label: entries[0].name, quantity: 300, unit: "g" as const, staple: false, entry_id: entries[0].id, quantity_left: 1, take: null, entry_unit: "pcs" as const, use_soon: true, grams: 300, fdc_id: null },
    { label: "Salt", quantity: null, unit: null, staple: true, entry_id: null, quantity_left: null, take: null, entry_unit: null, use_soon: false, grams: 2, fdc_id: null },
  ],
  steps: ["Peel and dice.", "Simmer 20 minutes."],
  saved: false,
  photo_url: null,
};
const cookIdeas = { ...capturedCookIdeas, dishes: [cookDish] };
/** The recipe library (2026-12-19): one Vietnamese recipe using food at home, more than one page in all */
const libraryCard = {
  recipe_id: "r0000000-0000-4000-8000-000000000001", name: "Canh cà chua trứng", style: "soup" as const, image_url: "https://cdn.example/canh.jpg",
  minutes: 20, servings: 2, vietnamese: true, have: 1, need: 2, use_soon: 1, kcal: 182.4,
};
const cookLibrary = { items: [libraryCard, { ...libraryCard, recipe_id: "r0000000-0000-4000-8000-000000000002", name: "Moussaka", image_url: null, vietnamese: false, use_soon: 0, kcal: null }], total: 30 };
/** The AI's picks (2026-12-20): none asked yet by default; `picked` is one ask's answer */
const noPicks = { items: [], ask: null, note: null, stale: false };
const picked = {
  items: [{ ...libraryCard, recipe_id: "r0000000-0000-4000-8000-000000000003", name: "Canh chua cá lóc", reason: "Chua nhẹ, đúng món bạn muốn" }],
  ask: { equipment: ["pan", "hob"], styles: ["soup"], max_minutes: null, wish: "canh chua" }, note: null, stale: false,
};
/** The user's copy of it, opened from the library */
const libraryDish = {
  ...cookDish, id: "c0000000-0000-4000-8000-000000000009", name: libraryCard.name, recipe_id: libraryCard.recipe_id, image_url: libraryCard.image_url,
  source_url: "https://www.bachhoaxanh.com/kinh-nghiem-hay/canh-1", nutrition: { energy_kcal: [182.4, "kcal"], protein: [9.1, "g"], fat: [7, "g"] },
};

// The week menu around FIXTURE_DAY (Wednesday): cooked, let go, tonight's soup from the kitchen, a note, one to shop for
const food = (name: string) => entries.find((e) => e.name === name)!;
const ingredient = (label: string, quantity: number, unit: "g" | "pcs", from?: (typeof entries)[number]): CookIngredientRead => ({
  label, quantity, unit, staple: false, entry_id: from?.id ?? null, quantity_left: from?.quantity ?? null, entry_unit: (from?.unit as "g") ?? null,
  take: from ? quantity : null, use_soon: from?.freshness_state === "Semi-Fresh", grams: 0, fdc_id: null,
});
const salt: CookIngredientRead = { ...ingredient("Salt", 0, "g"), quantity: null, unit: null, staple: true };
const meal = (n: number, day: string, slot: PlannedMealRead["slot"], name: string, ingredients: CookIngredientRead[], cooked = false): PlannedMealRead => ({
  id: `a0000000-0000-4000-8000-00000000000${n}`, day, slot, name, style: ingredients.length ? "stirfry" : "other", minutes: ingredients.length ? 20 : 0,
  servings: 2, summary: "", ingredients, steps: ingredients.length ? ["Cut.", "Cook."] : [], cooked,
});
const cookPlan: PlanRead = {
  meals: [
    meal(1, "2026-12-07", "dinner", "Đậu hũ sốt cà", [ingredient("Đậu hũ", 2, "pcs")], true),
    meal(2, "2026-12-08", "lunch", "Mì Ý", [ingredient("Mì Ý", 200, "g")]),
    meal(3, "2026-12-09", "dinner", "Gà xào cà tím", [ingredient("Thịt gà", 400, "g", food("Thịt gà")), ingredient("Cà tím", 2, "pcs", food("Cà tím")), salt]),
    meal(4, "2026-12-10", "lunch", "Ăn ngoài", []),
    meal(5, "2026-12-11", "dinner", "Canh cá hồi", [ingredient("Cá hồi", 300, "g"), ingredient("Thì là", 50, "g"), salt]),
  ],
  unplanned: [
    { entry_id: food("Đu đủ").id, name: "Đu đủ", freshness: "Semi-Fresh", due: null },
    { entry_id: food("Cà chua").id, name: "Cà chua", freshness: "Fresh", due: "2026-12-13" },
  ],
};
const eaten = [{ meal_id: "b0000000-0000-4000-8000-000000000001", name: "Phở bò", ingredients: ["Bánh phở", "Thịt bò"], eaten_on: "2026-12-03" }];

/** The freshness tab: the two-output model's 21 foods (no meat / fish model yet), and a spoiled papaya */
const freshnessFoods = {
  guide: 0.7,
  smallest: 0.3,
  states: ["Fresh", "Rotten"],
  foods: ["apple", "banana", "bell pepper", "bitter gourd", "carrot", "cucumber", "grape", "guava", "jujube", "kaki", "lime"].concat(
    ["mango", "orange", "papaya", "peach", "pear", "pomegranate", "potato", "strawberry", "tomato", "watermelon"],
  ),
};
const freshnessCheck = {
  food: "papaya",
  food_confidence: 0.99,
  freshness: "Rotten",
  confidence: 0.82,
  probabilities: [
    { state: "Fresh", probability: 0.18 },
    { state: "Rotten", probability: 0.82 },
  ],
  advice: "Discard, do not eat",
  model: "fresh44 r1 mobilenet_v3_large",
};

export const fx = {
  activity, calendar, catalog, categories, conversation, conversations, cookIdeas, cookLibrary, cookPlan, noPicks, picked, libraryDish, eaten, entries, freshnessCheck, freshnessFoods, history, household,
  kitchenProfile, locations, me, mealFoods, mealSummary, meals, notifications, push, report, scan, scans, shoppingIdeas,
  shoppingItems, shoppingSuggestions, storageAdvice, summary,
};

/** Every read the app makes, answered with the demo data; spread it and override what a test needs. */
export const readRoutes = () => ({
  "GET /users/me": me,
  "GET /users/me/stats": { used_up: 9, thrown_away: 1 },
  "GET /users/me/body": { height_cm: null, weight_kg: null, birth_year: null, sex: null, activity: null, kcal: null },
  "GET /auth/options": { password_reset: false },
  "GET /auth/sessions": [],
  "GET /users/me/kitchen-profile": kitchenProfile,
  "GET /households/me": household,
  "GET /storage/locations": locations,
  "GET /catalog/categories": categories,
  "GET /catalog/items": catalog,
  "GET /inventory/entries": entries,
  "GET /inventory/entries/:id/history": history,
  "GET /inventory/summary": summary,
  "GET /inventory/report": report,
  "GET /inventory/activity": activity,
  "GET /shopping/ideas": shoppingIdeas,
  "GET /shopping/items": shoppingItems,
  "GET /shopping/suggestions": shoppingSuggestions,
  "GET /vision/scans": scans,
  "GET /vision/scans/:id": scan,
  "GET /vision/freshness/foods": freshnessFoods,
  "GET /advisory/entries/:id/storage": storageAdvice,
  "GET /advisory/calendar": calendar,
  "GET /advisory/notifications": notifications,
  "GET /assistant/conversations": conversations,
  "GET /assistant/conversations/:id": conversation,
  "GET /meals": meals,
  "GET /meals/summary": mealSummary,
  "GET /meals/foods": mealFoods,
  "GET /cook/ideas": cookIdeas,
  "GET /cook/library": cookLibrary,
  "GET /cook/picks": noPicks,
  "GET /cook/plan": cookPlan,
  "GET /cook/eaten": eaten,
  "GET /notifications/push": push,
});

/** A dish photo read by Gemini (POST /meals/analyze): one ingredient matched to USDA, one not. */
export const dishDraft = {
  dish: "Phở bò",
  ingredients: [
    { label: "Bánh phở", name: "Rice noodles", grams: 200, food: mealFoods[0] ?? null },
    { label: "Rau thơm", name: "Herbs", grams: 20, food: null },
  ],
};

/** Plausible answers for every write, so a screen's buttons can be pressed without a backend. */
export const writeRoutes = () => ({
  "POST /auth/login": { access_token: "t", token_type: "bearer" },
  "POST /auth/register": undefined,
  "POST /auth/verify-email": { access_token: "t", token_type: "bearer" },
  "POST /auth/google": { access_token: "t", token_type: "bearer" },
  "POST /auth/logout": undefined,
  "PATCH /users/me": me,
  "POST /users/me/avatar": me,
  "DELETE /users/me/avatar": undefined,
  "PATCH /users/me/kitchen-profile": kitchenProfile,
  "POST /users/me/body/kcal": null,
  "PATCH /households/me": household,
  "POST /households/me/invite-code": household,
  "POST /households/join": household,
  "POST /households/me/leave": household,
  "DELETE /households/me/members/:id": household,
  "POST /inventory/entries": entries[0],
  "PATCH /inventory/entries/:id": entries[0],
  "DELETE /inventory/entries/:id": undefined,
  "POST /inventory/entries/:id/consume": entries[0],
  "POST /inventory/entries/:id/discard": entries[0],
  "POST /shopping/ideas": shoppingIdeas,
  "POST /shopping/ideas/:id/add": shoppingItems[0],
  "DELETE /shopping/ideas/:id": undefined,
  "POST /shopping/items": shoppingItems[0],
  "PATCH /shopping/items/:id": shoppingItems[0],
  "DELETE /shopping/items/:id": undefined,
  "POST /vision/scans": { ...scan, status: "pending" },
  "POST /vision/scans/:id/confirm": { entries: [entries[0]] },
  "POST /vision/by-hand": { entries: [entries[0]] },
  "GET /vision/foods": [] as unknown[],
  "POST /vision/freshness": freshnessCheck,
  "PATCH /advisory/notifications/:id/read": notifications[0],
  "POST /advisory/notifications/read-all": undefined,
  "POST /assistant/conversations": conversation,
  "DELETE /assistant/conversations/:id": undefined,
  "POST /meals/analyze": dishDraft,
  "POST /meals": meals.meals[0],
  "POST /meals/:id/photo": meals.meals[0],
  "DELETE /meals/:id": undefined,
  "POST /cook/ideas": cookIdeas,
  "POST /cook/library/:id": libraryDish,
  "POST /cook/picks": picked,
  "PATCH /cook/ideas/:id": { ...cookDish, saved: true },
  "POST /cook/ideas/:id/photo": cookDish,
  "PUT /cook/plan/:day/:slot": cookPlan,
  "POST /cook/plan/:day/:slot/ai": cookPlan,
  "POST /cook/plan/arrange": { ...cookPlan, filled: 3, empty: 0, ai: "not_needed" },
  "PATCH /cook/plan/:id": cookPlan,
  "DELETE /cook/plan/:id": undefined,
  "POST /cook/plan/:id/cooked": cookPlan,
  "POST /cook/plan/:id/ate": cookPlan,
  "POST /notifications/push/subscriptions": {},
  "POST /notifications/push/unsubscribe": undefined,
});
export const allRoutes = () => ({ ...readRoutes(), ...writeRoutes() });

export const FIXTURE_DAY = new Date("2026-12-09T12:00:00");
/** Fix the date (not the timers) to the day the fixtures were captured. */
export const pinDay = () => {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(FIXTURE_DAY);
};
