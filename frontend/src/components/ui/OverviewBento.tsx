"use client";

import { useRef, useState, type ReactNode } from "react";
import dynamic from "next/dynamic";
import { CalendarDays, ChefHat, Refrigerator, ScanLine, type LucideIcon } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";
import { foodIcon, useShelfLife } from "@/components/ui/FridgeInventory";
import {
  LOCATIONS,
  daysUntil,
  freshnessScore,
  useFoodStore,
  showsDays,
  useInventorySummary,
  type Freshness,
  type ItemState,
} from "@/store/useFoodStore";
import { useSceneStore, type Tab } from "@/store/useSceneStore";
import { WasteReport } from "@/components/ui/WasteReport";

const DOT: Record<ItemState, string> = { Fresh: "bg-fresh", "Semi-Fresh": "bg-semi", Rotten: "bg-rotten", Unchecked: "bg-ink/25" };
/** Segmented-bar band (DESIGN.md): >= 70 green, 40-69 orange, below 40 red. */
export const toneOf = (pct: number) => (pct >= 70 ? "bg-fresh" : pct >= 40 ? "bg-semi" : "bg-rotten");

export function CardHead({ title, lead, children }: { title: string; lead?: string; children?: ReactNode }) {
  return (
    <div className="flex items-start justify-between gap-3">
      <div className="min-w-0">
        <h2 className="text-[15px] font-medium leading-5">{title}</h2>
        {lead ? <p className="mt-0.5 text-[12px] font-medium leading-4 text-body">{lead}</p> : null}
      </div>
      {children}
    </div>
  );
}

export function StatusPill({ state }: { state: ItemState }) {
  const L = useLabels();
  return (
    <span className="inline-flex h-7 shrink-0 items-center gap-1.5 rounded-full bg-pill px-2.5 text-[12px] font-medium">
      <span aria-hidden className={`size-2 rounded-full ${DOT[state]}`} />
      {L.state(state)}
    </span>
  );
}

/** DESIGN.md segmented-bar: 24 ticks, `value` percent of them filled. */
export function Ticks({ value, filled, empty = "bg-ink/8" }: { value: number; filled: string; empty?: string }) {
  const on = Math.round((value / 100) * 24);
  return (
    <div aria-hidden className="flex h-4 justify-between">
      {Array.from({ length: 24 }, (_, i) => (
        <span key={i} className={`w-1 rounded-[1px] ${i < on ? `tick-on ${filled}` : empty}`} />
      ))}
    </div>
  );
}

const ACTION = "flex flex-col justify-between gap-4 rounded-2xl p-3.5 text-left text-[13px] font-medium leading-5 transition-[transform,background-color,translate] hover:-translate-y-0.5 active:scale-[0.97] cursor-pointer";

// Score bands pick the mesh: green on track, orange when things should be used soon, pink-red when it is bad.
// An aggregate of classifier states, never a day count
// WebGL cannot render on the server
export const LiquidBackdrop = dynamic(() => import("@/components/canvas/LiquidBackdrop"), { ssr: false });

export const BANDS = [
  { from: 70, mesh: "mesh-fresh", label: "onTrack" },
  { from: 40, mesh: "mesh-ripe", label: "useSoonFirst" },
  { from: 0, mesh: "mesh-spoil", label: "checkFridge" },
] as const;

