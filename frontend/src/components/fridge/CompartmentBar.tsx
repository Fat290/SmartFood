"use client";

import { Carrot, Package, Refrigerator, Snowflake, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { compartmentOf } from "@/components/fridge/compartments";
import { useFoodStore, type FoodItem, type ItemState } from "@/store/useFoodStore";
import { COMPARTMENT_IDS, useSceneStore, type Compartment } from "@/store/useSceneStore";

const ICON: Record<Compartment | "all", LucideIcon> = { all: Refrigerator, freezer: Snowflake, chiller: Carrot, pantry: Package };
const STATES: [ItemState, string][] = [
  ["Fresh", "bg-fresh"],
  ["Semi-Fresh", "bg-semi"],
  ["Rotten", "bg-rotten"],
  ["Unchecked", "bg-muted"],
];

/** The state mix of some foods as one bar of coloured segments (no figures: the counts are in the list). */
function MixBar({ items }: { items: FoodItem[] }) {
  return (
    <span aria-hidden className="flex h-1 w-full gap-0.5 overflow-hidden rounded-full bg-ink/8">
      {STATES.map(([state, tone]) => {
        const n = items.filter((i) => i.freshness === state).length;
        return n ? <span key={state} className={`rounded-full ${tone}`} style={{ flexGrow: n }} /> : null;
      })}
    </span>
  );
}

/** The fridge tab's zone tiles (v6, 2026-12-05): the whole kitchen, the freezer, the fridge and the pantry, each with
 * how many foods it holds and their state mix. A tap filters the list to it (the pantry also flies the camera there). */
export function CompartmentBar() {
  const t = useTranslations("fridge");
  const L = useLabels();
  const items = useFoodStore((s) => s.items);
  const compartment = useSceneStore((s) => s.compartment);
  const selectCompartment = useSceneStore((s) => s.selectCompartment);
  const zones: (Compartment | null)[] = [null, ...COMPARTMENT_IDS];
  return (
    <div role="group" aria-label={t("compartments")} className="grid grid-cols-4 gap-2 @max-md:gap-1.5">
      {zones.map((c) => {
        const inside = c ? items.filter((i) => compartmentOf(i) === c) : items;
        const active = compartment === c;
        const Icon = ICON[c ?? "all"];
        return (
          <button
            key={c ?? "all"}
            type="button"
            aria-pressed={active}
            onClick={() => selectCompartment(c)}
            className="group flex min-w-0 cursor-pointer flex-col gap-2 rounded-[18px] bg-tile p-2.5 text-left @max-md:p-2 transition-[transform,background-color] hover:bg-pill active:scale-[0.97] aria-pressed:bg-ink aria-pressed:text-white"
          >
            <span className="flex items-center justify-between gap-1">
              <Icon size={16} strokeWidth={1.5} aria-hidden />
              <span className="text-[13px] font-semibold tabular-nums text-muted group-aria-pressed:text-lime dark:group-aria-pressed:text-[#5d6b00]">{inside.length}</span>
            </span>
            <span className="truncate text-[13px] font-semibold leading-4 @max-md:text-[12px]">{c ? L.compartment(c) : t("zoneAll")}</span>
            <MixBar items={inside} />
          </button>
        );
      })}
    </div>
  );
}
