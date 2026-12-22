"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeftRight, Check, ChefHat, Heart, Minus, Plus, RefreshCw, Trash2, TriangleAlert, X } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import {
  cookArrangeMutation,
  cookAskOneDishMutation,
  cookListCookIdeasOptions,
  cookListEatenOptions,
  cookMealCookedMutation,
  cookMoveMealMutation,
  cookPutMealMutation,
  cookRemoveMealMutation,
  usersReadKitchenProfileOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { Options } from "@/lib/api/generated/sdk.gen";
import type { CookDishRead, CookIngredientRead, CookPutMealData, PlannedMealRead, PlanRead, UnplannedFoodRead } from "@/lib/api/generated/types.gen";
import { popIn, useGSAP } from "@/lib/motion";
import { canCook, dayDate, freeMeals, isNote, isOpen, mealAt, mealForFood, missing, needed, planAhead, SLOTS, stepOf, type Slot } from "@/lib/plan";
import { useIsSmall } from "@/lib/useIsMobile";
import { isoDay, shiftDay } from "@/components/ui/MealLog";
import { PillMark } from "@/components/ui/PillMark";
import { RowsSkeleton } from "@/components/ui/Skeleton";
import { StepText } from "@/components/ui/StepText";
import { useFoodStore } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

export const BTN =
  "flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-full px-5 text-[14px] font-medium transition-[transform,background-color,opacity] active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50";
export const DARK = "bg-ink text-white hover:bg-ink/85";
export const LIGHT = "bg-pill hover:bg-ink/10";
const ROUND = "flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full transition-[transform,background-color,opacity] active:scale-[0.94] disabled:cursor-not-allowed disabled:opacity-40";
const TILE = "rounded-2xl bg-tile";

/** "Tonight", "Last night", or "Dinner, Thursday 17 December" */
export function useWhen() {
  const t = useTranslations("week");
  const format = useFormatter();
  const today = isoDay(new Date());
  return (day: string, slot: Slot) =>
    day === today || day === shiftDay(today, -1)
      ? t(`${day === today ? "slotToday" : "slotYesterday"}.${slot}`)
      : t("slotOn", { slot: t(`slot.${slot}`), day: format.dateTime(dayDate(day), { weekday: "long", day: "numeric", month: "long" }) });
}

const useAmount = () => {
  const u = useTranslations("scanner");
  return (quantity: number | null, unit: string | null) => (quantity === null ? "" : `${Math.round(quantity * 100) / 100} ${unit ? u(`unit.${unit}`) : ""}`.trim());
};

/** A pane over the panel: next to what was pressed on a desktop (`at`), else in the middle; a sheet on a phone. */
function Pane({ title, lead, at, onClose, children }: { title: string; lead?: string; at: DOMRect | null; onClose: () => void; children: ReactNode }) {
  const t = useTranslations("week");
  const small = useIsSmall();
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    if (!el.open) el.showModal();
    if (small || !at) return;
    const place = () => {
      const { offsetWidth: w, offsetHeight: h } = el;
      const right = at.right + 8 + w <= window.innerWidth - 12;
      const x = right ? at.right + 8 : Math.max(12, at.left - 8 - w);
      Object.assign(el.style, { margin: "0", left: `${x}px`, top: `${Math.max(12, Math.min(at.top, window.innerHeight - h - 12))}px` });
    };
    place();
    const size = new ResizeObserver(place); // the list inside arrives after the pane is open
    size.observe(el);
    return () => size.disconnect();
  }, [small, at]);
  useGSAP(() => void popIn(ref.current, {}, small ? { y: 48, scale: 1 } : {}), { scope: ref });
  return (
    <dialog
      ref={ref}
      aria-labelledby="week-pane"
      onClose={onClose}
      onClick={(e) => e.target === e.currentTarget && onClose()}
      className="m-auto max-h-[calc(100dvh-1.5rem)] w-[min(22rem,calc(100vw-2rem))] rounded-3xl bg-white p-0 text-ink shadow-[0_24px_64px_-16px_rgb(16_16_20/0.4)] ring-1 ring-ink/10 backdrop:bg-coal/15 dark:backdrop:bg-coal/50 max-lg:mb-0 max-lg:w-full max-lg:max-w-120 max-lg:rounded-b-none short:mb-auto short:rounded-b-3xl"
    >
      <div className="flex max-h-[calc(100dvh-1.5rem)] flex-col">
        <div className="flex items-start gap-3 px-5 pt-5">
          <div className="min-w-0 flex-1">
            <h3 id="week-pane" className="text-[20px] font-medium leading-7">{title}</h3>
            {lead ? <p className="text-[12px] leading-4 text-body">{lead}</p> : null}
          </div>
          <button type="button" onClick={onClose} aria-label={t("close")} className={`${ROUND} ${LIGHT} -mr-1 -mt-1`}>
            <X size={18} strokeWidth={1.5} aria-hidden />
          </button>
        </div>
        <div className="flex min-h-0 flex-1 flex-col gap-3 overflow-y-auto overscroll-contain px-5 pb-[max(1.25rem,env(safe-area-inset-bottom))] pt-4 scrollbar-none">{children}</div>
      </div>
    </dialog>
  );
}

