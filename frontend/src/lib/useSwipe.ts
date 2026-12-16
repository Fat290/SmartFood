"use client";

import { useLayoutEffect, useRef, useState } from "react";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";

type Dir = 1 | -1;

/** Swipe a calendar to its next (finger to the left) or previous page (user decision 2026-12-16): the element follows a
 * finger or pen, and a two-finger sideways scroll on a trackpad; a mouse keeps the arrows. Let go past a quarter of the
 * width, or flick, and `turn(dir)` runs while the new page slides in; otherwise it springs back. `can(dir)` is the same
 * limit as the arrow (a page it cannot go to only gives a little). Returns the ref to put on the element. */
export function useSwipe(can: (dir: Dir) => boolean, turn: (dir: Dir) => void) {
  const [el, setEl] = useState<HTMLElement | null>(null);
  const latest = useRef({ can, turn });
  useLayoutEffect(() => {
    latest.current = { can, turn };
  });

  useGSAP(
    (_, contextSafe) => {
      if (!el || !contextSafe) return;
      const width = () => el.offsetWidth || 320;
      const dirOf = (dx: number): Dir => (dx < 0 ? 1 : -1);
      const follow = contextSafe((dx: number) => gsap.set(el, { x: latest.current.can(dirOf(dx)) ? dx : dx / 4 }));
      const settle = contextSafe((dx: number, flick = false) => {
        const dir = dirOf(dx);
        if ((Math.abs(dx) > width() / 4 || flick) && latest.current.can(dir)) {
          latest.current.turn(dir);
          gsap.fromTo(el, { x: dir * 48, autoAlpha: 0.2 }, { x: 0, autoAlpha: 1, duration: motionDuration(0.3), ease: POP, clearProps: "transform,opacity,visibility" });
        } else gsap.to(el, { x: 0, duration: motionDuration(0.3), ease: POP, clearProps: "transform" });
      });

      // Touch and pen: a sideways move of 10 px takes the swipe; an upright one leaves it to the page's scroll
      let id: number | null = null;
      let x0 = 0;
      let y0 = 0;
      let t0 = 0;
      let dx = 0;
      let axis: "x" | "y" | null = null;
      const swallow = (e: Event) => {
        e.stopPropagation();
        e.preventDefault();
      };
      const down = (e: PointerEvent) => {
        if (e.pointerType === "mouse" || !e.isPrimary) return;
        id = e.pointerId;
        [x0, y0, t0, dx, axis] = [e.clientX, e.clientY, e.timeStamp, 0, null];
      };
      const move = (e: PointerEvent) => {
        if (e.pointerId !== id) return;
        const [mx, my] = [e.clientX - x0, e.clientY - y0];
        if (!axis) {
          if (Math.max(Math.abs(mx), Math.abs(my)) < 10) return;
          axis = Math.abs(mx) > Math.abs(my) ? "x" : "y";
          if (axis === "y") return void (id = null);
          el.setPointerCapture?.(e.pointerId);
          gsap.killTweensOf(el);
        }
        e.stopPropagation(); // a sideways swipe is not also a drag of the phone sheet around it
        dx = mx;
        follow(dx);
      };
      const up = (e: PointerEvent) => {
        if (e.pointerId !== id) return;
        id = null;
        if (axis !== "x") return;
        settle(dx, Math.abs(dx) > 30 && Math.abs(dx) / Math.max(e.timeStamp - t0, 1) > 0.5);
        el.addEventListener("click", swallow, { capture: true, once: true }); // the tap that ends a swipe opens no day
        setTimeout(() => el.removeEventListener("click", swallow, true), 300);
      };
      const cancel = (e: PointerEvent) => {
        if (e.pointerId !== id) return;
        id = null;
        if (axis === "x") settle(0);
      };

      // Trackpad: sideways wheel deltas add up; past the quarter the page turns at once and the rest of that gesture
      // (its momentum) is ignored until it has been still for 200 ms; stopping short springs back after 120 ms
      let acc = 0;
      let locked = false;
      let quiet: ReturnType<typeof setTimeout> | undefined;
      let unlock: ReturnType<typeof setTimeout> | undefined;
      const wheel = (e: WheelEvent) => {
        if (e.ctrlKey || Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
        e.preventDefault();
        clearTimeout(quiet);
        if (locked) {
          clearTimeout(unlock);
          unlock = setTimeout(() => (locked = false), 200);
          return;
        }
        acc -= e.deltaX;
        if (Math.abs(acc) > width() / 4 && latest.current.can(dirOf(acc))) {
          settle(acc);
          [acc, locked] = [0, true];
          unlock = setTimeout(() => (locked = false), 200);
          return;
        }
        follow(acc);
        quiet = setTimeout(() => {
          acc = 0;
          settle(0);
        }, 120);
      };

      const style = el.style;
      [style.touchAction, style.overscrollBehaviorX] = ["pan-y pinch-zoom", "contain"];
      el.addEventListener("pointerdown", down);
      el.addEventListener("pointermove", move);
      el.addEventListener("pointerup", up);
      el.addEventListener("pointercancel", cancel);
      el.addEventListener("wheel", wheel, { passive: false });
      return () => {
        [style.touchAction, style.overscrollBehaviorX] = ["", ""];
        el.removeEventListener("pointerdown", down);
        el.removeEventListener("pointermove", move);
        el.removeEventListener("pointerup", up);
        el.removeEventListener("pointercancel", cancel);
        el.removeEventListener("wheel", wheel);
        clearTimeout(quiet);
        clearTimeout(unlock);
      };
    },
    { dependencies: [el] },
  );
  return setEl;
}
