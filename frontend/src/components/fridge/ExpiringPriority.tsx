"use client";

import { createElement } from "react";
import { useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { foodIcon, useShelfLife } from "@/components/ui/FridgeInventory";
import { CardHead } from "@/components/ui/OverviewBento";
import { daysUntil, type FoodItem } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

const SOON_DAYS = 3;

/** What to use first: use-soon food, then fresh food within 3 days of its date. Spoiled food is never here (it is
 * thrown away, not cooked: DESIGN.md food-safety rule); the list shows it with its discard action. */
export const priorityOf = (items: FoodItem[]) =>
  items
    .filter((i) => i.freshness === "Semi-Fresh" || (i.freshness !== "Rotten" && i.bestBefore !== undefined && daysUntil(i.bestBefore) <= SOON_DAYS))
    .sort((a, b) => (a.freshness === "Semi-Fresh" ? -1 : 0) - (b.freshness === "Semi-Fresh" ? -1 : 0) || daysUntil(a.bestBefore ?? "9999-12-31") - daysUntil(b.bestBefore ?? "9999-12-31"));

export function ExpiringPriority({ items, onPick }: { items: FoodItem[]; onPick: (id: string) => void }) {
  const t = useTranslations("fridge");
  const L = useLabels();
  const shelfLife = useShelfLife();
  const setTab = useSceneStore((s) => s.setTab);
  const first = priorityOf(items).slice(0, 3);
  return (
    <section aria-label={t("priority")} className="bento-card card lift flex flex-col gap-3 p-2 sm:min-h-56">
      <div className="px-3 pt-3">
        <CardHead title={t("priority")} lead={first.length ? t("priorityLead") : t("priorityEmpty")} />
      </div>
      <ul className="flex flex-1 flex-col gap-1">
        {first.map((item) => {
          const life = shelfLife(item);
          return (
            <li key={item.id}>
              <button type="button" onClick={() => onPick(item.id)} className="flex min-h-11 w-full cursor-pointer items-center gap-3 rounded-2xl bg-tile px-3 py-2 text-left transition-colors hover:bg-pill">
                <span className="flex size-8 shrink-0 items-center justify-center rounded-full bg-white">
                  {createElement(foodIcon(item), { size: 16, strokeWidth: 1.5, "aria-hidden": true })}
                </span>
                <span className="min-w-0 flex-1">
                  <span className="block truncate text-[14px] font-medium leading-5">{item.name}</span>
                  <span className="block truncate text-[12px] font-medium leading-4 text-body">{L.zone(item.location)}</span>
                </span>
                <span className={`shrink-0 text-[12px] font-medium leading-4 ${life.tone}`}>{life.text}</span>
              </button>
            </li>
          );
        })}
      </ul>
      <button type="button" onClick={() => setTab("recipes")} className="m-1 mt-0 h-11 cursor-pointer self-end rounded-full bg-sage px-5 text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-sage/85 active:scale-[0.97]">
        {t("cookNow")}
      </button>
    </section>
  );
}
