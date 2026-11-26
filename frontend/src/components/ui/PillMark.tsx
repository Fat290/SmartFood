"use client";

import { useRef } from "react";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";

/** Put the mark over its track's chosen segment: a springy slide, or a plain jump the first time and on a resize. */
function place(mark: HTMLElement | null, slide: boolean) {
  if (!mark) return;
  const on = mark.offsetParent?.querySelector<HTMLElement>('[aria-pressed="true"], [aria-current="page"]');
  if (!on) return void gsap.set(mark, { autoAlpha: 0 });
  const to = { x: on.offsetLeft, y: on.offsetTop, width: on.offsetWidth, height: on.offsetHeight, autoAlpha: 1 };
  if (slide && mark.dataset.placed) gsap.to(mark, { ...to, duration: motionDuration(0.45), ease: POP, overwrite: true });
  else gsap.set(mark, to);
  mark.dataset.placed = "1";
}

/** The lifted white pill of a segmented track, as one element that slides (with a small overshoot) to the chosen
 * segment instead of jumping. Put it first in a `relative` track whose segments are `relative` (so they paint above
 * it) and mark the chosen one with aria-pressed="true" or aria-current="page". `active` re-runs the move. */
export function PillMark({ active }: { active: unknown }) {
  const ref = useRef<HTMLSpanElement>(null);
  useGSAP(() => place(ref.current, true), { dependencies: [active] });
  // The track changes size (web font loaded, window resized): follow without a slide
  useGSAP(() => {
    const mark = ref.current;
    if (!mark?.offsetParent) return;
    const size = new ResizeObserver(() => place(mark, false));
    size.observe(mark.offsetParent);
    return () => size.disconnect();
  });
  return <span ref={ref} aria-hidden className="pill-mark pointer-events-none invisible absolute left-0 top-0 rounded-full bg-white shadow-lift" />;
}