function Stepper({ label, text, onStep, less = true, more = true }: { label: string; text: string; onStep: (by: 1 | -1) => void; less?: boolean; more?: boolean }) {
  const t = useTranslations("week");
  return (
    <span role="group" aria-label={label} className="flex shrink-0 items-center gap-1">
      <button type="button" disabled={!less} onClick={() => onStep(-1)} aria-label={t("less", { name: label })} className={`${ROUND} ${LIGHT}`}>
        <Minus size={16} strokeWidth={1.5} aria-hidden />
      </button>
      <output className="min-w-12 text-center text-[13px] font-medium tabular-nums">{text}</output>
      <button type="button" disabled={!more} onClick={() => onStep(1)} aria-label={t("more", { name: label })} className={`${ROUND} ${LIGHT}`}>
        <Plus size={16} strokeWidth={1.5} aria-hidden />
      </button>
    </span>
  );
}

/** Members allergic to something in a meal, under its name (user decision 2026-12-22: warned, not refused). */
export function AllergyLine({ meal }: { meal: PlannedMealRead }) {
  const t = useTranslations("week");
  if (!meal.allergies?.length) return null;
  return (
    <span className="flex items-start gap-1.5 text-[12px] font-medium leading-4 text-rotten-ink">
      <TriangleAlert size={13} strokeWidth={1.5} aria-hidden className="mt-px shrink-0" />
      {t("allergyLine", { who: meal.allergies.map((a) => `${a.name} (${a.allergy})`).join(", ") })}
    </span>
  );
}

/** Put a dish on a meal. When a member is allergic to something in it the server says who, and this asks before
 * putting it there anyway (user decision 2026-12-22). `ask` is the question, shown where the caller puts it. */
function usePutMeal(onPut: (day: string, slot: Slot) => void) {
  const t = useTranslations("week");
  const [asked, setAsked] = useState<{ who: string; vars: Options<CookPutMealData> } | null>(null);
  const put = useMutation({
    ...cookPutMealMutation(),
    onSuccess: (_, { path }) => {
      setAsked(null);
      onPut(path.day, path.slot);
    },
    onError: (e, vars) => {
      const { code, detail } = (e ?? {}) as { code?: string; detail?: string };
      if (code === "allergic") setAsked({ who: detail ?? "", vars });
    },
  });
  const ask = asked ? (
    <section role="alert" className="flex flex-col gap-3 rounded-2xl bg-rotten/10 p-3">
      <p className="flex items-start gap-2 text-[13px] leading-5 text-rotten-ink">
        <TriangleAlert size={16} strokeWidth={1.5} aria-hidden className="mt-0.5 shrink-0" />
        {t("allergyAsk", { who: asked.who })}
      </p>
      <div className="flex justify-end gap-2">
        <button type="button" onClick={() => setAsked(null)} className={`${BTN} ${LIGHT}`}>
          {t("allergyNo")}
        </button>
        <button type="button" disabled={put.isPending} onClick={() => put.mutate({ ...asked.vars, body: { ...asked.vars.body, allow_allergens: true } })} className={`${BTN} ${DARK}`}>
          {t("allergyYes")}
        </button>
      </div>
    </section>
  ) : null;
  return { put, ask };
}

