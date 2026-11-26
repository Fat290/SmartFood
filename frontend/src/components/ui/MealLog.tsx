"use client";

import { useDeferredValue, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Camera, Check, ChevronLeft, ChevronRight, PenLine, Plus, Search, Trash2, UtensilsCrossed, X } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import {
  mealsAnalyzeMealMutation,
  mealsCreateMealMutation,
  mealsDeleteMealMutation,
  mealsMealDayOptions,
  mealsSearchFoodsOptions,
  usersReadKitchenProfileOptions,
  usersUpdateKitchenProfileMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { FoodRead, MealRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { preparePhoto } from "@/lib/image";
import { gsap, leave, motionDuration, POP, popIn, useGSAP, useListMotion } from "@/lib/motion";
import { Count } from "@/components/ui/Count";

/** One ingredient of the dish being logged. The figures are USDA FoodData Central per 100 g times these grams. */
type Part = { id: string; label: string; grams: number; food: FoodRead | null; searching?: boolean };
type Nutrients = Record<string, unknown[]>;

const MACROS = ["protein", "fat", "carbohydrate", "fiber"] as const;
const MAX_GRAMS = 3000;
const amount = (n: Nutrients | undefined, key: string) => Number(n?.[key]?.[0] ?? 0);
const isoDay = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const shift = (day: string, by: number) => {
  const d = new Date(`${day}T00:00`);
  d.setDate(d.getDate() + by);
  return isoDay(d);
};
const newId = () => Math.random().toString(36).slice(2);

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

/** Meals tab (meal-3.7): photograph a cooked dish, correct what the model saw, log it; one day of the log beside it. */
export function MealLog() {
  const t = useTranslations("meals");
  const format = useFormatter();
  const queryClient = useQueryClient();
  const today = isoDay(new Date());
  const [day, setDay] = useState(today);
  const [dish, setDish] = useState<string | null>(null); // null: no draft open
  const [parts, setParts] = useState<Part[]>([]);
  const [pickError, setPickError] = useState<string | null>(null);

  const log = useQuery(mealsMealDayOptions({ query: { day } }));
  const analyze = useMutation({
    ...mealsAnalyzeMealMutation(),
    onSuccess: (d) => {
      setDish(d.dish);
      setParts(d.ingredients.map((i) => ({ id: newId(), label: i.label, grams: i.grams, food: i.food ?? null })));
    },
  });
  const save = useMutation({
    ...mealsCreateMealMutation(),
    onSuccess: () => {
      setDish(null);
      setParts([]);
      setDay(today);
      queryClient.invalidateQueries();
    },
  });
  const remove = useMutation({ ...mealsDeleteMealMutation(), onSuccess: () => queryClient.invalidateQueries() });

  const draft = useRef<HTMLDivElement>(null);
  const logBox = useRef<HTMLElement>(null);
  const way = useRef(0); // -1 an earlier day, 1 a later one
  // The draft pops up part by part when it opens; added or removed parts slide the others into place
  useGSAP(() => void (dish !== null && popIn(".draft-in", { stagger: 0.04 })), { dependencies: [dish !== null], scope: draft });
  useListMotion(draft, parts.map((p) => p.id).join());
  // Another day: its meals come in from the side you moved towards; added or removed meals slide the rest
  useGSAP(
    () => {
      if (log.isSuccess) popIn(".meal-row", {}, { x: 28 * way.current });
    },
    { dependencies: [day, log.isSuccess], scope: logBox },
  );
  useListMotion(logBox, (log.data?.meals ?? []).map((m) => m.id).join());
  const goDay = (by: number) => {
    way.current = by;
    setDay(shift(day, by));
  };

  const update = (id: string, patch: Partial<Part>) => setParts((ps) => ps.map((p) => (p.id === id ? { ...p, ...patch } : p)));
  const draftTotals = sum(parts.map(scaled));
  const uncounted = parts.filter((p) => !p.food).length;
  const valid = dish !== null && dish.trim() && parts.length > 0 && parts.every((p) => p.label.trim() && p.grams > 0);

  async function pick(file: File) {
    setPickError(null);
    const ready = await preparePhoto(file);
    if (typeof ready === "string") {
      setPickError(t(ready === "type" ? "photoType" : "photoSize"));
      return;
    }
    analyze.mutate({ body: { file: ready } });
  }

  return (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
      {/* Left: photo, then the draft to correct */}
      <section aria-label={t("draftTitle")} className="flex flex-col gap-3">
        <div className="grid grid-cols-2 gap-2">
          <label className="flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-xl border border-ink/8 bg-tile px-4 text-[14px] font-medium transition-[transform,background-color] hover:bg-pill active:scale-[0.97] has-focus-visible:outline-2 has-focus-visible:outline-ink">
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              capture="environment"
              className="sr-only"
              disabled={analyze.isPending}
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
            onClick={() => {
              setDish("");
              setParts([{ id: newId(), label: "", grams: 100, food: null, searching: true }]);
            }}
            className="flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-xl border border-ink/8 bg-tile px-4 text-[14px] font-medium transition-[transform,background-color] hover:bg-pill active:scale-[0.97]"
          >
            <PenLine size={16} strokeWidth={1.5} aria-hidden />
            {t("byHand")}
          </button>
        </div>
        <p className="px-2 text-[12px] leading-4 text-body">{t("privacy")}</p>
        {analyze.isPending ? (
          <p role="status" className="animate-pulse rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">
            {t("reading")}
          </p>
        ) : null}
        {pickError || analyze.error ? (
          <p role="alert" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-rotten-ink">
            {pickError ?? (analyze.error && "detail" in analyze.error ? errorText(analyze.error) : t("readFailed"))}
          </p>
        ) : null}

        {dish !== null ? (
          <div ref={draft} className="relative flex flex-col gap-2 rounded-2xl bg-tile p-3">
            <label className="draft-in flex flex-col gap-1 text-[12px] font-medium leading-4 text-body">
              {t("dish")}
              <input value={dish} onChange={(e) => setDish(e.target.value)} maxLength={120} placeholder={t("dishPlaceholder")} className="field text-[15px]! font-medium" />
            </label>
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
            {save.error ? (
              <p role="alert" className="text-[12px] leading-4 text-rotten-ink">
                {"detail" in (save.error as object) ? errorText(save.error) : t("saveFailed")}
              </p>
            ) : null}
            <div className="flex justify-end gap-2">
              <button
                type="button"
                onClick={() => {
                  setDish(null);
                  setParts([]);
                  analyze.reset();
                }}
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
                      eaten_on: day,
                      ingredients: parts.map((p) => ({ label: p.label.trim(), grams: p.grams, fdc_id: p.food?.fdc_id ?? null })),
                    },
                  })
                }
                className="flex min-h-11 cursor-pointer items-center gap-2 rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
              >
                <Check size={16} strokeWidth={1.5} aria-hidden />
                {save.isPending ? t("saving") : t("save", { day: day === today ? t("today") : format.dateTime(new Date(`${day}T00:00`), { day: "numeric", month: "short" }) })}
              </button>
            </div>
          </div>
        ) : null}
      </section>

      {/* Right: one day of the log */}
      <section ref={logBox} aria-label={t("logTitle")} className="relative flex flex-col gap-3">
        <div className="flex items-center justify-between gap-2">
          <button type="button" aria-label={t("prevDay")} onClick={() => goDay(-1)} className="flex size-10 cursor-pointer items-center justify-center rounded-full bg-pill transition-colors hover:bg-ink/10">
            <ChevronLeft size={18} strokeWidth={1.5} aria-hidden />
          </button>
          <span className="text-[15px] font-medium">{day === today ? t("today") : format.dateTime(new Date(`${day}T00:00`), { weekday: "long", day: "numeric", month: "long" })}</span>
          <button
            type="button"
            aria-label={t("nextDay")}
            disabled={day >= today}
            onClick={() => goDay(1)}
            className="flex size-10 cursor-pointer items-center justify-center rounded-full bg-pill transition-colors hover:bg-ink/10 disabled:cursor-not-allowed disabled:opacity-40"
          >
            <ChevronRight size={18} strokeWidth={1.5} aria-hidden />
          </button>
        </div>
        <DayTarget eaten={amount(log.data?.totals, "energy_kcal")} target={log.data?.target_kcal ?? null} />
        <Totals totals={log.data?.totals ?? {}} hideEnergy />
        {log.data && !log.data.meals.length ? <p className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("empty")}</p> : null}
        <ul className="flex flex-col gap-2">
          {log.data?.meals.map((m) => (
            <MealRow key={m.id} meal={m} busy={remove.isPending} onRemove={(row) => void leave(row, () => remove.mutateAsync({ path: { meal_id: m.id } })).catch(() => {})} />
          ))}
        </ul>
        <p className="px-1 text-[12px] leading-4 text-body">{t("source")}</p>
      </section>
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
    <li data-flip={part.id} className="draft-in flex flex-col gap-2 rounded-xl bg-white/70 p-2 ring-1 ring-ink/6">
      <div className="flex flex-wrap items-center gap-2">
        <input
          value={part.label}
          onChange={(e) => onChange({ label: e.target.value })}
          maxLength={80}
          placeholder={t("partName")}
          aria-label={t("partName")}
          className="h-9 min-w-24 flex-1 rounded-lg bg-transparent px-1 text-[14px] font-medium outline-none placeholder:font-normal placeholder:text-muted focus:bg-pill"
        />
        <label className="flex h-9 items-center gap-1 rounded-full bg-pill px-3 text-[13px]">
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
          <label className="flex h-9 items-center gap-2 rounded-full bg-pill px-3">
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
    <dl className={`grid grid-cols-4 gap-2 ${hideEnergy ? "" : "sm:grid-cols-5"}`}>
      {!hideEnergy ? (
        <div className="col-span-4 flex items-baseline gap-1.5 sm:col-span-1 sm:flex-col sm:items-start sm:gap-0">
          <dt className="text-[12px] font-medium leading-4 text-body">{t("nutrient.energy_kcal")}</dt>
          <dd className="text-[24px] font-light leading-8 tabular-nums">
            <Count value={Math.round(amount(totals, "energy_kcal"))} />
          </dd>
        </div>
      ) : null}
      {MACROS.map((k) => (
        <div key={k} className="flex flex-col rounded-xl bg-white/70 px-2.5 py-1.5 ring-1 ring-ink/6">
          <dt className="text-[12px] font-medium leading-4 text-body">{t(`nutrient.${k}`)}</dt>
          <dd className="text-[15px] leading-5 tabular-nums">
            <Count value={amount(totals, k)} decimals={1} /> <span className="text-[12px] text-body">g</span>
          </dd>
        </div>
      ))}
    </dl>
  );
}

