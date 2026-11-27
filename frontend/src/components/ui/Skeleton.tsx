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

/** The whole app while it starts: the rail, the top bar and the Home layout (studio card plus bento cards) as
 * placeholders in their real places, so nothing jumps when the app arrives. */
export function ShellSkeleton() {
  const t = useTranslations("common");
  return (
    <div role="status" aria-label={t("loading")} className="skeleton-in flex min-h-dvh lg:h-dvh lg:overflow-hidden">
      <div aria-hidden className="hidden w-14 shrink-0 flex-col items-center gap-2 py-4 lg:flex">
        <span className="mb-4 flex size-10 items-center justify-center rounded-full bg-ink text-white">
          <Leaf size={20} strokeWidth={1.5} />
        </span>
        {[1, 2, 3].map((k) => (
          <Bone key={k} i={k} className="size-10 rounded-full" />
        ))}
        <Bone i={6} className="mt-auto size-9 rounded-full" />
      </div>
      <div className="flex min-w-0 flex-1 flex-col gap-4 p-4 pt-[max(1rem,env(safe-area-inset-top))] lg:p-4 lg:pl-0">
        <div className="flex items-center gap-3 lg:h-14 lg:justify-between">
          <span className="mr-auto flex flex-col gap-1.5 lg:mr-0 lg:w-56">
            <span className="text-[15px] font-medium leading-5">Smart Food Guardian</span>
            <Bone i={1} className="h-3 w-28" />
          </span>
          <Bone i={2} className="size-9 rounded-full lg:hidden" />
          <Bone i={2} className="h-12 w-140 max-w-[50vw] rounded-full max-lg:hidden" />
          <span className="hidden w-56 lg:block" />
        </div>
        <div className="flex flex-col gap-4 lg:min-h-0 lg:flex-1 lg:flex-row">
          <div className="card relative flex h-[52dvh] items-center justify-center lg:h-auto lg:basis-[60%]">
            <FridgeSketch className="h-40" />
            <Bone i={3} className="absolute left-3 top-3 h-14 w-44 rounded-2xl" />
          </div>
          <div className="grid min-w-0 flex-1 auto-rows-min gap-4 sm:grid-cols-2">
            <CardSkeleton i={3} figure className="min-h-44 sm:col-span-2" />
            <CardSkeleton i={5} />
            <CardSkeleton i={6} />
            <CardSkeleton i={7} className="sm:col-span-2" />
          </div>
        </div>
      </div>
    </div>
  );
}
