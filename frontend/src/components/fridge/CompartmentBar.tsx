"use client";

import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { storageListLocationsOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { useLabels } from "@/lib/i18n";
import {
  COMPARTMENTS,
  COMPARTMENT_IDS,
  useSceneStore,
} from "@/store/useSceneStore";
import {
  itemsIn,
  sectionOf,
  sectionsOf,
} from "@/components/fridge/compartments";

/** The bar at the foot of the fridge viewport: each compartment with its set temperature and how much it holds
 * (real data only: the storage sections, no humidity, 2026-11-21). A tap filters the food list to it. */
export function CompartmentBar() {
  const t = useTranslations("fridge");
  const L = useLabels();
  const storage = useQuery(storageListLocationsOptions());
  const compartment = useSceneStore((s) => s.compartment);
  const selectCompartment = useSceneStore((s) => s.selectCompartment);
  const sections = sectionsOf(storage.data);
  return (
    // Liquid glass over the 3D fridge (LiquidGlass makes every `glass` refract, 2026-12-01)
    <div
      role="group"
      aria-label={t("compartments")}
      className="glass absolute inset-x-3 bottom-3 grid grid-cols-3 gap-1 rounded-3xl p-1"
    >
      {COMPARTMENT_IDS.map((c) => {
        const section = sectionOf(sections, c);
        const active = compartment === c;
        return (
          <button
            key={c}
            type="button"
            aria-pressed={active}
            onClick={() => selectCompartment(active ? null : c)}
            className="flex min-h-11 min-w-0 cursor-pointer flex-col items-start justify-center rounded-[20px] px-2.5 py-1.5 text-left transition-[background-color,color] hover:bg-pill aria-pressed:bg-ink aria-pressed:text-white"
          >
            <span className="flex w-full items-baseline justify-between gap-1 text-[12px] font-medium leading-4">
              <span className="truncate">
                {COMPARTMENTS[c].n} {L.compartment(c)}
              </span>
            </span>
            <span
              className={`text-[12px] leading-4 tabular-nums ${active ? "text-white/80" : "text-body"}`}
            >
              {section?.temperature != null
                ? `${Number(section.temperature)}°C`
                : "--"}{" "}
              · {t("items", { count: itemsIn(sections, c) })}
            </span>
          </button>
        );
      })}
    </div>
  );
}
