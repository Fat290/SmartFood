"use client";

import { RowsSkeleton } from "@/components/ui/Skeleton";
import { useDeferredValue, useEffect, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CalendarCheck, Camera, Check, ChevronLeft, ChevronRight, PenLine, Plus, Search, Trash2, UtensilsCrossed, X } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import {
  mealsAnalyzeMealMutation,
  mealsCreateMealMutation,
  mealsDeleteMealMutation,
  mealsMealDayOptions,
  mealsMealSummaryOptions,
  mealsSearchFoodsOptions,
  mealsUploadMealPhotoMutation,
  usersReadKitchenProfileOptions,
  usersUpdateKitchenProfileMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { FoodRead, MealRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { preparePhoto } from "@/lib/image";
import { gsap, leave, motionDuration, POP, popIn, useGSAP, useListMotion } from "@/lib/motion";
import { useSwipe } from "@/lib/useSwipe";
import { Count } from "@/components/ui/Count";
import { KitchenMeals } from "@/components/ui/KitchenMeals";
import { useSceneStore } from "@/store/useSceneStore";

/** One ingredient of the dish being logged. The figures are USDA FoodData Central per 100 g times these grams. */
type Part = { id: string; label: string; grams: number; food: FoodRead | null; searching?: boolean };
type Nutrients = Record<string, unknown[]>;
type Slot = NonNullable<MealRead["meal_type"]>;

const SLOTS: Slot[] = ["breakfast", "lunch", "dinner", "snack"];
const MACROS = ["protein", "fat", "carbohydrate", "fiber"] as const;
const MAX_GRAMS = 3000;
const amount = (n: Nutrients | undefined, key: string) => Number(n?.[key]?.[0] ?? 0);
export const isoDay = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
export const shiftDay = (day: string, by: number) => {
  const d = new Date(`${day}T00:00`);
  d.setDate(d.getDate() + by);
  return isoDay(d);
};
const newId = () => Math.random().toString(36).slice(2);
/** The meal of the day at a local time (user decision 2026-12-05): before 10 breakfast, 10-15 lunch, 17-22 dinner,
 * any other hour a snack. Also files meals logged before meal types existed. */
const slotAt = (d: Date): Slot => {
  const h = d.getHours();
  return h < 10 ? "breakfast" : h < 15 ? "lunch" : h >= 17 && h < 22 ? "dinner" : "snack";
};
const slotOf = (m: MealRead) => m.meal_type ?? slotAt(new Date(m.created_at));

/** Shown figures of a part, scaled from the USDA row exactly as the backend does when it saves (domain/meals.py). */
function scaled(p: Part): Nutrients {
  if (!p.food) return {};
  return Object.fromEntries(Object.entries(p.food.per_100g).map(([k, v]) => [k, [Math.round(((Number(v[0]) * p.grams) / 100) * 10) / 10, v[1]]]));
}
function sum(all: Nutrients[]): Nutrients {
  const out: Nutrients = {};
  for (const n of all) for (const [k, v] of Object.entries(n)) out[k] = [Math.round((amount(out, k) + Number(v[0])) * 10) / 10, v[1]];
  return out;
}

/** Meals tab, one day (redesign 2026-12-05): the week strip, kcal ring and macros of the day; photograph or type a
 * dish, correct what the model saw, file it under breakfast / lunch / dinner / snack; the day's meals by meal. The
 * photo is uploaded once the meal is saved (a cancelled draft keeps nothing). Meals are logged for today only (user
 * decision 2026-12-11): a past day is for looking back, its one button leads back to today. */
export function MealLog({ day, onDay }: { day: string; onDay: (day: string) => void }) {
  const t = useTranslations("meals");
  const format = useFormatter();
  const queryClient = useQueryClient();
  const today = isoDay(new Date());
  // A dish just cooked in the Cook tab arrives as an open draft (its one-portion USDA match and the photo taken)
  const [arrived] = useState(() => useSceneStore.getState().mealDraft);
  useEffect(() => void (arrived && useSceneStore.getState().setMealDraft(null)), [arrived]);
  const [dish, setDish] = useState<string | null>(arrived?.draft.dish ?? null); // null: no draft open
  const [parts, setParts] = useState<Part[]>(() => (arrived?.draft.ingredients ?? []).map((i) => ({ id: newId(), label: i.label, grams: i.grams, food: i.food ?? null })));
  const [slot, setSlot] = useState<Slot>(() => slotAt(new Date()));
  const [photo, setPhoto] = useState<File | null>(arrived?.photo ?? null); // the analysed photo, kept until the meal is saved
  const [shot, setShot] = useState<string | null>(null); // blob URL of the photo being read, shown until the draft opens
  const [pickError, setPickError] = useState<string | null>(null);
  const [photoFailed, setPhotoFailed] = useState(false);

  const log = useQuery(mealsMealDayOptions({ query: { day } }));
  const open = (next: string) => {
    setSlot(slotAt(new Date()));
    setPhotoFailed(false);
    setDish(next);
  };
  const analyze = useMutation({
    ...mealsAnalyzeMealMutation(),
    onSuccess: (d, sent) => {
      setPhoto(sent.body.file as File);
      open(d.dish);
      setParts(d.ingredients.map((i) => ({ id: newId(), label: i.label, grams: i.grams, food: i.food ?? null })));
    },
    onSettled: () => setShot(null),
  });
  useEffect(() => (shot ? () => URL.revokeObjectURL(shot) : undefined), [shot]);
  const upload = useMutation(mealsUploadMealPhotoMutation());
  const close = () => {
    setDish(null);
    setParts([]);
    setPhoto(null);
    analyze.reset();
  };
  const save = useMutation({
    ...mealsCreateMealMutation(),
    onSuccess: async (meal) => {
      const file = photo;
      close();
      if (file) await upload.mutateAsync({ path: { meal_id: meal.id }, body: { file } }).catch(() => setPhotoFailed(true));
      await queryClient.invalidateQueries();
    },
  });
  const remove = useMutation({ ...mealsDeleteMealMutation(), onSuccess: () => queryClient.invalidateQueries() });

  const draft = useRef<HTMLDivElement>(null);
  const logBox = useRef<HTMLElement>(null);
  // The draft pops up part by part when it opens; added or removed parts slide the others into place
  useGSAP(() => void (dish !== null && popIn(".draft-in", { stagger: 0.04 })), { dependencies: [dish !== null], scope: draft });
  useListMotion(draft, parts.map((p) => p.id).join());
  // The photo being read springs in and a light line sweeps down it, as in the scanner (endless: never under reduced motion)
  useGSAP(
    () => {
      if (!shot) return;
      // On a phone the camera button may sit at the bottom edge: bring the photo into view
      logBox.current?.querySelector(".shot")?.scrollIntoView({ block: "center", behavior: motionDuration(1) ? "smooth" : "auto" });
      popIn(".shot");
      if (motionDuration(1)) gsap.fromTo(".shot-sweep", { yPercent: -100 }, { yPercent: 100, duration: 1.8, ease: "power1.inOut", repeat: -1 });
    },
    { dependencies: [shot], scope: logBox, revertOnUpdate: true },
  );
  // Another day: its meals pop in; added or removed meals slide the rest
  useGSAP(() => void (log.isSuccess && popIn(".meal-row", { stagger: 0.04 })), { dependencies: [day, log.isSuccess], scope: logBox });
  useListMotion(logBox, (log.data?.meals ?? []).map((m) => m.id).join());

  const update = (id: string, patch: Partial<Part>) => setParts((ps) => ps.map((p) => (p.id === id ? { ...p, ...patch } : p)));
  const draftTotals = sum(parts.map(scaled));
  const uncounted = parts.filter((p) => !p.food).length;
  const valid = dish !== null && dish.trim() && parts.length > 0 && parts.every((p) => p.label.trim() && p.grams > 0);
  const dayName = day === today ? t("today") : format.dateTime(new Date(`${day}T00:00`), { weekday: "long", day: "numeric", month: "long" });

  async function pick(file: File) {
    setPickError(null);
    analyze.reset();
    setShot(URL.createObjectURL(file)); // at once: shrinking a large photo takes a moment on a phone
    const ready = await preparePhoto(file);
    if (typeof ready === "string") {
      setShot(null);
      setPickError(t(ready === "type" ? "photoType" : "photoSize"));
      return;
    }
    analyze.mutate({ body: { file: ready } });
  }

  return (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-5 @2xl:grid-cols-[minmax(0,5fr)_minmax(0,6fr)]">
      {/* Left: the week, then the day at a glance */}
      <section aria-label={dayName} className="flex flex-col gap-3">
        <WeekStrip day={day} onDay={onDay} target={log.data?.target_kcal ?? null} />
        <DayRing day={dayName} eaten={amount(log.data?.totals, "energy_kcal")} target={log.data?.target_kcal ?? null} />
        <Macros totals={log.data?.totals ?? {}} />
      </section>

      {/* Right: log a dish, then the day's meals by meal */}
      <section ref={logBox} aria-label={t("logTitle")} className="flex flex-col gap-3">
        {day === today ? (
          <div className="grid grid-cols-2 gap-2">
            <label className="flex min-h-12 cursor-pointer items-center justify-center gap-2 rounded-full bg-ink px-4 text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.97] has-disabled:cursor-not-allowed has-disabled:opacity-40 has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-ink">
              <input
                type="file"
                accept="image/jpeg,image/png,image/webp"
                className="sr-only"
                disabled={shot !== null}
                onChange={(e) => {
                  const file = e.target.files?.[0];
                  e.target.value = ""; // the same file can be picked again
                  if (file) pick(file);
                }}
              />
              <Camera size={16} strokeWidth={1.5} aria-hidden />
              {t("photo")}
            </label>
            <button
              type="button"
              disabled={shot !== null}
              onClick={() => {
                setPhoto(null);
                setParts([{ id: newId(), label: "", grams: 100, food: null, searching: true }]);
                open("");
              }}
              className="flex min-h-12 cursor-pointer items-center justify-center gap-2 rounded-full bg-white/70 px-4 text-[14px] font-medium ring-1 ring-inset ring-ink/8 transition-[transform,background-color,opacity] hover:bg-white active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
            >
              <PenLine size={16} strokeWidth={1.5} aria-hidden />
              {t("byHand")}
            </button>
          </div>
        ) : (
          <button
            type="button"
            onClick={() => onDay(today)}
            className="flex min-h-12 cursor-pointer items-center justify-center gap-2 rounded-full bg-ink px-4 text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]"
          >
            <CalendarCheck size={16} strokeWidth={1.5} aria-hidden />
            {t("logToday")}
          </button>
        )}
        {shot ? (
          <div className="shot relative aspect-4/3 shrink-0 overflow-hidden rounded-2xl bg-tile">
            {/* eslint-disable-next-line @next/next/no-img-element -- a local blob, nothing to optimise */}
            <img src={shot} alt={t("yourPhoto")} className="absolute inset-0 size-full object-cover" />
            <span aria-hidden className="shot-sweep pointer-events-none absolute inset-0 bg-[linear-gradient(to_bottom,transparent_70%,rgb(255_255_255/0.35)_97%,white_100%)]" />
            <span role="status" className="absolute bottom-3 left-1/2 flex -translate-x-1/2 items-center gap-2 rounded-full bg-ink/80 px-3 py-1.5 text-[12px] leading-4 whitespace-nowrap text-white">
              <span aria-hidden className="size-1.5 animate-pulse rounded-full bg-fresh" />
              {t("reading")}
            </span>
          </div>
        ) : null}
        {pickError || analyze.error ? (
          <p role="alert" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-rotten-ink">
            {pickError ?? (analyze.error && "detail" in analyze.error ? errorText(analyze.error) : t("readFailed"))}
          </p>
        ) : null}
        {photoFailed ? (
          <p role="alert" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-semi-ink">
            {t("photoFailed")}
          </p>
        ) : null}

        {dish !== null ? (
          <div ref={draft} className="card relative flex flex-col gap-2 p-3">
            <label className="draft-in flex flex-col gap-1 text-[12px] font-medium leading-4 text-body">
              {t("dish")}
              <input value={dish} onChange={(e) => setDish(e.target.value)} maxLength={120} placeholder={t("dishPlaceholder")} className="field text-[15px]! font-medium" />
            </label>
            {/* Which meal: guessed from the hour, one tap to change */}
            <div role="radiogroup" aria-label={t("slotPick")} className="draft-in flex flex-wrap gap-1.5">
              {SLOTS.map((s) => (
                <button
                  key={s}
                  type="button"
                  role="radio"
                  aria-checked={slot === s}
                  onClick={() => setSlot(s)}
                  className="h-9 cursor-pointer rounded-full bg-tile px-3.5 text-[13px] font-medium transition-[transform,background-color,color] hover:bg-pill active:scale-[0.97] aria-checked:bg-ink aria-checked:text-white"
                >
                  {t(`slot.${s}`)}
                </button>
              ))}
            </div>
            {analyze.data && !analyze.data.ingredients.length ? <p className="text-[13px] text-body">{t("noFood")}</p> : null}
            <ul className="flex flex-col gap-2">
              {parts.map((p) => (
                <PartRow
                  key={p.id}
                  part={p}
                  onChange={(patch) => update(p.id, patch)}
                  onRemove={(row) => void leave(row, async () => setParts((ps) => ps.filter((x) => x.id !== p.id)))}
                />
              ))}
            </ul>
            <button
              type="button"
              onClick={() => setParts((ps) => [...ps, { id: newId(), label: "", grams: 100, food: null, searching: true }])}
              className="flex min-h-10 cursor-pointer items-center justify-center gap-2 rounded-xl border border-dashed border-ink/15 text-[13px] text-body transition-colors hover:bg-pill"
            >
              <Plus size={16} strokeWidth={1.5} aria-hidden />
              {t("addPart")}
            </button>
            <Totals totals={draftTotals} />
            {uncounted ? <p className="text-[12px] leading-4 text-semi-ink">{t("uncounted", { count: uncounted })}</p> : null}
            <p className="text-[12px] leading-4 text-body">{t("disclaimer")}</p>
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={close}
                className="flex min-h-11 cursor-pointer items-center rounded-full bg-pill px-5 text-[14px] font-medium transition-[transform,background-color] hover:bg-ink/10 active:scale-[0.97]"
              >
                {t("cancel")}
              </button>
              <button
                type="button"
                disabled={!valid || save.isPending}
                onClick={() =>
                  save.mutate({
                    body: {
                      dish_name: dish!.trim(),
                      eaten_on: today, // whichever day is open by now
                      meal_type: slot,
                      ingredients: parts.map((p) => ({ label: p.label.trim(), grams: p.grams, fdc_id: p.food?.fdc_id ?? null })),
                    },
                  })
                }
                className="flex min-h-11 cursor-pointer items-center gap-2 rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
              >
                <Check size={16} strokeWidth={1.5} aria-hidden />
                {save.isPending || upload.isPending ? t("saving") : t("save", { day: t("today") })}
              </button>
            </div>
          </div>
        ) : null}

        <KitchenMeals day={day} />
        {log.isPending ? <RowsSkeleton rows={3} /> : null}
        {log.data ? (
          <div className="flex flex-col gap-3">
            {SLOTS.map((s) => {
              const ms = log.data.meals.filter((m) => slotOf(m) === s);
              return (
                <div key={s} className="flex flex-col gap-1.5">
                  <p className="flex items-baseline justify-between px-1 text-[13px] font-semibold leading-5">
                    {t(`slot.${s}`)}
                    <span className="text-[12px] font-medium tabular-nums text-body">
                      {ms.length ? t("kcal", { value: Math.round(ms.reduce((a, m) => a + amount(m.totals, "energy_kcal"), 0)) }) : t("slotEmpty")}
                    </span>
                  </p>
                  {ms.length ? (
                    <ul className="flex flex-col gap-1.5">
                      {ms.map((m) => (
                        <MealRow key={m.id} meal={m} busy={remove.isPending} onRemove={(row) => void leave(row, () => remove.mutateAsync({ path: { meal_id: m.id } })).catch(() => {})} />
                      ))}
                    </ul>
                  ) : null}
                </div>
              );
            })}
          </div>
        ) : null}
      </section>
    </div>
  );
}

/** Mon-Sun of the week holding `day`: a column of kcal per day against the target (or the week's most), tap to open
 * a day; the arrows move a week. Days after today cannot be picked. */
function WeekStrip({ day, onDay, target }: { day: string; onDay: (day: string) => void; target: number | null }) {
  const t = useTranslations("meals");
  const format = useFormatter();
  const today = isoDay(new Date());
  const monday = shiftDay(day, -((new Date(`${day}T00:00`).getDay() + 6) % 7));
  const days = Array.from({ length: 7 }, (_, i) => shiftDay(monday, i));
  const week = useQuery(mealsMealSummaryOptions({ query: { start: days[0], end: days[6] } }));
  const kcal = new Map(week.data?.days.map((d) => [d.day, d.kcal]));
  const top = Math.max(target ?? 0, ...kcal.values(), 1);
  const move = (by: 1 | -1) => onDay(by < 0 ? shiftDay(day, -7) : shiftDay(day, 7) > today ? today : shiftDay(day, 7));
  const swipe = useSwipe((by) => by < 0 || days[6] < today, move);
  return (
    <div className="card flex flex-col gap-2 p-3">
      <div className="flex items-center justify-between gap-2">
        <button type="button" aria-label={t("prevWeek")} onClick={() => move(-1)} className="flex size-9 cursor-pointer items-center justify-center rounded-full bg-pill transition-colors hover:bg-ink/10">
          <ChevronLeft size={16} strokeWidth={1.5} aria-hidden />
        </button>
        <span className="text-[13px] font-medium tabular-nums">
          {format.dateTime(new Date(`${days[0]}T00:00`), { day: "numeric", month: "short" })} – {format.dateTime(new Date(`${days[6]}T00:00`), { day: "numeric", month: "short" })}
        </span>
        <button
          type="button"
          aria-label={t("nextWeek")}
          disabled={days[6] >= today}
          onClick={() => move(1)}
          className="flex size-9 cursor-pointer items-center justify-center rounded-full bg-pill transition-colors hover:bg-ink/10 disabled:cursor-not-allowed disabled:opacity-40"
        >
          <ChevronRight size={16} strokeWidth={1.5} aria-hidden />
        </button>
      </div>
      <ul ref={swipe} className="grid grid-cols-7 gap-1">
        {days.map((d) => {
          const k = kcal.get(d) ?? 0;
          return (
            <li key={d}>
              <button
                type="button"
                disabled={d > today}
                aria-pressed={d === day}
                aria-label={`${format.dateTime(new Date(`${d}T00:00`), { weekday: "long", day: "numeric", month: "long" })}: ${t("kcal", { value: Math.round(k) })}`}
                onClick={() => onDay(d)}
                className="flex h-24 w-full cursor-pointer flex-col items-center gap-1 rounded-xl py-1.5 transition-colors hover:bg-pill disabled:cursor-not-allowed disabled:opacity-60 aria-pressed:bg-ink aria-pressed:text-white"
              >
                <span className="flex w-2 flex-1 items-end overflow-hidden rounded-full bg-ink/8">
                  <span className={`w-full rounded-full ${target && k > target ? "bg-semi" : "bg-fresh"}`} style={{ height: `${(k / top) * 100}%` }} />
                </span>
                <span className="text-[12px] font-medium leading-3 opacity-70">{format.dateTime(new Date(`${d}T00:00`), { weekday: "narrow" })}</span>
                <span className="text-[13px] font-medium leading-4 tabular-nums">{Number(d.slice(8))}</span>
              </button>
            </li>
          );
        })}
      </ul>
    </div>
  );
}

/** One ingredient: name, grams, and the USDA food it counts as (with a search to pick another). */
function PartRow({ part, onChange, onRemove }: { part: Part; onChange: (patch: Partial<Part>) => void; onRemove: (row: Element | null) => void }) {
  const t = useTranslations("meals");
  const [q, setQ] = useState(part.food ? "" : part.label);
  const query = useDeferredValue(q.trim());
  const found = useQuery({ ...mealsSearchFoodsOptions({ query: { q: query } }), enabled: !!part.searching && query.length >= 2 });
  const kcal = Math.round(amount(scaled(part), "energy_kcal"));
  return (
    <li data-flip={part.id} className="draft-in flex flex-col gap-2 rounded-xl bg-white/70 p-2 ring-1 ring-inset ring-ink/6">
      <div className="flex flex-wrap items-center gap-2">
        <input
          value={part.label}
          onChange={(e) => onChange({ label: e.target.value })}
          maxLength={80}
          placeholder={t("partName")}
          aria-label={t("partName")}
          className="h-9 min-w-24 flex-1 rounded-lg bg-transparent px-1 text-[14px] font-medium placeholder:font-normal placeholder:text-muted focus:bg-pill"
        />
        <label className="focus-ring flex h-9 items-center gap-1 rounded-full bg-pill px-3 text-[13px]">
          <input
            type="number"
            min={1}
            max={MAX_GRAMS}
            value={part.grams}
            onChange={(e) => onChange({ grams: Math.max(1, Math.min(MAX_GRAMS, Math.round(Number(e.target.value) || 1))) })}
            aria-label={t("gramsOf", { name: part.label || t("partName") })}
            className="w-12 bg-transparent text-right tabular-nums outline-none"
          />
          <span className="text-body">g</span>
        </label>
        <span className="min-w-16 text-right text-[13px] tabular-nums text-body">{part.food ? t("kcal", { value: kcal }) : "–"}</span>
        <button type="button" aria-label={t("removePart", { name: part.label || t("partName") })} onClick={(e) => onRemove(e.currentTarget.closest("li"))} className="flex size-9 cursor-pointer items-center justify-center rounded-full text-body transition-colors hover:bg-pill hover:text-rotten-ink">
          <Trash2 size={16} strokeWidth={1.5} aria-hidden />
        </button>
      </div>
      {part.searching ? (
        <div className="flex flex-col gap-1.5">
          <label className="focus-ring flex h-9 items-center gap-2 rounded-full bg-pill px-3">
            <Search size={14} strokeWidth={1.5} aria-hidden className="text-body" />
            <input value={q} onChange={(e) => setQ(e.target.value)} placeholder={t("searchUsda")} aria-label={t("searchUsda")} className="min-w-0 flex-1 bg-transparent text-[13px] outline-none" />
            <button type="button" aria-label={t("closeSearch")} onClick={() => onChange({ searching: false })} className="cursor-pointer text-body">
              <X size={14} strokeWidth={1.5} aria-hidden />
            </button>
          </label>
          {found.data?.length ? (
            <ul className="flex flex-col">
              {found.data.slice(0, 6).map((f) => (
                <li key={f.fdc_id}>
                  <button
                    type="button"
                    onClick={() => onChange({ food: f, searching: false })}
                    className="flex min-h-9 w-full cursor-pointer items-center justify-between gap-2 rounded-lg px-2 text-left text-[13px] transition-colors hover:bg-pill"
                  >
                    <span className="min-w-0 truncate">{f.description}</span>
                    <span className="shrink-0 tabular-nums text-body">{t("per100", { value: Math.round(amount(f.per_100g, "energy_kcal")) })}</span>
                  </button>
                </li>
              ))}
            </ul>
          ) : query.length >= 2 && found.isSuccess ? (
            <p className="px-2 text-[12px] text-body">{t("noMatch")}</p>
          ) : null}
        </div>
      ) : (
        <button
          type="button"
          onClick={() => onChange({ searching: true })}
          className={`flex min-h-8 w-fit max-w-full cursor-pointer items-center gap-1.5 rounded-full px-2.5 text-[12px] leading-4 transition-colors hover:bg-pill ${part.food ? "text-body" : "text-semi-ink"}`}
        >
          <Search size={12} strokeWidth={1.5} aria-hidden />
          <span className="truncate">{part.food ? t("countedAs", { food: part.food.description }) : t("pickUsda")}</span>
        </button>
      )}
    </li>
  );
}

/** Energy, then protein / fat / carbohydrate / fiber, in tabular figures. */
function Totals({ totals, hideEnergy }: { totals: Nutrients; hideEnergy?: boolean }) {
  const t = useTranslations("meals");
  return (
    // Its own container: in the desktop panel it has only half the width, so the energy keeps a line of its own there
    <div className="@container">
      <dl className={`grid grid-cols-4 gap-2 ${hideEnergy ? "" : "@md:grid-cols-5"}`}>
        {!hideEnergy ? (
          <div className="col-span-4 flex items-baseline gap-1.5 @md:col-span-1 @md:flex-col @md:items-start @md:gap-0">
            <dt className="text-[12px] font-medium leading-4 text-body">{t("nutrient.energy_kcal")}</dt>
            <dd className="text-[24px] font-light leading-8 tabular-nums">
              <Count value={Math.round(amount(totals, "energy_kcal"))} />
            </dd>
          </div>
        ) : null}
        {MACROS.map((k) => (
          <div key={k} className="flex flex-col rounded-xl bg-white/70 px-2.5 py-1.5 ring-1 ring-inset ring-ink/6">
            <dt className="text-[12px] font-medium leading-4 text-body">{t(`nutrient.${k}`)}</dt>
            <dd className="text-[15px] leading-5 tabular-nums">
              <Count value={amount(totals, k)} decimals={1} /> <span className="text-[12px] text-body">g</span>
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

/** The day's kcal as a ring against the user's own target, which they can set right here (kitchen profile, optional). */
function DayRing({ day, eaten, target }: { day: string; eaten: number; target: number | null }) {
  const t = useTranslations("meals");
  const queryClient = useQueryClient();
  const profile = useQuery(usersReadKitchenProfileOptions());
  const setTarget = useMutation({ ...usersUpdateKitchenProfileMutation(), onSuccess: () => queryClient.invalidateQueries() });
  const [editing, setEditing] = useState(false);
  const [value, setValue] = useState("");
  const share = target ? Math.min(1, eaten / target) : 0;
  const over = target !== null && eaten > target;
  const arc = useRef<SVGCircleElement>(null);
  const R = 46;
  const C = 2 * Math.PI * R;
  // The ring runs to the new share with a little overshoot
  useGSAP(() => void gsap.to(arc.current, { strokeDashoffset: C * (1 - share), duration: motionDuration(0.9), ease: POP }), { dependencies: [share] });
  return (
    <div className="card flex items-center gap-4 p-4">
      <div className="relative size-28 shrink-0">
        <svg viewBox="0 0 108 108" className="size-full -rotate-90" role="meter" aria-valuemin={0} aria-valuemax={target ?? undefined} aria-valuenow={Math.round(eaten)} aria-label={t("target")}>
          <circle cx="54" cy="54" r={R} fill="none" strokeWidth="10" className="stroke-ink/8" />
          <circle ref={arc} cx="54" cy="54" r={R} fill="none" strokeWidth="10" strokeLinecap="round" strokeDasharray={C} strokeDashoffset={C} opacity={share > 0 ? 1 : 0} className={over ? "stroke-semi" : "stroke-fresh"} />
        </svg>
        <span className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-[24px] font-light leading-7 tabular-nums">
            <Count value={Math.round(eaten)} />
          </span>
          <span className="text-[12px] leading-3 text-body">{target ? t("ofTarget", { target }) : "kcal"}</span>
        </span>
      </div>
      <div className="flex min-w-0 flex-1 flex-col items-start gap-2">
        <p className="text-[15px] font-medium leading-5">{day}</p>
        <p className={`text-[13px] leading-4 ${over ? "text-semi-ink" : "text-body"}`}>
          {target ? (over ? t("over", { value: Math.round(eaten - target) }) : t("left", { value: Math.round(target - eaten) })) : t("noTarget")}
        </p>
        {editing ? (
          <form
            className="flex items-center gap-1.5"
            onSubmit={(e) => {
              e.preventDefault();
              const n = Math.round(Number(value));
              setTarget.mutate({ body: { daily_kcal_target: value.trim() ? n : null } }, { onSuccess: () => setEditing(false) });
            }}
          >
            <input type="number" min={800} max={6000} value={value} onChange={(e) => setValue(e.target.value)} aria-label={t("target")} placeholder="2000" className="h-9 w-20 rounded-full bg-pill px-3 text-right text-[13px] tabular-nums" />
            <button type="submit" aria-label={t("saveTarget")} className="flex size-9 cursor-pointer items-center justify-center rounded-full bg-ink text-white">
              <Check size={14} strokeWidth={1.5} aria-hidden />
            </button>
          </form>
        ) : (
          <button
            type="button"
            onClick={() => {
              setValue(String(profile.data?.daily_kcal_target ?? ""));
              setEditing(true);
            }}
            className="min-h-9 cursor-pointer rounded-full bg-pill px-3 text-[12px] font-medium transition-colors hover:bg-ink/10"
          >
            {target ? t("changeTarget") : t("setTarget")}
          </button>
        )}
        {setTarget.error ? <p className="text-[12px] text-rotten-ink">{t("targetRange")}</p> : null}
      </div>
    </div>
  );
}

/** Protein, fat, carbs and fiber of the day as bars against the largest of them (no targets of their own). */
function Macros({ totals }: { totals: Nutrients }) {
  const t = useTranslations("meals");
  const top = Math.max(1, ...MACROS.map((k) => amount(totals, k)));
  return (
    <dl className="card grid grid-cols-[auto_minmax(0,1fr)_auto] items-center gap-x-3 gap-y-2 p-4">
      {MACROS.map((k) => (
        <div key={k} className="contents">
          <dt className="text-[12px] font-medium leading-4 text-body">{t(`nutrient.${k}`)}</dt>
          <span aria-hidden className="h-2 overflow-hidden rounded-full bg-ink/8">
            <span className="block h-full rounded-full bg-ink/70 transition-[width] duration-500" style={{ width: `${(amount(totals, k) / top) * 100}%` }} />
          </span>
          <dd className="text-right text-[13px] leading-5 tabular-nums">
            <Count value={amount(totals, k)} decimals={1} /> <span className="text-[12px] text-body">g</span>
          </dd>
        </div>
      ))}
    </dl>
  );
}

/** A logged meal: its photo (or an icon), dish, macros and kcal, its ingredients with the USDA food each counted as. */
function MealRow({ meal, busy, onRemove }: { meal: MealRead; busy: boolean; onRemove: (row: Element | null) => void }) {
  const t = useTranslations("meals");
  const [open, setOpen] = useState(false);
  return (
    <li data-flip={meal.id} className="meal-row flex flex-col gap-2 rounded-2xl bg-tile p-2">
      <div className="flex items-center gap-3">
        {meal.photo_url ? (
          // eslint-disable-next-line @next/next/no-img-element -- a stored dish photo (Cloudinary or the dev media folder)
          <img src={meal.photo_url} alt="" className="size-12 shrink-0 rounded-xl object-cover" />
        ) : (
          <span aria-hidden className="flex size-12 shrink-0 items-center justify-center rounded-xl bg-white/80 text-body">
            <UtensilsCrossed size={18} strokeWidth={1.5} />
          </span>
        )}
        <button type="button" onClick={() => setOpen((o) => !o)} aria-expanded={open} className="flex min-w-0 flex-1 cursor-pointer flex-col items-start text-left">
          <span className="w-full truncate text-[15px] font-medium leading-5">{meal.dish_name}</span>
          <span className="text-[12px] leading-4 tabular-nums text-body">
            {MACROS.slice(0, 3)
              .map((k) => `${t(`nutrient.${k}`)} ${Math.round(amount(meal.totals, k))} g`)
              .join(" · ")}
          </span>
        </button>
        <span className="shrink-0 text-[15px] tabular-nums">{t("kcal", { value: Math.round(amount(meal.totals, "energy_kcal")) })}</span>
        <button type="button" aria-label={t("removeMeal", { name: meal.dish_name })} disabled={busy} onClick={(e) => onRemove(e.currentTarget.closest("li"))} className="flex size-9 shrink-0 cursor-pointer items-center justify-center rounded-full text-body transition-colors hover:bg-pill hover:text-rotten-ink disabled:opacity-40">
          <Trash2 size={16} strokeWidth={1.5} aria-hidden />
        </button>
      </div>
      {open ? (
        <ul className="flex flex-col gap-1 border-t border-ink/6 px-1 pt-2">
          {meal.ingredients.map((i, k) => (
            <li key={k} className="flex items-baseline justify-between gap-2 text-[12px] leading-4">
              <span className="min-w-0">
                <span className="font-medium">{i.label}</span> <span className="tabular-nums text-body">{i.grams} g</span>
                <span className="block truncate text-body">{i.description ?? t("notCounted")}</span>
              </span>
              <span className="shrink-0 tabular-nums text-body">{i.description ? t("kcal", { value: Math.round(amount(i.nutrients, "energy_kcal")) }) : "–"}</span>
            </li>
          ))}
        </ul>
      ) : null}
    </li>
  );
}