/** People to cook for: the household size of Settings until changed here. */
const usePeople = () => {
  const profile = useQuery(usersReadKitchenProfileOptions());
  return Math.min(12, Math.max(1, profile.data?.household_size ?? 2));
};

type Source = "dishes" | "eaten" | "ai";
/** Put a dish on one meal: a name typed in, a dish of the Cook tab, one logged in Meals before, or one the AI makes. */
function AddMeal({ day, slot, food, loose, onDone }: { day: string; slot: Slot; food: { id: string; name: string } | null; loose: UnplannedFoodRead[]; onDone: () => void }) {
  const t = useTranslations("week");
  const c = useTranslations("cook");
  const format = useFormatter();
  const queryClient = useQueryClient();
  const people = usePeople();
  const items = useFoodStore((s) => s.items);
  const [source, setSource] = useState<Source>("dishes");
  const [name, setName] = useState("");
  const ideas = useQuery(cookListCookIdeasOptions());
  const eaten = useQuery(cookListEatenOptions());
  const saved = { onSuccess: () => (void queryClient.invalidateQueries(), onDone()) };
  const { put, ask } = usePutMeal(saved.onSuccess);
  const ai = useMutation({ ...cookAskOneDishMutation(), ...saved });
  const busy = put.isPending || ai.isPending;
  const path = { day, slot };

  // Whether the kitchen has it on that day: food to use soon is only for today, dated food up to its date
  const homeOn = (i: CookIngredientRead) => {
    const item = items.find((x) => x.id === i.entry_id);
    return !!item && (day === isoDay(new Date()) || (item.freshness !== "Semi-Fresh" && (!item.bestBefore || item.bestBefore >= day)));
  };
  const looseIds = new Set(loose.map((f) => f.entry_id));
  const uses = (i: CookIngredientRead) => i.entry_id === food?.id || i.label.trim().toLowerCase() === food?.name.trim().toLowerCase();
  const dishes = (ideas.data?.dishes ?? [])
    .map((d) => {
      const need = d.ingredients.filter((i) => !i.staple);
      const home = need.filter(homeOn);
      return { d, buy: need.length - home.length, rescues: home.filter((i) => looseIds.has(i.entry_id!)).length, wanted: !!food && d.ingredients.some(uses) };
    })
    .toSorted((a, b) => Number(b.wanted) - Number(a.wanted) || b.rescues - a.rescues || a.buy - b.buy);

  const row = (key: string, title: string, lead: string, status: ReactNode, add: () => void) => (
    <li key={key} className={`flex items-center gap-3 p-3 ${TILE}`}>
      <span className="min-w-0 flex-1">
        <span className="block text-[14px] font-medium leading-5">{title}</span>
        <span className="block text-[12px] leading-4 text-body">{lead}</span>
        {status}
      </span>
      <button type="button" disabled={busy} onClick={add} aria-label={t("addNamed", { name: title })} className={`${ROUND} ${DARK}`}>
        <Plus size={18} strokeWidth={1.5} aria-hidden />
      </button>
    </li>
  );
  const empty = (text: string) => <p className={`p-3 text-[13px] leading-5 text-body ${TILE}`}>{text}</p>;

  return (
    <>
      {ask}
      {food ? (
        <p className="flex w-fit items-center gap-1.5 rounded-full bg-semi/12 px-3 py-1.5 text-[12px] font-medium leading-4 text-semi-ink">
          <ChefHat size={14} strokeWidth={1.5} aria-hidden />
          {t("forFood", { name: food.name })}
        </p>
      ) : null}
      <form
        className="flex items-center gap-2"
        onSubmit={(e) => {
          e.preventDefault();
          if (name.trim() && !busy) put.mutate({ path, body: { name, servings: people } });
        }}
      >
        <input value={name} onChange={(e) => setName(e.target.value)} maxLength={120} aria-label={t("typeName")} placeholder={t("typeHint")} className="field min-w-0 flex-1" />
        {name.trim() ? (
          <button type="submit" disabled={busy} aria-label={t("addNamed", { name: name.trim() })} className={`${ROUND} ${DARK}`}>
            <Check size={18} strokeWidth={1.5} aria-hidden />
          </button>
        ) : null}
      </form>
      <div role="group" aria-label={t("source")} className="well relative flex rounded-full bg-ink/6 p-1">
        <PillMark active={source} />
        {(["dishes", "eaten", "ai"] as const).map((s) => (
          <button key={s} type="button" aria-pressed={source === s} onClick={() => setSource(s)} className="relative h-9 flex-1 cursor-pointer rounded-full px-2 text-[13px] font-medium">
            {t(`from.${s}`)}
          </button>
        ))}
      </div>
      {source === "dishes" ? (
        ideas.isPending ? <RowsSkeleton rows={3} /> : dishes.length ? (
          <ul className="flex flex-col gap-2">
            {dishes.map(({ d, buy, rescues }) =>
              row(
                d.id,
                d.name,
                `${d.ingredients.filter((i) => !i.staple).slice(0, 3).map((i) => i.label).join(", ")} · ${c("minutes", { minutes: d.minutes })}`,
                <span className={`flex items-center gap-1 text-[12px] font-medium leading-4 ${buy && !rescues ? "text-body" : "text-fresh-ink"}`}>
                  {d.saved ? <Heart size={12} strokeWidth={1.5} role="img" aria-label={t("hearted")} className="fill-rotten text-rotten" /> : null}
                  {rescues ? t("rescues", { count: rescues }) : buy ? t("toBuy", { count: buy }) : t("allHome")}
                </span>,
                () => put.mutate({ path, body: { idea_id: d.id, servings: people } }),
              ),
            )}
          </ul>
        ) : empty(t("noDishes"))
      ) : source === "eaten" ? (
        eaten.isPending ? <RowsSkeleton rows={3} /> : eaten.data?.length ? (
          <ul className="flex flex-col gap-2">
            {eaten.data.map((m) =>
              row(m.meal_id, m.name, m.ingredients.slice(0, 4).join(", "), <span className="block text-[12px] leading-4 text-body">{t("eatenOn", { day: format.dateTime(dayDate(m.eaten_on), { day: "numeric", month: "long" }) })}</span>, () =>
                put.mutate({ path, body: { meal_id: m.meal_id, servings: people } }),
              ),
            )}
          </ul>
        ) : empty(t("noEaten"))
      ) : ideas.data && !ideas.data.available ? empty(c("unavailable")) : (
        <>
          <p className="text-[13px] leading-5 text-body">{food ? t("aiForFood", { name: food.name }) : t("aiLead")}</p>
          <button type="button" disabled={busy} onClick={() => ai.mutate({ path, body: { servings: people, entry_id: food?.id } })} className={`${BTN} ${DARK}`}>
            {ai.isPending ? <RefreshCw size={16} strokeWidth={1.5} aria-hidden className="animate-spin" /> : <ChefHat size={16} strokeWidth={1.5} aria-hidden />}
            <span role="status">{ai.isPending ? c("thinking") : t("aiAsk")}</span>
          </button>
        </>
      )}
    </>
  );
}

