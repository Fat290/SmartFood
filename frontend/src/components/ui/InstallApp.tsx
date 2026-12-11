"use client";

import { useState } from "react";
import { Download, Share, SquarePlus, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { installApp, useInstallWay } from "@/lib/pwa";

/** The Install button, or on an iPhone the two taps that do it (Safari has no install API). */
export function InstallApp() {
  const t = useTranslations("install");
  const way = useInstallWay();
  if (way === "ios")
    return (
      <ol className="flex flex-col gap-2 text-[13px] font-medium leading-5">
        {([[Share, "ios1"], [SquarePlus, "ios2"]] as const).map(([Icon, key], i) => (
          <li key={key} className="flex items-center gap-2.5">
            <span aria-hidden className="flex size-8 shrink-0 items-center justify-center rounded-full bg-pill">
              <Icon size={16} strokeWidth={1.5} />
            </span>
            {i + 1}. {t(key)}
          </li>
        ))}
      </ol>
    );
  return (
    <button type="button" onClick={() => void installApp()} className="flex h-11 w-fit cursor-pointer items-center gap-2 rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]">
      <Download size={16} strokeWidth={1.5} aria-hidden />
      {t("act")}
    </button>
  );
}

const HIDDEN = "sfg.installHidden";
const wasHidden = () => {
  try {
    return localStorage.getItem(HIDDEN) === "1";
  } catch {
    return true; // storage blocked: it could not stay closed, so it is not shown
  }
};

/** Home on a phone: offers the install until it is closed, then never again (it stays in Settings). */
export function InstallCard() {
  const t = useTranslations("install");
  const way = useInstallWay();
  const [hidden, setHidden] = useState(wasHidden);
  if (!way || hidden) return null;
  const close = () => {
    setHidden(true);
    try {
      localStorage.setItem(HIDDEN, "1");
    } catch {
      // closed until reload
    }
  };
  return (
    <section aria-label={t("title")} className="card relative flex flex-col gap-3 p-4 pr-12">
      <div>
        <h3 className="text-[15px] font-semibold leading-5">{t("title")}</h3>
        <p className="mt-0.5 text-[13px] font-medium leading-5 text-body">{t("lead")}</p>
      </div>
      <InstallApp />
      <button type="button" onClick={close} aria-label={t("close")} className="absolute right-1 top-1 flex size-11 cursor-pointer items-center justify-center rounded-full text-body hover:text-ink">
        <X size={18} strokeWidth={1.5} aria-hidden />
      </button>
    </section>
  );
}
