"use client";

import { useRef } from "react";
import dynamic from "next/dynamic";
import Link from "next/link";
import { ArrowLeft } from "lucide-react";
import { useTranslations } from "next-intl";
import { gsap, motionDuration, POP, popIn, useGSAP } from "@/lib/motion";

const LiquidBackdrop = dynamic(() => import("@/components/canvas/LiquidBackdrop"), { ssr: false });

/** 404: the page is a food that has gone off. The card is the Spoiled liquid (score 0), the 404 drops in digit by
 * digit and its last 4 sags as it lands; one way out, back to the fridge. */
export function NotFound() {
  const t = useTranslations("notFound");
  const root = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const d = motionDuration;
      gsap
        .timeline()
        .from(".nf-card", { autoAlpha: 0, y: 28, scale: 0.96, duration: d(0.6), ease: POP })
        .from(".nf-digit", { autoAlpha: 0, yPercent: -70, rotation: (k) => [-14, 10, -8][k], duration: d(0.6), stagger: 0.09, ease: "back.out(2.2)" }, "<0.15")
        .to(".nf-digit:last-child", { rotation: 9, duration: d(0.9), ease: "elastic.out(1, 0.45)" }, ">-0.1");
      popIn(".nf-in", { stagger: 0.06, delay: d(0.35) });
    },
    { scope: root },
  );

  return (
    <main ref={root} className="flex min-h-dvh items-center justify-center p-4">
      <div className="nf-card card w-full max-w-md overflow-hidden">
        <div className="relative isolate h-64 overflow-hidden rounded-t-[23px]">
          <span aria-hidden className="pointer-events-none absolute inset-0 -z-10 bg-rotten">
            <LiquidBackdrop score={0} />
          </span>
          <p className="nf-in absolute left-4 top-4 flex items-center gap-1.5 rounded-full bg-white/90 px-3 py-1.5 text-[12px] font-medium leading-4 text-rotten-ink">
            <span aria-hidden className="size-1.5 rounded-full bg-rotten" />
            {t("state")}
          </p>
          <p aria-hidden className="absolute bottom-3 left-5 flex font-dot text-[128px] font-semibold leading-none text-paper">
            {[..."404"].map((c, k) => (
              <span key={k} className="nf-digit inline-block origin-bottom-left">
                {c}
              </span>
            ))}
          </p>
        </div>
        <div className="flex flex-col gap-2 p-6">
          <p className="nf-in text-[12px] font-medium leading-4 text-body">{t("code")}</p>
          <h1 className="nf-in text-[24px] font-medium leading-8">{t("title")}</h1>
          <p className="nf-in text-[14px] leading-5 text-body">{t("lead")}</p>
          <Link
            href="/"
            className="nf-in mt-4 inline-flex h-11 w-fit items-center gap-2 rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]"
          >
            <ArrowLeft size={18} strokeWidth={1.5} aria-hidden />
            {t("home")}
          </Link>
        </div>
      </div>
    </main>
  );
}