/** "Arrange for me": which meals and for how many people; the server fills them with the user's own dishes, then the AI. */
function Arrange({ plan, days, onDone }: { plan: PlanRead; days: string[]; onDone: () => void }) {
  const t = useTranslations("week");
  const queryClient = useQueryClient();
  const household = usePeople();
  const [chosen, setChosen] = useState<Slot[]>(["lunch", "dinner"]);
  const [people, setPeople] = useState<number | null>(null);
  const servings = people ?? household;
  const now = new Date();
  const free = (slots: Slot[]) => freeMeals(plan.meals, days, slots, now);
  const count = free(chosen).length;
  const urgent = plan.unplanned.filter((f) => f.due === null); // today or never: no day count is promised for it
  const todayFull = urgent.length > 0 && days.includes(isoDay(now)) && !free(chosen).some((f) => f.day === isoDay(now));
  const arrange = useMutation({
    ...cookArrangeMutation(),
    onSuccess: (d) => {
      void queryClient.invalidateQueries();
      if (!d.empty) onDone();
    },
  });
  const done = arrange.data;
  return (
    <>
      <div className="flex flex-col gap-2">
        {SLOTS.map((slot) => {
          const n = free([slot]).length;
          const on = chosen.includes(slot);
          return (
            <label key={slot} className={`flex min-h-12 cursor-pointer items-center gap-3 px-3 ${TILE} has-disabled:cursor-not-allowed has-disabled:opacity-60`}>
              <input
                type="checkbox"
                checked={on && n > 0}
                disabled={!n || arrange.isPending}
                onChange={() => setChosen(on ? chosen.filter((s) => s !== slot) : [...chosen, slot])}
                className="size-5 cursor-pointer accent-ink"
              />
              <span className="flex-1 text-[14px] font-medium">{t(`slot.${slot}`)}</span>
              <span className="text-[12px] tabular-nums text-body">{t("freeMeals", { count: n })}</span>
            </label>
          );
        })}
      </div>
      <div className="flex items-center justify-between gap-2">
        <span className="text-[13px]">{t("people")}</span>
        <Stepper label={t("people")} text={String(servings)} less={servings > 1} more={servings < 12} onStep={(by) => setPeople(servings + by)} />
      </div>
      <p className="text-[13px] leading-5 text-body">{t("arrangeNote")}</p>
      {todayFull ? <p className="rounded-2xl bg-semi/10 p-3 text-[13px] leading-5 text-semi-ink">{t("todayFull", { names: urgent.map((f) => f.name).join(", ") })}</p> : null}
      {done?.empty ? (
        <p role="status" className={`p-3 text-[13px] leading-5 text-body ${TILE}`}>
          {t("stillFree", { count: done.empty })} {done.ai === "failed" ? t("aiFailed") : done.ai === "unavailable" ? t("aiOff") : ""}
        </p>
      ) : null}
      <button
        type="button"
        disabled={!count || arrange.isPending}
        onClick={() => arrange.mutate({ body: { start: days[0], end: days[6], slots: chosen, servings } })}
        className={`${BTN} ${DARK}`}
      >
        {arrange.isPending ? <RefreshCw size={16} strokeWidth={1.5} aria-hidden className="animate-spin" /> : <ChefHat size={16} strokeWidth={1.5} aria-hidden />}
        <span role="status">{arrange.isPending ? t("arranging") : count ? t("arrangeDo", { count }) : t("nothingFree")}</span>
      </button>
    </>
  );
}

