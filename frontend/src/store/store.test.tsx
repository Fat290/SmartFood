import { act, renderHook, waitFor } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { beforeEach, describe, expect, it } from "vitest";
import { compartmentOf, itemsIn, sectionForZone, sectionOf, sectionsOf } from "@/components/fridge/compartments";
import { fx, readRoutes } from "@/test/fixtures";
import { mockApi } from "@/test/render";
import type { EntryRead } from "@/lib/api/generated/types.gen";
import {
  byUrgency, dateKey, daysUntil, freshnessScore, inDays, showsDays, toFoodItem, useFoodStore, useInventorySummary, type FoodItem,
} from "@/store/useFoodStore";
import { panelOf, useSceneStore, viewOf } from "@/store/useSceneStore";

const item = (over: Partial<FoodItem>): FoodItem => ({ id: "1", name: "Milk", category: "Dairy & Eggs", freshness: "Fresh", location: "Fridge", ...over });

describe("food helpers", () => {
  it("counts days on the local calendar", () => {
    expect(dateKey(new Date(2026, 0, 5))).toBe("2026-01-05");
    expect(daysUntil(inDays(3))).toBe(3);
    expect(daysUntil(inDays(-2))).toBe(-2);
  });

  it("never shows days for Use soon or Spoiled food (rule 1), sorts by urgency, scores assessed food only", () => {
    expect(showsDays("Fresh") && showsDays("Unchecked")).toBe(true);
    expect(showsDays("Semi-Fresh") || showsDays("Rotten")).toBe(false);
    const list = [item({ freshness: "Fresh" }), item({ freshness: "Rotten" }), item({ freshness: "Semi-Fresh" })].sort(byUrgency);
    expect(list.map((i) => i.freshness)).toEqual(["Rotten", "Semi-Fresh", "Fresh"]);
    expect(freshnessScore([item({ freshness: "Fresh" }), item({ freshness: "Semi-Fresh" }), item({ freshness: "Unchecked" })])).toBe(75);
    expect(freshnessScore([item({ freshness: "Unchecked" })])).toBe(0);
  });

  it("maps an API entry to the UI item", () => {
    const e = fx.entries[0] as EntryRead;
    const f = toFoodItem({ ...e, category: null, freshness_state: null, expiry_date: null, source_assessment_id: null });
    expect(f).toMatchObject({ id: e.id, name: e.name, category: "Other", freshness: "Unchecked", bestBefore: undefined, fromScan: false });
  });
});

describe("compartments", () => {
  const sections = sectionsOf(fx.locations as never);
  it("finds a food's compartment and each compartment's main section and count", () => {
    expect(compartmentOf(item({ section: "Freezer" }))).toBe("freezer");
    expect(compartmentOf(item({ section: "Crisper Drawer" }))).toBe("chiller");
    expect(compartmentOf(item({ section: "My box" }))).toBeNull();
    expect(sectionOf(sections, "freezer")?.name).toBe("Freezer");
    expect(itemsIn(sections, "chiller")).toBeGreaterThanOrEqual(0);
    expect(sectionForZone(sections, "Freezer")?.name).toBe("Freezer");
    expect(sectionForZone(sections, "Fridge")?.name).toBe("Upper Shelf");
    expect(sectionForZone(sections, "Pantry")?.zone).toBe("Pantry");
    expect(sectionsOf(undefined)).toEqual([]);
  });
});

