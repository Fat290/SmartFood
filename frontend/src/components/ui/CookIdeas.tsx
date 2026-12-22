"use client";

import { useDeferredValue, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ArrowLeft,
  ArrowRight,
  CalendarPlus,
  Camera,
  Check,
  ChefHat,
  CloudFog,
  Cookie,
  CookingPot,
  Drumstick,
  ExternalLink,
  Flame,
  Heart,
  HeartPulse,
  Heater,
  Lock,
  Microwave,
  Plus,
  Salad,
  Search,
  SlidersHorizontal,
  Soup,
  Sparkles,
  Timer,
  Users,
  Wheat,
  Wind,
  Zap,
  type LucideIcon,
} from "lucide-react";
import { useTranslations } from "next-intl";
import {
  cookCookMealDraftOptions,
  cookListCookIdeasOptions,
  cookListCookIdeasQueryKey,
  cookListCookPicksOptions,
  cookListCookPicksQueryKey,
  cookListLibraryOptions,
  cookMealCookedMutation,
  cookOpenLibraryRecipeMutation,
  cookPickCookDishesMutation,
  cookSaveCookIdeaMutation,
  cookUploadCookPhotoMutation,
  usersReadKitchenProfileOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { inventoryConsumeEntry, shoppingAddItem } from "@/lib/api/generated/sdk.gen";
import type { CookAsk, CookDishRead, CookIdeasRead, CookIngredientRead, LibraryCardRead, PickAsk, PickCardRead, PicksRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { preparePhoto } from "@/lib/image";
import { quietly } from "@/lib/notices";
import { gsap, motionDuration, popIn, useGSAP } from "@/lib/motion";
import { planAhead, canCook, type Slot } from "@/lib/plan";
import { isoDay } from "@/components/ui/MealLog";
import { Bone } from "@/components/ui/Skeleton";
import { PlaceDish, useWhen } from "@/components/ui/WeekPanes";
import { StepText } from "@/components/ui/StepText";
import { useFoodStore } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

type Style = CookDishRead["style"];
/** Card art per dish style (user decision 2026-12-05: icon and colour, the user's own photo once cooked) */
const STYLE: Record<Style, [LucideIcon, string]> = {
  soup: [Soup, "bg-sage/15 text-sage"],
  stirfry: [Flame, "bg-semi/15 text-semi-ink"],
  braise: [CookingPot, "bg-soon/15 text-soon-ink"],
  steam: [CloudFog, "bg-ink/6 text-body"],
  grill: [Drumstick, "bg-rotten/12 text-rotten-ink"],
  salad: [Salad, "bg-fresh/15 text-fresh-ink"],
  rice_noodle: [Wheat, "bg-lime/60 text-ink"],
  other: [ChefHat, "bg-tile text-body"],
};
// Tool and wanted-style ids come from the backend schema (POST /cook/ideas), so they cannot drift
type Tool = NonNullable<CookAsk["equipment"]>[number];
type Wanted = NonNullable<CookAsk["styles"]>[number];
const TOOL_OPTIONS: [Tool, LucideIcon][] = [
  ["pan", Flame],
  ["airfryer", Wind],
  ["microwave", Microwave],
  ["steamer", Soup],
  ["ricecooker", CookingPot],
  ["hob", Zap],
  ["oven", Heater],
];
const STYLE_OPTIONS: [Wanted, LucideIcon][] = [
  ["quick", Timer],
  ["light", HeartPulse],
  ["soup", Soup],
  ["stirfry", Flame],
  ["snack", Cookie],
];
const STEPS = ["tools", "taste", "dishes"] as const;
const MAX_STYLES = 2;
const CHOICE =
  "flex h-14 cursor-pointer items-center gap-2 rounded-2xl bg-tile px-3 text-left text-[13px] text-ink ring-1 ring-inset ring-ink/8 transition-[transform,background-color] hover:bg-pill active:scale-[0.97] aria-pressed:bg-ink aria-pressed:text-white aria-pressed:font-medium aria-pressed:ring-0 disabled:cursor-not-allowed disabled:opacity-40";
const PEOPLE = [1, 2, 3, 4, 5, 6];
const PAGE = 15; // best fits first; "Show more" adds as many (user decision 2026-12-20)
const TIMES = [15, 30, 60];
const CHIP =
  "flex min-h-9 cursor-pointer items-center justify-center rounded-full px-2.5 @lg:px-3 text-[13px] font-medium tabular-nums transition-[transform,background-color] active:scale-[0.96] bg-white/60 ring-1 ring-inset ring-ink/8 hover:bg-white aria-pressed:bg-ink aria-pressed:text-white aria-pressed:ring-0";
const BTN = "flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-full px-5 text-[14px] font-medium transition-[transform,background-color,opacity] active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50";
const round2 = (n: number) => Math.round(n * 100) / 100;
/** An amount for `people`, scaled from the servings the AI wrote the dish for */
const scaled = (i: CookIngredientRead, factor: number) => (i.quantity === null ? null : round2(i.quantity * factor));

/** Cook tab (redesign 2026-12-05, steps back by user decision the same day): 1 the tools for this meal (from Settings,
 * changeable), 2 the kind of dish, people, time and a wish in their words, 3 the recipe library (user decision
 * 2026-12-19, in place of six AI dishes): the AI's 15 picks with a reason each (2026-12-20), then the rest in the code's
 * order (use-soon food first), searchable by name. Opening one copies it into the
 * user's dishes (the backend), so the heart, the week menu and "cooked" work as before. */
export function CookIdeas() {
  const t = useTranslations("cook");
  const tool = useTranslations("tools");
  const queryClient = useQueryClient();
  const profile = useQuery(usersReadKitchenProfileOptions());
  // Use-soon food by name ("Orange ×3" for three entries)
  const soonItems = useFoodStore((s) => s.items).filter((i) => i.freshness === "Semi-Fresh");
  const useFirst = [...new Map(soonItems.map((i) => [i.name, soonItems.filter((j) => j.name === i.name).length]))];
  const ideas = useQuery(cookListCookIdeasOptions());
  const all = ideas.data?.dishes ?? [];
  const picks = useQuery(cookListCookPicksOptions());
  const pick = useMutation({ ...cookPickCookDishesMutation(), onSuccess: (d) => queryClient.setQueryData(cookListCookPicksQueryKey(), d) });
  const hasDishes = all.length > 0 || Boolean(picks.data?.items.length);

  const [picked, setStep] = useState<number | null>(null); // null: the dishes when there are some, else step 1
  const step = picked ?? (hasDishes ? 2 : 0);
  const [chosenTools, setTools] = useState<Set<Tool> | null>(null); // null: the tools saved in Settings
  const tools = chosenTools ?? new Set<Tool>(profile.data?.equipment?.length ? profile.data.equipment : ["pan", "microwave", "ricecooker", "hob"]);
  const [styles, setStyles] = useState<Set<Wanted>>(() => new Set());
  const [people, setPeople] = useState<number | null>(null); // null: the household size from Settings
  const servings = people ?? Math.min(6, Math.max(1, profile.data?.household_size ?? 2));
  const [minutes, setMinutes] = useState<number | null>(null); // null: any time
  const [wish, setWish] = useState("");
  const [savedOnly, setSavedOnly] = useState(false);
  const openId = useSceneStore((s) => s.cookDish); // in the store: Home's "cook now" card opens a dish too
  const setOpenId = useSceneStore((s) => s.openDish);

  const [query, setQuery] = useState("");
  const q = useDeferredValue(query.trim());
  const [vietnamese, setVietnamese] = useState(false);
  const [limit, setLimit] = useState(PAGE);
  // The choices the picks were made for (also after a reload), else those on screen
  const asked: PickAsk = picks.data?.ask ?? { equipment: [...tools], styles: [...styles], max_minutes: minutes };
  const pickCards = q ? [] : (picks.data?.items ?? []).filter((c) => !vietnamese || c.vietnamese);
  const pickIds = new Set(pickCards.map((c) => c.recipe_id));
  const library = useQuery({
    // as many more as the picks may take out of it again
    ...cookListLibraryOptions({ query: { q, equipment: asked.equipment, styles: asked.styles, max_minutes: asked.max_minutes, vietnamese, limit: Math.min(60, limit + pickIds.size) } }),
    enabled: step === 2 && !savedOnly,
    placeholderData: (previous) => previous, // "show more" keeps the cards on screen while the longer page loads
  });
  const openRecipe = useMutation({
    ...cookOpenLibraryRecipeMutation(),
    onSuccess: (d) => {
      // As the backend did: the copy takes the place of the dishes not saved
      queryClient.setQueryData<CookIdeasRead>(cookListCookIdeasQueryKey(), (old) => old && { ...old, dishes: [...old.dishes.filter((x) => x.saved && x.id !== d.id), d] });
      setOpenId(d.id);
    },
  });
  const ask = (body: PickAsk) => {
    setSavedOnly(false);
    setLimit(PAGE);
    setStep(2);
    pick.mutate({ body });
  };
  const generate = () => ask({ equipment: [...tools], styles: [...styles], max_minutes: minutes, wish: wish.trim() });
  const restart = () => {
    setOpenId(null);
    setStep(0);
  };
  const toggle = <T,>(set: Set<T>, value: T, max = Infinity) => {
    const next = new Set(set);
    if (next.has(value)) next.delete(value);
    else if (next.size < max) next.add(value);
    return next;
  };

  const shown = all.filter((d) => d.saved);
  const rest = (library.data?.items ?? []).filter((c) => !pickIds.has(c.recipe_id));
  const cards: (LibraryCardRead | PickCardRead)[] = [...pickCards, ...rest].slice(0, limit);
  const open = all.find((d) => d.id === openId);
  const root = useRef<HTMLDivElement>(null);
  useGSAP(
    () => {
      gsap.to(".step-fill", { scaleX: (i: number) => (i <= step ? 1 : 0), duration: motionDuration(0.45), ease: "power3.inOut", stagger: 0.06 });
      if (step === 2) popIn(".dish-card", { stagger: 0.03 });
      else popIn(".step-in", { stagger: 0.04 });
    },
    { dependencies: [step, library.data?.total, picks.data, q, savedOnly, openId === null], scope: root },
  );

  if (open) return <DishDetail dish={open} servings={servings} onBack={() => setOpenId(null)} />;

  return (
    <div ref={root} className="flex flex-col gap-4">
      {/* Personal, unlike the kitchen's menu beside it (user decision 2026-12-22) */}
      <p className="-mt-1 flex items-center gap-1.5 px-1 text-[12px] leading-4 text-body">
        <Lock size={13} strokeWidth={1.5} aria-hidden className="shrink-0" />
        {t("onlyYou")}
      </p>
      <ol className="grid grid-cols-3 gap-1 px-1" aria-label={t("stepsLabel")}>
        {STEPS.map((label, i) => (
          <li key={label} aria-current={i === step ? "step" : undefined} className="flex flex-col gap-2">
            <span className="h-1 overflow-hidden rounded-full bg-ink/8">
              <span className="step-fill block h-full origin-left rounded-full bg-ink" style={{ transform: `scaleX(${i <= step ? 1 : 0})` }} />
            </span>
            <span className={`text-[12px] leading-4 ${i === step ? "font-medium text-ink" : "text-ink"}`}>
              {i + 1}&nbsp;&nbsp;{t(`step.${label}`)}
            </span>
          </li>
        ))}
      </ol>

      {step === 0 ? (
        <>
          <fieldset className="step-in flex flex-col gap-2">
            <legend className="flex w-full flex-wrap justify-between gap-x-3 gap-y-0.5 px-1 pb-2 text-[12px] leading-4">
              <span className="font-medium text-body">{t("whichTools")}</span>
              <span>{t("picked", { count: tools.size, total: TOOL_OPTIONS.length })}</span>
            </legend>
            <div className="grid grid-cols-2 gap-1.5 @lg:grid-cols-3">
              {TOOL_OPTIONS.map(([id, Icon]) => (
                <button key={id} type="button" aria-pressed={tools.has(id)} onClick={() => setTools(toggle(tools, id))} className={CHOICE}>
                  <Icon size={16} strokeWidth={1.5} aria-hidden />
                  {tool(id)}
                </button>
              ))}
            </div>
            <p className="px-1 text-[12px] leading-4">{t("toolsNote")}</p>
          </fieldset>
          <div className="step-in flex items-center justify-end gap-2">
            {hasDishes ? (
              <button type="button" onClick={() => setStep(2)} className={`${BTN} bg-white ring-1 ring-inset ring-ink/8 hover:bg-pill`}>
                {t("toDishes")}
              </button>
            ) : null}
            <button type="button" disabled={!tools.size} onClick={() => setStep(1)} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
              {t("nextTaste")}
              <ArrowRight size={16} strokeWidth={1.5} aria-hidden />
            </button>
          </div>
        </>
      ) : null}

      {step === 1 ? (
        <>
          <fieldset className="step-in flex flex-col gap-2">
            <legend className="flex w-full flex-wrap justify-between gap-x-3 gap-y-0.5 px-1 pb-2 text-[12px] leading-4">
              <span className="font-medium text-body">{t("whichMeal")}</span>
              <span>{t("pickUpTo", { count: MAX_STYLES })}</span>
            </legend>
            <div className="grid grid-cols-2 gap-1.5 @lg:grid-cols-3">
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
          <label className="step-in flex flex-col gap-2">
            <span className="px-1 text-[12px] font-medium leading-4 text-body">{t("wish")}</span>
            <input
              value={wish}
              maxLength={200}
              onChange={(e) => setWish(e.target.value)}
              placeholder={t("wishHint")}
              className="min-h-11 rounded-2xl bg-white/60 px-3 text-[14px] outline-none ring-1 ring-inset ring-ink/8 placeholder:text-muted focus:ring-ink/30"
            />
          </label>
          <div role="group" aria-label={t("people")} className="step-in flex flex-wrap items-center gap-1.5">
            <span className="flex w-6 items-center text-body @lg:w-20 @lg:text-[12px] @lg:font-medium">
              <Users size={16} strokeWidth={1.5} aria-hidden className="@lg:hidden" />
              <span className="@max-lg:sr-only">{t("people")}</span>
            </span>
            {PEOPLE.map((n) => (
              <button key={n} type="button" aria-pressed={servings === n} onClick={() => setPeople(n)} className={`${CHIP} min-w-9 px-0`}>
                {n}
              </button>
            ))}
          </div>
          <div role="group" aria-label={t("time")} className="step-in flex flex-wrap items-center gap-1.5">
            <span className="flex w-6 items-center text-body @lg:w-20 @lg:text-[12px] @lg:font-medium">
              <Timer size={16} strokeWidth={1.5} aria-hidden className="@lg:hidden" />
              <span className="@max-lg:sr-only">{t("time")}</span>
            </span>
            {TIMES.map((m) => (
              <button key={m} type="button" aria-pressed={minutes === m} onClick={() => setMinutes(m)} className={CHIP}>
                {t("timeMax", { minutes: m })}
              </button>
            ))}
            <button type="button" aria-pressed={minutes === null} onClick={() => setMinutes(null)} className={CHIP}>
              {t("timeAny")}
            </button>
          </div>
          {useFirst.length ? (
            <div className="step-in flex flex-col gap-2">
              <p className="flex justify-between px-1 text-[12px] leading-4">
                <span className="font-medium text-body">{t("useFirst")}</span>
                <span className="text-muted">{t("fromKitchen")}</span>
              </p>
              <ul className="flex flex-wrap gap-1">
                {useFirst.map(([name, count]) => (
                  <li key={name} className="flex items-center gap-1.5 rounded-full bg-tile py-1.5 pl-2.5 pr-3 text-[12px] font-medium">
                    <span aria-hidden className="size-2 rounded-full bg-semi" />
                    {name}
                    {count > 1 ? <span className="text-body">×{count}</span> : null}
                  </li>
                ))}
              </ul>
            </div>
          ) : null}
          <div className="step-in flex items-center justify-between gap-2">
            <button type="button" onClick={() => setStep(0)} className={`${BTN} bg-white ring-1 ring-inset ring-ink/8 hover:bg-pill`}>
              <ArrowLeft size={16} strokeWidth={1.5} aria-hidden />
              {t("prev")}
            </button>
            <button type="button" onClick={generate} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
              {t("showDishes")}
              <ArrowRight size={16} strokeWidth={1.5} aria-hidden />
            </button>
          </div>
        </>
      ) : null}

      {step === 2 ? (
        <>
          <div className="flex flex-wrap items-center gap-2">
            <label className="flex min-h-10 min-w-0 flex-[1_1_12rem] items-center gap-2 rounded-full bg-white/60 px-3 ring-1 ring-inset ring-ink/8 focus-within:ring-ink/30">
              <Search size={15} strokeWidth={1.5} aria-hidden className="shrink-0 text-body" />
              <span className="sr-only">{t("search")}</span>
              <input
                type="search"
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  setSavedOnly(false);
                  setLimit(PAGE);
                }}
                placeholder={t("searchHint")}
                className="min-w-0 flex-1 bg-transparent text-[14px] outline-none placeholder:text-muted"
              />
            </label>
            <button type="button" onClick={restart} className={`${BTN} min-h-10 bg-ink px-4 text-white hover:bg-ink/85`}>
              <SlidersHorizontal size={15} strokeWidth={1.5} aria-hidden />
              {t("change")}
            </button>
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              aria-pressed={vietnamese && !savedOnly}
              onClick={() => {
                setVietnamese((v) => !v);
                setSavedOnly(false);
                setLimit(PAGE);
              }}
              className={CHIP}
            >
              {t("vietnamese")}
            </button>
            <button type="button" aria-pressed={savedOnly} onClick={() => setSavedOnly((v) => !v)} className={`${CHIP} gap-1.5`}>
              <Heart size={14} strokeWidth={1.5} aria-hidden className={savedOnly ? "fill-current" : ""} />
              {t("saved", { count: shown.length })}
            </button>
          </div>
          {!q && !savedOnly && !pick.isPending ? <PickNote picks={picks.data} failed={pick.isError} onAgain={() => ask(picks.data?.ask ?? asked)} /> : null}
          {openRecipe.isError ? (
            <p role="alert" className="rounded-2xl bg-tile p-3 text-[13px] leading-5 text-rotten-ink">
              {"detail" in openRecipe.error ? errorText(openRecipe.error) : t("failed")}
            </p>
          ) : null}
          {savedOnly ? (
            shown.length ? (
              <ul className="grid grid-cols-2 gap-2 @lg:grid-cols-3">
                {shown.map((d) => (
                  <DishCard key={d.id} dish={d} onOpen={() => setOpenId(d.id)} />
                ))}
              </ul>
            ) : (
              <p className="rounded-2xl bg-tile p-3 text-[13px] leading-5 text-body">{t("noneSaved")}</p>
            )
          ) : pick.isPending || library.isPending ? (
            <ul aria-hidden className="grid grid-cols-2 gap-2 @lg:grid-cols-3">
              {Array.from({ length: 6 }, (_, i) => (
                <li key={i} className="flex flex-col gap-2 rounded-2xl bg-tile p-2">
                  <Bone i={i} className="aspect-16/10 w-full rounded-xl" />
                  <Bone i={i} className="h-4 w-3/4 rounded-full" />
                  <Bone i={i} className="h-3 w-1/2 rounded-full" />
                </li>
              ))}
            </ul>
          ) : library.isError ? (
            <p role="alert" className="rounded-2xl bg-tile p-3 text-[13px] leading-5 text-rotten-ink">
              {t("failed")}
            </p>
          ) : cards.length ? (
            <>
              <ul className="grid grid-cols-2 gap-2 @lg:grid-cols-3">
                {cards.map((c) => (
                  <LibraryCard key={c.recipe_id} card={c} busy={openRecipe.isPending} onOpen={() => openRecipe.mutate({ path: { recipe_id: c.recipe_id } })} />
                ))}
              </ul>
              {cards.length < pickCards.length + rest.length || library.data.total > library.data.items.length ? (
                <button type="button" disabled={library.isFetching} onClick={() => setLimit((n) => n + PAGE)} className={`${BTN} min-h-10 self-center bg-white ring-1 ring-inset ring-ink/8 hover:bg-pill`}>
                  {t("showMore")}
                </button>
              ) : null}
            </>
          ) : (
            <p className="rounded-2xl bg-tile p-3 text-[13px] leading-5 text-body">{t("noMatch")}</p>
          )}
        </>
      ) : null}
      <p className="px-1 text-[12px] leading-4">{t("note")}</p>
    </div>
  );
}

