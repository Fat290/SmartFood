import { create } from "zustand";
import type { DishDraftRead } from "@/lib/api/generated/types.gen";

/** The tabs of the HUD nav, in order (DESIGN.md v5, Tabs); Scan is the round button beside the nav. panel: width in
 * px of the glass panel on the right of a desktop, which also decides how far the camera frames the room left of it. */
export const TABS = {
  // ~20 % wider (user decision 2026-12-05; were 440 / 680)
  overview: { panel: 520 },
  inventory: { panel: 520 },
  calendar: { panel: 800 },
  meals: { panel: 800 },
  recipes: { panel: 800 },
  scanner: { panel: 800 },
} satisfies Record<string, { panel: number }>;
export type Tab = keyof typeof TABS;
/** The side panel's width in px: the tab's own on a desktop, about half the screen on a phone held sideways (`short`). */
export const panelWidth = (tab: Tab, short: boolean, screen: number) => (short ? Math.min(416, Math.round(screen * 0.52)) : Math.min(TABS[tab].panel, screen - 48));
export const TAB_IDS = Object.keys(TABS) as Tab[];

/** The objects in the room a click opens (the walk-through kitchen, 2026-12-05): the fridge, the stove, the wall
 * cabinet over the fridge (the pantry) and the pin board on the back wall. v6 shows no pins for them: they are outlined
 * under the pointer instead. */
export const HOTSPOTS = {
  fridge: { n: "01", label: "Fridge", tab: "inventory" },
  cooking: { n: "02", label: "Stove", tab: "recipes" },
  pantry: { n: "03", label: "Pantry", tab: "inventory" },
  calendar: { n: "04", label: "Calendar", tab: "calendar" },
} satisfies Record<string, { n: string; label: string; tab: Tab }>;
export type Hotspot = keyof typeof HOTSPOTS;
export const HOTSPOT_IDS = Object.keys(HOTSPOTS) as Hotspot[];

export const ANGLES = { front: "Front", iso: "3/4", top: "Top" } as const;
export type Angle = keyof typeof ANGLES;

/** The fridge doors that open one at a time: GLB object name -> label. The freezer door sits over the fridge door. */
export const FRIDGE_PARTS = {
  Fridge_Door_Top: "Freezer door",
  Fridge_Door_Bottom: "Fridge door",
} as const;
export type FridgePart = keyof typeof FRIDGE_PARTS;

/** Fridge Preservation Studio (the Fridge tab, 2026-11-21): the freezer and the fridge (user decision 2026-11-27:
 * the shelf, crisper and door shelf are all in the fridge), and the pantry cabinet over it (2026-11-27). `sections` are
 * the storage sections they stand for (backend inventory DEFAULT_STORAGE), the first the main one (its temperature,
 * "Move to"). Picking the freezer or fridge only filters the food (the doors open on their own click in the room);
 * picking the pantry also flies the camera to it, and its door lifts. */
export const COMPARTMENTS = {
  freezer: { n: "01", sections: ["Freezer"] },
  chiller: { n: "02", sections: ["Upper Shelf", "Crisper Drawer", "Door Shelf"] },
  pantry: { n: "03", sections: ["Dry Rack"] },
} satisfies Record<string, { n: string; sections: string[] }>;
export type Compartment = keyof typeof COMPARTMENTS;
export const COMPARTMENT_IDS = Object.keys(COMPARTMENTS) as Compartment[];

/** Camera stations: the three Home angles and one per object (the island for Meals). */
export type View = Angle | Hotspot | "meals";

/** Phone bottom sheet snaps (DESIGN.md v5, Mobile): a strip over the tab bar, half the screen, or nearly all of it. */
export type Sheet = "peek" | "half" | "full";