function FreshnessScore() {
  const t = useTranslations("overview");
  const L = useLabels();
  // Computed by the backend over assessed entries (GET /inventory/summary); null while loading or with nothing assessed
  const summary = useInventorySummary();
  const s = summary.data;
  const score = s?.freshness_score ?? null;
  const figure = useRef<HTMLSpanElement>(null);
  const shown = useRef(0);
  const counts: Record<Freshness, number> = { Fresh: s?.fresh_count ?? 0, "Semi-Fresh": s?.semi_fresh_count ?? 0, Rotten: s?.rotten_count ?? 0 };
  const count = (state: Freshness) => counts[state];
  const status = summary.isPending ? t("loading") : summary.isError ? t("unreachable") : score === null ? t("nothingAssessed") : null;

  // The score counts up from 0 on first load and from the old value after an edit
  useGSAP(
    () => {
      if (score === null) return;
      const counter = { n: shown.current };
      gsap.to(counter, {
        n: score,
        duration: motionDuration(shown.current === 0 ? 1.1 : 0.5),
        ease: "power3.out",
        onUpdate: () => {
          shown.current = Math.round(counter.n);
          if (figure.current) figure.current.textContent = String(shown.current);
        },
      });
    },
    { dependencies: [score] },
  );

  const band = BANDS.find((b) => (score ?? 100) >= b.from)!;

  return (
    // The mesh follows the score band. Text sits where its contrast holds (DESIGN.md rule 4): ink on the light top,
    // the white figure on the saturated middle (24 px+, 3:1), white counts on the deep bottom (4.5:1)
    <section
      aria-label={t("score")}
      className={`bento-card card lift ${band.mesh} sheen relative isolate flex min-h-72 border-0 flex-col justify-between gap-4 overflow-hidden p-6 2xl:min-h-0 2xl:p-5`}
    >
      {/* Decoration: liquid colour over the whole card, its hue following the score; the CSS mesh shows without WebGL */}
      <span aria-hidden className="pointer-events-none absolute inset-0 -z-10">
        <LiquidBackdrop score={score ?? 100} />
      </span>
      <div className="flex items-start justify-between gap-3">
        <h2 className="text-[15px] font-medium leading-5">{t("score")}</h2>
        <span className="rounded-full bg-lime px-2.5 py-1 text-[12px] font-medium leading-4">{t("items", { count: s?.total_items ?? 0 })}</span>
      </div>
      <div className="flex flex-col items-center gap-3 text-white">
        <p className="flex items-baseline gap-1 font-dot font-semibold leading-none">
          <span ref={figure} className="text-[clamp(72px,5.5vw,104px)] tabular-nums">
            {score ?? "--"}
          </span>
          <span className="text-[24px]">/100</span>
        </p>
        <span role="status" className="rounded-full bg-white px-3 py-1 text-[12px] font-medium leading-4 text-ink">
          {status ?? t(band.label)}
        </span>
      </div>
      <div className="flex flex-col gap-3 text-white">
        <Ticks value={score ?? 0} filled="bg-white" empty="bg-white/30" />
        <dl className="flex justify-between">
          {(["Fresh", "Semi-Fresh", "Rotten"] as const).map((state) => (
            <div key={state} className="flex items-baseline gap-1.5">
              <dd className="text-[20px] font-medium leading-6 tabular-nums">{count(state)}</dd>
              <dt className="text-[13px] font-medium leading-4">{L.state(state)}</dt>
            </div>
          ))}
        </dl>
      </div>
    </section>
  );
}

function ExpiringNext() {
  const t = useTranslations("overview");
  const L = useLabels();
  const shelfLife = useShelfLife();
  const items = useFoodStore((s) => s.items);
  const setTab = useSceneStore((s) => s.setTab);
  // Use soon first (no day count, food-safety rule), then the Fresh items whose date comes soonest. Spoiled never
  // shows here as something to cook: it gets its own discard line
  const next = [
    ...items.filter((i) => i.freshness === "Semi-Fresh"),
    ...items
      .filter((i) => i.freshness === "Fresh" && i.bestBefore && daysUntil(i.bestBefore) >= 0)
      .sort((a, b) => a.bestBefore!.localeCompare(b.bestBefore!)),
  ].slice(0, 4);
  const spoiled = items.filter((i) => i.freshness === "Rotten").length;

  return (
    <section aria-label={t("expiringNext")} className="bento-card card lift flex min-h-64 flex-col gap-1 p-2 2xl:min-h-0">
      <div className="px-3 pt-3 pb-1">
        <CardHead title={t("expiringNext")}>
          <button type="button" onClick={() => setTab("calendar")} className="cursor-pointer text-[12px] font-medium leading-4 text-body underline-offset-4 hover:text-ink hover:underline">
            {t("viewCalendar")}
          </button>
        </CardHead>
      </div>
      <ul className="flex flex-col gap-1 lg:min-h-0 lg:flex-1 lg:overflow-y-auto lg:masked-edges">
        {next.map((item) => {
          const Icon = foodIcon(item);
          return (
            <li key={item.id} className="flex items-center gap-3 rounded-2xl bg-tile px-3 py-2.5">
              <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-white">
                <Icon size={18} strokeWidth={1.5} aria-hidden />
              </span>
              <span className="min-w-0 flex-1">
                <span className="block truncate text-[15px] font-medium leading-5">{item.name}</span>
                <span className="block truncate text-[12px] font-medium leading-4 text-body">
                  {L.zone(item.location)}
                  {showsDays(item.freshness) ? ` · ${shelfLife(item).text}` : null}
                </span>
              </span>
              <StatusPill state={item.freshness} />
            </li>
          );
        })}
      </ul>
      <div className="flex items-center justify-between gap-3 pl-3">
        <p className="text-[13px] font-medium leading-5 text-rotten-ink">{spoiled > 0 ? t("spoiledLine", { count: spoiled }) : null}</p>
        <button type="button" onClick={() => setTab("recipes")} className="h-11 shrink-0 cursor-pointer rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]">
          {t("cookNow")}
        </button>
      </div>
    </section>
  );
}

