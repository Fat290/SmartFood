"use client";

import { useRef, useState, type ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";
import { useFormatter, useLocale, useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { Check, ChefHat, ChevronLeft, ChevronRight, Trash2 } from "lucide-react";
import { foodIcon } from "@/components/ui/FridgeInventory";
import { isoDay } from "@/components/ui/MealLog";
import { RowsSkeleton } from "@/components/ui/Skeleton";
import { DueFood } from "@/components/ui/WeekMenu";
import { statusOf, useWhen } from "@/components/ui/WeekPanes";
import { Flip, gsap, motionDuration, POP, useGSAP } from "@/lib/motion";
import { cookGetPlanOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import type { CalendarDay } from "@/lib/api/generated/types.gen";
import { dayDate, mealAt, mealsByFood, SLOTS, useCalendar, weekOf } from "@/lib/plan";
import { useIsSmall } from "@/lib/useIsMobile";
import { useSwipe } from "@/lib/useSwipe";
import { byUrgency, daysUntil, showsDays, toFoodItem, useFoodStore, type ItemState } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

const DOT: Record<ItemState, string> = { Fresh: "bg-ink", "Semi-Fresh": "bg-semi", Rotten: "bg-rotten", Unchecked: "bg-ink" };
const BTN =
  "flex min-h-11 flex-1 cursor-pointer items-center justify-center rounded-full px-4 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97] disabled:opacity-50";
const ROUND = "flex size-11 cursor-pointer items-center justify-center rounded-full transition-[transform,background-color] hover:bg-white/70 active:scale-[0.94]";
const LINK = "min-h-11 cursor-pointer text-[13px] font-medium underline underline-offset-4 lg:min-h-9";
const SHOWN = 3; // names in a day's cell

const NOTHING: CalendarDay = { day: "", entries: [], used: [], discarded: [] };

/**
 * 03_Expiry_Calendar (redesign 2026-12-12): the month with the food's names, from GET /advisory/calendar. An item sits
 * on its best-before date, or the use-by date predicted from FoodKeeper when it has none; a hat marks food a meal of
 * the week menu already uses; a past day shows what was used and thrown away. The day picked opens on the right, where
 * its food is used, thrown away or given a meal. Food-safety rule: Use soon and Spoiled sit on today (the backend
 * places them), because their state comes from a photo and no day count is promised for them.
 */
export function ExpiryCalendar() {
  const t = useTranslations("calendar");
  const w = useTranslations("week");
  const L = useLabels();
  const format = useFormatter();
  const small = useIsSmall();
  const root = useRef<HTMLDivElement>(null);
  const openWeek = useSceneStore((s) => s.openWeek);
  const today = isoDay(new Date());
  const [month, setMonth] = useState(today.slice(0, 7));
  const [selected, setSelected] = useState(today);
  const direction = useRef(0);
  const selState = useRef<ReturnType<typeof Flip.getState> | null>(null);

  const first = `${month}-01`;
  const weeks = Array.from({ length: 6 }, (_, i) => weekOf(first, i)).filter((week) => week.some((d) => d.startsWith(month)));
  const cells = weeks.flat();
  const { byDay, pending } = useCalendar(cells);
  const plan = useQuery({ ...cookGetPlanOptions({ query: { start: cells[0], end: cells.at(-1)! } }), placeholderData: (prev) => prev });
  const meals = plan.data?.meals ?? [];
  const byFood = mealsByFood(meals, today);
  const sunday = weekOf(today)[6];
  const loose = (plan.data?.unplanned ?? []).filter((f) => f.due === null || f.due <= sunday).length;

  // Plain handlers: they only record state for the next render; every tween runs inside useGSAP below
  // The selection ring glides from the old day to the new one (Flip matches them by data-flip-id)
  const select = (key: string) => {
    selState.current = Flip.getState(".day-sel");
    setSelected(key);
  };
  const shiftMonth = (by: number) => {
    direction.current = by;
    const d = dayDate(first);
    d.setMonth(d.getMonth() + by);
    setMonth(isoDay(d).slice(0, 7));
  };
  // A swipe slides the grid in itself, so the arrows' slide-in below stays out of it
  const swipe = useSwipe(
    () => true,
    (by) => {
      shiftMonth(by);
      direction.current = 0;
    },
  );

  useGSAP(
    () => {
      const state = selState.current;
      selState.current = null;
      if (state) Flip.from(state, { duration: motionDuration(0.35), ease: "power3.inOut", targets: ".day-sel" });
      gsap.fromTo(".day-row", { autoAlpha: 0, y: 8 }, { autoAlpha: 1, y: 0, duration: motionDuration(0.3), stagger: 0.05, ease: POP });
    },
    { dependencies: [selected], scope: root },
  );
  useGSAP(
    () => {
      if (!direction.current) return;
      gsap.fromTo(".cal-grid", { x: direction.current * 24, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: motionDuration(0.3), ease: POP });
    },
    { dependencies: [month], scope: root },
  );

  const monthName = format.dateTime(dayDate(first), { month: "long", year: "numeric" });
  const notice = loose ? (
    <p className={`flex items-center gap-2 rounded-full bg-white/80 pl-4 pr-4 text-[13px] font-medium ${small ? "min-h-12 w-full justify-between" : "min-h-11"}`}>
      <span className="flex items-center gap-2">
        <span aria-hidden className="size-2 shrink-0 rounded-full bg-semi" />
        {t(small ? "looseShort" : "loose", { count: loose })}
      </span>
      <button type="button" onClick={() => openWeek({ kind: "arrange" })} className={`${LINK} shrink-0`}>{t("arrange")}</button>
    </p>
  ) : null;
  const monthNav = (
    <div className={`flex items-center rounded-full ${small ? "" : "well bg-ink/6 px-1"}`}>
      <button type="button" onClick={() => shiftMonth(-1)} aria-label={t("prev")} className={`${ROUND} ${small ? "bg-white/70" : "size-9"}`}>
        <ChevronLeft size={18} strokeWidth={1.5} aria-hidden />
      </button>
      {small ? <span className="w-2" /> : <span aria-live="polite" className="inline-block min-w-32 text-center text-[13px] font-medium first-letter:uppercase">{monthName}</span>}
      <button type="button" onClick={() => shiftMonth(1)} aria-label={t("next")} className={`${ROUND} ${small ? "bg-white/70" : "size-9"}`}>
        <ChevronRight size={18} strokeWidth={1.5} aria-hidden />
      </button>
    </div>
  );

  return (
    <div ref={root} className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-2">
        <div className="min-w-0 flex-1">
          {small ? (
            <h2 className="text-[22px] font-light leading-7 first-letter:uppercase" aria-live="polite">{monthName}</h2>
          ) : (
            <>
              <h2 className="text-[17px] font-medium leading-6">{t("title")}</h2>
              <p className="text-[12px] leading-4 text-body">{t("lead")}</p>
            </>
          )}
        </div>
        {small ? null : notice}
        {monthNav}
      </div>
      {small ? notice : null}

      <div className="grid items-start gap-4 @4xl:grid-cols-[minmax(0,1fr)_19rem]">
        <section aria-label={t("month")} className="flex min-w-0 flex-col gap-1">
          <div className="grid grid-cols-7 gap-1 text-center text-[12px] leading-5 text-body" aria-hidden>
            {weeks[0].map((d) => (
              <span key={d}>{format.dateTime(dayDate(d), { weekday: small ? "short" : "long" })}</span>
            ))}
          </div>
          <div ref={swipe} className="cal-grid grid grid-cols-7 gap-1">
            {cells.map((key) => {
              const d = byDay.get(key) ?? NOTHING;
              const due = d.entries.map(toFoodItem).toSorted(byUrgency);
              const past = key < today;
              const isSel = key === selected;
              const lines: ReactNode[] = [
                ...due.map((i) => (
                  <span key={i.id} className={`flex ${i.freshness === "Rotten" ? "text-rotten-ink" : ""}`}>
                    {i.freshness === "Rotten" ? <Gone name={i.name} kind="spoiled" /> : <DueFood name={i.name} soon={i.freshness === "Semi-Fresh"} planned={byFood.has(i.id)} />}
                  </span>
                )),
                ...d.used.map((o) => <Gone key={`u${o.name}`} name={o.name} kind="used" />),
                ...d.discarded.map((o) => <Gone key={`d${o.name}`} name={o.name} kind="discarded" />),
              ];
              const dots = [...due.map((i) => DOT[i.freshness]), ...d.used.map(() => "bg-fresh"), ...d.discarded.map(() => "bg-rotten")];
              const keep = lines.length > SHOWN ? SHOWN - 1 : SHOWN;
              const spoken = [
                format.dateTime(dayDate(key), { weekday: "long", month: "long", day: "numeric" }),
                ...(due.length ? [t("items", { count: due.length })] : []),
                ...(d.used.length ? [t("usedCount", { count: d.used.length })] : []),
                ...(d.discarded.length ? [t("discardedCount", { count: d.discarded.length })] : []),
              ].join(", ");
              return (
                <button
                  key={key}
                  type="button"
                  onClick={() => select(key)}
                  aria-pressed={isSel}
                  aria-current={key === today ? "date" : undefined}
                  aria-label={spoken}
                  className={`relative flex min-w-0 cursor-pointer flex-col rounded-xl text-left transition-colors ${small ? "h-12 items-center justify-center gap-1" : "h-[clamp(5.75rem,calc((100dvh-17rem)/5.4),7.75rem)] gap-1 p-2"} ${
                    isSel ? "bg-white" : past || !key.startsWith(month) ? "bg-tile text-body hover:bg-white/50" : "bg-white/55 hover:bg-white/80"
                  }`}
                >
                  {isSel ? <span data-flip-id="day-sel" className="day-sel pointer-events-none absolute inset-0 rounded-xl ring-2 ring-ink" /> : null}
                  <span className={`flex h-5 w-fit items-center text-[13px] leading-5 tabular-nums ${key === today ? "rounded-full bg-ink px-2 font-medium text-white" : ""}`}>{Number(key.slice(8))}</span>
                  {small ? (
                    <span aria-hidden className="flex h-1.5 gap-0.5">
                      {dots.slice(0, 3).map((dot, i) => (
                        <span key={i} className={`size-1.5 rounded-full ${dot}`} />
                      ))}
                    </span>
                  ) : (
                    <span aria-hidden className="flex min-h-0 min-w-0 flex-col gap-0.5 *:min-w-0">
                      {lines.slice(0, keep)}
                      {lines.length > keep ? <span className="pl-3 text-[12px] leading-4 text-body">{w("moreFoods", { count: lines.length - keep })}</span> : null}
                    </span>
                  )}
                </button>
              );
            })}
          </div>
          <div className="flex flex-wrap gap-x-4 gap-y-1 px-1 pt-1 text-[12px] leading-4 text-body">
            <Key mark={<span className="size-2 rounded-full bg-semi" />}>{L.state("Semi-Fresh")}</Key>
            <Key mark={<span className="size-2 rounded-full bg-ink" />}>{t("bestBefore")}</Key>
            {small ? null : <Key mark={<ChefHat size={13} strokeWidth={1.5} className="text-fresh-ink" />}>{w("hasMeal")}</Key>}
            <Key mark={small ? <span className="size-2 rounded-full bg-fresh" /> : <Check size={13} strokeWidth={1.5} className="text-fresh-ink" />}>{t("used")}</Key>
            <Key mark={small ? <span className="size-2 rounded-full bg-rotten" /> : <Trash2 size={13} strokeWidth={1.5} className="text-rotten-ink" />}>{t("thrown")}</Key>
          </div>
        </section>
        {pending && !byDay.size ? <RowsSkeleton rows={3} /> : <Day day={selected} data={byDay.get(selected) ?? NOTHING} meals={meals} byFood={byFood} />}
      </div>
    </div>
  );
}

const Key = ({ mark, children }: { mark: ReactNode; children: ReactNode }) => (
  <span className="flex items-center gap-1.5">
    <span aria-hidden className="flex">{mark}</span>
    {children}
  </span>
);

/** A food that left the kitchen that day, or should: an icon and its name. */
function Gone({ name, kind }: { name: string; kind: "used" | "discarded" | "spoiled" }) {
  const Icon = kind === "used" ? Check : Trash2;
  return (
    <span className="flex min-w-0 items-center gap-1 text-[12px] leading-4">
      <Icon size={13} strokeWidth={1.5} aria-hidden className={`shrink-0 ${kind === "used" ? "text-fresh-ink" : "text-rotten-ink"}`} />
      <span className="truncate">{name}</span>
    </span>
  );
}

/** The day picked: its food with what to do about it and its meals; a past day only to look back on. */
function Day({ day, data, meals, byFood }: { day: string; data: CalendarDay; meals: NonNullable<Parameters<typeof mealAt>[0]>; byFood: ReturnType<typeof mealsByFood> }) {
  const t = useTranslations("calendar");
  const w = useTranslations("week");
  const c = useTranslations("cook");
  const L = useLabels();
  const locale = useLocale();
  const format = useFormatter();
  const when = useWhen();
  const openWeek = useSceneStore((s) => s.openWeek);
  const { consumeFood, discardFood, busy } = useFoodStore((s) => s);
  const today = isoDay(new Date());
  const past = day < today;
  // "today", "tomorrow", "in 3 days" in the current language
  const relative = new Intl.RelativeTimeFormat(locale, { numeric: "auto" }).format(daysUntil(day), "day");
  const items = data.entries.map(toFoodItem).toSorted(byUrgency);
  const planned = SLOTS.map((slot) => ({ slot, meal: mealAt(meals, day, slot) }));
  const gone = [
    { kind: "used" as const, title: t("usedCount", { count: data.used.length }), list: data.used },
    { kind: "discarded" as const, title: t("discardedCount", { count: data.discarded.length }), list: data.discarded },
  ];
  return (
    <section aria-label={t("selectedDay")} className="flex min-w-0 flex-col gap-3">
      <div className="px-1">
        <h3 className="text-[20px] font-light leading-7">{format.dateTime(dayDate(day), { weekday: "long", month: "long", day: "numeric" })}</h3>
        <p className="text-[12px] leading-4 text-body first-letter:uppercase">{past ? t("lookBack") : `${relative} · ${items.length ? t("toUse", { count: items.length }) : t("nothingDue")}`}</p>
      </div>
      {items.length ? (
        <ul className="flex flex-col gap-2">
          {items.map((item) => {
            const Icon = foodIcon(item);
            const spoiled = item.freshness === "Rotten";
            const meal = byFood.get(item.id);
            return (
              <li key={item.id} className="day-row flex flex-col gap-2.5 rounded-2xl bg-white/70 p-3">
                <div className="flex items-center gap-3">
                  <span className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-ink/5">
                    <Icon size={20} strokeWidth={1.5} aria-hidden />
                  </span>
                  <div className="min-w-0">
                    <p className="truncate text-[15px] font-medium leading-5">{item.name}</p>
                    <p className={`text-[12px] leading-4 ${spoiled ? "text-rotten-ink" : item.freshness === "Semi-Fresh" ? "text-semi-ink" : "text-body"}`}>
                      {showsDays(item.freshness) ? t("bestBeforeWhen", { when: relative.toLocaleLowerCase(locale) }) : L.advice(item.freshness)}
                    </p>
                  </div>
                </div>
                {meal ? (
                  <button type="button" onClick={() => openWeek({ kind: "meal", id: meal.id }, meal.day)} className="flex min-h-11 cursor-pointer items-center gap-1.5 text-left text-[13px] font-medium leading-4 text-fresh-ink lg:min-h-6">
                    <ChefHat size={14} strokeWidth={1.5} aria-hidden className="shrink-0" />
                    {when(meal.day, meal.slot)}: {meal.name}
                  </button>
                ) : spoiled ? (
                  <button type="button" disabled={busy} onClick={() => discardFood(item.id)} className={`${BTN} bg-rotten/10 text-rotten-ink hover:bg-rotten/15`}>
                    {t("discard")}
                  </button>
                ) : (
                  <div className="flex gap-2">
                    {past ? (
                      <button type="button" disabled={busy} onClick={() => discardFood(item.id)} className={`${BTN} bg-rotten/10 text-rotten-ink hover:bg-rotten/15`}>
                        {t("discard")}
                      </button>
                    ) : (
                      <button type="button" onClick={() => openWeek({ kind: "food", id: item.id })} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
                        {t("findMeal")}
                      </button>
                    )}
                    <button type="button" disabled={busy} onClick={() => consumeFood(item.id)} className={`${BTN} bg-pill hover:bg-ink/10`}>
                      {t("used")}
                    </button>
                  </div>
                )}
              </li>
            );
          })}
        </ul>
      ) : null}
      {past && !items.length && !data.used.length && !data.discarded.length && !planned.some((p) => p.meal) ? (
        <p className="day-row rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("emptyDay")}</p>
      ) : null}
      {!past || planned.some((p) => p.meal) ? (
        <div className="day-row flex flex-col gap-1">
          <div className="flex items-center justify-between gap-2 px-1">
            <h4 className="text-[14px] font-medium leading-5">{day === today ? t("mealsToday") : t("mealsDay")}</h4>
            <button type="button" onClick={() => openWeek()} className={LINK}>{t("openWeek")}</button>
          </div>
          <dl className="flex flex-col rounded-2xl bg-white/55 px-3 py-1.5 text-[13px] leading-5">
            {planned.map(({ slot, meal }) => {
              const status = meal ? statusOf(meal, today) : null;
              return (
                <div key={slot} className="flex items-baseline gap-2 py-1.5">
                  <dt className="w-16 shrink-0 text-[12px] text-body">{w(`slot.${slot}`)}</dt>
                  <dd className={`min-w-0 flex-1 ${meal ? "font-medium" : "text-body"}`}>{meal?.name ?? t("noMeal")}</dd>
                  {status && meal ? (
                    <dd className={`shrink-0 text-[12px] ${status.key === "cooked" ? "font-medium text-fresh-ink" : "text-body"}`}>
                      {status.key === "cooked" || past ? w(status.key, { count: status.count }) : meal.minutes ? c("minutes", { minutes: meal.minutes }) : null}
                    </dd>
                  ) : null}
                </div>
              );
            })}
          </dl>
        </div>
      ) : null}
      {gone.map(({ kind, title, list }) =>
        list.length ? (
          <div key={kind} className="day-row flex flex-col gap-2 rounded-2xl bg-white/55 p-3">
            <h4 className={`text-[12px] font-medium leading-4 ${kind === "used" ? "text-fresh-ink" : "text-rotten-ink"}`}>{title}</h4>
            <ul className="flex flex-col gap-2">
              {list.map((o) => (
                <li key={o.name} className="text-[14px] leading-5">
                  {o.name}
                  {o.reason ? <span className="block text-[12px] leading-4 text-body">{o.reason}</span> : null}
                </li>
              ))}
            </ul>
          </div>
        ) : null,
      )}
    </section>
  );
}