/** A planned meal: what it takes from the kitchen, how to cook it, and what can be done with it. */
function MealDetail({ meal, onDone }: { meal: PlannedMealRead; onDone: () => void }) {
  const t = useTranslations("week");
  const amount = useAmount();
  const queryClient = useQueryClient();
  const open = useSceneStore((s) => s.setWeekPane);
  const today = isoDay(new Date());
  const live = !meal.cooked && meal.day >= today;
  const cookable = canCook(meal, today);
  const remove = useMutation({ ...cookRemoveMealMutation(), onSuccess: () => (void queryClient.invalidateQueries(), onDone()) });
  const staples = meal.ingredients.filter((i) => i.staple && !i.entry_id);
  return (
    <>
      {isNote(meal) ? <p className={`p-3 text-[13px] leading-5 text-body ${TILE}`}>{t("noteOnly")}</p> : (
        <div className={`flex flex-col gap-2 p-3 ${TILE}`}>
          <ul className="flex flex-col gap-1.5 text-[13px] leading-5">
            {needed(meal.ingredients).map((i, n) => (
              <li key={n} className="flex items-baseline gap-2">
                <span className="min-w-0 flex-1 font-medium">{i.label}</span>
                <span className="shrink-0 tabular-nums text-body">{amount(i.quantity, i.unit)}</span>
                {live || cookable ? (
                  <span className={`w-22 shrink-0 text-right text-[12px] font-medium ${i.use_soon ? "text-semi-ink" : i.entry_id ? "text-fresh-ink" : "text-body"}`}>
                    {i.use_soon ? t("useSoon") : i.entry_id ? t("atHome") : t("buy")}
                  </span>
                ) : null}
              </li>
            ))}
          </ul>
          {staples.length ? <p className="border-t border-ink/6 pt-2 text-[12px] leading-4 text-body">{t("staples", { names: staples.map((i) => i.label).join(", ") })}</p> : null}
        </div>
      )}
      {meal.steps.length ? (
        <ol className="flex list-decimal flex-col gap-1.5 pl-5 text-[13px] leading-5 marker:text-body">
          {meal.steps.map((s, n) => (
            <li key={n}>
              <StepText text={s} />
            </li>
          ))}
        </ol>
      ) : null}
      {cookable ? (
        <button type="button" onClick={() => open({ kind: "cooked", id: meal.id })} className={`${BTN} ${DARK}`}>
          <Check size={16} strokeWidth={1.5} aria-hidden />
          {t("markCooked")}
        </button>
      ) : null}
      {live ? (
        <>
          <div className="grid grid-cols-2 gap-2">
            <button type="button" onClick={() => open({ kind: "add", day: meal.day, slot: meal.slot })} className={`${BTN} ${LIGHT}`}>{t("swap")}</button>
            <button type="button" onClick={() => open({ kind: "move", id: meal.id })} className={`${BTN} ${LIGHT}`}>{t("move")}</button>
          </div>
          <button type="button" disabled={remove.isPending} onClick={() => remove.mutate({ path: { meal_id: meal.id } })} className={`${BTN} bg-rotten/10 text-rotten-ink hover:bg-rotten/15`}>
            <Trash2 size={16} strokeWidth={1.5} aria-hidden />
            {t("remove")}
          </button>
        </>
      ) : null}
    </>
  );
}

