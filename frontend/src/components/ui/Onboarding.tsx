"use client";

import { useEffect, useId, useRef, useState, type ReactNode } from "react";
import { keepPreviousData, useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Armchair,
  Bean,
  Bike,
  CandyOff,
  Check,
  ChefHat,
  Citrus,
  Cookie,
  CookingPot,
  Droplets,
  Dumbbell,
  Egg,
  Fan,
  Fish,
  Flame,
  Footprints,
  Heater,
  HeartPulse,
  Leaf,
  Lock,
  Mars,
  Microwave,
  Milk,
  Minus,
  Nut,
  Plus,
  Ruler,
  Salad,
  Scale,
  Shrimp,
  Soup,
  Sprout,
  UserRound,
  Venus,
  Wheat,
  WheatOff,
  X,
  Zap,
  type LucideIcon,
} from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import {
  usersReadBodyOptions,
  usersReadKitchenProfileOptions,
  usersReadMeOptions,
  usersSaveBodyMutation,
  usersUpdateKitchenProfileMutation,
  usersUpdateMeMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { usersPreviewKcal } from "@/lib/api/generated/sdk.gen";
import type { BodyProfileIn, BodyProfileRead, KitchenProfile } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";
import { useSceneStore } from "@/store/useSceneStore";

// First-run profile questions (user decisions 2026-12-20, Figma page "v11 — Onboarding"): new accounts only, before the
// tour; four steps, each skippable; "Next" saves that step at once, "Skip" saves nothing; reopened from Settings
const STEPS = ["allergy", "body", "eat", "kitchen"] as const;
type Step = (typeof STEPS)[number];
type Screen = "welcome" | Step | "done";
type Tool = NonNullable<KitchenProfile["equipment"]>[number];
type Figures = Required<{ [K in keyof BodyProfileIn]: BodyProfileIn[K] | null }>;

const ALLERGIES: [string, LucideIcon][] = [
  ["shrimp", Shrimp], ["fish", Fish], ["peanut", Bean], ["nuts", Nut], ["milk", Milk], ["egg", Egg], ["soy", Sprout], ["wheat", Wheat],
];
const DIETS: [string, LucideIcon][] = [["vegetarian", Leaf], ["vegan", Sprout], ["lowcarb", WheatOff], ["lowsugar", CandyOff]];
const TASTES: [string, LucideIcon][] = [["spicy", Flame], ["sour", Citrus], ["sweet", Cookie], ["rich", Soup], ["light", Salad]];
const GOALS: [string, LucideIcon][] = [["lose", Scale], ["fit", HeartPulse], ["muscle", Dumbbell], ["veg", Leaf]];
const TOOLS: [Tool, LucideIcon][] = [
  ["pan", CookingPot], ["hob", Flame], ["ricecooker", Soup], ["microwave", Microwave], ["airfryer", Fan], ["steamer", Droplets], ["oven", Heater],
];
const ACTIVITY: [NonNullable<BodyProfileIn["activity"]>, LucideIcon][] = [
  ["sedentary", Armchair], ["light", Footprints], ["moderate", Bike], ["active", Dumbbell], ["very_active", Zap],
];
// The picture beside each screen: a mesh from DESIGN.md and a cluster of icons
const ART: Record<Screen, [string, LucideIcon, LucideIcon[]]> = {
  welcome: ["mesh-fresh", ChefHat, [Leaf, Salad, CookingPot, HeartPulse]],
  allergy: ["mesh-spoil", Shrimp, [Nut, Milk, Egg, Wheat]],
  body: ["mesh-ripe", HeartPulse, [Ruler, Scale, Bike, Lock]],
  eat: ["mesh-fresh", Salad, [Flame, Citrus, Leaf, Dumbbell]],
  kitchen: ["mesh-fresh", CookingPot, [Microwave, Fan, Flame, UserRound]],
  done: ["mesh-fresh", Check, [ChefHat, Salad, Leaf, HeartPulse]],
};

const PILL = "flex h-11 cursor-pointer items-center justify-center gap-2 rounded-full px-5 text-[14px] font-medium transition-transform active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50";
const DARK = `${PILL} bg-ink text-white hover:bg-ink/85`;
const SOFT = `${PILL} bg-pill hover:bg-ink/10`;
const GHOST = `${PILL} px-3 hover:bg-pill`;
const LABEL = "text-[13px] font-medium leading-5";

const toggle = <T,>(list: T[], v: T) => (list.includes(v) ? list.filter((x) => x !== v) : [...list, v]);
const same = (a: string, b: string) => a.toLocaleLowerCase() === b.toLocaleLowerCase();

/** Mounted once in the app: opens by itself for an account that has not seen it, or from Settings. */
export function Onboarding() {
  const me = useQuery(usersReadMeOptions()).data;
  const again = useSceneStore((s) => s.onboarding);
  const profile = useQuery(usersReadKitchenProfileOptions());
  const body = useQuery(usersReadBodyOptions());
  const open = me?.onboarded === false || again;
  if (!open || !profile.data || !body.data) return null;
  return <Flow profile={profile.data} body={body.data} first={me?.onboarded === false} />;
}

function Flow({ profile, body, first }: { profile: KitchenProfile; body: BodyProfileRead; first: boolean }) {
  const t = useTranslations("onboarding");
  const s = useTranslations("settings");
  const tool = useTranslations("tools");
  const format = useFormatter();
  const queryClient = useQueryClient();
  const dialog = useRef<HTMLDialogElement>(null);
  const heading = useRef<HTMLHeadingElement>(null);
  const titleId = useId();
  const [screen, setScreen] = useState<Screen>(first ? "welcome" : "allergy");
  const [saved, setSaved] = useState<Partial<Record<Step, boolean>>>({}); // false: skipped
  const [error, setError] = useState<unknown>(null);

  const [allergies, setAllergies] = useState(profile.allergies ?? []);
  const [figures, setFigures] = useState<Figures>({
    height_cm: body.height_cm ?? null, weight_kg: body.weight_kg ?? null, birth_year: body.birth_year ?? null, sex: body.sex ?? null, activity: body.activity ?? null,
  });
  const [target, setTarget] = useState<number | null>(null);
  const [diet, setDiet] = useState(profile.diet ?? []);
  const [tastes, setTastes] = useState(profile.tastes ?? []);
  const [goals, setGoals] = useState(profile.goals ?? []);
  const [tools, setTools] = useState<Tool[]>(profile.equipment ?? []);
  const [people, setPeople] = useState(profile.household_size ?? 2);

  const kitchen = useMutation(usersUpdateKitchenProfileMutation());
  const saveBody = useMutation(usersSaveBodyMutation());
  const seen = useMutation(usersUpdateMeMutation());
  const busy = kitchen.isPending || saveBody.isPending || seen.isPending;

  useEffect(() => {
    const d = dialog.current;
    if (d && !d.open) d.showModal();
  }, []);
  useGSAP(
    () => {
      gsap.from(".ob-in > *", { y: 10, autoAlpha: 0, duration: motionDuration(0.35), stagger: 0.04, clearProps: "all" });
    },
    { dependencies: [screen], scope: dialog },
  );
  useEffect(() => heading.current?.focus(), [screen]);

  /** Closed for good: a new account is marked done, also when it puts the questions off. */
  const finish = async () => {
    if (first) await seen.mutateAsync({ body: { onboarded: true } }).catch(() => undefined); // asked again next time
    await queryClient.invalidateQueries();
    useSceneStore.getState().setOnboarding(false);
  };

  const store: Record<Step, () => Promise<unknown>> = {
    allergy: () => kitchen.mutateAsync({ body: { allergies } }),
    body: async () => {
      await saveBody.mutateAsync({ body: Object.fromEntries(Object.entries(figures).filter(([, v]) => v !== null)) });
      if (target) await kitchen.mutateAsync({ body: { daily_kcal_target: target } });
    },
    eat: () => kitchen.mutateAsync({ body: { diet, tastes, goals } }),
    kitchen: () => kitchen.mutateAsync({ body: { equipment: tools, household_size: people } }),
  };
  const after = (step: Step): Screen => STEPS[STEPS.indexOf(step) + 1] ?? "done";
  const next = async (step: Step, keep: boolean) => {
    setError(null);
    if (keep) {
      try {
        await store[step]();
      } catch (e) {
        setError(e);
        return;
      }
    }
    setSaved((v) => ({ ...v, [step]: keep }));
    setScreen(after(step));
  };

  const [mesh, Main, around] = ART[screen];
  const step = STEPS.indexOf(screen as Step);
  const asking = step >= 0;

  const content: Record<Screen, ReactNode> = {
    welcome: <Welcome />,
    allergy: (
      <Choices
        options={ALLERGIES.map(([id, Icon]) => [t(`allergy.${id}`), Icon])}
        values={allergies}
        onChange={setAllergies}
        tiles
        label={t("allergy.title")}
        other={t("allergy.other")}
        quiet
      />
    ),
    body: <BodyStep figures={figures} onChange={setFigures} target={target} onTarget={setTarget} />,
    eat: (
      <div className="flex flex-col gap-5">
        <Choices options={DIETS.map(([id, Icon]) => [t(`eat.diet.${id}`), Icon])} values={diet} onChange={setDiet} tiles label={t("eat.dietLabel")} />
        <Choices options={TASTES.map(([id, Icon]) => [t(`eat.taste.${id}`), Icon])} values={tastes} onChange={setTastes} label={t("eat.tasteLabel")} other={t("eat.other")} />
        <Choices options={GOALS.map(([id, Icon]) => [t(`eat.goal.${id}`), Icon])} values={goals} onChange={setGoals} label={t("eat.goalLabel")} other={t("eat.other")} />
      </div>
    ),
    kitchen: (
      <div className="flex flex-col gap-5">
        <People value={people} onChange={setPeople} />
        <fieldset className="flex flex-col gap-2">
          <legend className={`${LABEL} pb-2`}>{t("kitchen.tools")}</legend>
          <div className="grid grid-cols-2 gap-2 @md:grid-cols-4">
            {TOOLS.map(([id, Icon]) => (
              <Tile key={id} Icon={Icon} label={tool(id)} on={tools.includes(id)} onClick={() => setTools(toggle(tools, id))} />
            ))}
          </div>
        </fieldset>
      </div>
    ),
    done: (
      <ul className="flex flex-col gap-2">
        {STEPS.map((id) => {
          const text =
            saved[id] === false
              ? t("done.skipped")
              : {
                  allergy: allergies.join(", "),
                  body: [
                    figures.height_cm && `${figures.height_cm} cm`,
                    figures.weight_kg && `${format.number(figures.weight_kg)} kg`,
                    figures.birth_year,
                    target && `${format.number(target)} ${s("kcalPerDay")}`,
                  ]
                    .filter(Boolean)
                    .join(" · "),
                  eat: [...diet, ...tastes, ...goals].join(", "),
                  kitchen: [t("kitchen.people", { n: people }), ...tools.map((x) => tool(x))].join(", "),
                }[id] || t("done.nothing");
          return (
            <li key={id} className="flex items-center gap-3 rounded-2xl bg-tile px-4 py-3">
              <span className="min-w-0 flex-1">
                <span className="block text-[14px] font-medium leading-5">{t(`${id}.short`)}</span>
                <span className={`block truncate text-[13px] leading-5 ${saved[id] === false ? "text-muted" : "text-body"}`}>{text}</span>
              </span>
              <button type="button" onClick={() => setScreen(id)} className={`${GHOST} h-9`} aria-label={`${t(saved[id] === false ? "done.add" : "done.edit")} ${t(`${id}.short`)}`}>
                {t(saved[id] === false ? "done.add" : "done.edit")}
              </button>
            </li>
          );
        })}
        {first ? <li className="pt-1 text-[13px] leading-5 text-body">{t("done.tour")}</li> : null}
      </ul>
    ),
  };

  return (
    <dialog
      ref={dialog}
      aria-labelledby={titleId}
      // Escape puts it off like "Later"
      onCancel={(e) => {
        e.preventDefault();
        void finish();
      }}
      className="m-0 h-dvh max-h-none w-full max-w-none bg-canvas p-0 backdrop:bg-transparent"
    >
      <div className="flex h-full items-center justify-center bg-[radial-gradient(60%_50%_at_15%_0%,#b5c9a680_0%,transparent_100%),radial-gradient(55%_45%_at_90%_100%,#f1dda680_0%,transparent_100%)] dark:bg-[radial-gradient(60%_50%_at_15%_0%,#b5c9a61f_0%,transparent_100%),radial-gradient(55%_45%_at_90%_100%,#f1c27624_0%,transparent_100%)] md:p-6">
        <div className="flex h-full w-full flex-col overflow-hidden bg-white/80 md:h-[min(52rem,calc(100dvh-3rem))] md:max-w-220 md:flex-row md:rounded-3xl md:shadow-[0_30px_80px_-30px_rgb(0_0_0/0.35)]">
          {/* The picture: a column on a wide screen, a banner on a phone */}
          <div aria-hidden className={`${mesh} relative flex shrink-0 overflow-hidden max-md:h-31 max-md:items-center max-md:px-4 max-md:pt-[env(safe-area-inset-top)] md:w-81 md:flex-col md:justify-between md:p-7`}>
            <span className="absolute inset-0 bg-linear-to-r from-white/85 via-white/45 to-transparent md:hidden" />
            <p className="relative text-[13px] font-semibold leading-5 text-ink max-md:flex-1">
              Smart Food Guardian
              {asking ? <span className="block font-medium text-ink/80">{t("step", { n: step + 1 })}</span> : null}
            </p>
            <Cluster Main={Main} around={around} />
            <p className="relative text-[14px] leading-5 text-white max-md:hidden">
              <span className="block font-semibold">{t("why")}</span>
              {t(`${screen}.why`)}
            </p>
          </div>

          <section className="@container flex min-h-0 flex-1 flex-col gap-4 px-6 pb-[max(1.25rem,env(safe-area-inset-bottom))] pt-6 max-md:px-3 max-md:pt-4">
            {asking ? (
              <div className="flex items-center gap-3">
                <ol aria-label={t("step", { n: step + 1 })} className="flex flex-1 gap-1.5">
                  {STEPS.map((id, i) => (
                    <li key={id} className={`h-1.5 flex-1 rounded-full ${i <= step ? "bg-ink" : "bg-ink/12"}`} />
                  ))}
                </ol>
                <button type="button" onClick={() => setScreen("done")} className={`${GHOST} h-9 text-[13px]`}>
                  {t("skipAll")}
                </button>
              </div>
            ) : null}
            <div className="ob-in flex min-h-0 flex-1 flex-col gap-4">
              <header>
                <h2 ref={heading} id={titleId} tabIndex={-1} className="text-[28px] font-light leading-9 text-ink outline-none max-md:text-[24px] max-md:leading-8">
                  {t(`${screen}.title`)}
                </h2>
                <p className="mt-1 text-[14px] leading-5 text-body">{t(`${screen}.lead`)}</p>
              </header>
              <div className="-mx-1 min-h-0 flex-1 overflow-y-auto overscroll-contain px-1 py-2 scrollbar-none masked-edges">{content[screen]}</div>
            </div>
            {error ? (
              <p role="alert" className="rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] leading-5 text-rotten-ink">
                {errorText(error)}
              </p>
            ) : null}
            <footer className="flex items-center gap-2">
              {screen === "welcome" ? (
                <>
                  <button type="button" disabled={busy} onClick={() => void finish()} className={`${GHOST} mr-auto`}>
                    {t("later")}
                  </button>
                  <button type="button" onClick={() => setScreen("allergy")} className={DARK}>
                    {t("start")}
                  </button>
                </>
              ) : screen === "done" ? (
                <button type="button" disabled={busy} onClick={() => void finish()} className={`${DARK} ml-auto`}>
                  {t("toKitchen")}
                </button>
              ) : (
                <>
                  {step > 0 ? (
                    <button type="button" onClick={() => setScreen(STEPS[step - 1])} className={GHOST}>
                      {t("back")}
                    </button>
                  ) : null}
                  <button type="button" disabled={busy} onClick={() => void next(screen as Step, false)} className={`${SOFT} ml-auto`}>
                    {t("skip")}
                  </button>
                  <button type="button" disabled={busy} onClick={() => void next(screen as Step, true)} className={DARK}>
                    {step === STEPS.length - 1 ? t("finish") : t("next")}
                  </button>
                </>
              )}
            </footer>
          </section>
        </div>
      </div>
    </dialog>
  );
}

function Cluster({ Main, around }: { Main: LucideIcon; around: LucideIcon[] }) {
  // Satellites at the corners of the main disc
  const spots = ["-left-12 -top-4", "-right-12 top-0", "-left-8 -bottom-10", "-right-10 -bottom-8"];
  return (
    <div className="relative mx-auto flex size-33 items-center justify-center max-md:mx-6 max-md:size-18">
      <span className="flex size-full items-center justify-center rounded-full bg-white text-coal shadow-[0_20px_40px_-16px_rgb(0_0_0/0.35)]">
        <Main strokeWidth={1.5} className="size-1/2" />
      </span>
      {around.map((Icon, i) => (
        <span key={i} className={`absolute ${spots[i]} flex size-12 items-center justify-center rounded-full border border-white/60 bg-white/35 text-coal backdrop-blur-md max-md:hidden`}>
          <Icon size={20} strokeWidth={1.5} />
        </span>
      ))}
    </div>
  );
}

function Welcome() {
  const t = useTranslations("onboarding");
  return (
    <ul className="flex flex-col gap-2">
      {STEPS.map((id, i) => {
        const Icon = ART[id][1];
        return (
          <li key={id} className="flex items-center gap-3 rounded-2xl bg-tile px-4 py-3">
            <span className="flex size-10 shrink-0 items-center justify-center rounded-full bg-white text-coal">
              <Icon size={18} strokeWidth={1.5} aria-hidden />
            </span>
            <span className="min-w-0 flex-1">
              <span className="block text-[14px] font-medium leading-5">
                {i + 1}. {t(`${id}.short`)}
              </span>
              <span className="block text-[13px] leading-5 text-body">{t(`${id}.lead`)}</span>
            </span>
          </li>
        );
      })}
    </ul>
  );
}

/** A square choice with an icon, ticked when on. */
function Tile({ Icon, label, on, onClick }: { Icon: LucideIcon; label: string; on: boolean; onClick: () => void }) {
  return (
    <button
      type="button"
      aria-pressed={on}
      onClick={onClick}
      className="relative flex min-h-20 cursor-pointer flex-col items-center justify-center gap-2 rounded-2xl border-[1.5px] border-transparent bg-tile px-2 py-3 text-center text-[13px] font-medium leading-4 transition-colors hover:bg-pill aria-pressed:border-ink aria-pressed:bg-white"
    >
      <span className={`flex size-10 items-center justify-center rounded-full text-coal ${on ? "bg-lime" : "bg-white"}`}>
        <Icon size={20} strokeWidth={1.5} aria-hidden />
      </span>
      {label}
      {on ? (
        <span aria-hidden className="absolute right-2 top-2 flex size-5 items-center justify-center rounded-full bg-ink text-white">
          <Check size={12} strokeWidth={2} />
        </span>
      ) : null}
    </button>
  );
}

/** Options as tiles or chips, plus what the user types (Enter or +); all stored as one list of words. */
function Choices({ options, values, onChange, tiles, label, other, quiet }: {
  options: [string, LucideIcon][]; values: string[]; onChange: (v: string[]) => void; tiles?: boolean; label: string; other?: string; quiet?: boolean;
}) {
  const t = useTranslations("onboarding");
  const s = useTranslations("settings");
  const input = useRef<HTMLInputElement>(null);
  // Options are stored by their label in the app's language; anything else was typed
  const extra = values.filter((v) => !options.some(([l]) => same(v, l)));
  const flip = (l: string) => onChange(values.some((v) => same(v, l)) ? values.filter((v) => !same(v, l)) : [...values, l]);
  const add = () => {
    const v = input.current?.value.trim().slice(0, 60);
    if (v && values.length < 20 && !values.some((x) => same(x, v))) onChange([...values, v]);
    if (input.current) input.current.value = "";
  };
  return (
    <fieldset className="flex flex-col gap-2">
      <legend className={quiet ? "sr-only" : `${LABEL} pb-2`}>{label}</legend>
      <div className={tiles ? "grid grid-cols-2 gap-2 @md:grid-cols-4" : "flex flex-wrap gap-2"}>
        {options.map(([l, Icon]) => {
          const on = values.some((v) => same(v, l));
          return tiles ? (
            <Tile key={l} Icon={Icon} label={l} on={on} onClick={() => flip(l)} />
          ) : (
            <button
              key={l}
              type="button"
              aria-pressed={on}
              onClick={() => flip(l)}
              className="flex h-10 cursor-pointer items-center gap-1.5 rounded-full border border-transparent bg-tile pl-3 pr-4 text-[14px] font-medium transition-colors hover:bg-pill aria-pressed:border-ink aria-pressed:bg-lime aria-pressed:text-coal"
            >
              <Icon size={16} strokeWidth={1.5} aria-hidden />
              {l}
            </button>
          );
        })}
      </div>
      {other ? (
        <div className="mt-1 flex flex-col gap-2">
          <div className="flex gap-2">
            <input
              ref={input}
              aria-label={`${other}: ${label}`}
              placeholder={other}
              maxLength={60}
              enterKeyHint="done"
              onKeyDown={(e) => {
                if (e.key === "Enter") {
                  e.preventDefault();
                  add();
                }
              }}
              className="field rounded-full! px-4 text-[16px] md:text-[14px]"
            />
            <button type="button" onClick={add} aria-label={t("add")} className="flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full bg-ink text-white hover:bg-ink/85">
              <Plus size={18} strokeWidth={1.5} aria-hidden />
            </button>
          </div>
          {extra.length ? (
            <ul className="flex flex-wrap gap-1.5">
              {extra.map((v) => (
                <li key={v} className="inline-flex h-8 items-center gap-1 rounded-full bg-ink pl-3 pr-1 text-[13px] font-medium text-white">
                  {v}
                  <button type="button" onClick={() => onChange(values.filter((x) => x !== v))} aria-label={s("removeTag", { value: v })} className="relative flex size-6 cursor-pointer items-center justify-center rounded-full before:absolute before:-inset-2.5 before:content-[''] hover:bg-white/20">
                    <X size={14} strokeWidth={1.5} aria-hidden />
                  </button>
                </li>
              ))}
            </ul>
          ) : null}
        </div>
      ) : null}
    </fieldset>
  );
}

/** A figure typed, or picked on the ruler under it (height, weight). A typed figure counts once it is in range. */
function Figure({ label, value, min, max, step, start, ruler, onChange }: {
  label: string; value: number | null; min: number; max: number; step: number; start?: number; ruler?: boolean;
  onChange: (v: number | null) => void;
}) {
  const s = useTranslations("settings");
  const id = useId();
  const [text, setText] = useState(value === null ? "" : String(value));
  const wrong = text !== "" && value === null;
  const type = (raw: string) => {
    const clean = raw.replace(",", ".").replace(step < 1 ? /[^\d.]/g : /\D/g, "").slice(0, 5);
    const v = Number(clean);
    setText(clean);
    onChange(clean && v >= min && v <= max ? v : null);
  };
  return (
    <div className="flex flex-col gap-1 rounded-2xl bg-tile px-4 py-3">
      <div className="flex items-center justify-between gap-2">
        <label htmlFor={id} className={LABEL}>
          {label}
        </label>
        <input
            id={id}
            inputMode={step < 1 ? "decimal" : "numeric"}
            placeholder="—"
            value={text}
            aria-invalid={wrong}
            aria-describedby={wrong ? `${id}-error` : undefined}
            onChange={(e) => type(e.target.value)}
            className="h-11 w-24 rounded-xl bg-white px-3 text-right text-[20px] font-light tabular-nums text-ink outline-none focus-visible:ring-2 focus-visible:ring-ink aria-invalid:ring-2 aria-invalid:ring-rotten"
          />
      </div>
      {ruler ? (
        <>
          <input
            type="range"
            aria-label={label}
            min={min}
            max={max}
            step={step}
            value={value ?? start}
            onChange={(e) => {
              setText(e.target.value);
              onChange(Number(e.target.value));
            }}
            className={`h-8 w-full cursor-pointer ${value === null ? "opacity-60" : ""}`}
          />
          <span aria-hidden className="h-2 bg-[repeating-linear-gradient(90deg,var(--color-ink)_0_1px,transparent_1px_10px)] opacity-25" />
        </>
      ) : null}
      {wrong ? (
        <p id={`${id}-error`} className="text-[12px] leading-4 text-rotten-ink">
          {s("range", { min, max })}
        </p>
      ) : null}
    </div>
  );
}

function BodyStep({ figures, onChange, target, onTarget }: {
  figures: Figures; onChange: (f: Figures) => void; target: number | null; onTarget: (kcal: number | null) => void;
}) {
  const t = useTranslations("onboarding");
  const s = useTranslations("settings");
  const format = useFormatter();
  const year = new Date().getFullYear();
  const set = (patch: Partial<Figures>) => {
    onChange({ ...figures, ...patch });
    onTarget(null); // the figure taken was for the old figures
  };
  const full = Object.values(figures).every((v) => v !== null);
  // A ruler fires on every pixel: ask only once it has been still for a moment
  const [asked, setAsked] = useState(figures);
  useEffect(() => {
    const timer = setTimeout(() => setAsked(figures), 400);
    return () => clearTimeout(timer);
  }, [figures]);
  const kcal = useQuery({
    queryKey: ["kcalPreview", asked],
    queryFn: async () => (await usersPreviewKcal({ body: asked as BodyProfileIn, throwOnError: true })).data,
    enabled: Object.values(asked).every((v) => v !== null),
    placeholderData: keepPreviousData,
  });
  const keep = full ? kcal.data?.keep : undefined;
  return (
    <div className="flex flex-col gap-3">
      <div className="grid gap-3 @md:grid-cols-2">
        <Figure label={s("height")} value={figures.height_cm} min={100} max={250} step={1} start={165} ruler onChange={(height_cm) => set({ height_cm })} />
        <Figure label={s("weight")} value={figures.weight_kg} min={30} max={300} step={0.1} start={58} ruler onChange={(weight_kg) => set({ weight_kg })} />
      </div>
      <Figure label={s("birthYear")} value={figures.birth_year} min={1900} max={year} step={1} onChange={(birth_year) => set({ birth_year })} />
      <fieldset className="flex flex-col gap-2">
        <legend className={`${LABEL} pb-2`}>{s("sexLabel")}</legend>
        <div className="grid grid-cols-2 gap-2">
          {([["female", Venus], ["male", Mars]] as const).map(([id, Icon]) => (
            <Tile key={id} Icon={Icon} label={s(`sex.${id}`)} on={figures.sex === id} onClick={() => set({ sex: figures.sex === id ? null : id })} />
          ))}
        </div>
      </fieldset>
      <fieldset className="flex flex-col gap-2">
        <legend className={`${LABEL} pb-2`}>{s("activityLabel")}</legend>
        <div className="grid grid-cols-5 gap-1.5 @md:gap-2">
          {ACTIVITY.map(([id, Icon]) => (
            <Tile key={id} Icon={Icon} label={t(`body.activity.${id}`)} on={figures.activity === id} onClick={() => set({ activity: figures.activity === id ? null : id })} />
          ))}
        </div>
        {figures.activity ? <p className="text-[13px] leading-5 text-body">{s(`activityLong.${figures.activity}`)}</p> : null}
      </fieldset>
      <div className="flex flex-col gap-2 rounded-2xl bg-white px-4 py-3">
        {keep ? (
          <div className="flex items-center gap-3">
            <p className="min-w-0 flex-1 text-[13px] leading-5 text-body">
              {t("body.suggestion")}
              <span className="block text-[24px] font-light leading-8 tabular-nums text-ink">
                {format.number(keep)} <span className="text-[13px] text-body">{s("kcalPerDay")}</span>
              </span>
            </p>
            <button type="button" aria-pressed={target === keep} onClick={() => onTarget(target === keep ? null : keep)} className={`${SOFT} aria-pressed:bg-lime aria-pressed:text-coal`}>
              {target === keep ? <Check size={16} strokeWidth={1.5} aria-hidden /> : null}
              {s("kcalUse")}
            </button>
          </div>
        ) : (
          <p className="text-[13px] leading-5 text-body">{s(full && kcal.isFetched && !kcal.isPlaceholderData ? "kcalMinor" : "kcalMissing")}</p>
        )}
        <p className="flex items-center gap-1.5 text-[12px] leading-4 text-body">
          <Lock size={14} strokeWidth={1.5} aria-hidden />
          {t("body.private")} {s("kcalNote")}
        </p>
      </div>
    </div>
  );
}

function People({ value, onChange }: { value: number; onChange: (n: number) => void }) {
  const t = useTranslations("onboarding");
  const s = useTranslations("settings");
  return (
    <div className="flex flex-col gap-3 rounded-2xl bg-tile px-4 py-3">
      <div className="flex items-center justify-between gap-3">
        <span id="ob-people" className={LABEL}>
          {s("people")}
        </span>
        <div role="group" aria-labelledby="ob-people" className="flex items-center gap-1 rounded-full bg-white p-1">
          <button type="button" aria-label={s("fewer")} disabled={value <= 1} onClick={() => onChange(value - 1)} className="flex size-9 cursor-pointer items-center justify-center rounded-full hover:bg-pill disabled:opacity-40">
            <Minus size={16} strokeWidth={1.5} aria-hidden />
          </button>
          <output className="w-8 text-center text-[18px] font-light tabular-nums">{value}</output>
          <button type="button" aria-label={s("more")} disabled={value >= 20} onClick={() => onChange(value + 1)} className="flex size-9 cursor-pointer items-center justify-center rounded-full hover:bg-pill disabled:opacity-40">
            <Plus size={16} strokeWidth={1.5} aria-hidden />
          </button>
        </div>
      </div>
      <div aria-hidden className="flex flex-wrap gap-1.5">
        {Array.from({ length: Math.min(value, 10) }, (_, i) => (
          <span key={i} className={`flex size-9 items-center justify-center rounded-full text-coal ${i === 0 ? "bg-lime" : "bg-white"}`}>
            <UserRound size={16} strokeWidth={1.5} />
          </span>
        ))}
        {value > 10 ? <span className="flex h-9 items-center px-1 text-[13px] text-body">+{value - 10}</span> : null}
      </div>
      <p className="text-[13px] leading-5 text-body">{t("kitchen.peopleNote")}</p>
    </div>
  );
}
