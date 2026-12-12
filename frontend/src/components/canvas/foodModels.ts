import type { FoodItem } from "@/store/useFoodStore";

// Which model stands for a food, and where it stands in the fridge (user decisions 2026-12-11): every food of the
// kitchen in its own compartment, the closest model when there is none of its own, a few samples in an empty fridge.

/** public/models/foods/<name>.glb: width, height, depth in metres (checked against the files in the test). */
export const FOOD_MODELS = {
  apple: [0.085, 0.074, 0.084],
  avocado: [0.118, 0.078, 0.078],
  banana: [0.126, 0.168, 0.21],
  bitter_gourd: [0.212, 0.055, 0.055],
  carrot: [0.183, 0.034, 0.035],
  cucumber: [0.214, 0.04, 0.04],
  eggplant: [0.198, 0.064, 0.063],
  fish_tray: [0.22, 0.035, 0.151],
  food_box: [0.18, 0.061, 0.127],
  jam_jar: [0.074, 0.1, 0.074],
  kiwi: [0.07, 0.054, 0.053],
  lemon: [0.088, 0.063, 0.063],
  lettuce: [0.17, 0.103, 0.169],
  lime: [0.062, 0.049, 0.05],
  lychee: [0.034, 0.042, 0.035],
  meat_tray: [0.22, 0.035, 0.151],
  milk_bottle: [0.08, 0.24, 0.08],
  onion: [0.071, 0.085, 0.068],
  orange: [0.076, 0.074, 0.076],
  papaya: [0.217, 0.105, 0.108],
  pear: [0.052, 0.052, 0.095],
  pomegranate: [0.099, 0.1, 0.1],
  shrimp_tray: [0.22, 0.035, 0.151],
  sweet_potato: [0.13, 0.075, 0.079],
  tomato: [0.072, 0.065, 0.072],
} as const satisfies Record<string, readonly [number, number, number]>;
export type FoodModel = keyof typeof FOOD_MODELS;

// Names come from the catalogue (English), the vision model or the user (either language). First match wins, so the
// longer names stand first ("cà chua" before "cà", "sweet potato" before "potato")
const NAMES: [FoodModel, RegExp][] = [
  ["jam_jar", /jam|honey|sauce|pickle|kimchi|mứt|mật ong|nước mắm|tương|sốt|dưa chua|dưa muối/],
  ["milk_bottle", /milk|yogh?urt|juice|drink|water(?!melon)|sữa|nước/],
  ["shrimp_tray", /shrimp|prawn|crab|squid|clam|tôm|cua|mực|nghêu|sò|ốc/],
  ["fish_tray", /fish|salmon|tuna|mackerel|(^|\s)cá(\s|$)/],
  ["meat_tray", /beef|pork|chicken|duck|meat|sausage|\bham\b|bacon|thịt|bò|heo|gà|vịt|xúc xích/],
  ["bitter_gourd", /bitter|khổ qua|mướp/],
  ["eggplant", /eggplant|aubergine|cà tím/],
  ["tomato", /tomato|bell pepper|capsicum|cà chua|ớt chuông/],
  ["carrot", /carrot|radish|cà rốt|củ cải/],
  ["cucumber", /cucumber|zucchini|courgette|dưa leo|dưa chuột|bí ngòi/],
  ["sweet_potato", /potato|taro|cassava|beet|ginger|khoai|sắn|củ dền|gừng/],
  ["onion", /onion|garlic|shallot|hành tây|tỏi|hành/],
  ["pomegranate", /pomegranate|lựu|mangosteen|măng cụt/],
  ["lychee", /lychee|longan|rambutan|grape|berry|cherry|vải|nhãn|chôm chôm|nho|dâu/],
  ["banana", /banana|chuối/],
  ["papaya", /papaya|mango|melon|đu đủ|xoài|dưa/],
  ["orange", /orange|mandarin|tangerine|grapefruit|pomelo|peach|cam|quýt|bưởi|đào/],
  ["lime", /lime|chanh xanh|quất/],
  ["lemon", /lemon|chanh/],
  ["avocado", /avocado|(^|\s)bơ(\s|$)/],
  ["kiwi", /kiwi/],
  ["pear", /pear|(^|\s)lê(\s|$)/],
  ["apple", /apple|guava|táo|ổi/],
  ["lettuce", /lettuce|cabbage|spinach|bok choy|broccoli|herb|rau|xà lách|bắp cải|cải|súp lơ/],
  ["food_box", /egg|tofu|cheese|butter|trứng|đậu hũ|đậu phụ|phô mai/],
];
const BY_CATEGORY: Record<string, FoodModel> = { Vegetables: "lettuce", Fruit: "apple", Meat: "meat_tray", Seafood: "fish_tray", "Dairy & Eggs": "food_box" };

/** The model of a food: its own, the closest by name, then by category, then a plain food box. */
export const modelOf = ({ name, category }: Pick<FoodItem, "name" | "category">): FoodModel => {
  const key = name.normalize("NFC").toLowerCase();
  return NAMES.find(([, re]) => re.test(key))?.[0] ?? BY_CATEGORY[category] ?? "food_box";
};

/** A surface food stands on, in metres in the frame of the node it moves with. `front`: which way the user stands
 * (1: +z, -1: -z, the inside of the door). `door`: the part that must be open to see it. */