/** The heart: keeps a dish across new batches */
function SaveButton({ dish, className = "" }: { dish: CookDishRead; className?: string }) {
  const t = useTranslations("cook");
  const queryClient = useQueryClient();
  const save = useMutation({ ...cookSaveCookIdeaMutation(), onSuccess: () => queryClient.invalidateQueries({ queryKey: cookListCookIdeasQueryKey() }) });
  const on = save.isPending ? !dish.saved : dish.saved; // answers the tap at once
  return (
    <button
      type="button"
      aria-pressed={on}
      aria-label={t(on ? "unsave" : "save", { name: dish.name })}
      disabled={save.isPending}
      onClick={(e) => {
        e.stopPropagation();
        save.mutate({ path: { idea_id: dish.id }, body: { saved: !dish.saved } });
      }}
      className={`flex size-9 cursor-pointer items-center justify-center rounded-full bg-white/85 text-ink shadow-sm transition-transform active:scale-90 ${className}`}
    >
      <Heart size={16} strokeWidth={1.5} aria-hidden className={on ? "fill-rotten text-rotten" : ""} />
    </button>
  );
}

function DishArt({ dish, className = "" }: { dish: Pick<CookDishRead, "style" | "photo_url" | "image_url">; className?: string }) {
  const [Icon, tone] = STYLE[dish.style];
  const src = dish.photo_url ?? dish.image_url;
  const [broken, setBroken] = useState<string | null>(null); // a source site's photo that failed: the dish's icon instead
  return src && src !== broken ? (
    // eslint-disable-next-line @next/next/no-img-element -- the user's own photo, or the library recipe's from its source site
    <img src={src} alt="" loading="lazy" referrerPolicy="no-referrer" onError={() => setBroken(src)} className={`object-cover ${className}`} />
  ) : (
    <span aria-hidden className={`flex items-center justify-center ${tone} ${className}`}>
      <Icon size={36} strokeWidth={1.5} />
    </span>
  );
}

