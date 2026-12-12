import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { CRISPERS, DOOR_BINS, FOOD_MODELS, FREEZER, modelOf, restock, SAMPLES, SHELVES, type FoodModel, type Slot } from "@/components/canvas/foodModels";

const food = (id: string, name: string, section = "Upper Shelf", location: "Fridge" | "Freezer" | "Pantry" = "Fridge") => ({ id, name, category: "Other", section, location });

describe("modelOf", () => {
  it("names the model of a food in English and Vietnamese, the longer name first", () => {
    const of = (name: string, category = "Other") => modelOf({ name, category });
    expect(["Tomato", "Cà chua", "Cà tím", "Cà rốt", "Bitter melon", "Khổ qua", "Dưa leo", "Đu đủ", "Chuối", "Cam"].map((n) => of(n))).toEqual([
      "tomato", "tomato", "eggplant", "carrot", "bitter_gourd", "bitter_gourd", "cucumber", "papaya", "banana", "orange",
    ]);
    expect(["Milk", "Sữa tươi", "Beef", "Thịt gà", "Salmon", "Cá hồi", "Shrimp", "Eggs", "Đậu hũ", "Garlic", "Mango", "Potato"].map((n) => of(n))).toEqual([
      "milk_bottle", "milk_bottle", "meat_tray", "meat_tray", "fish_tray", "fish_tray", "shrimp_tray", "food_box", "food_box", "onion", "papaya", "sweet_potato",
    ]);
  });

  it("falls back to the category, then to a food box", () => {
    expect([modelOf({ name: "Xyz", category: "Vegetables" }), modelOf({ name: "Xyz", category: "Seafood" }), modelOf({ name: "Xyz", category: "Other" })]).toEqual(["lettuce", "fish_tray", "food_box"]);
  });

  it("knows the real size of every model file", () => {
    for (const [name, size] of Object.entries(FOOD_MODELS)) {
      const file = readFileSync(`public/models/foods/${name}.glb`);
      const { meshes, accessors } = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString()) as { meshes: { primitives: { attributes: { POSITION: number } }[] }[]; accessors: { min: number[]; max: number[] }[] };
      const boxes = meshes.flatMap((m) => m.primitives.map((p) => accessors[p.attributes.POSITION]));
      size.forEach((metres, axis) => expect(Math.max(...boxes.map((b) => b.max[axis])) - Math.min(...boxes.map((b) => b.min[axis])), `${name} ${"xyz"[axis]}`).toBeCloseTo(metres, 2));
    }
  });
});

/** Every food stands whole on its surface and touches no other. */
function standsFree(slots: Slot[]) {
  const rect = ({ at, model }: Slot) => ({ x: at[0], z: at[2], w: FOOD_MODELS[model][0], d: FOOD_MODELS[model][2] });
  for (const s of slots) {
    const r = rect(s);
    expect(r.x - r.w / 2).toBeGreaterThanOrEqual(s.area.x[0] - 1e-6);
    expect(r.x + r.w / 2).toBeLessThanOrEqual(s.area.x[1] + 1e-6);
    expect(r.z - r.d / 2).toBeGreaterThanOrEqual(s.area.z[0] - 1e-6);
    expect(r.z + r.d / 2).toBeLessThanOrEqual(s.area.z[1] + 1e-6);
    expect(FOOD_MODELS[s.model][1]).toBeLessThanOrEqual(s.area.tall);
    for (const other of slots) {
      if (other === s || other.area !== s.area) continue;
      const o = rect(other);
      expect(Math.abs(o.x - r.x) >= (o.w + r.w) / 2 || Math.abs(o.z - r.z) >= (o.d + r.d) / 2, `${s.key} / ${other.key}`).toBe(true);
    }
  }
}

describe("restock", () => {
  it("puts each food in its own compartment; the pantry has none", () => {
    const slots = restock(null, [food("a", "Milk", "Door Shelf"), food("b", "Tomato", "Crisper Drawer"), food("c", "Beef", "Freezer", "Freezer"), food("d", "Eggs"), food("e", "Rice", "Dry Rack", "Pantry")]);
    expect(slots.map((s) => s.id)).toEqual(["a", "b", "c", "d"]);
    expect([DOOR_BINS.includes(slots[0].area), CRISPERS.includes(slots[1].area), FREEZER.includes(slots[2].area), SHELVES.includes(slots[3].area)]).toEqual([true, true, true, true]);
    expect(slots.every((s) => !s.fresh && !s.leaving)).toBe(true); // there when the app opened: nothing flies in
    standsFree(slots);
  });

  it("sends what does not fit a narrow place to the shelves", () => {
    const [tray] = restock(null, [food("a", "Beef", "Door Shelf")]);
    expect(SHELVES).toContain(tray.area);
  });

  it("shows samples in an empty fridge and clears them for the first real food", () => {
    const empty = restock(null, [food("p", "Rice", "Dry Rack", "Pantry")]);
    expect(empty).toHaveLength(SAMPLES.length);
    expect(empty.every((s) => s.id === null)).toBe(true);
    standsFree(empty);
    const next = restock(empty, [food("a", "Orange")]);
    expect(next.filter((s) => !s.leaving).map((s) => [s.id, s.fresh])).toEqual([["a", true]]);
  });

  it("keeps every food where it stands while others come, go and move", () => {
    const before = restock(null, [food("a", "Orange"), food("b", "Papaya"), food("c", "Eggs")]);
    const after = restock(before, [food("a", "Orange"), food("c", "Eggs", "Crisper Drawer"), food("d", "Milk")]);
    const by = (id: string) => after.filter((s) => s.id === id);
    expect(by("a")[0].at).toEqual(before[0].at);
    expect(by("b").map((s) => s.leaving)).toEqual([true]);
    expect(by("c").map((s) => [s.leaving, s.fresh])).toEqual([[true, false], [false, true]]);
    expect(by("d").map((s) => [s.leaving, s.fresh])).toEqual([[false, true]]);
    // back again before it was gone
    expect(restock(after, [food("b", "Papaya")]).find((s) => s.id === "b")!.leaving).toBe(false);
  });

  it("leaves out what no longer fits instead of piling it up", () => {
    const names: FoodModel[] = ["papaya", "lettuce", "banana", "tomato", "milk_bottle", "food_box"];
    const slots = restock(null, Array.from({ length: 80 }, (_, i) => food(`f${i}`, names[i % names.length].replace("_", " "))));
    expect(slots.length).toBeGreaterThan(20);
    expect(slots.length).toBeLessThan(80);
    standsFree(slots);
  });
});
