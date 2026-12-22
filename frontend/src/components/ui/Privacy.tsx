"use client";

import Link from "next/link";
import { ArrowLeft, Mail } from "lucide-react";
import { useTranslations } from "next-intl";
import { LanguageSwitch } from "@/components/ui/LanguageSwitch";

// Public contact address: the app's own mailbox, the one that sends the codes (user decision 2026-12-21)
const CONTACT = "smartfoodguardian@gmail.com";

/** The privacy policy, in the messages files. It states what the code does: update it with every change to what is
 * stored, sent to a third party (Gemini, Cloudinary) or can be deleted. */
export function Privacy() {
  const t = useTranslations("privacy");
  const sections = t.raw("sections") as { title: string; lines: string[] }[];
  return (
    // The page scrolls inside this box: faded edges and no scrollbar, like every scroll area of the app
    <main className="h-dvh overflow-y-auto overscroll-contain outline-none masked-edges" tabIndex={0}>
      <div className="mx-auto flex w-full max-w-2xl flex-col gap-6 px-4 py-8 pt-[max(2rem,env(safe-area-inset-top))]">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <Link href="/" className="inline-flex h-11 items-center gap-2 rounded-full bg-pill px-4 text-[14px] font-medium transition-[transform,background-color] hover:bg-ink/10 active:scale-[0.97]">
            <ArrowLeft size={18} strokeWidth={1.5} aria-hidden />
            {t("back")}
          </Link>
          <div className="w-56">
            <LanguageSwitch />
          </div>
        </div>
        <header className="flex flex-col gap-2">
          <h1 className="text-[32px] font-light leading-10 tracking-[-0.02em]">{t("title")}</h1>
          <p className="text-[13px] leading-5 tabular-nums text-body">{t("updated")}</p>
          <p className="mt-2 text-[15px] leading-6">{t("intro")}</p>
        </header>
        {sections.map((s) => (
          <section key={s.title} className="flex flex-col gap-3 rounded-3xl bg-white p-5">
            <h2 className="text-[17px] font-medium leading-6">{s.title}</h2>
            <ul className="flex list-disc flex-col gap-2 pl-5 text-[15px] leading-6 text-body marker:text-muted">
              {s.lines.map((line) => (
                <li key={line}>{line}</li>
              ))}
            </ul>
          </section>
        ))}
        <a href={`mailto:${CONTACT}`} aria-label={`${t("contactAction")}: ${CONTACT}`} className="inline-flex h-11 w-fit items-center gap-2 rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]">
          <Mail size={18} strokeWidth={1.5} aria-hidden />
          {CONTACT}
        </a>
      </div>
    </main>
  );
}