/** A library recipe (user decision 2026-12-19): photo, time, fresh food at home, one serving's kcal from USDA */
function LibraryCard({ card, busy, onOpen }: { card: LibraryCardRead | PickCardRead; busy: boolean; onOpen: () => void }) {
  const t = useTranslations("cook");
  return (
    <li className="dish-card">
      <button
        type="button"
        disabled={busy}
        onClick={onOpen}
        className="flex w-full cursor-pointer flex-col gap-2 rounded-2xl bg-tile p-2 text-left transition-[transform,background-color] hover:bg-pill active:scale-[0.98] disabled:cursor-wait"
      >
        <DishArt dish={{ style: card.style, photo_url: null, image_url: card.image_url }} className="aspect-16/10 w-full rounded-xl" />
        <span className="line-clamp-2 min-h-10 px-1 text-[14px] font-medium leading-5">{card.name}</span>
        {"reason" in card && card.reason ? (
          <span className="flex gap-1.5 px-1 text-[12px] leading-4 text-ink">
            <Sparkles size={13} strokeWidth={1.5} aria-hidden className="mt-0.5 shrink-0 text-sage" />
            <span className="line-clamp-2">{card.reason}</span>
          </span>
        ) : null}
        <span className="flex flex-wrap items-center gap-x-1.5 px-1 text-[12px] leading-4 text-body">
          <Timer size={13} strokeWidth={1.5} aria-hidden />
          {t("minutes", { minutes: card.minutes })} · {t("atHome", { have: card.have, total: card.need })}
          {card.kcal !== null ? <span className="tabular-nums">· {t("kcal", { kcal: Math.round(card.kcal) })}</span> : null}
        </span>
        {card.use_soon ? (
          <span className="mx-1 mb-0.5 flex w-fit items-center gap-1.5 rounded-full bg-semi/12 px-2 py-0.5 text-[12px] font-medium leading-4 text-semi-ink">
            <span aria-hidden className="size-1.5 rounded-full bg-semi" />
            {t("usesSoon", { count: card.use_soon })}
          </span>
        ) : null}
      </button>
    </li>
  );
}