export type Area = { /** filled from this side */ from: "left" | "right"; node: string | null; door: "Fridge_Top" | "Fridge_Bottom"; x: [number, number]; z: [number, number]; y: number; tall: number; front: 1 | -1 };
const inside = { x: [1.345, 1.88], z: [-2.31, -1.96], front: 1 } as const;
const shelf = (from: Area["from"], y: number, tall: number): Area => ({ ...inside, x: [...inside.x], z: [...inside.z], from, node: null, door: "Fridge_Top", y, tall });
const crisper = (side: "L" | "R", x: [number, number]): Area => ({ from: side === "L" ? "left" : "right", node: `Crisper_${side}`, door: "Fridge_Top", x, z: [-2.3, -1.945], y: 0.76, tall: 0.22, front: 1 });
const bin = (y: number, tall: number): Area => ({ from: "right", node: "Fridge_Door_Top", door: "Fridge_Top", x: [-0.62, -0.055], z: [-0.1, -0.016], y, tall, front: -1 });
const basket = (side: "Top" | "Bottom", y: number, tall: number): Area => ({ from: "left", node: `Freezer_Basket_${side}`, door: "Fridge_Bottom", x: [1.33, 1.895], z: [-2.3, -1.95], y, tall, front: 1 });

export const SHELVES = [shelf("left", 1.301, 0.25), shelf("right", 1.571, 0.33), shelf("left", 1.031, 0.25)];
export const CRISPERS = [crisper("L", [1.33, 1.6]), crisper("R", [1.625, 1.895])];
export const DOOR_BINS = [bin(0.078, 0.37), bin(0.468, 0.32), bin(0.808, 0.33)];
export const FREEZER = [basket("Top", 0.409, 0.3), basket("Bottom", 0.092, 0.29)];

/** The surfaces of a food's compartment, best first; none in the pantry, whose shelves are full of jars. */
const areasOf = ({ section, location }: Pick<FoodItem, "section" | "location">): Area[][] =>
  location === "Freezer" ? [FREEZER] : location === "Pantry" ? [] : section === "Crisper Drawer" ? [CRISPERS, SHELVES] : section === "Door Shelf" ? [DOOR_BINS, SHELVES] : [SHELVES];

export type Slot = {
  /** The food, its compartment and model: one that moves to another shelf leaves here and arrives there */
  key: string;
  /** Inventory entry, null for a sample */
  id: string | null;
  model: FoodModel;
  area: Area;
  at: [number, number, number];
  /** Arrived after the fridge was first shown: it is put in before the user's eyes */
  fresh: boolean;
  leaving: boolean;
};

const GAP = 0.025;
/** The first free place for a model on one of the areas: the emptiest area first, from its front corner. */
function place(model: FoodModel, areas: Area[], taken: Slot[]): Pick<Slot, "area" | "at"> | null {
  const [w, h, d] = FOOD_MODELS[model];
  const on = (a: Area) => taken.filter((s) => s.area === a);
  for (const area of [...areas].sort((a, b) => on(a).length - on(b).length)) {
    if (h > area.tall) continue;
    const others = on(area).map((s) => ({ x: s.at[0], z: s.at[2], w: FOOD_MODELS[s.model][0], d: FOOD_MODELS[s.model][2] }));
    for (let back = 0; back + d <= area.z[1] - area.z[0] + 1e-6; back += 0.02) {
      const z = area.front === 1 ? area.z[1] - back - d / 2 : area.z[0] + back + d / 2;
      for (let along = 0; along + w <= area.x[1] - area.x[0] + 1e-6; along += 0.01) {
        const x = area.from === "left" ? area.x[0] + along + w / 2 : area.x[1] - along - w / 2;
        if (others.every((o) => Math.abs(o.x - x) >= (o.w + w) / 2 + GAP || Math.abs(o.z - z) >= (o.d + d) / 2 + GAP)) return { area, at: [x, area.y, z] };
      }
    }
  }
  return null;
}

type Shown = Pick<FoodItem, "name" | "category" | "section" | "location"> & { id: string | null };
const sample = (name: string, location: FoodItem["location"], section?: string): Shown => ({ id: null, name, category: "Other", location, section });
/** An empty kitchen still shows what the fridge is for. */
export const SAMPLES = [
  sample("milk", "Fridge", "Door Shelf"),
  sample("jam", "Fridge", "Door Shelf"),
  sample("orange", "Fridge"),
  sample("milk bottle", "Fridge"),
  sample("avocado", "Fridge"),
  sample("shrimp", "Fridge"),
  sample("papaya", "Fridge"),
  sample("cheese", "Fridge"),
  sample("tomato", "Fridge", "Crisper Drawer"),
  sample("lettuce", "Fridge", "Crisper Drawer"),
  sample("carrot", "Fridge", "Crisper Drawer"),
  sample("eggplant", "Fridge", "Crisper Drawer"),
  sample("beef", "Freezer"),
  sample("salmon", "Freezer"),
];

/** What stands in the fridge after the kitchen changed: what stays keeps its place, what went is leaving, what came
 * gets a free place (none left: it is only in the list). `before` null: the fridge is shown for the first time. */
export function restock(before: Slot[] | null, foods: Shown[]): Slot[] {
  const inFridge = foods.filter((f) => f.location !== "Pantry");
  const wanted = new Map((inFridge.length ? inFridge : SAMPLES).map((f) => [[f.id ?? "sample", f.section ?? f.location, modelOf(f)].join("|"), f] as const));
  const slots = (before ?? []).map((s) => (wanted.has(s.key) ? { ...s, leaving: false } : { ...s, leaving: true }));
  for (const [key, food] of wanted) {
    if (slots.some((s) => s.key === key)) continue;
    const model = modelOf(food);
    for (const areas of areasOf(food)) {
      const spot = place(model, areas, slots);
      if (!spot) continue;
      slots.push({ key, id: food.id, model, ...spot, fresh: before !== null, leaving: false });
      break;
    }
  }
  return slots;
}