function StorageZones() {
  const t = useTranslations("overview");
  const L = useLabels();
  const items = useFoodStore((s) => s.items);
  const root = useRef<HTMLElement>(null);

  // Ticks fill one by one once the stock has loaded (the list arrives after the first render)
  const loaded = items.length > 0;
  useGSAP(
    () => {
      if (loaded) gsap.from(".tick-on", { opacity: 0, duration: motionDuration(0.2), stagger: 0.012, delay: motionDuration(0.2) });
    },
    { scope: root, dependencies: [loaded] },
  );

  return (
    <section ref={root} aria-label={t("zones")} className="bento-card card lift flex min-h-64 flex-col gap-4 p-6 2xl:min-h-0 2xl:gap-3 2xl:p-5">
      <CardHead title={t("zones")} lead={t("zonesLead")} />
      <ul className="flex flex-1 flex-col justify-center gap-4 2xl:min-h-0 2xl:gap-3">
        {LOCATIONS.map((zone) => {
          const inZone = items.filter((i) => i.location === zone);
          const pct = freshnessScore(inZone);
          const attention = inZone.filter((i) => i.freshness !== "Fresh").length;
          return (
            <li key={zone} className="flex flex-col gap-1.5">
              <p className="flex justify-between text-[13px] font-medium leading-5">
                <span>{L.zone(zone)}</span>
                <span>{pct}%</span>
              </p>
              <Ticks value={pct} filled={toneOf(pct)} />
              <p className="text-[12px] font-medium leading-4 text-body">
                {t("items", { count: inZone.length })}
                {attention > 0 ? ` · ${t("attention", { count: attention })}` : ""}
              </p>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

const ACTIONS: { tab: Tab; Icon: LucideIcon; tint: string }[] = [
  { tab: "scanner", Icon: ScanLine, tint: "mesh-scan" },
  { tab: "recipes", Icon: ChefHat, tint: "tint-peach" },
  { tab: "calendar", Icon: CalendarDays, tint: "tint-sky" },
  { tab: "inventory", Icon: Refrigerator, tint: "tint-mint" },
];

function QuickActions() {
  const t = useTranslations("overview");
  const setTab = useSceneStore((s) => s.setTab);

  return (
    <section aria-label={t("quick")} className="bento-card card lift flex min-h-64 flex-col gap-2 p-2 2xl:min-h-0">
      <div className="px-3 pt-3 pb-1">
        <CardHead title={t("quick")} />
      </div>
      <div className="grid flex-1 grid-cols-2 gap-1">
        {ACTIONS.map(({ tab, Icon, tint }) =>
          tint === "mesh-scan" ? (
            // The scan target: label in ink on the pale corner, white rings around the hot centre (decoration)
            <button key={tab} type="button" onClick={() => setTab(tab)} className={`${ACTION} mesh-scan sheen overflow-hidden`}>
              {t(`action.${tab}`)}
              {/* A zero-size anchor at 72% / 72%, the mesh's hot spot; rings and icon centre on it */}
              <span aria-hidden className="absolute left-[72%] top-[72%] size-0">
                {[96, 64, 36].map((d) => (
                  <span key={d} className="absolute left-0 top-0 -translate-1/2 rounded-full border border-white/70" style={{ width: d, height: d }} />
                ))}

                <Icon size={20} strokeWidth={1.75} className="absolute left-0 top-0 -translate-1/2 text-white" />
              </span>
            </button>
          ) : (
            <button key={tab} type="button" onClick={() => setTab(tab)} className={`${ACTION} ${tint} sheen hover:brightness-[1.03]`}>
              <Icon size={20} strokeWidth={1.5} aria-hidden />
              {t(`action.${tab}`)}
            </button>
          ),
        )}
      </div>
    </section>
  );
}

/** 01_Overview_Bento, right side: the 2x2 bento. */
export function OverviewBento() {
  return (
    // The 3D kitchen is the hero of Home (60% on desktop, 2026-11-21): the figures stack in the narrower column beside
    // it, two side by side only where that column is wide enough; the chart comes last, after what needs action
    // Wide screens (2026-11-26): the four cards are a 2x2 exactly as tall as the content row, so they fit one screen
    // and read close to square; the chart follows below the fold
    <div className="flex flex-col gap-4 2xl:h-full">
      <div className="grid gap-4 2xl:h-full 2xl:shrink-0 2xl:grid-cols-2 2xl:grid-rows-2">
        <FreshnessScore />
        <ExpiringNext />
        <StorageZones />
        <QuickActions />
      </div>
      <ConsumptionChart />
    </div>
  );
}

/** 01_Overview_Bento, under the model: used vs discarded over the last seven days (usage / waste records, UC5 / UC9). */
export function ConsumptionChart() {
  const t = useTranslations("overview");
  const format = useFormatter();
  const week = useInventorySummary().data?.last_7_days ?? [];
  const USED = week.map((d) => d.used);
  const DISCARDED = week.map((d) => d.discarded);
  // Backend days are UTC dates (YYYY-MM-DD); read them as noon UTC so the weekday never slips a day
  const days = week.map((d, i) => (i === week.length - 1 ? t("today") : format.dateTime(new Date(`${d.day}T12:00:00Z`), { weekday: "short" })));
  const max = Math.max(1, ...USED, ...DISCARDED) + 1;
  const points = (series: number[]) => series.map((v, i) => `${(i / 6) * 100},${100 - (v / max) * 92}`).join(" ");
  const sum = (series: number[]) => series.reduce((a, b) => a + b, 0);
  const [report, setReport] = useState(false);

  return (
    <section aria-label={t("consumption")} className="bento-card card lift flex h-52 shrink-0 flex-col gap-3 p-5">
      <CardHead title={t("consumption")} lead={t("last7")}>
        <p className="flex gap-4 text-[12px] font-medium leading-4 text-body">
          <span className="flex items-center gap-1.5">
            <span aria-hidden className="h-0.5 w-3 bg-fresh" />
            {t("used", { count: sum(USED) })}
          </span>
          <span className="flex items-center gap-1.5">
            <span aria-hidden className="h-0.5 w-3 bg-rotten" />
            {t("discarded", { count: sum(DISCARDED) })}
          </span>
          <button
            type="button"
            onClick={() => setReport(true)}
            className="relative -my-1 h-7 cursor-pointer rounded-full bg-pill px-3 text-ink transition-[transform,background-color] before:absolute before:-inset-x-1 before:-inset-y-2 before:content-[''] hover:bg-ink/10 active:scale-[0.97]"
          >
            {t("report")}
          </button>
        </p>
      </CardHead>
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="min-h-0 w-full flex-1 overflow-visible" role="img" aria-label={t("chartAria", { used: sum(USED), discarded: sum(DISCARDED) })}>
        {[8, 38.7, 69.3, 100].map((y) => (
          <line key={y} x1="0" x2="100" y1={y} y2={y} stroke="currentColor" className="text-ink/6" vectorEffect="non-scaling-stroke" />
        ))}
        <polyline points={points(DISCARDED)} fill="none" stroke="var(--color-rotten)" strokeWidth="1.5" strokeDasharray="3 3" vectorEffect="non-scaling-stroke" strokeLinejoin="round" />
        <defs>
          <linearGradient id="used-fill" x1="0" x2="0" y1="0" y2="1">
            <stop offset="0" stopColor="#a6b585" stopOpacity="0.45" />
            <stop offset="1" stopColor="#d6de9e" stopOpacity="0" />
          </linearGradient>
        </defs>
        <polygon points={`0,100 ${points(USED)} 100,100`} fill="url(#used-fill)" />
        <polyline points={points(USED)} fill="none" stroke="var(--color-fresh)" strokeWidth="1.5" vectorEffect="non-scaling-stroke" strokeLinejoin="round" />
      </svg>
      <p aria-hidden className="flex justify-between text-[12px] font-medium leading-4 text-body">
        {days.map((d) => (
          <span key={d}>{d}</span>
        ))}
      </p>
      <WasteReport open={report} onClose={() => setReport(false)} />
    </section>
  );
}