/** kcal eaten against the user's own target, which they can set right here (kitchen profile, optional). */
function DayTarget({ eaten, target }: { eaten: number; target: number | null }) {
  const t = useTranslations("meals");
  const queryClient = useQueryClient();
  const profile = useQuery(usersReadKitchenProfileOptions());
  const setTarget = useMutation({ ...usersUpdateKitchenProfileMutation(), onSuccess: () => queryClient.invalidateQueries() });
  const [editing, setEditing] = useState(false);
  const [value, setValue] = useState("");
  const share = target ? Math.min(1, eaten / target) : 0;
  const over = target !== null && eaten > target;
  const fill = useRef<HTMLDivElement>(null);
  // The bar runs to the new share with a little overshoot
  useGSAP(() => void gsap.to(fill.current, { width: `${share * 100}%`, duration: motionDuration(0.8), ease: POP }), { dependencies: [share, !!target] });
  return (
    <div className="flex flex-col gap-2 rounded-2xl bg-tile p-3">
      <div className="flex items-baseline justify-between gap-2">
        <span className="text-[32px] font-light leading-9 tabular-nums">
          <Count value={Math.round(eaten)} />
          <span className="ml-1 text-[13px] font-normal text-body">{target ? t("ofTarget", { target }) : "kcal"}</span>
        </span>
        {editing ? (
          <form
            className="flex items-center gap-1.5"
            onSubmit={(e) => {
              e.preventDefault();
              const n = Math.round(Number(value));
              setTarget.mutate({ body: { daily_kcal_target: value.trim() ? n : null } }, { onSuccess: () => setEditing(false) });
            }}
          >
            <input type="number" min={800} max={6000} value={value} onChange={(e) => setValue(e.target.value)} aria-label={t("target")} placeholder="2000" className="h-9 w-20 rounded-full bg-pill px-3 text-right text-[13px] tabular-nums outline-none" />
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
      </div>
      {target ? (
        <div className="h-2 overflow-hidden rounded-full bg-ink/6" role="meter" aria-valuemin={0} aria-valuemax={target} aria-valuenow={Math.round(eaten)} aria-label={t("target")}>
          <div ref={fill} className={`h-full w-0 rounded-full transition-colors ${over ? "bg-semi" : "bg-fresh"}`} />
        </div>
      ) : null}
      {setTarget.error ? <p className="text-[12px] text-rotten-ink">{t("targetRange")}</p> : null}
    </div>
  );
}

/** A logged meal: dish, kcal and macros, its ingredients with the USDA food each was counted as. */
function MealRow({ meal, busy, onRemove }: { meal: MealRead; busy: boolean; onRemove: (row: Element | null) => void }) {
  const t = useTranslations("meals");
  const [open, setOpen] = useState(false);
  return (
    <li data-flip={meal.id} className="meal-row flex flex-col gap-2 rounded-2xl bg-tile p-3">
      <div className="flex items-center gap-3">
        <span aria-hidden className="flex size-10 shrink-0 items-center justify-center rounded-[12px] bg-white/80 text-body">
          <UtensilsCrossed size={18} strokeWidth={1.5} />
        </span>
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
        <ul className="flex flex-col gap-1 border-t border-ink/6 pt-2">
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
