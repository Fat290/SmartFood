import { CalendarDays, ChefHat, LayoutGrid, type LucideIcon, Refrigerator, ScanLine, UtensilsCrossed } from "lucide-react";
import { create } from "zustand";

/** The five tabs of the pill nav (the 3D Kitchen tab was dropped 2026-11-22: Overview has the kitchen) (DESIGN.md, Tabs). split: the 3D studio card's share of the content row on desktop. */
export const TABS = {
  overview: { label: "Overview", Icon: LayoutGrid, split: "60%" }, // the kitchen is the hero of Home (2026-11-21)
  inventory: { label: "Inventory", Icon: Refrigerator, split: "42%" },
  calendar: { label: "Calendar", Icon: CalendarDays, split: "32%" },
  scanner: { label: "Scanner", Icon: ScanLine, split: "32%" },
  recipes: { label: "Recipes", Icon: ChefHat, split: "32%" },
  meals: { label: "Meals", Icon: UtensilsCrossed, split: "32%" }, // meal log (2026-11-26): no 3D object, camera stays on the overview angle
} satisfies Record<string, { label: string; Icon: LucideIcon; split: string }>;
export type Tab = keyof typeof TABS;
export const TAB_IDS = Object.keys(TABS) as Tab[];

/** The numbered pins in the studio card, in badge order. The pantry is the cabinet over the fridge and the calendar
 * the pin board on the left wall (both 2026-11-27). */
export const HOTSPOTS = {
  fridge: { n: "01", label: "Fridge", tab: "inventory" },
  cooking: { n: "02", label: "Stove", tab: "recipes" },
  pantry: { n: "03", label: "Pantry", tab: "inventory" },
  scanner: { n: "04", label: "Scanner", tab: "scanner" },
  calendar: { n: "05", label: "Calendar", tab: "calendar" },
} satisfies Record<string, { n: string; label: string; tab: Tab }>;
export type Hotspot = keyof typeof HOTSPOTS;
export const HOTSPOT_IDS = Object.keys(HOTSPOTS) as Hotspot[];

export const ANGLES = { front: "Front", iso: "3/4", top: "Top" } as const;
export type Angle = keyof typeof ANGLES;

/** The parts of the fridge that open one at a time: GLB object name -> label. The retro fridge (2026-11-28) has a
 * small freezer door over the big fridge door. */
export const FRIDGE_PARTS = {
  Fridge_Freezer: "Freezer door",
  Fridge_Door: "Fridge door",
} as const;
export type FridgePart = keyof typeof FRIDGE_PARTS;

/** Fridge Preservation Studio (the Inventory tab, 2026-11-21): the freezer and the fridge (user decision 2026-11-27:
 * the shelf, crisper and door shelf are all in the fridge), and the pantry cabinet over it (2026-11-27). `sections` are
 * the storage sections they stand for (backend inventory DEFAULT_STORAGE), the first the main one (its temperature,
 * "Move to"). Picking the freezer or fridge only filters the food (the doors open on their own click in the 3D card);
 * picking the pantry also flies the camera to it, and its doors open. */
export const COMPARTMENTS = {
  freezer: { n: "01", sections: ["Freezer"] },
  chiller: { n: "02", sections: ["Upper Shelf", "Crisper Drawer", "Door Shelf"] },
  pantry: { n: "03", sections: ["Dry Rack"] },
} satisfies Record<string, { n: string; sections: string[] }>;
export type Compartment = keyof typeof COMPARTMENTS;
export const COMPARTMENT_IDS = Object.keys(COMPARTMENTS) as Compartment[];

/** Camera views: the three overview angles and one per pin. */
export type View = Angle | Hotspot;

type SceneStore = {
  tab: Tab;
  angle: Angle;
  fridgeOpen: FridgePart[];
  /** Compartment picked in the fridge studio (Inventory tab); null: the whole fridge. */
  compartment: Compartment | null;
  /** Inventory entry open in the Preservation Inspector sheet (from the list, the fridge map or a 3D label). */
  inspected: string | null;
  inspect: (id: string | null) => void;
  setTab: (tab: Tab) => void;
  /** Filter the fridge studio to one compartment, or back to the whole fridge with null. */
  selectCompartment: (compartment: Compartment | null) => void;
  /** A pin or a click on its object: open the tab of that object. */
  select: (hotspot: Hotspot) => void;
  setAngle: (angle: Angle) => void;
  toggleFridge: (part: FridgePart) => void;
};

const TAB_VIEW: Partial<Record<Tab, View>> = { inventory: "fridge", calendar: "calendar", scanner: "scanner", recipes: "cooking" };

/** Where the camera is for a state: each feature tab has its object (Inventory: the pantry when it is the compartment
 * picked, else the fridge), Overview uses the angle. */
export const viewOf = (s: Pick<SceneStore, "tab" | "angle" | "compartment">): View =>
  s.tab === "inventory" && s.compartment === "pantry" ? "pantry" : (TAB_VIEW[s.tab] ?? s.angle);

// Walking away from the fridge (the Inventory studio faces it) shuts it
const closeUnlessFridge = (s: SceneStore, next: Partial<SceneStore>) =>
  viewOf({ ...s, ...next }) === "fridge" ? next : { ...next, fridgeOpen: [] };

/** Tab and camera angle. Shared by the 3D studio card and the tab content on "/", the only route. */
export const useSceneStore = create<SceneStore>((set) => ({
  tab: "overview",
  angle: "iso",
  fridgeOpen: [],
  compartment: null,
  inspected: null,
  inspect: (inspected) => set({ inspected }),
  setTab: (tab) => set((s) => closeUnlessFridge(s, { tab })),
  selectCompartment: (compartment) => set((s) => closeUnlessFridge(s, { compartment, tab: "inventory" })),
  // The pantry pin picks the pantry compartment; the fridge pin leaves it (its view is the fridge again)
  select: (hotspot) =>
    set((s) => {
      const compartment = hotspot === "pantry" ? "pantry" : hotspot === "fridge" && s.compartment === "pantry" ? null : s.compartment;
      return closeUnlessFridge(s, { tab: HOTSPOTS[hotspot].tab, compartment });
    }),
  setAngle: (angle) => set((s) => closeUnlessFridge(s, { angle })),
  toggleFridge: (part) =>
    set((s) => ({ fridgeOpen: s.fridgeOpen.includes(part) ? s.fridgeOpen.filter((p) => p !== part) : [...s.fridgeOpen, part] })),
}));
