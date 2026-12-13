"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  catalogListItemsOptions,
  inventoryConsumeEntryMutation,
  inventoryCreateEntryMutation,
  inventoryDeleteEntryMutation,
  inventoryDiscardEntryMutation,
  inventoryGetSummaryOptions,
  inventoryListEntriesOptions,
  inventoryUpdateEntryMutation,
  storageListLocationsOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { EntryRead } from "@/lib/api/generated/types.gen";

// Server state lives in TanStack Query (frontend/CLAUDE.md); this module only adapts it for the UI. Every backend
// type comes from the generated client (CLAUDE.md rule 2): FoodItem below is a UI view model mapped from EntryRead
// in toFoodItem, so a schema change breaks the build here instead of drifting.

export const FRESHNESS = ["Fresh", "Semi-Fresh", "Rotten"] as const satisfies readonly NonNullable<EntryRead["freshness_state"]>[];
export const LOCATIONS = ["Fridge", "Freezer", "Pantry"] as const satisfies readonly EntryRead["zone"][];
// Same names as the backend catalogue and the vision prompt (backend/scripts/seed_data.py, ai/prompts.py)
export const CATEGORIES = ["Vegetables", "Fruit", "Meat", "Seafood", "Dairy & Eggs", "Dry Goods", "Other"] as const;

/** A state the classifier, the vision model or the user can set. */
export type Freshness = (typeof FRESHNESS)[number];
/** What an item shows: one of the three states, or Unchecked (typed by hand, dry goods) until someone assesses it. */
export type ItemState = Freshness | "Unchecked";
export type FoodLocation = (typeof LOCATIONS)[number];
/** UI view of an inventory entry. bestBefore: YYYY-MM-DD from the backend expiry date. */
export type FoodItem = {
  id: string;
  name: string;
  /** The catalogue food it is, whatever the language of its name */
  foodItemId?: string;
  category: string;
  freshness: ItemState;
  /** Last time a state was set or confirmed (UC8), ISO timestamp. */
  checkedAt?: string;
  location: FoodLocation;
  bestBefore?: string;
  quantity?: number;
  unit?: EntryRead["unit"];
  /** Where exactly: the storage section (fridge studio compartments) */
  sectionId?: string;
  section?: string;
  /** Added from an AI scan (its state came from the vision model, confirmed by the user) */
  fromScan?: boolean;
  /** Who put it in the kitchen, i.e. whose it is in a shared kitchen, and when (ISO timestamp) */
  addedBy?: string;
  addedById?: string;
  addedAt?: string;
};

const pad = (n: number) => String(n).padStart(2, "0");
/** Local calendar date as YYYY-MM-DD (not toISOString, which shifts to UTC). */
export const dateKey = (d: Date) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
export const inDays = (n: number) => {
  const d = new Date();
  d.setDate(d.getDate() + n);
  return dateKey(d);
};
/** Whole days from today to a YYYY-MM-DD date; negative when it has passed. */
export const daysUntil = (key: string) => {
  const [y, m, d] = key.split("-").map(Number);
  const today = new Date();
  return Math.round((Date.UTC(y, m - 1, d) - Date.UTC(today.getFullYear(), today.getMonth(), today.getDate())) / 86_400_000);
};

/** Fresh and unchecked items count down to their date; Use soon and Spoiled never show days (rule 1). */
export const showsDays = (state: ItemState): state is "Fresh" | "Unchecked" => state === "Fresh" || state === "Unchecked";

// Labels and the food-safety advice per state (Rotten -> discard; Semi-Fresh -> use soon, never a day count) are fixed
// tables in src/i18n/{en,vi}.json under "common", read with useLabels() from src/lib/i18n.tsx

const RANK: Record<ItemState, number> = { Rotten: 0, "Semi-Fresh": 1, Fresh: 2, Unchecked: 2 };
const SCORE: Record<Freshness, number> = { Rotten: 0, "Semi-Fresh": 50, Fresh: 100 };

/** Urgency order for UC3: Rotten, then Semi-Fresh, then Fresh. */
export const byUrgency = (a: FoodItem, b: FoodItem) => RANK[a.freshness] - RANK[b.freshness];

/** DESIGN.md Freshness Score: mean of Fresh 100, Use soon 50, Spoiled 0 over assessed items (as the backend). An
 * aggregate of states, never a day count. */
export const freshnessScore = (items: FoodItem[]) => {
  const scores = items.flatMap((i) => (i.freshness === "Unchecked" ? [] : [SCORE[i.freshness]]));
  return scores.length ? Math.round(scores.reduce((a, b) => a + b, 0) / scores.length) : 0;
};