/** Why the list is in the code's order (no AI, today's picks used up, a failure), or that the kitchen changed since */
function PickNote({ picks, failed, onAgain }: { picks: PicksRead | undefined; failed: boolean; onAgain: () => void }) {
  const t = useTranslations("cook");
  const note = failed ? "failed" : picks?.note;
  const text = note ? t(`pickNote.${note}`) : picks?.stale ? t("pickStale") : null;
  if (!text) return null;
  return (
    <p className="flex flex-wrap items-center justify-between gap-2 rounded-2xl bg-tile py-2 pl-3 pr-2 text-[13px] leading-5 text-body">
      {text}
      {note === "unavailable" ? null : (
        <button type="button" onClick={onAgain} className={`${BTN} min-h-9 bg-white px-4 text-[13px] ring-1 ring-inset ring-ink/8 hover:bg-pill`}>
          {t(note ? "pickRetry" : "pickAgain")}
        </button>
      )}
    </p>
  );
}

function DishCard({ dish, onOpen }: { dish: CookDishRead; onOpen: () => void }) {
  const t = useTranslations("cook");
  const counted = dish.ingredients.filter((i) => !i.staple || i.entry_id);
  const have = counted.filter((i) => i.entry_id).length;
  const soon = dish.ingredients.filter((i) => i.use_soon);
  return (
    <li className="dish-card relative">
      <button type="button" onClick={onOpen} className="flex w-full cursor-pointer flex-col gap-2 rounded-2xl bg-tile p-2 text-left transition-[transform,background-color] hover:bg-pill active:scale-[0.98]">
        <DishArt dish={dish} className="aspect-16/10 w-full rounded-xl" />
        <span className="line-clamp-2 min-h-10 px-1 text-[14px] font-medium leading-5">{dish.name}</span>
        <span className="flex items-center gap-1.5 px-1 text-[12px] leading-4 text-body">
          <Timer size={13} strokeWidth={1.5} aria-hidden />
          {t("minutes", { minutes: dish.minutes })} · {t("atHome", { have, total: counted.length })}
        </span>
        {soon.length ? (
          <span className="mx-1 mb-0.5 flex w-fit items-center gap-1.5 rounded-full bg-semi/12 px-2 py-0.5 text-[12px] font-medium leading-4 text-semi-ink">
            <span aria-hidden className="size-1.5 rounded-full bg-semi" />
            {t("usesSoon", { count: soon.length })}
          </span>
        ) : null}
      </button>
      <SaveButton dish={dish} className="absolute right-3.5 top-3.5" />
    </li>
  );
}

