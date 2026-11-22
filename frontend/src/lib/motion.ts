"use client";

import gsap from "gsap";
import { useGSAP } from "@gsap/react";
import { Flip } from "gsap/Flip";

gsap.registerPlugin(useGSAP, Flip);

/** 0 when the user prefers reduced motion, so tweens jump straight to the end state. */
export function motionDuration(seconds: number) {
  if (typeof window === "undefined") return seconds;
  return window.matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : seconds;
}

export { Flip, gsap, useGSAP };
