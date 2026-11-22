"use client";

import { useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useFormatter, useLocale, useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { CalendarDays, ChevronLeft, ChevronRight } from "lucide-react";
import { foodIcon } from "@/components/ui/FridgeInventory";
import { Flip, gsap, motionDuration, useGSAP } from "@/lib/motion";
import { advisoryGetCalendarOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { byUrgency, dateKey, daysUntil, showsDays, toFoodItem, useFoodStore, type ItemState } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

const DOT: Record<ItemState, string> = { Fresh: "bg-ink/25", "Semi-Fresh": "bg-semi", Rotten: "bg-rotten", Unchecked: "bg-ink/25" };
const MONDAY = new Date(2026, 0, 5); // any Monday: the weekday header starts on Monday
const fromKey = (k: string) => {
  const [y, m, d] = k.split("-").map(Number);
  return new Date(y, m - 1, d);
};
const BTN =
  "flex min-h-10 flex-1 cursor-pointer items-center justify-center rounded-lg px-4 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97]";

/**
 * 03_Expiry_Calendar, from GET /advisory/calendar: an item sits on its best-before date, or the use-by date predicted
 * from FoodKeeper when it has none. Food-safety rule: Use soon and Spoiled sit on today (the backend places them),
 * because their state comes from a photo and no day count is promised for them.
 */
export function ExpiryCalendar() {
  const t = useTranslations("calendar");
  const L = useLabels();
  const format = useFormatter();
  const locale = useLocale();
  // "today", "tomorrow", "in 3 days" in the current language
  const relative = (k: string) => new Intl.RelativeTimeFormat(locale, { numeric: "auto" }).format(daysUntil(k), "day");
  const weekdays = Array.from({ length: 7 }, (_, i) => format.dateTime(new Date(MONDAY.getFullYear(), MONDAY.getMonth(), MONDAY.getDate() + i), { weekday: "short" }));
  const root = useRef<HTMLDivElement>(null);
  const consumeFood = useFoodStore((s) => s.consumeFood);
  const discardFood = useFoodStore((s) => s.discardFood);
  const busy = useFoodStore((s) => s.busy);
  const setTab = useSceneStore((s) => s.setTab);
  const today = dateKey(new Date());
  const [month, setMonth] = useState(() => ({ y: new Date().getFullYear(), m: new Date().getMonth() }));
  const [selected, setSelected] = useState(today);
  const direction = useRef(0);
  const selState = useRef<ReturnType<typeof Flip.getState> | null>(null);

  const monthKey = `${month.y}-${String(month.m + 1).padStart(2, "0")}`;
  const calendar = useQuery({ ...advisoryGetCalendarOptions({ query: { month: monthKey } }), placeholderData: (prev) => prev });
  const byDay = new Map((calendar.data?.days ?? []).map((d) => [d.day, d.entries.map(toFoodItem)]));
  const first = new Date(month.y, month.m, 1);
  const cells = Array.from({ length: 42 }, (_, i) => new Date(month.y, month.m, 1 - ((first.getDay() + 6) % 7) + i));
  const dayItems = (byDay.get(selected) ?? []).toSorted(byUrgency);

  // Plain handlers: they only record state for the next render; every tween runs inside useGSAP below
  // The selection pill glides from the old day to the new one (Flip matches them by data-flip-id)
  const select = (key: string) => {
    selState.current = Flip.getState(".day-sel");
    setSelected(key);
  };
  const shiftMonth = (by: number) => {
    direction.current = by;
    setMonth(({ y, m }) => ({ y: m + by < 0 ? y - 1 : m + by > 11 ? y + 1 : y, m: (m + by + 12) % 12 }));
  };

  useGSAP(
    () => {
      const state = selState.current;
      selState.current = null;
      if (state) Flip.from(state, { duration: motionDuration(0.35), ease: "power3.inOut", targets: ".day-sel" });
      gsap.fromTo(".day-row", { autoAlpha: 0, y: 8 }, { autoAlpha: 1, y: 0, duration: motionDuration(0.3), stagger: 0.05, ease: "power3.out" });
    },
    { dependencies: [selected], scope: root },
  );
  useGSAP(
    () => {
      if (!direction.current) return;
      gsap.fromTo(".cal-grid", { x: direction.current * 24, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: motionDuration(0.3), ease: "power3.out" });
    },
    { dependencies: [month.y, month.m], scope: root },
  );

  const selDate = fromKey(selected);
  return (
    <div ref={root} className="grid gap-2 lg:grid-cols-[minmax(0,624fr)_minmax(0,390fr)]">
      {/* Month card: radius 16 inside the p-2 panel, day cells 8 inside its p-2 */}
      <section aria-label={t("month")} className="drawer-row flex flex-col gap-2 rounded-2xl bg-tile p-2">
        <div className="flex items-center gap-2 pl-2">
          <CalendarDays size={18} strokeWidth={1.5} aria-hidden className="text-body" />
          <h3 className="flex-1 text-[22px] font-light leading-7" aria-live="polite">
            {format.dateTime(first, { month: "long", year: "numeric" })}
          </h3>
          <button type="button" onClick={() => shiftMonth(-1)} aria-label={t("prev")} className="flex size-11 cursor-pointer items-center justify-center rounded-lg transition-[transform,background-color] hover:bg-pill active:scale-[0.94]">
            <ChevronLeft size={18} strokeWidth={1.5} aria-hidden />
          </button>
          <button type="button" onClick={() => shiftMonth(1)} aria-label={t("next")} className="flex size-11 cursor-pointer items-center justify-center rounded-lg transition-[transform,background-color] hover:bg-pill active:scale-[0.94]">
            <ChevronRight size={18} strokeWidth={1.5} aria-hidden />
          </button>
        </div>
        <div className="grid grid-cols-7 gap-1 text-center text-[12px] leading-6 text-muted" aria-hidden>
          {weekdays.map((d) => (
            <span key={d}>{d}</span>
          ))}
        </div>
        <div className="cal-grid grid grid-cols-7 gap-1">
          {cells.map((d) => {
            const key = dateKey(d);
            const out = d.getMonth() !== month.m;
            const list = byDay.get(key) ?? [];
            const isSel = key === selected;
            return (
              <button
                key={key}
                type="button"
                onClick={() => select(key)}
                aria-pressed={isSel}
                aria-current={key === today ? "date" : undefined}
                aria-label={`${format.dateTime(d, { weekday: "long", month: "long", day: "numeric" })}${list.length ? `, ${t("items", { count: list.length })}` : ""}`}
                className={`relative flex h-14 cursor-pointer flex-col items-center justify-center gap-1.5 rounded-lg transition-colors hover:bg-ink/4 lg:h-19 ${
                  key === today && !isSel ? "ring-1 ring-ink ring-inset" : ""
                }`}
              >
                {isSel ? <span data-flip-id="day-sel" className="day-sel absolute inset-0 rounded-lg bg-ink" /> : null}
                <span className={`relative text-[13px] tabular-nums ${isSel ? "font-medium text-white" : out ? "text-muted" : "text-ink"}`}>{d.getDate()}</span>
                <span className="relative flex h-1.5 gap-1">
                  {list.toSorted(byUrgency).slice(0, 3).map((i) => (
                    <span key={i.id} className={`size-1.5 rounded-full ${DOT[i.freshness]}`} />
                  ))}
                </span>
              </button>
            );
          })}
        </div>
        <div className="flex flex-wrap gap-x-4 gap-y-1 px-2 pb-1 text-[12px] text-body">
          {(
            [
              [L.state("Semi-Fresh"), "bg-semi"],
              [L.state("Rotten"), "bg-rotten"],
              [t("bestBefore"), "bg-ink/25"],
            ] as const
          ).map(([label, dot]) => (
            <span key={label} className="flex items-center gap-1.5">
              <span aria-hidden className={`size-2 rounded-full ${dot}`} />
              {label}
            </span>
          ))}
          <span className="flex items-center gap-1.5">
            <span aria-hidden className="size-2 rounded-full ring-1 ring-ink" />
            {t("today")}
          </span>
        </div>
      </section>

      {/* Selected day */}
      <section aria-label={t("selectedDay")} className="flex min-h-0 flex-col gap-2">
        <div className="drawer-row px-2 pt-2">
          <h3 className="text-[22px] font-light leading-7">{format.dateTime(selDate, { weekday: "long", month: "short", day: "numeric" })}</h3>
          <p className="text-[12px] leading-4 text-body">
            {dayItems.length ? `${t("items", { count: dayItems.length })} · ${relative(selected)}` : `${t("nothingDue")} · ${relative(selected)}`}
          </p>
        </div>
        <ul className="flex flex-col gap-1">
          {dayItems.map((item) => {
            const Icon = foodIcon(item);
            const spoiled = item.freshness === "Rotten";
            return (
              <li key={item.id} className="day-row flex flex-col gap-2 rounded-2xl bg-tile p-2">
                <div className="flex items-center gap-3">
                  <span className="flex size-11 shrink-0 items-center justify-center rounded-lg bg-ink/4">
                    <Icon size={20} strokeWidth={1.5} aria-hidden />
                  </span>
                  <div className="min-w-0">
                    <p className="truncate text-[15px] font-medium leading-5">{item.name}</p>
                    <p className={`text-[12px] leading-4 ${spoiled ? "text-rotten-ink" : item.freshness === "Semi-Fresh" ? "text-semi-ink" : "text-body"}`}>
                      {showsDays(item.freshness) ? t("bestBeforeWhen", { when: relative(selected) }) : L.advice(item.freshness)}
                    </p>
                  </div>
                </div>
                <div className="flex gap-2">
                  {spoiled ? (
                    <button type="button" disabled={busy} onClick={() => discardFood(item.id)} className={`${BTN} border border-rotten/40 bg-tile text-rotten-ink hover:bg-pill disabled:opacity-50`}>
                      {t("discard")}
                    </button>
                  ) : (
                    <>
                      <button type="button" onClick={() => setTab("recipes")} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
                        {t("cookNow")}
                      </button>
                      <button type="button" disabled={busy} onClick={() => consumeFood(item.id)} className={`${BTN} border border-ink/8 bg-tile hover:bg-pill disabled:opacity-50`}>
                        {t("used")}
                      </button>
                    </>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
        {dayItems.length === 0 ? <p className="day-row rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("pickDay")}</p> : null}
        <div className="flex-1" />
        <p className="px-2 text-[12px] leading-4 text-muted">
          {t("note")}
        </p>
      </section>
    </div>
  );
}
