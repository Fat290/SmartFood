"use client";

import { useRef, useState, type MouseEvent, type ReactNode } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, ChefHat, ChevronLeft, ChevronRight, PenLine, Plus, ShoppingCart, Timer, Users } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import { cookGetPlanOptions, cookMoveMealMutation, householdsReadHouseholdOptions, shoppingListItemsOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { shoppingAddItem } from "@/lib/api/generated/sdk.gen";
import type { EntryRead, PlannedMealRead } from "@/lib/api/generated/types.gen";
import { gsap, motionDuration, popIn, useGSAP } from "@/lib/motion";
import { canCook, dayDate, isOpen, mealAt, mealsByFood, notInCart, shoppingOf, SLOTS, useCalendar, weekOf, type Slot } from "@/lib/plan";
import { quietly } from "@/lib/notices";
import { useIsSmall } from "@/lib/useIsMobile";
import { useSwipe } from "@/lib/useSwipe";
import { isoDay, shiftDay } from "@/components/ui/MealLog";
import { Bone } from "@/components/ui/Skeleton";
import { AllergyLine, BTN, DARK, statusOf, WeekPanes } from "@/components/ui/WeekPanes";
import { useFoodStore } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

const WEEKS_AHEAD = 4;
const ROUND = "flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full transition-[transform,background-color] hover:bg-white/70 active:scale-[0.94] disabled:cursor-not-allowed disabled:opacity-40";
const MILKY = "bg-white/70 ring-1 ring-inset ring-ink/6 hover:bg-white";

/** The food that reaches its date on a day (or should be used today): a dot, its name, a hat once a meal uses it. */
export function DueFood({ name, soon, planned }: { name: string; soon: boolean; planned: boolean }) {
  const t = useTranslations("week");
  return (
    <span className={`flex min-w-0 items-center gap-1.5 text-[12px] leading-4 ${soon ? "font-medium text-semi-ink" : ""}`}>
      <span aria-hidden className={`size-1.5 shrink-0 rounded-full ${soon ? "bg-semi" : "bg-ink"}`} />
      <span className="min-w-0 flex-1 truncate">{name}</span>
      {planned ? <ChefHat size={13} strokeWidth={1.5} role="img" aria-label={t("hasMeal")} className="shrink-0 text-fresh-ink" /> : null}
    </span>
  );
}

/** Week menu (user decision 2026-12-12, in place of seven suggested dinners): breakfast, lunch and dinner of a week,
 * shared by the kitchen. A board on a desktop (cards are dragged to another meal), a day at a time on a phone. Which
 * food a meal may take is the backend's business (domain/plan.py). `lead`: the Cook tab's view switch. */
export function WeekMenu({ lead }: { lead: ReactNode }) {
  const t = useTranslations("week");
  const format = useFormatter();
  const queryClient = useQueryClient();
  const small = useIsSmall();
  const now = new Date();
  const today = isoDay(now);
  const weekDay = useSceneStore((s) => s.weekDay);
  const setWeekDay = useSceneStore((s) => s.setWeekDay);
  const days = weekOf(weekDay ?? today);
  const setOffset = (by: 1 | -1) => setWeekDay(shiftDay(days[0], by * 7));
  const [picked, setPicked] = useState<string | null>(null); // phone: the day shown
  const day = picked && days.includes(picked) ? picked : days.includes(today) ? today : (weekDay ?? days[0]);
  // From today when a later week is shown: the cart must also cover the meals before it
  const plan = useQuery(cookGetPlanOptions({ query: { start: days[0] < today ? days[0] : today, end: days[6] } }));
  const cart = useQuery(shoppingListItemsOptions());
  const { byDay } = useCalendar(days);
  const home = useQuery(householdsReadHouseholdOptions());
  const items = useFoodStore((s) => s.items);
  const setPane = useSceneStore((s) => s.setWeekPane);
  const [at, setAt] = useState<DOMRect | null>(null); // what was pressed: the pane opens beside it
  const open = (e: MouseEvent<HTMLElement>, pane: Parameters<typeof setPane>[0]) => {
    setAt(e.currentTarget.getBoundingClientRect());
    setPane(pane);
  };

  const meals = plan.data?.meals ?? [];
  const byFood = mealsByFood(meals, today);
  const coming = meals.filter((m) => !m.cooked && m.day >= today);
  const needs = shoppingOf(coming);
  const toBuy = notInCart(needs, cart.data ?? []);
  const over = days[6] < today;
  // Food whose date is over before this week starts (or is for today only, `due` null) has no meal to find in it
  const loose = (plan.data?.unplanned ?? []).filter((f) => (f.due ?? today) >= days[0]);
  // Spoiled food is on no menu (rule 1)
  const dueOn = (d: string): EntryRead[] => (d < today ? [] : (byDay.get(d)?.entries ?? []).filter((e) => e.freshness_state !== "Rotten"));

  const toCart = useMutation({
    // One answer ("In the cart") for all of them, not a note per food
    mutationFn: () => quietly(() => Promise.all(toBuy.map((i) => shoppingAddItem({ body: { name: i.label, quantity: i.quantity, unit: i.unit, source: "recipe" }, throwOnError: true })))),
    // Also when one of them failed: what did go in is not added twice
    onSettled: () => queryClient.invalidateQueries({ queryKey: shoppingListItemsOptions().queryKey }),
  });
  const move = useMutation({ ...cookMoveMealMutation(), onSettled: () => queryClient.invalidateQueries() });
  const [dragged, setDragged] = useState<PlannedMealRead | null>(null);
  const [target, setTarget] = useState<string | null>(null);
  const canDrop = (d: string, slot: Slot) => !!dragged && isOpen(d, slot, now) && mealAt(meals, d, slot)?.id !== dragged.id && !mealAt(meals, d, slot)?.cooked;

  const root = useRef<HTMLDivElement>(null);
  useGSAP(() => void (plan.isSuccess && popIn(".week-in", { stagger: 0.015 })), { dependencies: [plan.isSuccess, days[0], small && day], scope: root });
  // fromTo: a second run while the first still plays (it happens on opening) would take its half-way place as the end
  useGSAP(() => void gsap.fromTo(".week-day", { autoAlpha: 0, y: -6 }, { autoAlpha: 1, y: 0, duration: motionDuration(0.3), stagger: 0.03, clearProps: "transform" }), { dependencies: [days[0]], scope: root });

  const [monday] = weekOf(today);
  const canWeek = (by: 1 | -1) => (by < 0 ? days[0] > shiftDay(monday, -7 * WEEKS_AHEAD) : days[0] < shiftDay(monday, 7 * WEEKS_AHEAD));
  const swipe = useSwipe(canWeek, setOffset);
  const range = format.dateTimeRange(dayDate(days[0]), dayDate(days[6]), { day: "numeric", month: "long" });
  const weekNav = (
    <div className={`flex items-center rounded-full ${small ? "w-full justify-between" : "well bg-ink/6 px-1"}`}>
      <button type="button" onClick={() => setOffset(-1)} disabled={!canWeek(-1)} aria-label={t("prevWeek")} className={`${ROUND} ${small ? MILKY : "size-9"}`}>
        <ChevronLeft size={18} strokeWidth={1.5} aria-hidden />
      </button>
      <span aria-live="polite" className="px-2 text-center text-[13px] font-medium tabular-nums">{range}</span>
      <button type="button" onClick={() => setOffset(1)} disabled={!canWeek(1)} aria-label={t("nextWeek")} className={`${ROUND} ${small ? MILKY : "size-9"}`}>
        <ChevronRight size={18} strokeWidth={1.5} aria-hidden />
      </button>
    </div>
  );
  const arrange = (
    <button type="button" disabled={over || !plan.data} onClick={(e) => open(e, { kind: "arrange" })} className={`${BTN} ${DARK} text-[13px] ${small ? "flex-1 whitespace-nowrap px-2.5!" : "px-4"}`}>
      {small ? null : <ChefHat size={16} strokeWidth={1.5} aria-hidden />}
      {t("arrange")}
    </button>
  );

  const soon = items.filter((i) => i.freshness === "Semi-Fresh");
  const blank = plan.data && !meals.some((m) => m.day >= days[0]) && !over;
  return (
    <div ref={root} className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-1.5 lg:gap-2 [&>.well]:mb-0">
        {lead}
        {small ? null : weekNav}
        {small ? null : <span className="flex-1" />}
        {(home.data?.members.length ?? 0) > 1 ? (
          <span className={`flex items-center gap-1.5 px-2 text-[12px] text-body ${small ? "order-last basis-full" : ""}`}>
            <Users size={14} strokeWidth={1.5} aria-hidden />
            {t("shared")}
          </span>
        ) : null}
        {arrange}
      </div>
      {small ? weekNav : null}
      {plan.isError ? <p role="alert" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-rotten-ink">{t("failed")}</p> : null}

      {blank ? (
        <section className="week-in flex flex-col gap-3 rounded-2xl bg-tile p-4">
          <div>
            <h3 className="text-[17px] font-medium leading-6">{t("blankTitle")}</h3>
            <p className="text-[12px] leading-4 text-body">{t("blankLead", { count: items.length, soon: soon.length })}</p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button type="button" onClick={(e) => open(e, { kind: "arrange" })} className={`${BTN} ${DARK}`}>
              <ChefHat size={16} strokeWidth={1.5} aria-hidden />
              {t("arrange")}
            </button>
            <button
              type="button"
              onClick={(e) => open(e, { kind: "add", day: days.includes(today) ? today : days[0], slot: "dinner" })}
              className={`${BTN} ${MILKY}`}
            >
              <Plus size={16} strokeWidth={1.5} aria-hidden />
              {t("addSelf")}
            </button>
          </div>
        </section>
      ) : null}

      {small ? (
        <>
          <div ref={swipe} role="group" aria-label={t("days")} className="grid grid-cols-7 gap-1">
            {days.map((d) => (
              <button
                key={d}
                type="button"
                aria-pressed={d === day}
                aria-label={format.dateTime(dayDate(d), { weekday: "long", day: "numeric", month: "long" })}
                onClick={() => setPicked(d)}
                className={`week-day flex h-17 cursor-pointer flex-col items-center justify-center gap-0.5 rounded-2xl text-ink transition-[transform,background-color] active:scale-[0.95] aria-pressed:bg-ink aria-pressed:text-white ${d < today ? "bg-tile" : "bg-white/70"}`}
              >
                <span className="text-[12px] leading-4">{format.dateTime(dayDate(d), { weekday: "short" })}</span>
                <span className="text-[16px] font-medium leading-5 tabular-nums">{Number(d.slice(8))}</span>
                <span aria-hidden className="mt-1 flex gap-0.5">
                  {SLOTS.map((slot) => {
                    const m = mealAt(meals, d, slot);
                    return <span key={slot} className={`h-1 w-2 rounded-full ${m?.cooked ? "bg-fresh" : m ? "bg-current" : "bg-current opacity-25"}`} />;
                  })}
                </span>
              </button>
            ))}
          </div>
          {dueOn(day).length ? (
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="text-[12px] text-body">{t("due")}</span>
              {dueOn(day).map((e) => (
                <span key={e.id} className="rounded-full bg-white/70 px-3 py-1.5">
                  <DueFood name={e.name} soon={e.freshness_state === "Semi-Fresh"} planned={byFood.has(e.id)} />
                </span>
              ))}
            </div>
          ) : null}
          <ul className="flex flex-col gap-2">
            {SLOTS.map((slot) => (
              <li key={slot} className="week-in">
                {plan.isPending ? <Bone className="h-24 rounded-2xl" /> : <DayMeal day={day} slot={slot} meal={mealAt(meals, day, slot)} free={isOpen(day, slot, now)} onOpen={open} />}
              </li>
            ))}
          </ul>
        </>
      ) : (
        <div ref={swipe} role="table" aria-label={t("title")} className="grid grid-cols-[3.25rem_repeat(7,minmax(0,1fr))] gap-1.5">
          <div role="row" className="contents">
            <span role="columnheader"><span className="sr-only">{t("meal")}</span></span>
            {days.map((d) => (
              <span
                key={d}
                role="columnheader"
                aria-current={d === today ? "date" : undefined}
                className={`week-day flex h-11 items-center justify-center gap-2 rounded-2xl text-[12px] ${d === today ? "bg-ink text-white" : d < today ? "bg-tile text-body" : "bg-white/55"}`}
              >
                {format.dateTime(dayDate(d), { weekday: "short" })}
                <span className="text-[16px] font-medium tabular-nums">{Number(d.slice(8))}</span>
              </span>
            ))}
          </div>
          <div role="row" className="contents">
            <span role="rowheader" className="self-center text-[12px] text-body">{t("due")}</span>
            {days.map((d) => {
              const due = dueOn(d);
              return (
                <div key={d} role="cell" className="flex min-h-15 flex-col gap-0.5 rounded-2xl bg-tile px-2 py-1.5">
                  {due.slice(0, due.length > 3 ? 2 : 3).map((e) => (
                    <DueFood key={e.id} name={e.name} soon={e.freshness_state === "Semi-Fresh"} planned={byFood.has(e.id)} />
                  ))}
                  {due.length > 3 ? <span className="pl-3 text-[12px] leading-4 text-body" title={due.slice(2).map((e) => e.name).join(", ")}>{t("moreFoods", { count: due.length - 2 })}</span> : null}
                </div>
              );
            })}
          </div>
          {SLOTS.map((slot) => (
            <div key={slot} role="row" className="contents">
              <span role="rowheader" className="self-center text-[12px] text-body">{t(`slot.${slot}`)}</span>
              {days.map((d) => {
                const meal = mealAt(meals, d, slot);
                const key = `${d}/${slot}`;
                return (
                  <div
                    key={d}
                    role="cell"
                    onDragOver={(e) => {
                      if (!canDrop(d, slot)) return;
                      e.preventDefault();
                      if (target !== key) setTarget(key);
                    }}
                    onDragLeave={() => setTarget((k) => (k === key ? null : k))}
                    onDrop={(e) => {
                      e.preventDefault();
                      if (dragged && canDrop(d, slot)) move.mutate({ path: { meal_id: dragged.id }, body: { day: d, slot } });
                      setDragged(null);
                      setTarget(null);
                    }}
                    className={`week-in h-[clamp(8.25rem,calc((100dvh-29rem)/3),10.5rem)] rounded-2xl transition-shadow ${target === key ? "ring-2 ring-ink" : ""}`}
                  >
                    {plan.isPending ? (
                      <Bone className="h-full rounded-2xl" />
                    ) : meal ? (
                      <MealCard meal={meal} today={today} onOpen={open} onDrag={setDragged} />
                    ) : isOpen(d, slot, now) ? (
                      <button
                        type="button"
                        onClick={(e) => open(e, { kind: "add", day: d, slot })}
                        aria-label={t("addTo", { slot: t(`slot.${slot}`), day: format.dateTime(dayDate(d), { weekday: "long", day: "numeric", month: "long" }) })}
                        className="flex size-full cursor-pointer items-center justify-center rounded-2xl border border-dashed border-ink/30 text-body transition-colors hover:bg-white/50 hover:text-ink"
                      >
                        <Plus size={18} strokeWidth={1.5} aria-hidden />
                      </button>
                    ) : (
                      <span className="block size-full rounded-2xl bg-tile" />
                    )}
                  </div>
                );
              })}
            </div>
          ))}
        </div>
      )}

      {plan.data && !over && (loose.length || needs.length) ? (
        <div className="flex flex-wrap items-center gap-x-2 gap-y-3">
          {loose.length ? (
            <div className="flex min-w-0 flex-1 flex-wrap items-center gap-1.5">
              <span className="pr-1 text-[12px] text-body">{t("unplanned")}</span>
              {loose.map((f) => (
                <button key={f.entry_id} type="button" onClick={(e) => open(e, { kind: "food", id: f.entry_id })} className={`flex min-h-11 cursor-pointer items-center rounded-full px-3.5 transition-[transform,background-color] active:scale-[0.97] lg:min-h-9 ${MILKY}`}>
                  <DueFood name={f.name} soon={f.due === null} planned={false} />
                </button>
              ))}
            </div>
          ) : (
            <span className="flex-1" />
          )}
          {needs.length && cart.data ? (
            toBuy.length ? (
              <div className="flex items-center gap-3">
                <span className="text-[13px]">{t("weekBuy", { count: toBuy.length })}</span>
                <button type="button" disabled={toCart.isPending || cart.isFetching} onClick={() => toCart.mutate()} className={`${BTN} px-4 text-[13px] ${MILKY}`}>
                  <ShoppingCart size={16} strokeWidth={1.5} aria-hidden />
                  {t("addToCart")}
                </button>
              </div>
            ) : (
              <p role="status" className="flex min-h-11 items-center gap-1.5 text-[13px] font-medium text-fresh-ink">
                <Check size={16} strokeWidth={1.5} aria-hidden />
                {t("inCart")}
              </p>
            )
          ) : null}
        </div>
      ) : null}
      {plan.data ? <WeekPanes plan={plan.data} days={days} at={at} /> : null}
    </div>
  );
}

type Open = (e: MouseEvent<HTMLElement>, pane: NonNullable<Parameters<ReturnType<typeof useSceneStore.getState>["setWeekPane"]>[0]>) => void;

/** The foods of a dish that matter on its card: what is taken from the kitchen and what is to buy, no staples. */
const foodsOf = (m: PlannedMealRead) => m.ingredients.filter((i) => !i.staple).slice(0, 3).map((i) => i.label).join(", ");

function Status({ meal, today }: { meal: PlannedMealRead; today: string }) {
  const t = useTranslations("week");
  const { key, count, good } = statusOf(meal, today);
  const Icon = key === "note" ? PenLine : key === "toBuy" ? ShoppingCart : key === "notCooked" || key === "unmarked" ? null : Check;
  return (
    <span className={`flex items-center gap-1.5 text-[12px] leading-4 ${good ? "font-medium text-fresh-ink" : "text-body"}`}>
      {Icon ? <Icon size={14} strokeWidth={1.5} aria-hidden className="shrink-0" /> : null}
      {key === "cooked" && meal.cooked_by ? t("cookedBy", { name: meal.cooked_by }) : t(key, { count })}
    </span>
  );
}

/** A meal on the board: pressed for its detail, dragged to another meal while it is still to come. */
function MealCard({ meal, today, onOpen, onDrag }: { meal: PlannedMealRead; today: string; onOpen: Open; onDrag: (m: PlannedMealRead | null) => void }) {
  const c = useTranslations("cook");
  const live = !meal.cooked && meal.day >= today;
  return (
    <button
      type="button"
      draggable={live}
      onDragStart={(e) => {
        e.dataTransfer.effectAllowed = "move";
        e.dataTransfer.setData("text/plain", meal.name);
        onDrag(meal);
      }}
      onDragEnd={() => onDrag(null)}
      onClick={(e) => onOpen(e, { kind: "meal", id: meal.id })}
      className={`flex size-full flex-col gap-1 rounded-2xl p-2.5 text-left transition-[transform,background-color] active:scale-[0.98] ${live ? "cursor-grab bg-white/80 hover:bg-white" : "cursor-pointer bg-tile"}`}
    >
      <span className="line-clamp-2 shrink-0 text-[13px] font-medium leading-4.5">{meal.name}</span>
      {meal.minutes ? (
        <span className="flex items-center gap-1.5 text-[12px] leading-4 text-body">
          <Timer size={13} strokeWidth={1.5} aria-hidden />
          {c("minutes", { minutes: meal.minutes })}
        </span>
      ) : null}
      <span className="line-clamp-2 text-[12px] leading-4 text-body">{foodsOf(meal)}</span>
      <AllergyLine meal={meal} />
      <span className="mt-auto">
        <Status meal={meal} today={today} />
      </span>
    </button>
  );
}

/** One meal of the day picked on a phone. */
function DayMeal({ day, slot, meal, free, onOpen }: { day: string; slot: Slot; meal: PlannedMealRead | undefined; free: boolean; onOpen: Open }) {
  const t = useTranslations("week");
  const c = useTranslations("cook");
  const today = isoDay(new Date());
  if (!meal)
    return free ? (
      <button type="button" onClick={(e) => onOpen(e, { kind: "add", day, slot })} className="flex min-h-14 w-full cursor-pointer items-center gap-3 rounded-2xl border border-dashed border-ink/30 px-4 text-left text-[14px] transition-colors hover:bg-white/50">
        <span className="w-11 shrink-0 text-[12px] text-body">{t(`slot.${slot}`)}</span>
        <span className="flex-1">{t("addTitle")}</span>
        <Plus size={18} strokeWidth={1.5} aria-hidden />
      </button>
    ) : (
      <p className="flex min-h-14 items-center gap-3 rounded-2xl bg-tile px-4 text-[13px] text-body">
        <span className="w-11 shrink-0 text-[12px]">{t(`slot.${slot}`)}</span>
        {t("nothingHere")}
      </p>
    );
  const live = !meal.cooked && day >= today;
  const cookable = canCook(meal, today);
  const line = [foodsOf(meal), ...(meal.minutes ? [c("minutes", { minutes: meal.minutes })] : [])].filter(Boolean).join(" · ");
  return (
    <div className={`flex flex-col gap-3 rounded-2xl p-3 ${live ? "bg-white/80" : "bg-tile"}`}>
      <button type="button" onClick={(e) => onOpen(e, { kind: "meal", id: meal.id })} className="flex min-h-11 w-full cursor-pointer items-start gap-3 px-1 text-left">
        <span className="w-11 shrink-0 pt-0.5 text-[12px] leading-4 text-body">{t(`slot.${slot}`)}</span>
        <span className="min-w-0 flex-1">
          <span className="block text-[15px] font-medium leading-5">{meal.name}</span>
          {line ? <span className="block text-[12px] leading-4 text-body">{line}</span> : null}
          <AllergyLine meal={meal} />
        </span>
        <span className="shrink-0 pt-0.5">
          <Status meal={meal} today={today} />
        </span>
      </button>
      {live || cookable ? (
        <div className="flex gap-2">
          {cookable ? (
            <button type="button" onClick={(e) => onOpen(e, { kind: "cooked", id: meal.id })} className={`${BTN} ${DARK} flex-1`}>
              {t("markCooked")}
            </button>
          ) : null}
          {live ? (
            <button type="button" onClick={(e) => onOpen(e, { kind: "add", day, slot })} className={`${BTN} flex-1 bg-pill hover:bg-ink/10`}>
              {t("swap")}
            </button>
          ) : null}
        </div>
      ) : null}
    </div>
  );
}
