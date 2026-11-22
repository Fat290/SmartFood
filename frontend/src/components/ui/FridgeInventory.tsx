"use client";

import { Apple, Beef, Carrot, Egg, Fish, Milk, Package, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { daysUntil, type FoodItem, type ItemState } from "@/store/useFoodStore";

// Shared food helpers. The list that lived here became the fridge studio (src/components/fridge/, 2026-11-21)

export const FRESH_DOT: Record<ItemState, string> = { Fresh: "bg-fresh", "Semi-Fresh": "bg-semi", Rotten: "bg-rotten", Unchecked: "bg-ink/25" };

const CATEGORY_ICON: Record<string, LucideIcon> = { Vegetables: Carrot, Fruit: Apple, Meat: Beef, Seafood: Fish, "Dairy & Eggs": Milk };
export const foodIcon = (item: Pick<FoodItem, "name" | "category">): LucideIcon =>
  /egg/i.test(item.name) ? Egg : (CATEGORY_ICON[item.category] ?? Package);

/**
 * Shelf life as text, tone and bar length, in the current language. Food-safety rule: only Fresh (and unchecked)
 * items show a day count (from the FoodKeeper best-before date); Use soon and Spoiled show their hard-coded advice
 * and never promise days.
 */
export function useShelfLife() {
  const t = useTranslations("food");
  const L = useLabels();
  return (item: FoodItem): { text: string; tone: string; left: number } => {
    if (item.freshness === "Rotten") return { text: L.advice("Rotten"), tone: "text-rotten-ink", left: 0.04 };
    if (item.freshness === "Semi-Fresh") return { text: L.advice("Semi-Fresh"), tone: "text-semi-ink", left: 0.2 };
    if (!item.bestBefore) return { text: L.state(item.freshness), tone: "text-body", left: 1 };
    const d = daysUntil(item.bestBefore);
    if (d < 0) return { text: t("pastDate"), tone: "text-semi-ink", left: 0.08 };
    const text = d === 0 ? t("today") : d >= 60 ? t("monthsLeft", { count: Math.round(d / 30) }) : t("daysLeft", { count: d });
    // Within 3 days (the Use first window): amber, so the near dates stand out from the 18-days-left rows
    return { text, tone: d <= 3 ? "text-soon-ink" : "text-body", left: Math.min(1, Math.max(0.08, d / 14)) };
  };
}
