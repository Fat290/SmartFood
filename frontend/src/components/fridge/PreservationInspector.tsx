"use client";

import { useShared, Who } from "@/components/ui/Who";
import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowRightLeft, BookOpen, ChevronDown, Trash2 } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import {
  advisoryCalculatePredictionsMutation,
  advisoryStorageAdviceOptions,
  storageListLocationsOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { useLabels } from "@/lib/i18n";
import { CardHead, StatusPill } from "@/components/ui/OverviewBento";
import { sectionForZone, sectionsOf } from "@/components/fridge/compartments";
import { EntryCheck } from "@/components/ui/EntryCheck";
import { FRESHNESS, useFoodStore, type FoodItem, type Freshness } from "@/store/useFoodStore";

/** One food, inspected: what USDA FoodKeeper says for it in each zone (rule-based, not AI) and the date that gives
 * it there, with a button to move it where it keeps longer. Spoiled and use-soon food shows only its fixed advice,
 * never a storage time (rule 1). */
export function PreservationInspector({ item }: { item: FoodItem | undefined }) {
  const { shared } = useShared();
  const t = useTranslations("fridge");
  const f = useTranslations("food");
  const L = useLabels();
  const setFreshness = useFoodStore((s) => s.setFreshness);
  const removeFood = useFoodStore((s) => s.removeFood);
  const busy = useFoodStore((s) => s.busy);
  const [history, setHistory] = useState(false);
  const format = useFormatter();
  const queryClient = useQueryClient();
  const moveFood = useFoodStore((s) => s.moveFood);
  const storage = useQuery(storageListLocationsOptions());
  const advice = useQuery({ ...advisoryStorageAdviceOptions({ path: { entry_id: item?.id ?? "" } }), enabled: item !== undefined });
  const recalc = useMutation(advisoryCalculatePredictionsMutation());
  const [moving, setMoving] = useState<string | null>(null);
  const sections = sectionsOf(storage.data);

  if (!item)
    return (
      <section aria-label={t("inspector")} className="bento-card card p-5">
        <CardHead title={t("inspector")} lead={t("inspectorEmpty")} />
      </section>
    );

  const a = advice.data;
  const current = a?.zones.find((z) => z.zone === a.zone);
  const others = (a?.zones ?? []).filter((z) => z.zone !== a?.zone && z.window);
  // Worth moving only where FoodKeeper gives a real time ("Not Recommended" has none) and the food is not past it there
  const movable = (z: (typeof others)[number]) => z.use_by !== null && (z.remaining_days ?? 0) >= 0 && sectionForZone(sections, z.zone) !== undefined;

  async function move(zone: "Pantry" | "Fridge" | "Freezer") {
    const target = sectionForZone(sections, zone);
    if (!target || !item) return;
    setMoving(zone);
    try {
      await moveFood(item.id, target.id);
      // A new zone, a new FoodKeeper date: recompute the stored prediction the calendar reads
      await recalc.mutateAsync({ body: { entry_ids: [item.id] } });
      await queryClient.invalidateQueries();
    } catch {
      // the note at the top right says what failed
    } finally {
      setMoving(null);
    }
  }

  const date = (d: string | null | undefined, days: number | null | undefined) =>
    d ? `${t("until", { date: format.dateTime(new Date(`${d}T12:00:00`), { day: "numeric", month: "short" }) })}${days != null ? ` · ${days < 0 ? t("past") : t("daysLeft", { count: days })}` : ""}` : null;

  return (
    <section aria-label={t("inspector")} className="bento-card card flex flex-col gap-3 p-2">
      <div className="px-3 pt-3">
        <CardHead title={`${t("inspector")} · ${item.name}`} lead={a?.record ? t("source", { record: a.record }) : advice.isPending ? t("loading") : t("noRecord")}>
          <StatusPill state={item.freshness} />
        </CardHead>
      </div>
      {a && !a.zones.length ? (
        // Rule 1: the fixed advice, nothing else
        <p className={`rounded-2xl px-4 py-3 text-[14px] leading-5 ${item.freshness === "Rotten" ? "bg-rotten/10 text-rotten-ink" : "bg-semi/10 text-semi-ink"}`}>
          {item.freshness === "Rotten" || item.freshness === "Semi-Fresh" ? L.advice(item.freshness) : t("noData")} · {t("noTimeRule")}
        </p>
      ) : (
        <div className="grid gap-1 sm:grid-cols-[1.2fr_1fr]">
          <div className="flex flex-col gap-1.5 rounded-2xl bg-tile p-3.5">
            <p className="text-[12px] font-medium leading-4 text-body">
              {t("here", { place: item.section ? L.section(item.section) : L.zone(item.location) })}
            </p>
            {shared && item.addedBy ? (
              <p className="flex items-center gap-1.5 text-[12px] leading-4 text-body">
                <Who name={item.addedBy} size={18} />
                {t("addedBy", { name: item.addedBy, date: item.addedAt ? format.dateTime(new Date(item.addedAt), { day: "numeric", month: "short" }) : "" })}
              </p>
            ) : null}
            <p className="text-[28px] font-light leading-8 tracking-[-0.02em] tabular-nums">{current?.window ?? "--"}</p>
            <p className="text-[13px] leading-5 text-body">{date(current?.use_by, current?.remaining_days) ?? t("noDate")}</p>
            {current?.tip ? (
              <p className="mt-1 flex gap-2 text-[12px] leading-4 text-body">
                <BookOpen size={14} strokeWidth={1.5} aria-hidden className="mt-px shrink-0" />
                {current.tip}
              </p>
            ) : null}
          </div>
          <ul className="flex flex-col gap-1">
            {others.map((z) => (
              <li key={z.zone} className="flex items-center gap-2 rounded-2xl bg-tile p-2 pl-3.5">
                <span className="min-w-0 flex-1">
                  <span className="block text-[13px] font-medium leading-5">
                    {L.zone(z.zone)} · <span className="tabular-nums">{z.window}</span>
                  </span>
                  <span className="block text-[12px] leading-4 text-body">{date(z.use_by, z.remaining_days)}</span>
                </span>
                {movable(z) ? (
                <button
                  type="button"
                  disabled={moving !== null}
                  onClick={() => move(z.zone)}
                  // One black primary per view (DESIGN.md rule 3, "Cook now"): moving is a secondary pill
                  className="flex h-11 shrink-0 cursor-pointer items-center gap-1.5 rounded-full bg-white px-3.5 text-[13px] font-medium shadow-pin transition-[transform,background-color] hover:bg-pill active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <ArrowRightLeft size={15} strokeWidth={1.5} aria-hidden />
                  {moving === z.zone ? t("moving") : t("moveTo", { place: L.zone(z.zone) })}
                </button>
                ) : null}
              </li>
            ))}
            {!others.length && a ? <li className="rounded-2xl bg-tile p-3.5 text-[12px] leading-4 text-body">{t("noOtherZone")}</li> : null}
          </ul>
        </div>
      )}
      {/* The food's own controls: the manual state override (human in the loop), its history and re-check (UC8),
          and removing an entry added by mistake (eating or throwing away is in the list) */}
      <div className="flex flex-wrap items-center gap-1 px-1 pb-1">
        <select
          aria-label={f("freshnessOf", { name: item.name })}
          value={item.freshness}
          onChange={(e) => setFreshness(item.id, e.target.value as Freshness).catch(() => {})}
          className="field min-h-11! w-36 rounded-full! px-4 text-[13px]"
        >
          {item.freshness === "Unchecked" ? (
            <option value="Unchecked" disabled>
              {L.state("Unchecked")}
            </option>
          ) : null}
          {FRESHNESS.map((state) => (
            <option key={state} value={state}>
              {L.state(state)}
            </option>
          ))}
        </select>
        <button
          type="button"
          aria-expanded={history}
          onClick={() => setHistory((h) => !h)}
          className="flex h-11 cursor-pointer items-center gap-1.5 rounded-full bg-pill px-4 text-[13px] font-medium transition-[transform,background-color] hover:bg-ink/10 active:scale-[0.97]"
        >
          {t("history")}
          <ChevronDown size={15} strokeWidth={1.5} aria-hidden className={`transition-transform ${history ? "rotate-180" : ""}`} />
        </button>
        <button
          type="button"
          aria-label={f("remove", { name: item.name })}
          disabled={busy}
          onClick={() => removeFood(item.id).catch(() => {})}
          className="ml-auto flex size-11 cursor-pointer items-center justify-center rounded-full text-muted transition-[transform,background-color,color] hover:bg-pill hover:text-rotten-ink active:scale-[0.94] disabled:opacity-50"
        >
          <Trash2 size={16} strokeWidth={1.5} aria-hidden />
        </button>
      </div>
      {history ? (
        <div className="px-1 pb-1">
          <EntryCheck item={item} />
        </div>
      ) : null}
    </section>
  );
}