export const toFoodItem = (e: EntryRead): FoodItem => ({
  id: e.id,
  name: e.name,
  foodItemId: e.food_item_id ?? undefined,
  category: e.category ?? "Other",
  freshness: e.freshness_state ?? "Unchecked",
  checkedAt: e.freshness_checked_at ?? undefined,
  location: e.zone,
  bestBefore: e.expiry_date ?? undefined,
  quantity: e.quantity,
  unit: e.unit,
  sectionId: e.storage_section_id,
  section: e.section_name,
  fromScan: e.source_assessment_id !== null,
  addedBy: e.added_by ?? undefined,
  addedById: e.added_by_id ?? undefined,
  addedAt: e.created_at,
});

const EMPTY: FoodItem[] = [];

/** Active stock with loading and error state, plus the actions the UI calls. Mutations refresh every query. */
function useFoodState() {
  const queryClient = useQueryClient();
  const entries = useQuery({ ...inventoryListEntriesOptions(), select: (data) => data.map(toFoodItem) });
  const storage = useQuery(storageListLocationsOptions());
  const catalog = useQuery(catalogListItemsOptions());
  const refresh = { onSuccess: () => queryClient.invalidateQueries() };
  const create = useMutation({ ...inventoryCreateEntryMutation(), ...refresh });
  const update = useMutation({ ...inventoryUpdateEntryMutation(), ...refresh });
  const remove = useMutation({ ...inventoryDeleteEntryMutation(), ...refresh });
  const consume = useMutation({ ...inventoryConsumeEntryMutation(), ...refresh });
  const discard = useMutation({ ...inventoryDiscardEntryMutation(), ...refresh });
  const items = entries.data ?? EMPTY;
  const quantityOf = (id: string) => items.find((i) => i.id === id)?.quantity ?? 1;

  return {
    items,
    isLoading: entries.isPending,
    error: entries.error,
    /** A stock change is on its way: buttons that send one stay disabled, so a double tap sends it once */
    busy: create.isPending || update.isPending || remove.isPending || consume.isPending || discard.isPending,
    /** Store a reviewed food in the first section of its zone, linked to the catalogue when the name matches. */
    addFood: (food: Omit<FoodItem, "id" | "freshness"> & { freshness: Freshness | null }) => {
      const section = storage.data?.flatMap((l) => l.sections).find((s) => s.zone === food.location);
      if (!section) throw new Error("Storage is not loaded yet");
      const name = food.name.trim().toLowerCase();
      const known = catalog.data?.find((c) => name === c.name.toLowerCase() || name.startsWith(c.name.toLowerCase()));
      return create.mutateAsync({
        body: {
          storage_section_id: section.id,
          quantity: food.quantity ?? 1,
          food_item_id: known?.id,
          custom_name: known ? undefined : food.name,
          custom_category: known ? undefined : food.category,
          unit: food.unit ?? known?.default_unit ?? "pcs",
          expiry_date: food.bestBefore,
          freshness_state: food.freshness,
        },
      });
    },
    /** A manual override, or with rechecked the result of checking it again (UC8, kept even when unchanged). */
    setFreshness: (id: string, freshness: Freshness, rechecked = false) =>
      update.mutateAsync({ path: { entry_id: id }, body: { freshness_state: freshness, rechecked } }),
    /** Delete an entry added by mistake. Eating or throwing away goes through consume / discard (UC5, UC9). */
    removeFood: (id: string) => remove.mutateAsync({ path: { entry_id: id } }),
    consumeFood: (id: string) => consume.mutateAsync({ path: { entry_id: id }, body: { quantity_used: quantityOf(id) } }),
    discardFood: (id: string) => discard.mutateAsync({ path: { entry_id: id }, body: { quantity_used: quantityOf(id) } }),
    /** UC5 in part: one unit, or half of what is left when there is a unit or less */
    takeSome: (id: string) => {
      const q = quantityOf(id);
      return consume.mutateAsync({ path: { entry_id: id }, body: { quantity_used: q > 1 ? 1 : Math.max(0.01, Math.round((q / 2) * 100) / 100) } });
    },
    /** Move to another storage section (fridge studio "move to" buttons) */
    moveFood: (id: string, sectionId: string) => update.mutateAsync({ path: { entry_id: id }, body: { storage_section_id: sectionId } }),
  };
}

export type FoodState = ReturnType<typeof useFoodState>;

/** Same call shape the components used with the old in-memory store: `useFoodStore((s) => s.items)`. */
export const useFoodStore = <T,>(select: (state: FoodState) => T): T => select(useFoodState());

/** Overview KPIs and the 7-day used / discarded series, computed by the backend. */
export const useInventorySummary = () => useQuery(inventoryGetSummaryOptions());