function DishDetail({ dish, servings, onBack }: { dish: CookDishRead; servings: number; onBack: () => void }) {
  const t = useTranslations("cook");
  const u = useTranslations("scanner");
  const queryClient = useQueryClient();
  const factor = servings / dish.servings;
  const home = dish.ingredients.filter((i) => i.entry_id);
  const buy = dish.ingredients.filter((i) => !i.entry_id && !i.staple);
  const staples = dish.ingredients.filter((i) => !i.entry_id && i.staple);
  const [cooking, setCooking] = useState(false);
  const when = useWhen();
  const [placing, setPlacing] = useState<DOMRect | null>(null); // the button pressed: the meals open beside it
  const [placed, setPlaced] = useState<{ day: string; slot: Slot } | null>(null);
  const amount = (i: CookIngredientRead) => {
    const q = scaled(i, factor);
    return q === null ? "" : `${q} ${i.unit ? u(`unit.${i.unit}`) : ""}`.trim();
  };
  const toCart = useMutation({
    mutationFn: () =>
      Promise.all(buy.map((i) => shoppingAddItem({ body: { name: i.label, quantity: scaled(i, factor), unit: i.unit, source: "recipe" }, throwOnError: true }))),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [{ _id: "shoppingListItems" }] }),
  });
  const root = useRef<HTMLDivElement>(null);
  useGSAP(() => void popIn(".detail-in", { stagger: 0.04 }), { scope: root });

  return (
    <div ref={root} className="flex flex-col gap-4">
      <button type="button" onClick={onBack} className="detail-in flex w-fit cursor-pointer items-center gap-1.5 rounded-full bg-pill px-3 py-2 text-[13px] font-medium transition-colors hover:bg-ink/10">
        <ArrowLeft size={15} strokeWidth={1.5} aria-hidden />
        {t("back")}
      </button>
      <div className="detail-in flex items-start gap-3">
        <DishArt dish={dish} className="size-24 shrink-0 rounded-2xl" />
        <div className="flex min-w-0 flex-1 flex-col gap-1">
          <h3 className="text-[19px] font-medium leading-6">{dish.name}</h3>
          {dish.summary ? <p className="text-[13px] leading-5 text-body">{dish.summary}</p> : null}
          <p className="flex items-center gap-1.5 text-[12px] text-body">
            <Timer size={13} strokeWidth={1.5} aria-hidden />
            {t("minutes", { minutes: dish.minutes })} · {t("forPeople", { count: servings })}
          </p>
        </div>
        <SaveButton dish={dish} />
      </div>

      {cooking ? (
        <CookDone dish={dish} factor={factor} onClose={() => setCooking(false)} />
      ) : (
        <>
          <div className="grid gap-3 @lg:grid-cols-2">
            <section className="detail-in flex flex-col gap-2 rounded-2xl bg-tile p-3">
              <h4 className="text-[12px] font-medium leading-4 text-body">{t("home", { count: home.length })}</h4>
              <ul className="flex flex-col gap-1.5 text-[13px] leading-5">
                {home.map((i, n) => (
                  <li key={n} className="flex items-center gap-2">
                    <span aria-hidden className={`size-1.5 shrink-0 rounded-full ${i.use_soon ? "bg-semi" : "bg-fresh"}`} />
                    <span className="min-w-0 flex-1">{i.label}</span>
                    {i.use_soon ? <span className="text-[12px] font-medium text-semi-ink">{t("useSoon")}</span> : null}
                    <span className="shrink-0 tabular-nums text-body">{amount(i)}</span>
                  </li>
                ))}
              </ul>
              {staples.length ? <p className="border-t border-ink/6 pt-2 text-[12px] leading-4 text-muted">{t("staples", { names: staples.map((i) => i.label).join(", ") })}</p> : null}
            </section>
            <section className="detail-in flex flex-col gap-2 rounded-2xl bg-tile p-3">
              <h4 className="text-[12px] font-medium leading-4 text-body">{t("buy", { count: buy.length })}</h4>
              {buy.length ? (
                <>
                  <ul className="flex flex-col gap-1.5 text-[13px] leading-5">
                    {buy.map((i, n) => (
                      <li key={n} className="flex items-center gap-2">
                        <span aria-hidden className="size-1.5 shrink-0 rounded-full bg-ink/20" />
                        <span className="min-w-0 flex-1">{i.label}</span>
                        <span className="shrink-0 tabular-nums text-body">{amount(i)}</span>
                      </li>
                    ))}
                  </ul>
                  <button
                    type="button"
                    onClick={() => toCart.mutate()}
                    disabled={toCart.isPending || toCart.isSuccess}
                    className={`${BTN} mt-auto min-h-10 bg-white text-[13px] ring-1 ring-inset ring-ink/8 hover:bg-pill`}
                  >
                    {toCart.isSuccess ? <Check size={15} strokeWidth={1.5} aria-hidden /> : <Plus size={15} strokeWidth={1.5} aria-hidden />}
                    {toCart.isSuccess ? t("inCart") : t("addToCart", { count: buy.length })}
                  </button>
                </>
              ) : (
                <p className="text-[13px] leading-5 text-body">{t("nothingToBuy")}</p>
              )}
            </section>
          </div>

          {dish.recipe_id ? <Nutrition dish={dish} /> : null}
          <section className="detail-in flex flex-col gap-2">
            <h4 className="px-1 text-[12px] font-medium leading-4 text-body">{t("steps")}</h4>
            <ol className="flex flex-col gap-2">
              {dish.steps.map((s, n) => (
                <li key={n} className="flex gap-3 rounded-2xl bg-tile p-3 text-[14px] leading-5">
                  <span className="flex size-6 shrink-0 items-center justify-center rounded-full bg-ink text-[12px] font-medium text-white tabular-nums">{n + 1}</span>
                  <StepText text={s} />
                </li>
              ))}
            </ol>
          </section>
          <div className="detail-in grid gap-2 @lg:grid-cols-2">
            <button type="button" onClick={(e) => setPlacing(e.currentTarget.getBoundingClientRect())} className={`${BTN} bg-white ring-1 ring-inset ring-ink/8 hover:bg-pill`}>
              <CalendarPlus size={16} strokeWidth={1.5} aria-hidden />
              {t("toMenu")}
            </button>
            <button type="button" onClick={() => setCooking(true)} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
              <ChefHat size={16} strokeWidth={1.5} aria-hidden />
              {t("cooked")}
            </button>
          </div>
          <p role="status" className="flex items-center gap-1.5 px-1 text-[13px] font-medium leading-5 text-fresh-ink empty:hidden">
            {placed ? (
              <>
                <Check size={15} strokeWidth={1.5} aria-hidden />
                {t("placed", { when: when(placed.day, placed.slot) })}
              </>
            ) : null}
          </p>
          {placing ? <PlaceDish dish={dish} servings={servings} at={placing} onClose={() => setPlacing(null)} onPlaced={(day, slot) => setPlaced({ day, slot })} /> : null}
        </>
      )}
    </div>
  );
}

