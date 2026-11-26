"use client";

import { useRef } from "react";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";

/** A figure that counts up to `value` (from 0 on mount, from the old value after a change). The text is GSAP's, never
 * React's: React would keep writing to a text node GSAP has replaced. */
export function Count({ value, decimals = 0, className }: { value: number; decimals?: number; className?: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const shown = useRef(0);
  useGSAP(
    () => {
      const el = ref.current!;
      const counter = { n: shown.current };
      const write = () => (el.textContent = counter.n.toFixed(decimals));
      write(); // before the first paint, so the span is never empty
      gsap.to(counter, {
        n: value,
        duration: motionDuration(0.9),
        ease: "power3.out",
        onUpdate: () => {
          shown.current = counter.n;
          write();
        },
      });
    },
    { dependencies: [value, decimals] },
  );
  return <span ref={ref} className={className} />;
}
