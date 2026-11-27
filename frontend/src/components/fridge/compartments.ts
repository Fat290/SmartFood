import type { StorageLocationRead, StorageSectionRead } from "@/lib/api/generated/types.gen";
import type { FoodItem } from "@/store/useFoodStore";
import { COMPARTMENTS, COMPARTMENT_IDS, type Compartment } from "@/store/useSceneStore";

/** The fridge compartment a food is in (by its storage section), or null for the pantry and custom sections. */
export const compartmentOf = (item: FoodItem): Compartment | null =>
  COMPARTMENT_IDS.find((c) => (COMPARTMENTS[c].sections as readonly string[]).includes(item.section ?? "")) ?? null;

export const sectionsOf = (locations: StorageLocationRead[] | undefined): StorageSectionRead[] => locations?.flatMap((l) => l.sections) ?? [];

/** The main storage section of a compartment, from the household's own storage tree. */
export const sectionOf = (sections: StorageSectionRead[], c: Compartment) => sections.find((s) => s.name === COMPARTMENTS[c].sections[0]);

/** How many foods a compartment holds, over all its sections. */
export const itemsIn = (sections: StorageSectionRead[], c: Compartment) =>
  sections.filter((s) => (COMPARTMENTS[c].sections as readonly string[]).includes(s.name)).reduce((n, s) => n + (s.item_count ?? 0), 0);

/** "Move to" target for a FoodKeeper zone: the freezer, the main fridge shelf, or the first pantry section. */
export const sectionForZone = (sections: StorageSectionRead[], zone: "Pantry" | "Fridge" | "Freezer") =>
  zone === "Freezer" ? sectionOf(sections, "freezer") : zone === "Fridge" ? sectionOf(sections, "chiller") : sections.find((s) => s.zone === "Pantry");
