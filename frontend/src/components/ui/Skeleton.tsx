"use client";

import type { CSSProperties } from "react";
import { Leaf } from "lucide-react";
import { useTranslations } from "next-intl";

/** One placeholder block. `i` is its place in the sweep wave (the light reaches it i × 90 ms later). */
export function Bone({ className = "", i = 0, style }: { className?: string; i?: number; style?: CSSProperties }) {
  return <span aria-hidden className={`skeleton block ${className}`} style={{ "--i": i, ...style } as CSSProperties} />;
}

const WIDTHS = ["w-2/5", "w-1/2", "w-1/3", "w-3/5"];

/** Placeholder rows shaped like the food / shopping / notification rows: a 44 px tile, a name and a meta line. */
export function RowsSkeleton({ rows = 3, from = 0 }: { rows?: number; from?: number }) {
  const t = useTranslations("common");
  return (
    <div role="status" aria-label={t("loading")} className="skeleton-in flex flex-col gap-1">
      {Array.from({ length: rows }, (_, k) => (
        <div key={k} className="flex items-center gap-3 rounded-2xl bg-tile p-2">
          <Bone i={from + k} className="size-11 shrink-0 rounded-xl" />
          <span className="flex flex-1 flex-col gap-2">
            <Bone i={from + k} className={`h-3 ${WIDTHS[k % WIDTHS.length]}`} />
            <Bone i={from + k + 1} className="h-2.5 w-1/4" />
          </span>
          <Bone i={from + k + 1} className="h-7 w-14 rounded-full" />
        </div>
      ))}
    </div>
  );
}

// A two-door fridge in one line weight; each stroke draws itself a beat after the one before (globals.css, fridge-draw)
const FRIDGE = [
  "M28 6h64a10 10 0 0 1 10 10v124a10 10 0 0 1-10 10H28a10 10 0 0 1-10-10V16A10 10 0 0 1 28 6z",
  "M18 54h84",
  "M32 22v18",
  "M32 70v32",
  "M30 150v6M90 150v6",
];

/** Line drawing of the fridge, shown where the 3D kitchen is still loading. */
export function FridgeSketch({ className = "" }: { className?: string }) {
  return (
    <svg aria-hidden viewBox="0 0 120 160" fill="none" className={`fridge-draw text-ink/30 ${className}`}>
      {FRIDGE.map((d, k) => (
        <path key={k} d={d} pathLength={1} stroke="currentColor" strokeWidth={1.5} strokeLinecap="round" style={{ animationDelay: `${k * 120}ms` }} />
      ))}
    </svg>
  );
}

/** A card of placeholder text: a title, a lead and some rows (or one big figure for the score card). */
function CardSkeleton({ i, figure = false, className = "" }: { i: number; figure?: boolean; className?: string }) {
  return (
    <div className={`card flex flex-col gap-4 p-5 ${className}`}>
      <span className="flex flex-col gap-2">
        <Bone i={i} className="h-3.5 w-1/3" />
        <Bone i={i + 1} className="h-2.5 w-1/2" />
      </span>
      {figure ? (
        <Bone i={i + 2} className="mt-auto h-16 w-36 rounded-2xl" />
      ) : (
        <span className="flex flex-col gap-1">
          {[0, 1, 2].map((k) => (
            <span key={k} className="flex items-center gap-3 rounded-2xl bg-tile p-2">
              <Bone i={i + 2 + k} className="size-9 shrink-0 rounded-xl" />
              <Bone i={i + 2 + k} className={`h-3 ${WIDTHS[k]}`} />
            </span>
          ))}
        </span>
      )}
    </div>
  );
}

/** The whole app while it starts: the brand chip and the Home panel as placeholders in their real places, so nothing
 * jumps when the app arrives. suppressHydrationWarning: LiquidGlass may style these panes before React hydrates them. */
export function ShellSkeleton() {
  const t = useTranslations("common");
  return (
    // The HUD's outline (DESIGN.md v6): the fridge drawing where the room will be, the brand chip, and the panel
    <div role="status" aria-label={t("loading")} className="skeleton-in fixed inset-0 flex items-center justify-center">
      <FridgeSketch className="h-40" />
      <span suppressHydrationWarning className="glass absolute left-3 top-3 flex h-12 items-center gap-3 rounded-full pl-2 pr-5 lg:left-6 lg:top-6 lg:h-14">
        <span aria-hidden className="flex size-8 items-center justify-center rounded-full bg-ink text-white lg:size-10">
          <Leaf size={18} strokeWidth={1.5} />
        </span>
        <span className="flex flex-col gap-1.5">
          <span className="text-[15px] font-medium leading-5">Smart Food Guardian</span>
          <Bone i={1} className="h-3 w-28" />
        </span>
      </span>
      <div suppressHydrationWarning className="card absolute inset-x-0 bottom-0 flex h-56 flex-col gap-3 rounded-b-none p-4 lg:inset-x-auto lg:bottom-auto lg:right-6 lg:top-24 lg:h-auto lg:w-110 lg:rounded-b-3xl">
        <CardSkeleton i={3} figure className="min-h-44" />
        <CardSkeleton i={5} className="max-lg:hidden" />
      </div>
    </div>
  );
}