/** The meals still to come among `days`, to pick one. `current`: the meal being moved, which swaps places with the one
 * picked; without it the dish there is replaced. */
function SlotPicker({ meals, days, current, busy, onPick }: { meals: PlannedMealRead[]; days: string[]; current?: string; busy: boolean; onPick: (day: string, slot: Slot) => void }) {
  const t = useTranslations("week");
  const format = useFormatter();
  const now = new Date();
  const Taken = current ? ArrowLeftRight : RefreshCw;
  return (
    <ul className="flex flex-col gap-2">
      {days.filter((day) => day >= isoDay(now)).map((day) => (
        <li key={day} className={`flex flex-col gap-2 p-3 ${TILE}`}>
          <span className="text-[12px] font-medium leading-4 text-body">{format.dateTime(dayDate(day), { weekday: "long", day: "numeric", month: "numeric" })}</span>
          <span className="grid grid-cols-3 gap-1.5">
            {SLOTS.map((slot) => {
              const there = mealAt(meals, day, slot);
              const here = !!there && there.id === current;
              return (
                <button
                  key={slot}
                  type="button"
                  disabled={here || !!there?.cooked || !isOpen(day, slot, now) || busy}
                  onClick={() => onPick(day, slot)}
                  className={`flex min-h-11 min-w-0 cursor-pointer flex-col items-center justify-center rounded-xl px-1.5 py-1 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97] disabled:cursor-not-allowed ${here ? "bg-ink text-white" : "bg-pill hover:bg-ink/10 disabled:opacity-40"}`}
                >
                  {t(`slot.${slot}`)}
                  {there && !here ? (
                    <span className="flex w-full items-center justify-center gap-1 text-[12px] font-normal leading-4">
                      <Taken size={12} strokeWidth={1.5} role="img" aria-label={t(current ? "swapWith" : "replaces")} className="shrink-0" />
                      <span className="truncate">{there.name}</span>
                    </span>
                  ) : null}
                </button>
              );
            })}
          </span>
        </li>
      ))}
    </ul>
  );
}

/** Another day or meal of the week shown (dragging a card does the same on a desktop); a meal there swaps places. */
function MoveMeal({ meal, meals, days, onDone }: { meal: PlannedMealRead; meals: PlannedMealRead[]; days: string[]; onDone: () => void }) {
  const queryClient = useQueryClient();
  const move = useMutation({ ...cookMoveMealMutation(), onSuccess: () => (void queryClient.invalidateQueries(), onDone()) });
  return <SlotPicker meals={meals} days={days} current={meal.id} busy={move.isPending} onPick={(day, slot) => move.mutate({ path: { meal_id: meal.id }, body: { day, slot } })} />;
}