const SHOWN_NUTRIENTS = ["energy_kcal", "protein", "fat", "carbohydrate"] as const;

/** One serving of a library recipe (user decision 2026-12-19): kcal, protein, fat and carbohydrate summed by the
 * backend from USDA rows, marked as an estimate; none when the rows do not cover the dish. And where it comes from. */
function Nutrition({ dish }: { dish: CookDishRead }) {
  const t = useTranslations("cook");
  const n = dish.nutrition;
  return (
    <section className="detail-in flex flex-col gap-2 rounded-2xl bg-tile p-3">
      <h4 className="text-[12px] font-medium leading-4 text-body">{t("perServing")}</h4>
      {n ? (
        <dl className="grid grid-cols-4 gap-2">
          {SHOWN_NUTRIENTS.map((k) => (
            <div key={k} className="flex flex-col gap-0.5">
              <dt className="text-[12px] leading-4 text-body">{t(`nutrient.${k}`)}</dt>
              <dd className="text-[15px] font-light tabular-nums leading-5">{n[k] ? `${Math.round(Number(n[k][0]))} ${n[k][1]}` : "–"}</dd>
            </div>
          ))}
        </dl>
      ) : (
        <p className="text-[13px] leading-5 text-body">{t("noFigures")}</p>
      )}
      <p className="flex flex-wrap items-center gap-x-1.5 border-t border-ink/6 pt-2 text-[12px] leading-4 text-muted">
        {n ? t("usdaEstimate") : null}
        {dish.source_url ? (
          <a href={dish.source_url} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-1 font-medium text-body underline-offset-2 hover:underline">
            {t("source")}
            <ExternalLink size={12} strokeWidth={1.5} aria-hidden />
          </a>
        ) : null}
      </p>
    </section>
  );
}

