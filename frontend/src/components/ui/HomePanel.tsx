"use client";

import { createElement, useState, type MouseEvent, type ReactNode } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, Camera, Check, ChefHat, ChevronRight, PenLine, Refrigerator, ScanLine, Trash2, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { create } from "zustand";
import { inventoryDiscardEntry, shoppingAddItem, type CookDishRead } from "@/lib/api/generated";
import { cookListCookIdeasOptions, cookRemoveMealMutation, usersReadMeOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { leave } from "@/lib/motion";
import { quietly } from "@/lib/notices";
import { canCook, isNote, mealsByFood, planAhead, SLOTS } from "@/lib/plan";
import { toast } from "@/lib/toast";
import { useIsSmall } from "@/lib/useIsMobile";
import { foodIcon, useShelfLife } from "@/components/ui/FridgeInventory";
import { daysUntil, showsDays, useFoodStore, type FoodItem } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";
import { InstallCard } from "@/components/ui/InstallApp";
import { isoDay, shiftDay } from "@/components/ui/MealLog";
import { useWhen, WeekPanes } from "@/components/ui/WeekPanes";
import { HealthCard } from "@/components/fridge/HealthCard";
import { ConsumptionChart } from "@/components/ui/OverviewBento";

// Foods the classifier or the user can judge (Phase 1, CLAUDE.md §1b): an unchecked one of these asks for a check.
// Dry goods stay unchecked on purpose and never show up as a task
const FRESH_GROUPS = new Set(["Vegetables", "Fruit", "Meat", "Seafood"]);
const MAX_TASKS = 2;
const toCheck = (i: FoodItem) => i.freshness === "Unchecked" && FRESH_GROUPS.has(i.category);

export const PRIMARY =
  "flex h-12 w-full cursor-pointer items-center justify-center gap-2 rounded-full bg-ink text-[15px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.98]";
const ACT = "h-10 shrink-0 cursor-pointer rounded-full border px-4 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97] disabled:opacity-50";
const ACT_KIND = {
  danger: `${ACT} border-rotten/40 bg-white text-rotten-ink hover:bg-rotten/8`,
  primary: `${ACT} border-transparent bg-ink text-white hover:bg-ink/85`,
  neutral: `${ACT} border-ink/12 bg-white hover:bg-pill`,
};

type Task = { item: FoodItem; detail: string; tone: string; act: "check" | "used" };

/** What only the user can settle, most urgent first: food near or past its date, checked or not, as the bell reminds
 * (2026-12-12: milk past its date was missing here), then fresh-food groups nobody has checked. Use-soon and spoiled food have their own cards above (user decision 2026-12-08). Advice and order are
 * fixed rules (CLAUDE.md rule 1), never the LLM. */
function useTasks(): Task[] {
  const t = useTranslations("home");
  const shelfLife = useShelfLife();
  const items = useFoodStore((s) => s.items);
  const dated = items
    .filter((i) => showsDays(i.freshness) && i.bestBefore && daysUntil(i.bestBefore) <= 2)
    .sort((a, b) => a.bestBefore!.localeCompare(b.bestBefore!))
    .map((item): Task => {
      const { text, tone } = shelfLife(item);
      const look = daysUntil(item.bestBefore!) < 0 || toCheck(item);
      return { item, detail: item.freshness === "Fresh" ? t("task.date", { when: text }) : text, tone, act: look ? "check" : "used" };
    });
  const unchecked = items
    .filter((i) => toCheck(i) && !dated.some((d) => d.item === i))
    .map((item): Task => ({ item, detail: t("task.Unchecked"), tone: "text-body", act: "check" }));
  return [...dated, ...unchecked].slice(0, MAX_TASKS);
}

function Greeting() {
  const t = useTranslations("home");
  const me = useQuery(usersReadMeOptions());
  const hour = new Date().getHours();
  const part = hour < 12 ? "morning" : hour < 18 ? "afternoon" : "evening";
  return (
    <div>
      <h2 className="text-[22px] font-semibold leading-7">{t("hello", { part, name: me.data?.full_name?.trim() || "none" })}</h2>
      <p className="mt-1 text-[14px] font-medium leading-5 text-body">{t("lead")}</p>
    </div>
  );
}

function TaskRow({ task }: { task: Task }) {
  const t = useTranslations("home");
  const consumeFood = useFoodStore((s) => s.consumeFood);
  const busy = useFoodStore((s) => s.busy);
  const setTab = useSceneStore((s) => s.setTab);
  const inspect = useSceneStore((s) => s.inspect);
  const { item, act } = task;
  const run = (e: MouseEvent<HTMLButtonElement>) => {
    const row = e.currentTarget.closest("li");
    if (act === "used") void leave(row, () => consumeFood(item.id)).catch(() => {});
    else {
      inspect(item.id); // the fridge tab opens with this food in the inspector, where its state is set
      setTab("inventory");
    }
  };
  return (
    <li className="flex items-center gap-3 rounded-2xl bg-tile p-2 pl-3">
      <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-white">
        {createElement(foodIcon(item), { size: 18, strokeWidth: 1.5, "aria-hidden": true })}
      </span>
      <span className="min-w-0 flex-1">
        <span className="block truncate text-[15px] font-medium leading-5">{item.name}</span>
        <span className={`block truncate text-[13px] font-medium leading-4 ${task.tone}`}>{task.detail}</span>
      </span>
      <button type="button" disabled={busy && act === "used"} onClick={run} className={ACT_KIND[act === "used" ? "primary" : "neutral"]}>
        {t(`act.${act}`)}
      </button>
    </li>
  );
}

/** Something the app offers to do in one tap (user decision 2026-12-08: at most two cards, above the checks). */
function ActionCard({ Icon, title, detail, tone, children }: { Icon: LucideIcon; title: string; detail: string; tone: string; children: ReactNode }) {
  return (
    <li className="flex flex-col gap-2.5 rounded-2xl bg-tile p-3">
      <div className="flex items-center gap-3">
        <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-white">
          <Icon size={18} strokeWidth={1.5} aria-hidden />
        </span>
        <div className="min-w-0 flex-1">
          <p className="truncate text-[15px] font-medium leading-5">{title}</p>
          <p className={`truncate text-[13px] font-medium leading-4 ${tone}`}>{detail}</p>
        </div>
      </div>
      {children}
    </li>
  );
}

/** The week menu on Home (user decision 2026-12-13): today's meals, each marked as cooked from here, and first the
 * question about yesterday's dish nobody marked, so its food still leaves the kitchen. Nothing planned: nothing shown. */
function TodayMeals() {
  const t = useTranslations("home.meals");
  const w = useTranslations("week");
  const when = useWhen();
  const queryClient = useQueryClient();
  const openWeek = useSceneStore((s) => s.openWeek);
  const setPane = useSceneStore((s) => s.setWeekPane);
  const [at, setAt] = useState<DOMRect | null>(null);
  const plan = useQuery(planAhead());
  const remove = useMutation({ ...cookRemoveMealMutation(), onSuccess: () => queryClient.invalidateQueries() });
  const today = isoDay(new Date());
  const meals = plan.data?.meals ?? [];
  const now = meals.filter((m) => m.day === today).toSorted((a, b) => SLOTS.indexOf(a.slot) - SLOTS.indexOf(b.slot));
  const late = meals.find((m) => m.day < today && canCook(m, today)); // one question at a time
  if (!plan.data || (!now.length && !late)) return null;
  const open = (e: MouseEvent<HTMLElement>, kind: "meal" | "cooked", id: string) => {
    setAt(e.currentTarget.getBoundingClientRect());
    setPane({ kind, id });
  };
  return (
    <section aria-label={t("title")} className="flex flex-col gap-2">
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-[15px] font-semibold leading-5">{t("title")}</h3>
        <button type="button" onClick={() => openWeek()} className="flex min-h-6 cursor-pointer items-center gap-0.5 text-[13px] font-medium text-body hover:text-ink">
          {t("open")}
          <ChevronRight size={15} strokeWidth={1.5} aria-hidden />
        </button>
      </div>
      <ul className="flex flex-col gap-1.5">
        {late ? (
          <ActionCard Icon={ChefHat} title={late.name} detail={t("ask", { when: when(late.day, late.slot) })} tone="text-body">
            <div className="grid grid-cols-2 gap-2">
              <button type="button" disabled={remove.isPending} onClick={() => remove.mutate({ path: { meal_id: late.id } })} className={ACT_KIND.neutral}>
                {w("notCooked")}
              </button>
              <button type="button" onClick={(e) => open(e, "cooked", late.id)} className={ACT_KIND.primary}>
                {w("markCooked")}
              </button>
            </div>
          </ActionCard>
        ) : null}
        {now.map((m) => (
          <li key={m.id} className="flex items-center gap-3 rounded-2xl bg-tile p-2 pl-3">
            <button type="button" onClick={(e) => open(e, "meal", m.id)} className="flex min-h-11 min-w-0 flex-1 cursor-pointer items-center gap-3 text-left">
              <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-white">
                {createElement(isNote(m) ? PenLine : ChefHat, { size: 18, strokeWidth: 1.5, "aria-hidden": true })}
              </span>
              <span className="min-w-0 flex-1">
                <span className="block truncate text-[15px] font-medium leading-5">{m.name}</span>
                <span className="block truncate text-[13px] font-medium leading-4 text-body">{when(m.day, m.slot)}</span>
              </span>
            </button>
            {m.cooked ? (
              <span className="flex shrink-0 items-center gap-1.5 px-2 text-[13px] font-medium text-fresh-ink">
                <Check size={15} strokeWidth={1.5} aria-hidden />
                {w("cooked")}
              </span>
            ) : canCook(m, today) ? (
              <button type="button" onClick={(e) => open(e, "cooked", m.id)} className={ACT_KIND.primary}>
                {w("markCooked")}
              </button>
            ) : null}
          </li>
        ))}
      </ul>
      <WeekPanes plan={plan.data} days={Array.from({ length: 7 }, (_, n) => shiftDay(today, n))} at={at} />
    </section>
  );
}

/** Use-soon food: the dish among the user's Cook ideas that takes the most of it, one tap from the stove (the Cook
 * tab opens on it and the burner lights). The ideas never hold spoiled food; the words here are fixed. */
function RescueCard({ soon }: { soon: FoodItem[] }) {
  const t = useTranslations("home");
  const setTab = useSceneStore((s) => s.setTab);
  const openDish = useSceneStore((s) => s.openDish);
  const ideas = useQuery(cookListCookIdeasOptions());
  // Only the food this card is about: what a planned meal uses is spoken for
  const usesSoon = (d: CookDishRead) => d.ingredients.filter((i) => soon.some((s) => s.id === i.entry_id)).length;
  const best = [...(ideas.data?.dishes ?? [])].sort((a, b) => usesSoon(b) - usesSoon(a))[0];
  const dish = best && usesSoon(best) ? best : null; // none yet: the button asks the Cook tab for ideas
  return (
    <ActionCard
      Icon={ChefHat}
      title={dish?.name ?? t("rescue.title", { count: soon.length })}
      detail={dish ? t("rescue.dish", { count: usesSoon(dish) }) : [...new Set(soon.map((i) => i.name))].join(", ")}
      tone="text-semi-ink"
    >
      <button
        type="button"
        onClick={() => {
          openDish(dish?.id ?? null);
          setTab("recipes");
        }}
        className={`${ACT_KIND.primary} w-full`}
      >
        {t(dish ? "rescue.cook" : "act.ideas")}
      </button>
    </ActionCard>
  );
}

// Whether a clear-out is waiting out its Undo note or being sent: outside the card, which a tab change unmounts
const useClearing = create(() => ({ on: false }));

/** Spoiled food: one button throws all of it away (each recorded as waste, UC9) and puts the names on the shopping
 * list. Nothing is sent while the note shows (5 s): its Undo calls it off (user decision 2026-12-08). */
function ClearCard({ spoiled }: { spoiled: FoodItem[] }) {
  const t = useTranslations("home");
  const queryClient = useQueryClient();
  const clearing = useClearing((s) => s.on);
  if (clearing) return null;
  const clear = () => {
    useClearing.setState({ on: true });
    toast({
      tone: "ok",
      key: "toast.cleared",
      values: { count: spoiled.length },
      action: { key: "undo", run: () => useClearing.setState({ on: false }) },
      onGone: () =>
        void quietly(async () => {
          for (const i of spoiled) {
            // keepalive: the request outlives the page when this runs as the user leaves
            const gone = await inventoryDiscardEntry({ path: { entry_id: i.id }, body: { quantity_used: i.quantity ?? 1 }, keepalive: true });
            if (!gone.error) await shoppingAddItem({ body: { name: i.name, unit: i.unit, source: "discarded" }, keepalive: true });
          }
        }).finally(async () => {
          await queryClient.invalidateQueries();
          useClearing.setState({ on: false });
        }),
    });
  };
  return (
    <ActionCard Icon={Trash2} title={t("clear.title", { count: spoiled.length })} detail={spoiled.map((i) => i.name).join(", ")} tone="text-rotten-ink">
      <button type="button" onClick={clear} className={`${ACT_KIND.danger} w-full`}>
        {t("clear.act")}
      </button>
    </ActionCard>
  );
}

function Actions() {
  const t = useTranslations("home");
  const setTab = useSceneStore((s) => s.setTab);
  return (
    <div className="flex flex-col items-center gap-2.5">
      <button type="button" data-tour="scan-cta" onClick={() => setTab("scanner")} className={PRIMARY}>
        <ScanLine size={18} strokeWidth={1.5} aria-hidden />
        {t("scan")}
      </button>
      {/* The scanner tab also takes foods typed by hand (its "add by hand" row) */}
      <button type="button" onClick={() => setTab("scanner")} className="min-h-6 cursor-pointer text-[14px] font-medium text-body underline-offset-4 hover:text-ink hover:underline">
        {t("byHand")}
      </button>
    </div>
  );
}

const STEPS: { n: 1 | 2 | 3; Icon: LucideIcon }[] = [
  { n: 1, Icon: Camera },
  { n: 2, Icon: Check },
  { n: 3, Icon: Bell },
];

/** Nothing stored yet: how to begin, in three steps, and the scan button. */
function EmptyKitchen({ install }: { install: boolean }) {
  const t = useTranslations("home");
  const setTab = useSceneStore((s) => s.setTab);
  return (
    <div className="flex flex-col gap-5">
      <span aria-hidden className="flex size-16 items-center justify-center rounded-3xl bg-lime">
        <Refrigerator size={30} strokeWidth={1.5} />
      </span>
      <div>
        <h2 className="text-[22px] font-semibold leading-7">{t("empty.title")}</h2>
        <p className="mt-1 text-[14px] font-medium leading-5 text-body">{t("empty.lead")}</p>
      </div>
      <ol className="flex flex-col gap-2">
        {STEPS.map(({ n, Icon }) => (
          <li key={n} className="flex items-center gap-3 rounded-2xl bg-tile p-3">
            <span aria-hidden className="flex size-9 shrink-0 items-center justify-center rounded-full bg-white">
              <Icon size={17} strokeWidth={1.5} />
            </span>
            <span className="min-w-0">
              <span className="block text-[15px] font-semibold leading-5">
                {n}. {t(`empty.s${n}`)}
              </span>
              <span className="block text-[13px] font-medium leading-4 text-body">{t(`empty.d${n}`)}</span>
            </span>
          </li>
        ))}
      </ol>
      <div className="flex flex-col items-center gap-2.5">
        <button type="button" data-tour="scan-cta" onClick={() => setTab("scanner")} className={PRIMARY}>
          <ScanLine size={18} strokeWidth={1.5} aria-hidden />
          {t("empty.cta")}
        </button>
        <button type="button" onClick={() => setTab("scanner")} className="min-h-6 cursor-pointer text-[14px] font-medium text-body underline-offset-4 hover:text-ink hover:underline">
          {t("byHand")}
        </button>
      </div>
      {install ? <InstallCard /> : null}
    </div>
  );
}

/** Home (v6 "simple HUD", 2026-12-05): one panel, read top to bottom: a greeting, the fridge health card (user request 2026-12-05: kept from the old Home), what to
 * do today (2026-12-13: today's meals of the week menu first; 2026-12-08: a "cook now" card for use-soon food, a "clear out" card for spoiled food, then the foods only
 * the user can check), and the scan button. An empty kitchen shows how to begin instead. */
export function HomePanel() {
  const t = useTranslations("home");
  const items = useFoodStore((s) => s.items);
  const loading = useFoodStore((s) => s.isLoading);
  const error = useFoodStore((s) => s.error);
  const setTab = useSceneStore((s) => s.setTab);
  const tasks = useTasks();
  const small = useIsSmall();
  const plan = useQuery(planAhead());
  const planned = mealsByFood(plan.data?.meals ?? [], isoDay(new Date()));
  // Food a meal of today already uses needs no other dish; the card waits for the menu, so it never flashes
  const soon = plan.isPending ? [] : items.filter((i) => i.freshness === "Semi-Fresh" && !planned.has(i.id));
  const spoiled = items.filter((i) => i.freshness === "Rotten");
  if (!loading && !error && items.length === 0) return <EmptyKitchen install={small} />;
  return (
    <div className="flex flex-col gap-5">
      <Greeting />
      <HealthCard items={items.filter((i) => i.location !== "Pantry")} />
      {small ? <InstallCard /> : null}
      {/* Used vs thrown away (also in Settings › Reports). Desktop: the shell floats it at the bottom left (2026-12-08) */}
      {small ? <ConsumptionChart /> : null}
      <TodayMeals />
      <section aria-label={t("today")} className="flex flex-col gap-2">
        <div className="flex items-center justify-between gap-3">
          <h3 className="text-[15px] font-semibold leading-5">{t("today")}</h3>
          <button type="button" onClick={() => setTab("inventory")} className="flex min-h-6 cursor-pointer items-center gap-0.5 text-[13px] font-medium text-body hover:text-ink">
            {t("seeFridge")}
            <ChevronRight size={15} strokeWidth={1.5} aria-hidden />
          </button>
        </div>
        {soon.length || spoiled.length || tasks.length ? (
          <ul className="flex flex-col gap-1.5">
            {soon.length ? <RescueCard soon={soon} /> : null}
            {spoiled.length ? <ClearCard spoiled={spoiled} /> : null}
            {tasks.map((task) => (
              <TaskRow key={task.item.id} task={task} />
            ))}
          </ul>
        ) : (
          <p className="rounded-2xl bg-tile px-4 py-5 text-center text-[13px] font-medium leading-5 text-body">{loading ? "…" : t("allClear")}</p>
        )}
      </section>
      <Actions />
    </div>
  );
}
