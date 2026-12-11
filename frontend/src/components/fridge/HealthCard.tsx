"use client";

import { useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { BANDS, LiquidBackdrop, Ticks } from "@/components/ui/OverviewBento";
import { FRESHNESS, freshnessScore, type FoodItem } from "@/store/useFoodStore";

/** Fridge Health Score: the Overview score formula over the fridge and freezer only (Fresh 100, Use soon 50,
 * Spoiled 0), on the mesh of its band. An aggregate of states, never a day count. Text follows the mesh bands
 * (DESIGN.md rule 4): ink on the light top, the white figure in the saturated middle, white counts at the bottom. */
export function HealthCard({ items }: { items: FoodItem[] }) {
  const t = useTranslations("fridge");
  const o = useTranslations("overview");
  const L = useLabels();
  const assessed = items.filter((i) => i.freshness !== "Unchecked");
  const score = assessed.length ? freshnessScore(items) : null;
  const band = BANDS.find((b) => (score ?? 100) >= b.from)!;
  return (
    <section aria-label={t("health")} className={`bento-card card lift ${band.mesh} sheen relative isolate flex min-h-56 flex-col justify-between gap-4 overflow-hidden border-0 p-5`}>
      {/* Decoration: the same liquid as the Overview score card */}
      <span aria-hidden className="pointer-events-none absolute inset-0 -z-10">
        <LiquidBackdrop score={score ?? 100} />
        {/* The small white counts at the foot stood at 4.2:1 on the liquid's light green (2026-12-11) */}
        <span className="absolute inset-x-0 bottom-0 h-2/5 bg-linear-to-t from-black/25 to-transparent" />
      </span>
      <div className="flex items-start justify-between gap-3">
        <h2 className="text-[15px] font-medium leading-5">{t("health")}</h2>
        <span className="rounded-full bg-lime px-2.5 py-1 text-[12px] font-medium leading-4">{t("items", { count: items.length })}</span>
      </div>
      <div className="flex flex-wrap items-end justify-between gap-x-3 gap-y-2 text-white">
        <p className="flex items-baseline gap-1.5">
          <span className="font-dot text-[64px] font-semibold leading-none tabular-nums">{score ?? "--"}%</span>
          <span className="text-[24px] font-medium leading-none">{t("fresh")}</span>
        </p>
        <span role="status" className="whitespace-nowrap rounded-full bg-white px-3 py-1 text-[12px] font-medium leading-4 text-ink">
          {score === null ? t("nothingAssessed") : o(band.label)}
        </span>
      </div>
      <div className="flex flex-col gap-2.5 text-white">
        <Ticks value={score ?? 0} filled="bg-white" empty="bg-white/30" />
        <dl className="flex justify-between">
          {FRESHNESS.map((state) => (
            <div key={state} className="flex items-baseline gap-1.5">
              <dd className="text-[17px] font-medium leading-5 tabular-nums">{items.filter((i) => i.freshness === state).length}</dd>
              <dt className="text-[12px] font-medium leading-4">{L.state(state)}</dt>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
}