/** "Cooked it" (user decision 2026-12-05): the kitchen food the dish took, scaled to the people, each one editable or
 * unticked; confirming takes it from the kitchen (an entry used up is recorded as used), a photo is kept on the dish,
 * then the meal can be logged in Meals with figures from USDA. */
function CookDone({ dish, factor, onClose }: { dish: CookDishRead; factor: number; onClose: () => void }) {
  const t = useTranslations("cook");
  const u = useTranslations("scanner");
  const queryClient = useQueryClient();
  const setTab = useSceneStore((s) => s.setTab);
  const setMealDraft = useSceneStore((s) => s.setMealDraft);
  const home = dish.ingredients.filter((i): i is CookIngredientRead & { entry_id: string } => i.entry_id !== null && !i.staple);
  const [rows, setRows] = useState(() =>
    home.map((i) => {
      const want = scaled(i, factor) ?? 0;
      return { on: true, amount: String(i.quantity_left !== null ? Math.min(want, i.quantity_left) : want) };
    }),
  );
  const [photo, setPhoto] = useState<File | null>(null);
  const [pickError, setPickError] = useState<string | null>(null);
  const upload = useMutation(cookUploadCookPhotoMutation());
  const markCooked = useMutation(cookMealCookedMutation());
  const deduct = useMutation({
    mutationFn: async () => {
      const failed: string[] = [];
      let taken = 0;
      for (const [n, i] of home.entries()) {
        const q = Number(rows[n].amount);
        if (!rows[n].on || !(q > 0)) continue;
        const r = await inventoryConsumeEntry({ path: { entry_id: i.entry_id }, body: { quantity_used: q } });
        if (r.error) failed.push(i.label);
        else taken += 1;
      }
      if (photo) await upload.mutateAsync({ path: { idea_id: dish.id }, body: { file: photo } }).catch(() => failed.push(t("photo")));
      // The same dish on today's menu is this one: marked too, taking nothing more from the kitchen (2026-12-13)
      const onMenu = await quietly(async () => {
        const today = isoDay(new Date());
        const { meals } = await queryClient.fetchQuery({ ...planAhead(), staleTime: 0 });
        const meal = meals.find((m) => m.day === today && canCook(m, today) && m.name.trim().toLowerCase() === dish.name.trim().toLowerCase());
        if (meal) await markCooked.mutateAsync({ path: { meal_id: meal.id }, body: { uses: [], portions: null } });
        return !!meal;
      }).catch(() => false);
      return { taken, failed, onMenu };
    },
    onSettled: () => queryClient.invalidateQueries(),
  });
  const draft = useMutation({
    mutationFn: () => queryClient.fetchQuery(cookCookMealDraftOptions({ path: { idea_id: dish.id } })),
    onSuccess: (d) => {
      setMealDraft({ draft: d, photo });
      setTab("meals");
    },
  });

  if (deduct.data)
    return (
      <section className="detail-in flex flex-col gap-3 rounded-2xl bg-tile p-4" aria-live="polite">
        <p className="flex items-center gap-2 text-[15px] font-medium">
          <Check size={18} strokeWidth={1.5} aria-hidden className="text-fresh" />
          {t("deducted", { count: deduct.data.taken })}
        </p>
        {deduct.data.failed.length ? <p className="text-[13px] leading-5 text-semi-ink">{t("deductFailed", { names: deduct.data.failed.join(", ") })}</p> : null}
        {deduct.data.onMenu ? <p className="text-[13px] leading-5 text-body">{t("menuDone")}</p> : null}
        <p className="text-[13px] leading-5 text-body">{t("logAsk")}</p>
        <div className="grid grid-cols-2 gap-2">
          <button type="button" onClick={onClose} className={`${BTN} bg-white ring-1 ring-inset ring-ink/8 hover:bg-pill`}>
            {t("later")}
          </button>
          <button type="button" disabled={draft.isPending} onClick={() => draft.mutate()} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
            {t("logMeal")}
          </button>
        </div>
        {draft.isError ? <p role="alert" className="text-[13px] text-rotten-ink">{t("failed")}</p> : null}
      </section>
    );

  return (
    <section className="detail-in flex flex-col gap-3 rounded-2xl bg-tile p-3">
      <div className="flex flex-col gap-0.5 px-1">
        <h4 className="text-[15px] font-medium leading-5">{t("review")}</h4>
        <p className="text-[12px] leading-4 text-body">{t("reviewLead")}</p>
      </div>
      <ul className="flex flex-col gap-1">
        {home.map((i, n) => (
          <li key={n} className="flex items-center gap-2 rounded-xl bg-white/60 p-2">
            <input
              type="checkbox"
              checked={rows[n].on}
              aria-label={i.label}
              onChange={(e) => setRows((rs) => rs.map((r, k) => (k === n ? { ...r, on: e.target.checked } : r)))}
              className="size-5 shrink-0 cursor-pointer accent-ink"
            />
            <span className={`min-w-0 flex-1 text-[14px] leading-5 ${rows[n].on ? "" : "text-muted line-through"}`}>
              {i.label}
              {i.quantity_left !== null ? <span className="block text-[12px] leading-4 text-body">{t("left", { amount: `${i.quantity_left} ${i.unit ? u(`unit.${i.unit}`) : ""}`.trim() })}</span> : null}
            </span>
            <input
              type="number"
              inputMode="decimal"
              min={0}
              max={i.quantity_left ?? undefined}
              step="any"
              disabled={!rows[n].on}
              value={rows[n].amount}
              aria-label={t("amountOf", { name: i.label })}
              onChange={(e) => setRows((rs) => rs.map((r, k) => (k === n ? { ...r, amount: e.target.value } : r)))}
              className="h-9 w-20 rounded-full bg-pill px-3 text-right text-[13px] tabular-nums disabled:opacity-40"
            />
            <span className="w-10 text-[12px] text-body">{i.unit ? u(`unit.${i.unit}`) : ""}</span>
          </li>
        ))}
      </ul>
      <label className="flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-full bg-white/70 px-4 text-[14px] font-medium ring-1 ring-inset ring-ink/8 transition-colors hover:bg-white has-focus-visible:outline-2 has-focus-visible:outline-ink">
        <input
          type="file"
          accept="image/jpeg,image/png,image/webp"
          className="sr-only"
          onChange={async (e) => {
            const file = e.target.files?.[0];
            e.target.value = "";
            if (!file) return;
            const ready = await preparePhoto(file);
            setPickError(typeof ready === "string" ? t(ready === "type" ? "photoType" : "photoSize") : null);
            if (typeof ready !== "string") setPhoto(ready);
          }}
        />
        {photo ? <Check size={16} strokeWidth={1.5} aria-hidden /> : <Camera size={16} strokeWidth={1.5} aria-hidden />}
        {photo ? t("photoTaken") : t("photo")}
      </label>
      {pickError ? <p role="alert" className="text-[13px] text-rotten-ink">{pickError}</p> : null}
      <div className="grid grid-cols-2 gap-2">
        <button type="button" onClick={onClose} className={`${BTN} bg-white ring-1 ring-inset ring-ink/8 hover:bg-pill`}>
          {t("cancel")}
        </button>
        <button type="button" disabled={deduct.isPending} onClick={() => deduct.mutate()} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
          {t("deduct")}
        </button>
      </div>
    </section>
  );
}
