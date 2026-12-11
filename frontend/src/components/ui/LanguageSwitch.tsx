"use client";

import { useTranslations } from "next-intl";
import { PillMark } from "@/components/ui/PillMark";
import { LOCALES, setLocale, useLocale, type Locale } from "@/lib/i18n";

/** English / Tiếng Việt, kept per browser (Settings and the privacy page). */
export function LanguageSwitch() {
  const t = useTranslations("settings");
  const locale = useLocale();
  return (
    <div role="group" aria-label={t("language")} className="relative flex gap-0.5 rounded-full bg-ink/6 well p-1">
      <PillMark active={locale} />
      {(Object.keys(LOCALES) as Locale[]).map((l) => (
        <button
          key={l}
          type="button"
          lang={l}
          aria-pressed={locale === l}
          onClick={() => setLocale(l)}
          className="relative h-9 flex-1 cursor-pointer rounded-full text-[13px] font-medium transition-[transform,background-color] hover:bg-white/60 active:scale-[0.97] aria-pressed:hover:bg-transparent"
        >
          {LOCALES[l]}
        </button>
      ))}
    </div>
  );
}
