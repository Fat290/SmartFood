"use client";

import { useEffect, useId, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { usersReadMeOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { useSceneStore } from "@/store/useSceneStore";

// The three things a first-time user needs (v6, 2026-12-05): the tab bar, the scan button, the assistant and its
// neighbours. Each points at the element marked data-tour="<step>" in the HUD
const STEPS = ["tabs", "scan", "assistant"] as const;
const DONE_KEY = "sfg.tourDone";
const BUBBLE = 320;
const PAD = 6;

const seen = () => {
  try {
    return localStorage.getItem(DONE_KEY) === "1";
  } catch {
    return true; // storage blocked: do not show it on every load
  }
};

/** First-run coachmarks: dims the room, rings one HUD element and explains it, three steps, skippable. Starts by
 * itself once, after the opening; Settings can start it again (setTour(0)). */
export function Tour() {
  const t = useTranslations("tour");
  const step = useSceneStore((s) => s.tour);
  const setTour = useSceneStore((s) => s.setTour);
  const [rect, setRect] = useState<DOMRect | null>(null);
  const next = useRef<HTMLButtonElement>(null);
  const title = useId();
  // A new account answers the profile questions first (Onboarding.tsx)
  const ready = useQuery(usersReadMeOptions()).data?.onboarded === true;

  // Once, after the intro flight and the HUD entrance have settled
  useEffect(() => {
    if (!ready || seen()) return;
    const timer = window.setTimeout(() => setTour(0), 2600);
    return () => clearTimeout(timer);
  }, [ready, setTour]);

  useEffect(() => {
    if (step === null) return;
    const measure = () => setRect(document.querySelector(`[data-tour="${STEPS[step]}"]`)?.getBoundingClientRect() ?? null);
    const frame = requestAnimationFrame(measure);
    window.addEventListener("resize", measure);
    next.current?.focus();
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("resize", measure);
    };
  }, [step]);

  const finish = () => {
    try {
      localStorage.setItem(DONE_KEY, "1");
    } catch {
      // shown again next time
    }
    setTour(null);
  };
  useEffect(() => {
    if (step === null) return;
    const key = (e: KeyboardEvent) => e.key === "Escape" && finish();
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });

  if (step === null || !rect) return null;
  const last = step === STEPS.length - 1;
  const id = STEPS[step];
  const vw = window.innerWidth;
  const vh = window.innerHeight;
  // Under the element when there is room (the top bar), else above it (the phone tab bar)
  const below = rect.bottom + 230 < vh;
  const left = Math.min(Math.max(rect.left + rect.width / 2 - BUBBLE / 2, 12), vw - Math.min(BUBBLE, vw - 24) - 12);

  return (
    <div className="fixed inset-0 z-50" role="dialog" aria-modal="true" aria-labelledby={title}>
      {/* The ring's own shadow dims everything else; the layer under it swallows clicks on the HUD */}
      <div
        aria-hidden
        className="pointer-events-none absolute rounded-full outline-3 outline-lime transition-all duration-300"
        style={{
          left: rect.left - PAD,
          top: rect.top - PAD,
          width: rect.width + PAD * 2,
          height: rect.height + PAD * 2,
          boxShadow: "0 0 0 9999px rgb(14 14 18 / 0.55)",
        }}
      />
      {/* The bubble stays charcoal in both modes: the lime step label needs a dark ground */}
      <div
        className="absolute flex flex-col gap-2 rounded-3xl bg-coal p-4 text-paper shadow-[0_20px_48px_-16px_rgb(0_0_0/0.5)]"
        style={{ left, width: `min(${BUBBLE}px, calc(100vw - 24px))`, ...(below ? { top: rect.bottom + 18 } : { bottom: vh - rect.top + 18 }) }}
      >
        <p className="text-[12px] font-semibold leading-4 text-lime">{t("step", { n: step + 1 })}</p>
        <h2 id={title} className="text-[16px] font-semibold leading-6">
          {t(`${id}.title`)}
        </h2>
        <p className="text-[14px] leading-5 text-paper/80">{t(`${id}.body`)}</p>
        <div className="mt-1 flex items-center justify-between gap-3">
          <button type="button" onClick={finish} className="h-10 cursor-pointer rounded-full px-1 text-[13px] font-medium text-paper/75 hover:text-paper">
            {t("skip")}
          </button>
          <button
            ref={next}
            type="button"
            onClick={() => (last ? finish() : setTour(step + 1))}
            className="h-10 cursor-pointer rounded-full bg-paper px-5 text-[14px] font-semibold text-coal transition-transform active:scale-[0.97]"
          >
            {last ? t("done") : t("next")}
          </button>
        </div>
      </div>
    </div>
  );
}
