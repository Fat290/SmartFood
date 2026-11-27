"use client";

import { useLayoutEffect, useRef, type RefObject } from "react";
import gsap from "gsap";
import { useGSAP } from "@gsap/react";
import { Flip } from "gsap/Flip";

gsap.registerPlugin(useGSAP, Flip);
// The app animates "whatever of this is on screen" (rows, notes, cards): an empty list is normal, not a mistake, so GSAP's
// "target not found" warning only buried real messages in the console
gsap.config({ nullTargetWarn: false });

/** 0 when the user prefers reduced motion, so tweens jump straight to the end state. */
export function motionDuration(seconds: number) {
  if (typeof window === "undefined") return seconds;
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : seconds;
}

/** The app's bounce (user decision 2026-11-26: livelier motion): a small overshoot, then it settles. */
export const POP = "back.out(1.6)";

/** Pop items in one after another: they rise 14 px and grow from 96 % with a small overshoot. `vars` tune the tween,
 * `from` the start (e.g. `{ x: 28 }` to come in from the right). */
export function popIn(targets: gsap.TweenTarget, vars: gsap.TweenVars = {}, from: gsap.TweenVars = {}) {
  return gsap.fromTo(
    targets,
    { autoAlpha: 0, y: 14, scale: 0.96, ...from },
    { autoAlpha: 1, x: 0, y: 0, scale: 1, duration: motionDuration(0.5), stagger: 0.05, ease: POP, clearProps: "transform", ...vars },
  );
}

/** Rows marked `data-flip="<id>"` inside `scope` slide to their new place when `key` changes (FLIP on offsetTop, so a
 * scroll does not count as a move), and rows that were not there before pop in. `key` names the data, e.g. the ids
 * joined; a change of filter keeps the key, so the list's own entrance plays instead. The scope must be the rows'
 * offsetParent (`relative`). The places are read after every render, so they are never stale. */
export function useListMotion(scope: RefObject<HTMLElement | null>, key: string) {
  const tops = useRef<Map<string, number>>(null);
  const lastKey = useRef(key);
  const { contextSafe } = useGSAP({ scope });
  const animate = contextSafe((rows: HTMLElement[], before: Map<string, number>) => {
    const born = rows.filter((el) => !before.has(el.dataset.flip!));
    if (born.length) popIn(born, { stagger: 0.04 });
    for (const el of rows) {
      const was = before.get(el.dataset.flip!);
      if (was !== undefined && was !== el.offsetTop)
        gsap.fromTo(el, { y: was - el.offsetTop }, { y: 0, duration: motionDuration(0.55), ease: POP, clearProps: "transform" });
    }
  });
  useLayoutEffect(() => {
    const rows = scope.current ? [...scope.current.querySelectorAll<HTMLElement>("[data-flip]")] : [];
    const before = tops.current;
    tops.current = new Map(rows.map((el) => [el.dataset.flip!, el.offsetTop]));
    if (before && key !== lastKey.current) animate(rows, before);
    lastKey.current = key;
  });
}

/** Play a row out (slide right and fade) and then run `action`; if the action fails the row comes back. The rows
 * below close the gap with useListMotion once the row is gone (folding its height here would make them slide twice). */
export async function leave(el: Element | null, action: () => Promise<unknown>) {
  if (el) await gsap.to(el, { x: 48, autoAlpha: 0, scale: 0.96, duration: motionDuration(0.28), ease: "power2.in" });
  try {
    return await action();
  } catch (e) {
    if (el) gsap.set(el, { clearProps: "all" });
    throw e;
  }
}

export { Flip, gsap, useGSAP };
