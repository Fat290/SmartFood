"use client";

import { useRef } from "react";
import { useGSAP } from "@/lib/motion";

/** Put the mark over its track's chosen segment: a soft slide, or a plain jump the first time and on a resize. */
function place(mark: HTMLElement | null, slide: boolean) {
  if (!mark) return;
  const track = mark.offsetParent;
  const chosen = track?.querySelector<HTMLElement>('[aria-pressed="true"], [aria-current="page"]');
  const on = chosen?.querySelector<HTMLElement>("[data-pill]") ?? chosen; // a [data-pill] inside wraps only part (an icon)
  if (!on) return void (mark.style.visibility = "hidden");
  // Layout offsets up to the track (not getBoundingClientRect: the pressed button is scaled for a moment)
  let x = 0;
  let y = 0;
  for (let e: Element | null = on; e && e !== track && e instanceof HTMLElement; e = e.offsetParent) {
    x += e.offsetLeft;
    y += e.offsetTop;
  }
  const jump = !slide || !mark.dataset.placed;
  if (jump) mark.style.transition = "none";
  Object.assign(mark.style, {
    translate: `${x}px ${y}px`,
    width: `${on.offsetWidth}px`,
    height: `${on.offsetHeight}px`,
    visibility: "visible",
  });
  if (jump) {
    void mark.offsetWidth; // commit the jump before the transition comes back
    mark.style.transition = "";
  }
  mark.dataset.placed = "1";
}

/** The pill of a segmented track, as one element that slides to the chosen segment instead of jumping. A CSS
 * transition on `translate` (2026-11-27): it runs on the compositor, so the slide stays smooth while React renders the
 * new tab (the GSAP tween stuttered there), with a soft ease-out and no overshoot. Put it first in a `relative` track
 * whose segments are `relative` (so they paint above it) and mark the chosen one with aria-pressed="true" or
 * aria-current="page" (a `data-pill` element inside it takes the pill instead, e.g. only the icon). `active` re-runs the move; `look` replaces the white lifted fill. */
export function PillMark({ active, look = "bg-white shadow-lift" }: { active: unknown; look?: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  useGSAP(() => place(ref.current, true), { dependencies: [active] });
  // The track changes size (web font loaded, window resized, language changed, its dialog opens): follow without a
  // slide. The nearest parent with a box (the nav's <li> is `contents`: its size is never reported, so the pill kept the
  // English place and width in Vietnamese, 2026-12-12), not offsetParent: inside a dialog that is still
  // closed there is none yet, so the mark never showed in Settings (production only: in development React runs
  // effects twice, the second time after showModal)
  useGSAP(() => {
    const mark = ref.current;
    const track = mark?.parentElement?.closest(":not(.contents)");
    if (!mark || !track) return;
    const size = new ResizeObserver(() => place(mark, false));
    size.observe(track);
    return () => size.disconnect();
  });
  return (
    <span
      ref={ref}
      aria-hidden
      className={`pill-mark pointer-events-none invisible absolute left-0 top-0 rounded-full duration-500 ease-[cubic-bezier(0.25,1,0.5,1)] motion-safe:transition-[translate,width,height] ${look}`}
    />
  );
}
