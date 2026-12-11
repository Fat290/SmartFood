"use client";

import { useRef, useState, type PointerEvent, type ReactNode } from "react";
import dynamic from "next/dynamic";
import { useFormatter, useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";
import { Count } from "@/components/ui/Count";
import { useInventorySummary, type ItemState } from "@/store/useFoodStore";
import { WasteReport } from "@/components/ui/WasteReport";

const DOT: Record<ItemState, string> = { Fresh: "bg-fresh", "Semi-Fresh": "bg-semi", Rotten: "bg-rotten", Unchecked: "bg-ink/25" };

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

// Score bands pick the mesh: green on track, orange when things should be used soon, pink-red when it is bad.
// An aggregate of classifier states, never a day count
export const BANDS = [
  { from: 70, mesh: "mesh-fresh", label: "onTrack" },
  { from: 40, mesh: "mesh-ripe", label: "useSoonFirst" },
  { from: 0, mesh: "mesh-spoil", label: "checkFridge" },
] as const;

// WebGL cannot render on the server
export const LiquidBackdrop = dynamic(() => import("@/components/canvas/LiquidBackdrop"), { ssr: false });

type Point = [number, number];
/** The knots of a running total, [day, total so far]: the first and last day and each day it grew. */
const knotsOf = (counts: number[]) => {
  let sum = 0;
  return counts.map((c, day): Point => [day, (sum += c)]).filter(([day]) => day === 0 || day === counts.length - 1 || counts[day] > 0);
};
/** The height of a flowing line at a day (fractions too): between two knots it eases in and out, so a rise spreads
 * over the quiet days before it instead of stepping up on its own day (user decision 2026-12-08: soft like the
 * reference, though the line then shows growth on days when nothing happened; the pointer reads the true totals). */
const flow = (knots: Point[], day: number) => {
  const next = knots.findIndex(([d]) => d >= day);
  const i = next < 0 ? knots.length - 1 : Math.max(1, next);
  const [d0, v0] = knots[i - 1];
  const [d1, v1] = knots[i];
  const u = Math.min(1, Math.max(0, (day - d0) / (d1 - d0)));
  return v0 + (v1 - v0) * u * u * (3 - 2 * u);
};
const trace = (points: Point[]) => points.map(([x, y]) => `${x},${y}`).join(" L");
/** The band between two lines drawn left to right. */
const band = (upper: Point[], lower: Point[]) => `M${trace(upper)} L${trace([...lower].reverse())} Z`;
const SAMPLES = Array.from({ length: 97 }, (_, i) => i / 96); // points along a line: one every 4 px or so

const RANGES = [7, 30] as const;

/** Home (user decision 2026-12-08: its own glass panel at the bottom left on desktop, in the sheet on phones) and
 * Settings › Reports: food used and thrown away (usage / waste records, UC5 / UC9) over 7 or 30 days, as two flowing
 * stacked areas of the running totals that rise in; the pointer reads one day. */
export function ConsumptionChart() {
  const t = useTranslations("overview");
  const format = useFormatter();
  const summary = useInventorySummary().data;
  const [range, setRange] = useState<(typeof RANGES)[number]>(7);
  const [at, setAt] = useState<number | null>(null); // the day under the pointer
  const [report, setReport] = useState(false);
  const days = (range === 7 ? summary?.last_7_days : summary?.last_30_days) ?? [];
  const last = days.length - 1;
  const used = days.reduce((sum, d) => sum + d.used, 0);
  const discarded = days.reduce((sum, d) => sum + d.discarded, 0);
  const total = used + discarded;

  // Running totals over the range (user decision 2026-12-08: daily counts are mostly zero, so their areas never met):
  // the two bands keep their height and stack like the reference
  const drawn = last > 0 && total > 0;
  const usedKnots = knotsOf(days.map((d) => d.used));
  const goneKnots = knotsOf(days.map((d) => d.discarded));
  const usedAt = (day: number) => flow(usedKnots, day);
  const allAt = (day: number) => usedAt(day) + flow(goneKnots, day); // stacked on it: never under the used line
  // The plot is 100 x 100, stretched to its box: used at the bottom, thrown away stacked on it
  const top = Math.max(1, total) * 1.15; // head room over the last day
  const x = (i: number) => (last > 0 ? (i / last) * 100 : 50);
  const y = (v: number) => 100 - (v / top) * 100;
  const usedLine = drawn ? SAMPLES.map((s): Point => [s * 100, y(usedAt(s * last))]) : [];
  const allLine = drawn ? SAMPLES.map((s): Point => [s * 100, y(allAt(s * last))]) : [];
  const floor: Point[] = [[0, 100], [100, 100]];
  // The bands rise from the baseline when the chart appears and when the range changes, not on every refetch
  const rising = useRef<SVGGElement>(null);
  useGSAP(() => void (rising.current && gsap.from(rising.current, { scaleY: 0, svgOrigin: "50 100", duration: motionDuration(0.9), ease: "power3.out" })), {
    dependencies: [range, drawn],
  });
  // Backend days are UTC dates (YYYY-MM-DD); read them as noon UTC so the day never slips
  const dayName = (i: number) =>
    i === last ? t("today") : format.dateTime(new Date(`${days[i].day}T12:00:00Z`), range === 7 ? { weekday: "short" } : { day: "numeric", month: "numeric" });
  const ticks = days.map((_, i) => i).filter((i) => range === 7 || (last - i) % 7 === 0); // 30 days: one a week
  const point = (e: PointerEvent<HTMLDivElement>) => {
    const box = e.currentTarget.getBoundingClientRect();
    setAt(Math.min(last, Math.max(0, Math.round(((e.clientX - box.left) / box.width) * last))));
  };
  // What the pointer reads: the totals up to its day, the same figures the bands draw (the day's own count read
  // "0 · 0" over a tall band, which the user took for a fault, 2026-12-08)
  const seen =
    at !== null && at <= last
      ? days.slice(0, at + 1).reduce((sum, d) => ({ used: sum.used + d.used, discarded: sum.discarded + d.discarded }), { used: 0, discarded: 0 })
      : null;

  return (
    <section aria-label={t("consumption")} className="bento-card card flex shrink-0 flex-col gap-3 p-5">
      <div className="flex flex-wrap items-center justify-between gap-x-2 gap-y-3 whitespace-nowrap">
        <h2 className="text-[15px] font-medium leading-5">{t("consumption")}</h2>
        <div className="flex items-center gap-1.5">
          <div role="group" aria-label={t("range")} className="flex gap-0.5 rounded-full bg-ink/6 well p-0.5">
            {RANGES.map((r) => (
              <button
                key={r}
                type="button"
                aria-pressed={range === r}
                onClick={() => {
                  setRange(r);
                  setAt(null);
                }}
                className={`relative h-7 cursor-pointer rounded-full px-2.5 text-[12px] font-medium transition-colors before:absolute before:-inset-y-2 before:inset-x-0 before:content-[''] ${range === r ? "bg-white shadow-lift" : "text-ink"}`}
              >
                {t("days", { count: r })}
              </button>
            ))}
          </div>
          <button
            type="button"
            onClick={() => setReport(true)}
            className="relative h-8 cursor-pointer rounded-full bg-pill px-3 text-[12px] font-medium transition-[transform,background-color] before:absolute before:-inset-x-1 before:-inset-y-2 before:content-[''] hover:bg-ink/10 active:scale-[0.97]"
          >
            {t("report")}
          </button>
        </div>
      </div>

      <div className="flex flex-wrap items-end justify-between gap-x-3 gap-y-1 whitespace-nowrap">
        <p className="flex items-baseline gap-2">
          <Count value={total} className="text-[34px] font-light leading-9 tabular-nums" />
          <span className="text-[12px] font-medium leading-4 text-ink">{t("wasted", { count: total, pct: total ? Math.round((discarded / total) * 100) : 0 })}</span>
        </p>
        <p className="flex gap-3 pb-1 text-[12px] font-medium leading-4 text-ink">
          <span className="flex items-center gap-1.5">
            <span aria-hidden className="size-2 rounded-full bg-fresh" />
            {t("used", { count: used })}
          </span>
          <span className="flex items-center gap-1.5">
            <span aria-hidden className="size-2 rounded-full bg-rotten" />
            {t("discarded", { count: discarded })}
          </span>
        </p>
      </div>

      <div
        role="img"
        aria-label={t("chartAria", { days: range, used, discarded })}
        onPointerMove={point}
        onPointerDown={point}
        onPointerLeave={() => setAt(null)}
        className="relative h-28 touch-pan-y border-b border-ink/8"
      >
        {drawn ? (
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden className="absolute inset-0 size-full overflow-visible">
            <defs>
              <linearGradient id="area-used" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stopColor="var(--color-fresh)" stopOpacity="0.8" />
                <stop offset="1" stopColor="var(--color-fresh)" stopOpacity="0.3" />
              </linearGradient>
              <linearGradient id="area-discarded" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stopColor="var(--color-rotten)" stopOpacity="0.8" />
                <stop offset="1" stopColor="var(--color-rotten)" stopOpacity="0.35" />
              </linearGradient>
            </defs>
            <g ref={rising}>
              <path d={band(allLine, usedLine)} fill="url(#area-discarded)" />
              <path d={band(usedLine, floor)} fill="url(#area-used)" />
              <path d={`M${trace(allLine)}`} fill="none" stroke="var(--color-rotten)" strokeWidth="2" strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
              <path d={`M${trace(usedLine)}`} fill="none" stroke="var(--color-fresh)" strokeWidth="2" strokeLinejoin="round" vectorEffect="non-scaling-stroke" />
            </g>
          </svg>
        ) : (
          <span className="absolute inset-0 flex items-center justify-center text-[13px] text-body">{t("chartEmpty")}</span>
        )}
        {seen && drawn && at !== null ? (
          <>
            <span aria-hidden className="pointer-events-none absolute inset-y-0 w-px bg-ink/25" style={{ left: `${x(at)}%` }} />
            {[allAt(at), usedAt(at)].map((v, n) => (
              <span
                key={n}
                aria-hidden
                className={`pointer-events-none absolute size-2.5 -translate-1/2 rounded-full ring-2 ring-white ${n ? "bg-fresh" : "bg-rotten"}`}
                style={{ left: `${x(at)}%`, top: `${y(v)}%` }}
              />
            ))}
            {/* Kept inside the card at either end */}
            <span
              className="pointer-events-none absolute -top-1 -translate-x-1/2 whitespace-nowrap rounded-full bg-ink px-2.5 py-1 text-[12px] font-medium leading-4 text-white"
              style={{ left: `clamp(8.5rem, ${x(at)}%, calc(100% - 8.5rem))` }}
            >
              {dayName(at)} · {t("soFar")} · {t("used", { count: seen.used })} · {t("discarded", { count: seen.discarded })}
            </span>
          </>
        ) : null}
      </div>
      <p aria-hidden className="@container relative -mt-1.5 h-4 text-[12px] font-medium leading-4 text-body">
        {ticks.map((i) => (
          // Each label slides left by its day's share of its own width: the first and last end inside the plot's
          // edges and neighbours never meet ("Thứ 2" ran into "Hôm nay" when all but the ends were centred)
          // On a small phone there is no room between yesterday and "Today": yesterday's name goes
          <span key={i} className={`absolute whitespace-nowrap ${i === last - 1 ? "@max-xs:hidden" : ""}`} style={{ left: `${x(i)}%`, transform: `translateX(-${x(i)}%)` }}>
            {dayName(i)}
          </span>
        ))}
      </p>
      <WasteReport open={report} onClose={() => setReport(false)} />
    </section>
  );
}