/** A dish of the Cook tab onto a meal of the next seven days (2026-12-13). */
export function PlaceDish({ dish, servings, at, onClose, onPlaced }: { dish: CookDishRead; servings: number; at: DOMRect | null; onClose: () => void; onPlaced: (day: string, slot: Slot) => void }) {
  const t = useTranslations("week");
  const queryClient = useQueryClient();
  const plan = useQuery(planAhead());
  const today = isoDay(new Date());
  const { put, ask } = usePutMeal((day, slot) => (void queryClient.invalidateQueries(), onPlaced(day, slot), onClose()));
  return (
    <Pane title={t("placeTitle")} lead={t("placeLead")} at={at} onClose={onClose}>
      {ask}
      {plan.data ? (
        <SlotPicker
          meals={plan.data.meals}
          days={Array.from({ length: 7 }, (_, n) => shiftDay(today, n))}
          busy={put.isPending}
          onPick={(day, slot) => put.mutate({ path: { day, slot }, body: { idea_id: dish.id, servings } })}
        />
      ) : plan.isError ? <p role="alert" className={`p-3 text-[13px] leading-5 text-rotten-ink ${TILE}`}>{t("failed")}</p> : <RowsSkeleton rows={4} />}
    </Pane>
  );
}

/** Cooked: what really left the kitchen, and whether this person's portion goes to their Meals. */
function MealCooked({ meal, onDone }: { meal: PlannedMealRead; onDone: () => void }) {
  const t = useTranslations("week");
  const amount = useAmount();
  const queryClient = useQueryClient();
  const items = useFoodStore((s) => s.items);
  const home = meal.ingredients.filter((i): i is CookIngredientRead & { entry_id: string } => i.entry_id !== null && !i.staple);
  const [taken, setTaken] = useState(() => home.map((i) => i.take ?? 0)); // units that do not convert: the user says
  const [log, setLog] = useState(true);
  const [portions, setPortions] = useState(1);
  const save = useMutation({ ...cookMealCookedMutation(), onSuccess: () => (void queryClient.invalidateQueries(), onDone()) });
  const round = (n: number) => Math.round(n * 100) / 100;
  return (
    <>
      {home.length ? (
        <section className={`flex flex-col gap-2 p-3 ${TILE}`}>
          <h4 className="text-[12px] font-medium leading-4 text-body">{t("takeOut")}</h4>
          {home.map((i, n) => {
            const have = items.find((x) => x.id === i.entry_id)?.quantity ?? i.quantity_left ?? 0;
            const step = stepOf(i.entry_unit);
            return (
              <div key={n} className="flex items-center gap-2">
                <span className="min-w-0 flex-1">
                  <span className="block text-[14px] font-medium leading-5">{i.label}</span>
                  <span className="block text-[12px] leading-4 text-body">{t("left", { amount: amount(have, i.entry_unit) })}</span>
                </span>
                <Stepper
                  label={i.label}
                  text={amount(taken[n], i.entry_unit)}
                  less={taken[n] > 0}
                  more={taken[n] < have}
                  onStep={(by) => setTaken((all) => all.map((q, k) => (k === n ? round(Math.min(have, Math.max(0, q + by * step))) : q)))}
                />
              </div>
            );
          })}
        </section>
      ) : null}
      <section className={`flex flex-col gap-2 p-3 ${TILE}`}>
        <label className="flex min-h-11 cursor-pointer items-center gap-3">
          <span className="min-w-0 flex-1">
            <span className="block text-[14px] font-medium leading-5">{t("logMine")}</span>
            <span className="block text-[12px] leading-4 text-body">{t("logNote")}</span>
          </span>
          <input type="checkbox" checked={log} onChange={(e) => setLog(e.target.checked)} className="size-5 cursor-pointer accent-ink" />
        </label>
        {log ? (
          <div className="flex items-center justify-between gap-2">
            <span className="text-[13px]">{t("portions")}</span>
            <Stepper label={t("portions")} text={String(portions)} less={portions > 0.5} more={portions < 5} onStep={(by) => setPortions(portions + by * 0.5)} />
          </div>
        ) : null}
      </section>
      <button
        type="button"
        disabled={save.isPending}
        onClick={() =>
          save.mutate({
            path: { meal_id: meal.id },
            body: { uses: home.flatMap((i, n) => (taken[n] > 0 ? [{ entry_id: i.entry_id, quantity: taken[n] }] : [])), portions: log ? portions : null },
          })
        }
        className={`${BTN} ${DARK}`}
      >
        <Check size={16} strokeWidth={1.5} aria-hidden />
        {t("save")}
      </button>
    </>
  );
}

