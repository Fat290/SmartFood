"use client";

import { useEffect, useSyncExternalStore, type ReactNode } from "react";
import { NextIntlClientProvider, useTranslations } from "next-intl";
import en from "@/i18n/en.json";
import vi from "@/i18n/vi.json";
import type { Freshness, FoodLocation, ItemState } from "@/store/useFoodStore";
import type { Angle, Compartment, FridgePart, Hotspot, Tab } from "@/store/useSceneStore";

// VI / EN without i18n routing: the whole app renders on the client (AuthGate), so the locale lives in localStorage
// and both message files ship in the bundle (a few KB). Server text (notification messages, API errors) stays English.
export const LOCALES = { en: "English", vi: "Tiếng Việt" } as const;
export type Locale = keyof typeof LOCALES;
const MESSAGES: Record<Locale, typeof en> = { en, vi };
const KEY = "sfg.locale";
const listeners = new Set<() => void>();

/** The chosen locale (also sent to the API as Accept-Language, so its 422 messages match). */
export function currentLocale(): Locale {
  try {
    const saved = localStorage.getItem(KEY);
    if (saved === "en" || saved === "vi") return saved;
  } catch {
    // storage blocked: fall through to the browser language
  }
  return navigator.language.toLowerCase().startsWith("vi") ? "vi" : "en";
}

export function setLocale(locale: Locale) {
  try {
    localStorage.setItem(KEY, locale);
  } catch {
    // the choice lasts until reload
  }
  listeners.forEach((l) => l());
}

const subscribe = (l: () => void) => (listeners.add(l), () => void listeners.delete(l));
export const useLocale = () => useSyncExternalStore<Locale>(subscribe, currentLocale, () => "en");

export function I18nProvider({ children }: { children: ReactNode }) {
  const locale = useLocale();
  useEffect(() => {
    document.documentElement.lang = locale;
    // For the service worker, which shows reminders with the app closed (public/sw.js). No Cache API over plain http
    if ("caches" in window) void caches.open("sfg-prefs").then((c) => c.put("/app-language", new Response(locale))).catch(() => {});
  }, [locale]);
  return (
    <NextIntlClientProvider locale={locale} messages={MESSAGES[locale]} timeZone={Intl.DateTimeFormat().resolvedOptions().timeZone}>
      {children}
    </NextIntlClientProvider>
  );
}

/** The shared label tables (states, zones, advice, tabs, 3D parts) in the current language. Advice stays a fixed
 * table per state (food-safety rule 1), only translated. */
export function useLabels() {
  const t = useTranslations("common");
  return {
    state: (s: ItemState) => t(`state.${s}`),
    advice: (s: Freshness) => t(`advice.${s}`),
    zone: (z: FoodLocation) => t(`zone.${z}`),
    tab: (id: Tab) => t(`tab.${id}`),
    angle: (a: Angle) => t(`angle.${a}`),
    part: (p: FridgePart) => t(`part.${p}`),
    hotspot: (h: Hotspot) => t(`hotspot.${h}`),
    compartment: (c: Compartment) => t(`compartment.${c}`),
    compartmentShort: (c: Compartment) => t(`compartmentShort.${c}`), // the 3D pins
    category: (c: string) => (t.has(`category.${c}`) ? t(`category.${c}`) : c),
    // Storage section names as seeded (backend DEFAULT_STORAGE); a section the user named stays as typed
    section: (name: string) => (t.has(`section.${name}`) ? t(`section.${name}`) : name),
  };
}
/** A USDA FoodKeeper storage time ("6-18 Months") in the current language: the figure stays, only its words change. A
 * wording we do not know is shown as it is. */
export function useWindowText() {
  const t = useTranslations("common.window");
  return (text: string) =>
    text.replace(/not recommended|indefinitely|or until ripe|(?:when|until) ripe|\b(?:day|week|month|year|hour)s?\b/gi, (word) => {
      const key = word.toLowerCase().replace(/^(day|week|month|year|hour)s$/, "$1");
      return t.has(key as "day") ? t(key as "day") : word;
    });
}
export type Labels = ReturnType<typeof useLabels>;
