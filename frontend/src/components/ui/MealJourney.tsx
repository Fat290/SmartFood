"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ChevronLeft, ChevronRight, Flame } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import { mealsMealSummaryOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { isoDay, shiftDay } from "@/components/ui/MealLog";
import { useSwipe } from "@/lib/useSwipe";

/** Meals tab, "Journey" (user decision 2026-12-05): a month of dish photos, one tile a day (its first photo, number
 * of meals, kcal), the logging streak on top; a tap opens that day's log. Days with nothing logged stay plain. */
export function MealJourney({ onPick }: { onPick: (day: string) => void }) {
  const t = useTranslations("meals");
  const format = useFormatter();
  const today = isoDay(new Date());
  const [month, setMonth] = useState(today.slice(0, 7)); // YYYY-MM
  const first = `${month}-01`;
  const start = shiftDay(first, -((new Date(`${first}T00:00`).getDay() + 6) % 7)); // the Monday on or before the 1st
  const all = Array.from({ length: 42 }, (_, i) => shiftDay(start, i));
  const cells = all[35].startsWith(month) ? all : all.slice(0, 35); // six rows only when the month needs them
  const summary = useQuery(mealsMealSummaryOptions({ query: { start: cells[0], end: cells[cells.length - 1] } }));
  const byDay = new Map(summary.data?.days.map((d) => [d.day, d]));
  const logged = cells.filter((d) => d.startsWith(month) && byDay.has(d)).length;
  const moveMonth = (by: number) => {
    const d = new Date(`${first}T00:00`);
    d.setMonth(d.getMonth() + by);
    setMonth(isoDay(d).slice(0, 7));
  };
  const streak = summary.data?.streak ?? 0;
  const swipe = useSwipe((by) => by < 0 || month < today.slice(0, 7), moveMonth);

  return (
    <section aria-label={t("journey")} className="card flex flex-col gap-3 p-3 @lg:p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-1">
          <button type="button" aria-label={t("prevMonth")} onClick={() => moveMonth(-1)} className="flex size-9 cursor-pointer items-center justify-center rounded-full bg-pill transition-colors hover:bg-ink/10">
            <ChevronLeft size={16} strokeWidth={1.5} aria-hidden />
          </button>
          <h3 className="min-w-36 text-center text-[17px] font-medium leading-6 first-letter:uppercase">{format.dateTime(new Date(`${first}T00:00`), { month: "long", year: "numeric" })}</h3>
          <button
            type="button"
            aria-label={t("nextMonth")}
            disabled={month >= today.slice(0, 7)}
            onClick={() => moveMonth(1)}
            className="flex size-9 cursor-pointer items-center justify-center rounded-full bg-pill transition-colors hover:bg-ink/10 disabled:cursor-not-allowed disabled:opacity-40"
          >
            <ChevronRight size={16} strokeWidth={1.5} aria-hidden />
          </button>
        </div>
        <p className="flex items-center gap-2 text-[13px] font-medium">
          <span className={`flex h-8 items-center gap-1.5 rounded-full px-3 ${streak ? "bg-soon/15 text-soon-ink" : "bg-pill text-body"}`}>
            <Flame size={15} strokeWidth={1.5} aria-hidden />
            {streak ? t("streak", { count: streak }) : t("noStreak")}
          </span>
          <span className="text-body">{t("loggedDays", { count: logged })}</span>
        </p>
      </div>

      <ol ref={swipe} className="grid grid-cols-7 gap-1 @lg:gap-1.5" aria-busy={summary.isPending}>
        {cells.slice(0, 7).map((d) => (
          <li key={`h${d}`} aria-hidden className="pb-0.5 text-center text-[12px] font-medium text-body">
            {format.dateTime(new Date(`${d}T00:00`), { weekday: "short" })}
          </li>
        ))}
        {cells.map((d) => {
          const s = byDay.get(d);
          const inMonth = d.startsWith(month);
          return (
            <li key={d} className={inMonth ? "" : "opacity-35"}>
              <button
                type="button"
                disabled={d > today}
                onClick={() => onPick(d)}
                aria-label={`${format.dateTime(new Date(`${d}T00:00`), { weekday: "long", day: "numeric", month: "long" })}: ${s ? t("dayCell", { count: s.meals, kcal: Math.round(s.kcal) }) : t("dayEmpty")}`}
                className={`relative isolate flex aspect-square w-full cursor-pointer flex-col justify-between overflow-hidden rounded-xl p-1.5 text-left transition-transform active:scale-[0.96] disabled:cursor-default disabled:opacity-45 ${
                  s ? (s.photo_url ? "text-paper" : "bg-fresh/15") : "bg-tile"
                } ${d === today ? "ring-2 ring-ink ring-offset-1 ring-offset-transparent" : ""}`}
              >
                {s?.photo_url ? (
                  <>
                    {/* eslint-disable-next-line @next/next/no-img-element -- a stored dish photo */}
                    <img src={s.photo_url} alt="" className="absolute inset-0 -z-10 size-full object-cover" />
                    <span aria-hidden className="absolute inset-0 -z-10 bg-linear-to-b from-ink/35 via-transparent to-ink/55" />
                  </>
                ) : null}
                <span className="relative text-[12px] font-semibold leading-4 tabular-nums">{Number(d.slice(8))}</span>
                {s ? (
                  <span className="relative text-[12px] font-medium leading-3 tabular-nums @max-lg:hidden">
                    {s.meals} · {Math.round(s.kcal)}
                  </span>
                ) : null}
              </button>
            </li>
          );
        })}
      </ol>
      {!summary.isPending && !logged ? <p className="text-center text-[13px] text-body">{t("journeyEmpty")}</p> : null}
    </section>
  );
}