/** Whatever is open over the week menu (`weekPane` in the scene store). `at`: the box of what was pressed. */
export function WeekPanes({ plan, days, at }: { plan: PlanRead; days: string[]; at: DOMRect | null }) {
  const t = useTranslations("week");
  const c = useTranslations("cook");
  const format = useFormatter();
  const when = useWhen();
  const pane = useSceneStore((s) => s.weekPane);
  const open = useSceneStore((s) => s.setWeekPane);
  const items = useFoodStore((s) => s.items);
  if (!pane) return null;
  const close = () => open(null);
  const day = (d: string) => format.dateTime(dayDate(d), { weekday: "long", day: "numeric", month: "long" });

  if (pane.kind === "arrange")
    return (
      <Pane title={t("arrangeTitle")} lead={t("arrangeLead", { day: day(days[6]) })} at={at} onClose={close}>
        <Arrange plan={plan} days={days} onDone={close} />
      </Pane>
    );
  if (pane.kind === "food" || pane.kind === "add") {
    const food = pane.kind === "food" ? items.find((i) => i.id === pane.id) : undefined;
    // Food to use soon: today only, no day is promised for it (rule 1). Food without a date: any day of the week
    const to = pane.kind === "add" ? pane : food ? mealForFood(plan.meals, days, food.freshness === "Semi-Fresh" ? null : (food.bestBefore ?? days[6]), new Date()) : null;
    if (!to)
      return (
        <Pane title={food?.name ?? t("addTitle")} at={at} onClose={close}>
          <p className={`p-3 text-[13px] leading-5 text-body ${TILE}`}>{t("noMealLeft")}</p>
        </Pane>
      );
    const there = mealAt(plan.meals, to.day, to.slot);
    return (
      <Pane title={there ? t("swapTitle") : t("addTitle")} lead={there ? `${when(to.day, to.slot)} · ${t("instead", { name: there.name })}` : when(to.day, to.slot)} at={at} onClose={close}>
        <AddMeal key={`${to.day}${to.slot}`} day={to.day} slot={to.slot} food={food ?? null} loose={plan.unplanned} onDone={close} />
      </Pane>
    );
  }
  const meal = plan.meals.find((m) => m.id === pane.id);
  if (!meal) return null; // somebody else took it off the menu
  const lead = [when(meal.day, meal.slot), ...(isNote(meal) ? [] : [...(meal.minutes ? [c("minutes", { minutes: meal.minutes })] : []), c("forPeople", { count: meal.servings })])].join(" · ");
  if (pane.kind === "cooked")
    return (
      <Pane title={t("cookedTitle")} lead={`${meal.name} · ${when(meal.day, meal.slot)}`} at={at} onClose={close}>
        <MealCooked key={meal.id} meal={meal} onDone={close} />
      </Pane>
    );
  return (
    <Pane title={pane.kind === "move" ? t("moveTitle", { name: meal.name }) : meal.name} lead={lead} at={at} onClose={close}>
      {pane.kind === "move" ? <MoveMeal meal={meal} meals={plan.meals} days={days} onDone={close} /> : <MealDetail meal={meal} onDone={close} />}
    </Pane>
  );
}

/** "Everything at home", "2 to buy", "Cooked", "Not confirmed" (yesterday's, still to say), "Note": the line at the foot of a meal's card. */
export const statusOf = (m: PlannedMealRead, today: string): { key: "cooked" | "note" | "notCooked" | "unmarked" | "allHome" | "toBuy"; count: number; good: boolean } => {
  const count = missing(m.ingredients).length;
  if (m.cooked) return { key: "cooked", count, good: true };
  if (isNote(m)) return { key: "note", count, good: false };
  if (m.day < today) return { key: canCook(m, today) ? "unmarked" : "notCooked", count, good: false };
  return count ? { key: "toBuy", count, good: false } : { key: "allHome", count, good: true };
};
