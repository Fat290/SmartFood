"use client";

import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ArrowLeft,
  ArrowRight,
  Check,
  Clock,
  CookingPot,
  Cookie,
  Flame,
  HeartPulse,
  Heater,
  Microwave,
  Minus,
  Plus,
  Soup,
  Timer,
  Users,
  Wind,
  Zap,
  type LucideIcon,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";
import { recipesSuggestMutation, usersReadKitchenProfileOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { shoppingAddItem } from "@/lib/api/generated/sdk.gen";
import type { RecipeSuggestionRead, SuggestRequest } from "@/lib/api/generated/types.gen";
import { useFoodStore } from "@/store/useFoodStore";

// Tool and style ids come from the backend schema (POST /recipes/suggest), so they cannot drift
type Tool = NonNullable<SuggestRequest["available_equipment"]>[number];
type Style = NonNullable<SuggestRequest["cuisine_style"]>[number];

// Words come from the "tools" and "recipes.style" messages
const TOOL_OPTIONS: [Tool, LucideIcon][] = [
  ["pan", Flame],
  ["airfryer", Wind],
  ["microwave", Microwave],
  ["steamer", Soup],
  ["ricecooker", CookingPot],
  ["hob", Zap],
  ["oven", Heater],
];
const STYLE_OPTIONS: [Style, LucideIcon][] = [
  ["quick", Timer],
  ["light", HeartPulse],
  ["soup", Soup],
  ["stirfry", Flame],
  ["snack", Cookie],
];
const STEPS = ["tools", "taste", "suggestions"] as const;
const MAX_STYLES = 2;

const CHOICE =
  "flex h-14 cursor-pointer items-center gap-2 rounded-2xl border border-ink/8 bg-tile px-3 text-left text-[13px] text-ink transition-[transform,background-color] hover:bg-pill active:scale-[0.97] aria-pressed:border-transparent aria-pressed:bg-ink aria-pressed:text-white aria-pressed:font-medium disabled:cursor-not-allowed disabled:opacity-40";
const BTN = "flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-2xl px-5 text-[14px] font-medium transition-[transform,background-color,opacity] active:scale-[0.97]";

/** 04_AI_Recipe_Wizard: tools, then taste and servings, then three recipes ranked to use up what expires first. */
export function RecipeWizard() {
  const t = useTranslations("recipes");
  const tool = useTranslations("tools");
  const root = useRef<HTMLDivElement>(null);
  const items = useFoodStore((s) => s.items);
  const consumeFood = useFoodStore((s) => s.consumeFood);
  const [step, setStep] = useState(0);
  // Starts from the tools saved in Settings (kitchen profile); a choice here only applies to this suggestion
  const profile = useQuery(usersReadKitchenProfileOptions());
  const saved = profile.data?.equipment?.length ? profile.data.equipment : null;
  const [picked, setTools] = useState<Set<Tool> | null>(null);
  const tools = picked ?? new Set<Tool>(saved ?? ["pan", "microwave", "ricecooker", "hob"]);
  const [styles, setStyles] = useState<Set<Style>>(() => new Set());
  const [servings, setServings] = useState(2);
  const [cooked, setCooked] = useState<string | null>(null);
  const queryClient = useQueryClient();
  // Missing ingredients of one recipe onto the shopping list (the backend skips names already open on it)
  const toList = useMutation({
    mutationFn: (r: RecipeSuggestionRead) =>
      Promise.all(
        r.missing_ingredients.map((u) =>
          shoppingAddItem({ body: { name: u.name, food_item_id: u.food_item_id, quantity: u.quantity, unit: u.unit, source: "recipe" }, throwOnError: true }),
        ),
      ),
    onSuccess: () => queryClient.invalidateQueries(),
  });
  const listed = toList.isSuccess ? toList.variables?.recipe_id : null;
  const direction = useRef(1);

  // Ranked by the backend when step 3 opens, then frozen: marking a recipe cooked changes the stock, and the cards must
  // not reshuffle under the pointer
  const suggest = useMutation(recipesSuggestMutation());
  const results = suggest.data ?? [];

  // Plain handlers: they only record state for the next render; every tween runs inside useGSAP below
  const go = (to: number) => {
    direction.current = to > step ? 1 : -1;
    setCooked(null);
    if (to === 2)
      suggest.mutate({ body: { available_equipment: [...tools], cuisine_style: [...styles], servings, prioritize_expiring: true } });
    setStep(to);
  };
  const toggle = <T,>(set: Set<T>, value: T, max = Infinity) => {
    const next = new Set(set);
    if (next.has(value)) next.delete(value);
    else if (next.size < max) next.add(value);
    return next;
  };

  // Progress bars fill like a track; the step body slides in from the side we are heading to
  useGSAP(
    () => {
      gsap.to(".step-fill", { scaleX: (i: number) => (i <= step ? 1 : 0), duration: motionDuration(0.45), ease: "power3.inOut", stagger: 0.06 });
      gsap.fromTo(".step-body", { autoAlpha: 0, x: direction.current * 24 }, { autoAlpha: 1, x: 0, duration: motionDuration(0.35), ease: "power3.out" });
      if (step === 2) {
        gsap.fromTo(".recipe-card", { autoAlpha: 0, y: 16 }, { autoAlpha: 1, y: 0, duration: motionDuration(0.4), stagger: 0.08, delay: motionDuration(0.1), ease: "power3.out" });
        // The match figures count up as their card lands
        root.current!.querySelectorAll<HTMLElement>(".match-figure").forEach((el, i) => {
          const target = Number(el.dataset.value);
          const counter = { n: 0 };
          gsap.to(counter, {
            n: target,
            duration: motionDuration(0.8),
            delay: motionDuration(0.15 + i * 0.08),
            ease: "power3.out",
            onUpdate: () => {
              el.textContent = `${Math.round(counter.n)}%`;
            },
          });
        });
      }
    },
    { dependencies: [step, suggest.data], scope: root },
  );

  return (
    <div ref={root} className="flex flex-col gap-4">
      <ol className="drawer-row grid grid-cols-3 gap-1 px-2" aria-label={t("steps")}>
        {STEPS.map((label, i) => (
          <li key={label} aria-current={i === step ? "step" : undefined} className="flex flex-col gap-2">
            <span className="h-1 overflow-hidden rounded-full bg-ink/8">
              <span className="step-fill block h-full origin-left rounded-full bg-ink" style={{ transform: `scaleX(${i <= step ? 1 : 0})` }} />
            </span>
            <span className={`text-[12px] leading-4 ${i === step ? "font-medium text-ink" : i < step ? "text-ink" : "text-muted"}`}>
              {i + 1}&nbsp;&nbsp;{t(`step.${label}`)}
            </span>
          </li>
        ))}
      </ol>

      <div className="step-body flex flex-col gap-4">
        {step === 0 ? (
          <fieldset className="flex flex-col gap-2">
            <legend className="flex w-full justify-between px-2 pb-2 text-[12px] leading-4">
              <span className="font-medium text-body">{t("whichTools")}</span>
              <span className="text-muted">{t("picked", { count: tools.size, total: TOOL_OPTIONS.length })}</span>
            </legend>
            <div className="grid grid-cols-2 gap-1 sm:grid-cols-3">
              {TOOL_OPTIONS.map(([id, Icon]) => (
                <button key={id} type="button" aria-pressed={tools.has(id)} onClick={() => setTools(toggle(tools, id))} className={CHOICE}>
                  <Icon size={16} strokeWidth={1.5} aria-hidden />
                  {tool(id)}
                </button>
              ))}
            </div>
          </fieldset>
        ) : null}

        {step === 1 ? (
          <>
            <fieldset className="flex flex-col gap-2">
              <legend className="flex w-full justify-between px-2 pb-2 text-[12px] leading-4">
                <span className="font-medium text-body">{t("whichMeal")}</span>
                <span className="text-muted">{t("pickUpTo", { count: MAX_STYLES })}</span>
              </legend>
              <div className="grid grid-cols-2 gap-1 sm:grid-cols-3">
                {STYLE_OPTIONS.map(([id, Icon]) => (
                  <button
                    key={id}
                    type="button"
                    aria-pressed={styles.has(id)}
                    disabled={!styles.has(id) && styles.size >= MAX_STYLES}
                    onClick={() => setStyles((s) => toggle(s, id, MAX_STYLES))}
                    className={CHOICE}
                  >
                    <Icon size={16} strokeWidth={1.5} aria-hidden />
                    {t(`style.${id}`)}
                  </button>
                ))}
              </div>
            </fieldset>
            <div className="flex flex-col gap-2">
              <p className="px-2 text-[12px] font-medium leading-4 text-body">{t("howMany")}</p>
              <div className="flex items-center gap-3 rounded-2xl bg-tile p-2">
                <span className="flex size-11 items-center justify-center rounded-lg bg-ink/4">
                  <Users size={20} strokeWidth={1.5} aria-hidden />
                </span>
                <span className="flex-1 text-[15px] font-medium">{t("servings")}</span>
                <button type="button" aria-label={t("fewer")} disabled={servings <= 1} onClick={() => setServings((n) => n - 1)} className="flex size-11 cursor-pointer items-center justify-center rounded-lg bg-ink/4 transition-[transform,background-color] hover:bg-ink/8 active:scale-[0.94] disabled:opacity-40">
                  <Minus size={18} strokeWidth={1.5} aria-hidden />
                </button>
                <output aria-live="polite" className="w-8 text-center text-[32px] font-light leading-none">
                  {servings}
                </output>
                <button type="button" aria-label={t("more")} disabled={servings >= 8} onClick={() => setServings((n) => n + 1)} className="flex size-11 cursor-pointer items-center justify-center rounded-lg bg-ink/4 transition-[transform,background-color] hover:bg-ink/8 active:scale-[0.94] disabled:opacity-40">
                  <Plus size={18} strokeWidth={1.5} aria-hidden />
                </button>
              </div>
            </div>
            <div className="flex flex-col gap-2">
              <p className="flex justify-between px-2 text-[12px] leading-4">
                <span className="font-medium text-body">{t("useFirst")}</span>
                <span className="text-muted">{t("fromKitchen")}</span>
              </p>
              <ul className="flex flex-wrap gap-1 px-1">
                {items
                  .filter((i) => i.freshness === "Semi-Fresh")
                  .map((i) => (
                    <li key={i.id} className="flex items-center gap-1.5 rounded-full bg-tile py-1.5 pl-2.5 pr-3 text-[12px] font-medium">
                      <span aria-hidden className="size-2 rounded-full bg-semi" />
                      {i.name}
                    </li>
                  ))}
              </ul>
            </div>
          </>
        ) : null}

        {step === 2 ? (
          suggest.isPending ? (
            <p role="status" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("ranking")}</p>
          ) : suggest.isError ? (
            <p role="alert" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-rotten-ink">{t("failed")}</p>
          ) : results.length === 0 ? (
            <p className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("none")}</p>
          ) : (
            <ul className="grid gap-1 md:grid-cols-[repeat(auto-fit,minmax(0,1fr))]">
              {results.map((r, i) => {
                const best = i === 0;
                const uses = [...r.matched_ingredients, ...r.missing_ingredients];
                const urgent = r.matched_ingredients.filter((u) => u.use_soon && u.entry_id);
                return (
                  // Concentric: card 16 with p-2, so the button inside is 8
                  <li key={r.recipe_id} className={`recipe-card flex flex-col gap-2 rounded-2xl bg-tile p-2 ${best ? "ring-1 ring-ink" : ""}`}>
                    <div className="flex flex-1 flex-col gap-3 p-2">
                      <div className="flex items-end gap-2">
                        <span className="match-figure text-[32px] font-light leading-none tabular-nums" data-value={r.match_percentage}>
                          {r.match_percentage}%
                        </span>
                        <span className="flex-1 text-[12px] leading-4 text-body">{t("match")}</span>
                        {best ? <span className="rounded-full bg-lime px-2 py-0.5 text-[12px] font-medium">{t("best")}</span> : null}
                      </div>
                      <h4 className="text-[15px] font-medium leading-5">{r.name}</h4>
                      <p className="flex items-center gap-1.5 text-[12px] text-body">
                        <Clock size={14} strokeWidth={1.5} aria-hidden />
                        {t("timeFor", { minutes: r.prep_time_minutes, servings: r.servings })}
                      </p>
                      <ul className="flex flex-col gap-1.5 text-[12px] leading-4">
                        {uses.map((u) => (
                          <li key={u.food_item_id} className={`flex items-center gap-2 ${u.use_soon ? "text-semi-ink" : u.entry_id ? "text-body" : "text-muted"}`}>
                            <span aria-hidden className={`size-1.5 rounded-full ${u.use_soon ? "bg-semi" : u.entry_id ? "bg-fresh" : "bg-ink/20"}`} />
                            {u.name}
                            {u.quantity !== null ? ` · ${+u.quantity.toFixed(2)} ${u.unit ?? ""}` : ""}
                            {u.use_soon ? ` · ${t("useSoon")}` : u.entry_id ? "" : ` · ${t("toBuy")}`}
                          </li>
                        ))}
                      </ul>
                      <hr className="border-ink/8" />
                      <ol className="flex flex-col gap-2 text-[13px] leading-5">
                        {r.instructions.map((s, n) => (
                          <li key={s} className="flex gap-2">
                            <span className="font-medium text-muted">{n + 1}</span>
                            {s}
                          </li>
                        ))}
                      </ol>
                    </div>
                    {r.missing_ingredients.length ? (
                      <button
                        type="button"
                        onClick={() => toList.mutate(r)}
                        disabled={toList.isPending || listed === r.recipe_id}
                        className={`${BTN} rounded-lg border border-ink/8 bg-white text-[13px] hover:bg-pill disabled:opacity-60`}
                      >
                        {listed === r.recipe_id ? <Check size={16} strokeWidth={1.5} aria-hidden /> : <Plus size={16} strokeWidth={1.5} aria-hidden />}
                        {listed === r.recipe_id ? t("onList") : t("addToList", { count: r.missing_ingredients.length })}
                      </button>
                    ) : null}
                    <button
                      type="button"
                      onClick={() => {
                        // Outcome "consumed" (UC5) for the use-soon items this recipe used up
                        for (const u of urgent) if (u.entry_id) consumeFood(u.entry_id);
                        setCooked(r.name);
                      }}
                      disabled={cooked === r.name}
                      className={`${BTN} rounded-lg ${best ? "bg-ink text-white hover:bg-ink/85" : "border border-ink/8 bg-white hover:bg-pill"} disabled:opacity-60`}
                    >
                      {cooked === r.name ? <Check size={16} strokeWidth={1.5} aria-hidden /> : null}
                      {cooked === r.name ? t("cooked", { count: urgent.length }) : t("cookedThis")}
                    </button>
                  </li>
                );
              })}
            </ul>
          )
        ) : null}
      </div>

      <div className="drawer-row flex items-center gap-2">
        {step > 0 ? (
          <button type="button" onClick={() => go(step - 1)} className={`${BTN} border border-ink/8 bg-tile hover:bg-pill`}>
            <ArrowLeft size={16} strokeWidth={1.5} aria-hidden />
            {step === 2 ? t("change") : t("back")}
          </button>
        ) : null}
        <span className="flex-1 text-right text-[12px] text-muted">
          {step === 2 ? t("rankedNote") : t("stepOf", { n: step + 1, total: STEPS.length })}
        </span>
        {step < 2 ? (
          <button type="button" disabled={step === 0 && tools.size === 0} onClick={() => go(step + 1)} className={`${BTN} bg-ink text-white hover:bg-ink/85 disabled:opacity-40`}>
            {step === 0 ? t("nextTaste") : t("show")}
            <ArrowRight size={16} strokeWidth={1.5} aria-hidden />
          </button>
        ) : null}
      </div>
    </div>
  );
}
