import { create } from "zustand";
import type { DishDraftRead, PlannedMealRead } from "@/lib/api/generated/types.gen";

/** The tabs of the HUD nav, in order (DESIGN.md v5, Tabs); Scan is the round button beside the nav. panel: width in
 * px of the glass panel on the right of a desktop, which also decides how far the camera frames the room left of it. */
export const TABS = {
  // ~20 % wider (user decision 2026-12-05; were 440 / 680)
  overview: { panel: 520 },
  inventory: { panel: 520 },
  // The month with food names, and the week board below, need the width (user decision 2026-12-12; was 800)
  calendar: { panel: 1240 },
  meals: { panel: 800 },
  recipes: { panel: 800 },
  scanner: { panel: 800 },
} satisfies Record<string, { panel: number }>;
export type Tab = keyof typeof TABS;
/** The Scan tab's two modes: the shopping scan, and the freshness check. */
export type ScanMode = "photo" | "freshness";
/** The Fridge list's filter. "mine" (the foods I put in) only in a shared kitchen. */
export const FRIDGE_FILTERS = ["all", "expiring", "scanned", "packaged", "mine"] as const;
export type FridgeFilter = (typeof FRIDGE_FILTERS)[number];
/** The Cook tab's two views: the suggested dishes, and the kitchen's week menu. */
export type CookView = "today" | "week";
/** A tab's panel on a desktop: the Cook tab is as wide as the calendar while the week menu is open. */
export const panelOf = (tab: Tab, view: CookView) => (tab === "recipes" && view === "week" ? TABS.calendar : TABS[tab]).panel;
/** The side panel's width in px: the tab's own on a desktop, about half the screen on a phone held sideways (`short`). */
export const panelWidth = (tab: Tab, short: boolean, screen: number, view: CookView = "today") =>
  short ? Math.min(416, Math.round(screen * 0.52)) : Math.min(panelOf(tab, view), screen - 48);
/** What is open over the week menu: filling the free meals, a meal for one food (the app picks which meal), a dish for
 * one meal, or a planned meal (its detail, moving it, marking it cooked). In the store: the calendar opens them too. */
export type WeekPane =
  | { kind: "arrange" }
  | { kind: "food"; id: string }
  | { kind: "add"; day: string; slot: PlannedMealRead["slot"] }
  | { kind: "meal" | "move" | "cooked"; id: string };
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

/** Fridge Preservation Studio (the Fridge tab, 2026-11-21): the freezer and the fridge (user decision 2026-11-27:
 * the shelf, crisper and door shelf are all in the fridge), and the pantry cabinet over it (2026-11-27). `sections` are
 * the storage sections they stand for (backend inventory DEFAULT_STORAGE), the first the main one (its temperature,
 * "Move to"). Picking one filters the food and opens its door in the room (2026-12-11); the freezer and the pantry also have a
 * camera station of their own. */
export const COMPARTMENTS = {
  freezer: { n: "01", sections: ["Freezer"] },
  chiller: { n: "02", sections: ["Upper Shelf", "Crisper Drawer", "Door Shelf"] },
  pantry: { n: "03", sections: ["Dry Rack"] },
} satisfies Record<string, { n: string; sections: string[] }>;
export type Compartment = keyof typeof COMPARTMENTS;
export const COMPARTMENT_IDS = Object.keys(COMPARTMENTS) as Compartment[];

/** Camera stations: the three Home angles and one per object (the island for Meals). */
export type View = Angle | Hotspot | "freezer" | "meals";

/** Phone bottom sheet snaps (DESIGN.md v5, Mobile): a strip over the tab bar, half the screen, or nearly all of it. */
export type Sheet = "peek" | "half" | "full";