type SceneStore = {
  tab: Tab;
  angle: Angle;
  sheet: Sheet;
  fridgeOpen: FridgePart[];
  /** Explore mode (Home, 2026-12-05): the HUD steps aside and the user walks the room (drag to look, scroll to walk,
   * click the floor to go there). Any tab change ends it. */
  explore: boolean;
  /** Bumped by "Reset view" while exploring: the camera flies back to the Home angle. */
  recentered: number;
  setExplore: (explore: boolean) => void;
  recenter: () => void;
  /** First-run tour (v6, 2026-12-05): the coachmark step shown (0..2), or null. Replayed from Settings. */
  tour: number | null;
  setTour: (step: number | null) => void;
  /** Compartment picked in the fridge studio (Fridge tab); null: the whole fridge. */
  compartment: Compartment | null;
  /** Inventory entry open in the Preservation Inspector sheet (from the list, the fridge map or a 3D label). */
  inspected: string | null;
  inspect: (id: string | null) => void;
  setTab: (tab: Tab) => void;
  setSheet: (sheet: Sheet) => void;
  /** Filter the fridge studio to one compartment, or back to the whole fridge with null. */
  selectCompartment: (compartment: Compartment | null) => void;
  /** A pin or a click on its object: open the tab of that object. */
  select: (hotspot: Hotspot) => void;
  setAngle: (angle: Angle) => void;
  toggleFridge: (part: FridgePart) => void;
  /** A cooked dish handed from Cook to Meals (2026-12-05): its one-portion draft and the photo taken, opened in the
   * meal editor on arrival, then cleared. */
  mealDraft: { draft: DishDraftRead; photo: File | null } | null;
  setMealDraft: (mealDraft: { draft: DishDraftRead; photo: File | null } | null) => void;
  /** The dish open in the Cook tab (its id), or none: Home's "cook now" card opens one (2026-12-08) */
  cookDish: string | null;
  openDish: (cookDish: string | null) => void;
};

// Scan has no station: the camera stays where it was (CameraRig skips it)
const TAB_VIEW: Partial<Record<Tab, View>> = { inventory: "fridge", calendar: "calendar", recipes: "cooking", meals: "meals" };

/** Where the camera is for a state: each feature tab has its station (Fridge: the pantry when it is the compartment
 * picked), Home uses the angle. */
export const viewOf = (s: Pick<SceneStore, "tab" | "angle" | "compartment">): View =>
  s.tab === "inventory" && s.compartment === "pantry" ? "pantry" : (TAB_VIEW[s.tab] ?? s.angle);

// Walking away from the fridge shuts it
const closeUnlessFridge = (s: SceneStore, next: Partial<SceneStore>) =>
  viewOf({ ...s, ...next }) === "fridge" ? next : { ...next, fridgeOpen: [] };

// A new tab on a phone: Home leaves the room in view, the others open their sheet halfway
const sheetFor = (tab: Tab): Sheet => (tab === "overview" ? "peek" : "half");

/** Tab, camera angle and the phone sheet. Shared by the 3D room and the HUD on "/", the only route. */
export const useSceneStore = create<SceneStore>((set) => ({
  tab: "overview",
  angle: "front",
  sheet: "peek",
  fridgeOpen: [],
  explore: false,
  recentered: 0,
  setExplore: (explore) => set({ explore, sheet: "peek" }),
  recenter: () => set((s) => ({ recentered: s.recentered + 1 })),
  tour: null,
  setTour: (tour) => set({ tour }),
  compartment: null,
  inspected: null,
  inspect: (inspected) => set({ inspected }),
  // A second tap on the open tab flies the camera back to its station (after a Home orbit)
  setTab: (tab) =>
    set((s) => closeUnlessFridge(s, { tab, explore: false, sheet: tab === s.tab ? s.sheet : sheetFor(tab), recentered: s.recentered + (tab === s.tab ? 1 : 0) })),
  setSheet: (sheet) => set({ sheet }),
  selectCompartment: (compartment) => set((s) => closeUnlessFridge(s, { compartment, tab: "inventory", explore: false, sheet: s.tab === "inventory" ? s.sheet : "half" })),
  // The pantry pin picks the pantry compartment; the fridge pin leaves it (its view is the fridge again)
  select: (hotspot) =>
    set((s) => {
      const compartment = hotspot === "pantry" ? "pantry" : hotspot === "fridge" && s.compartment === "pantry" ? null : s.compartment;
      const tab = HOTSPOTS[hotspot].tab;
      return closeUnlessFridge(s, { tab, compartment, explore: false, sheet: tab === s.tab ? s.sheet : sheetFor(tab) });
    }),
  setAngle: (angle) => set((s) => closeUnlessFridge(s, { angle })),
  mealDraft: null,
  setMealDraft: (mealDraft) => set({ mealDraft }),
  cookDish: null,
  openDish: (cookDish) => set({ cookDish }),
  toggleFridge: (part) =>
    set((s) => ({ fridgeOpen: s.fridgeOpen.includes(part) ? s.fridgeOpen.filter((p) => p !== part) : [...s.fridgeOpen, part] })),
}));