describe("useFoodStore", () => {
  const wrapper = ({ children }: { children: ReactNode }) => (
    <QueryClientProvider client={new QueryClient({ defaultOptions: { queries: { retry: false } } })}>{children}</QueryClientProvider>
  );

  it("loads the stock and sends each action to the API", async () => {
    const calls = mockApi({ ...readRoutes(), "POST /inventory/entries": fx.entries[0], "PATCH /inventory/entries/:id": fx.entries[0],
      "DELETE /inventory/entries/:id": undefined, "POST /inventory/entries/:id/consume": fx.entries[0], "POST /inventory/entries/:id/discard": fx.entries[0] });
    const { result } = renderHook(() => useFoodStore((s) => s), { wrapper });
    await waitFor(() => expect(result.current.items.length).toBe(fx.entries.length));
    // the catalogue is loaded too before a food can be linked to it
    await waitFor(() => expect(calls.some((c) => c.path === "/catalog/items")).toBe(true));
    const first = result.current.items[0];
    await act(() => result.current.addFood({ name: "Cà chua", category: "Vegetables", location: "Fridge", freshness: "Fresh", bestBefore: "2026-12-12" }));
    await act(() => result.current.setFreshness(first.id, "Semi-Fresh", true));
    await act(() => result.current.removeFood(first.id));
    await act(() => result.current.consumeFood(first.id));
    await act(() => result.current.discardFood(first.id));
    await act(() => result.current.takeSome(first.id));
    await act(() => result.current.moveFood(first.id, "s2"));
    const writes = calls.filter((c) => c.method !== "GET");
    expect(writes.map((c) => `${c.method} ${c.path.replace(first.id, ":id")}`)).toEqual([
      "POST /inventory/entries", "PATCH /inventory/entries/:id", "DELETE /inventory/entries/:id", "POST /inventory/entries/:id/consume",
      "POST /inventory/entries/:id/discard", "POST /inventory/entries/:id/consume", "PATCH /inventory/entries/:id",
    ]);
    expect(writes[1].body).toEqual({ freshness_state: "Semi-Fresh", rechecked: true });
    expect((writes[0].body as { storage_section_id: string }).storage_section_id).toBeTruthy();
    const q = first.quantity ?? 1;
    expect((writes[5].body as { quantity_used: number }).quantity_used).toBe(q > 1 ? 1 : Math.max(0.01, Math.round((q / 2) * 100) / 100));
  });

  it("refuses to add before storage is loaded and reads the summary", async () => {
    mockApi({ "GET /inventory/entries": [], "GET /inventory/summary": fx.summary });
    const { result } = renderHook(() => ({ s: useFoodStore((s) => s), sum: useInventorySummary() }), { wrapper });
    expect(() => result.current.s.addFood({ name: "x", category: "Other", location: "Fridge", freshness: null })).toThrow("Storage is not loaded yet");
    await waitFor(() => expect(result.current.sum.data?.total_items).toBe(fx.summary.total_items));
  });
});

describe("useSceneStore", () => {
  beforeEach(() => useSceneStore.setState({ tab: "overview", angle: "front", sheet: "peek", explore: false, recentered: 0, compartment: null }));
  const s = () => useSceneStore.getState();

  it("opens a tab's sheet halfway, re-centres on a second tap and ends explore mode", () => {
    s().setExplore(true);
    s().setTab("calendar");
    expect([s().tab, s().sheet, s().explore]).toEqual(["calendar", "half", false]);
    s().setSheet("full");
    s().setTab("calendar");
    expect([s().sheet, s().recentered]).toEqual(["full", 1]);
    s().setTab("overview");
    expect(s().sheet).toBe("peek");
    s().recenter();
    expect(s().recentered).toBe(2);
  });

  it("frames each station, the pantry on its own", () => {
    s().select("fridge");
    expect(viewOf(s())).toBe("fridge");
    s().select("pantry");
    expect([s().compartment, viewOf(s())]).toEqual(["pantry", "pantry"]);
    s().select("fridge");
    expect(s().compartment).toBeNull();
    s().selectCompartment("freezer");
    expect([s().compartment, viewOf(s())]).toEqual(["freezer", "freezer"]);
    s().select("cooking");
    expect(viewOf(s())).toBe("cooking");
    s().setTab("overview");
    s().setAngle("top");
    expect(viewOf(s())).toBe("top");
    expect(viewOf({ tab: "meals", angle: "front", compartment: null })).toBe("meals");
    expect(viewOf({ tab: "scanner", angle: "iso", compartment: null })).toBe("iso");
  });

  it("keeps the tour step, the inspected food, the meal draft and the open dish", () => {
    s().setTour(1);
    s().inspect("e1");
    s().setMealDraft({ draft: { dish: "Pho", ingredients: [] }, photo: null });
    s().openDish("d1");
    expect([s().tour, s().inspected, s().mealDraft?.draft.dish, s().cookDish]).toEqual([1, "e1", "Pho", "d1"]);
  });

  it("opens the week menu from anywhere, and a dish back in the dishes", () => {
    s().openWeek({ kind: "food", id: "e1" });
    expect([s().tab, s().cookView, s().weekPane]).toEqual(["recipes", "week", { kind: "food", id: "e1" }]);
    expect(panelOf(s().tab, s().cookView)).toBe(1240);
    s().openWeek({ kind: "meal", id: "m1" }, "2026-12-16");
    expect(s().weekDay).toBe("2026-12-16");
    s().setTab("overview");
    expect([s().weekPane, s().weekDay]).toEqual([null, null]); // nothing reopens on another tab
    s().openWeek();
    expect(s().weekPane).toBeNull();
    s().openDish(null);
    expect(s().cookView).toBe("today"); // "ideas" on Home: the dishes, not the menu left open
  });
});