type SceneStore = {
  tab: Tab;
  angle: Angle;
  sheet: Sheet;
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
  /** The first-run profile questions opened again from Settings (new accounts see them by themselves). */
  onboarding: boolean;
  setOnboarding: (onboarding: boolean) => void;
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
  /** A cooked dish handed from Cook to Meals (2026-12-05): its one-portion draft and the photo taken, opened in the
   * meal editor on arrival, then cleared. */
  mealDraft: { draft: DishDraftRead; photo: File | null } | null;
  setMealDraft: (mealDraft: { draft: DishDraftRead; photo: File | null } | null) => void;
  /** The dish open in the Cook tab (its id), or none: Home's "cook now" card opens one (2026-12-08) */
  cookDish: string | null;
  openDish: (cookDish: string | null) => void;
  cookView: CookView;
  setCookView: (cookView: CookView) => void;
  weekPane: WeekPane | null;
  setWeekPane: (weekPane: WeekPane | null) => void;
  /** A day of the week the menu shows; null: this week. */
  weekDay: string | null;
  setWeekDay: (weekDay: string) => void;
  /** Open the Cook tab on the week menu, with one of its panes or none, on the week of `day`. */
  openWeek: (weekPane?: WeekPane, day?: string) => void;
  /** In the store so a shortcut on the app's icon can open them (user decision 2026-12-16) */
  scanMode: ScanMode;
  setScanMode: (scanMode: ScanMode) => void;
  fridgeFilter: FridgeFilter;
  setFridgeFilter: (fridgeFilter: FridgeFilter) => void;
};

// Scan has no station: the camera stays where it was (CameraRig skips it)
const TAB_VIEW: Partial<Record<Tab, View>> = { inventory: "fridge", calendar: "calendar", recipes: "cooking", meals: "meals" };

/** Where the camera is for a state: each feature tab has its station (Fridge: the freezer or the pantry
 * when it is the compartment picked), Home uses the angle. */
export const viewOf = (s: Pick<SceneStore, "tab" | "angle" | "compartment">): View =>
  s.tab === "inventory" && (s.compartment === "pantry" || s.compartment === "freezer") ? s.compartment : (TAB_VIEW[s.tab] ?? s.angle);

// A new tab on a phone: Home leaves the room in view, the others open their sheet halfway
const sheetFor = (tab: Tab): Sheet => (tab === "overview" ? "peek" : "half");

/** Tab, camera angle and the phone sheet. Shared by the 3D room and the HUD on "/", the only route. */
export const useSceneStore = create<SceneStore>((set) => ({
  tab: "overview",
  angle: "front",
  sheet: "peek",
  explore: false,
  recentered: 0,
  setExplore: (explore) => set({ explore, sheet: "peek" }),
  recenter: () => set((s) => ({ recentered: s.recentered + 1 })),
  tour: null,
  setTour: (tour) => set({ tour }),
  onboarding: false,
  setOnboarding: (onboarding) => set({ onboarding }),
  compartment: null,
  inspected: null,
  inspect: (inspected) => set({ inspected }),
  // A second tap on the open tab flies the camera back to its station (after a Home orbit)
  setTab: (tab) =>
    set((s) => ({ tab, weekPane: null, weekDay: null, explore: false, sheet: tab === s.tab ? s.sheet : sheetFor(tab), recentered: s.recentered + (tab === s.tab ? 1 : 0) })),
  setSheet: (sheet) => set({ sheet }),
  selectCompartment: (compartment) => set((s) => ({ compartment, tab: "inventory", explore: false, sheet: s.tab === "inventory" ? s.sheet : "half" })),
  // The pantry pin picks the pantry compartment; the fridge pin leaves it (its view is the fridge again)
  select: (hotspot) =>
    set((s) => {
      const compartment = hotspot === "pantry" ? "pantry" : hotspot === "fridge" && s.compartment === "pantry" ? null : s.compartment;
      const tab = HOTSPOTS[hotspot].tab;
      return { tab, compartment, explore: false, sheet: tab === s.tab ? s.sheet : sheetFor(tab) };
    }),
  setAngle: (angle) => set({ angle }),
  mealDraft: null,
  setMealDraft: (mealDraft) => set({ mealDraft }),
  cookDish: null,
  openDish: (cookDish) => set({ cookDish, cookView: "today" }),
  cookView: "today",
  setCookView: (cookView) => set({ cookView, weekPane: null, weekDay: null }),
  weekPane: null,
  setWeekPane: (weekPane) => set({ weekPane }),
  weekDay: null,
  setWeekDay: (weekDay) => set({ weekDay }),
  openWeek: (weekPane, day) => set({ tab: "recipes", cookView: "week", weekPane: weekPane ?? null, weekDay: day ?? null, explore: false, sheet: weekPane ? "half" : "full" }),
  scanMode: "photo",
  setScanMode: (scanMode) => set({ scanMode }),
  fridgeFilter: "all",
  setFridgeFilter: (fridgeFilter) => set({ fridgeFilter }),
}));
