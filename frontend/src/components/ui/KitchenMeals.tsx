"use client";

import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Users } from "lucide-react";
import { useTranslations } from "next-intl";
import { cookGetPlanOptions, cookMealEatenMutation } from "@/lib/api/generated/@tanstack/react-query.gen";
import type { PlannedMealRead } from "@/lib/api/generated/types.gen";
import { isoDay, shiftDay } from "@/components/ui/MealLog";
import { AllergyLine } from "@/components/ui/WeekPanes";

const PORTIONS: [number, string][] = [
  [0.5, "½"],
  [1, "1"],
  [1.5, "1½"],
  [2, "2"],
];

/** The kitchen's menu meals of one day, on top of this person's own log (user decision 2026-12-22): planned, cooked by
 * someone, and a tap to log the portion they ate. Nobody logs a meal for someone else. */
export function KitchenMeals({ day }: { day: string }) {
  const t = useTranslations("meals");
  const plan = useQuery(cookGetPlanOptions({ query: { start: day, end: day } }));
  const today = isoDay(new Date());
  const meals = (plan.data?.meals ?? []).filter((m) => m.day === day);
  if (!meals.length) return null;
  return (
    <section aria-labelledby="kitchen-meals" className="flex flex-col gap-2 rounded-2xl bg-tile p-3">
      <h3 id="kitchen-meals" className="flex items-center gap-1.5 px-1 text-[13px] font-semibold leading-5">
        <Users size={14} strokeWidth={1.5} aria-hidden />
        {t("kitchen")}
      </h3>
      <ul className="flex flex-col gap-1.5">
        {meals.map((m) => (
          // Like "cooked": only today's meal, or yesterday's dinner confirmed the morning after
          <KitchenMeal key={m.id} meal={m} open={day === today || day === shiftDay(today, -1)} />
        ))}
      </ul>
    </section>
  );
}

function KitchenMeal({ meal, open }: { meal: PlannedMealRead; open: boolean }) {
  const t = useTranslations("meals");
  const w = useTranslations("week");
  const queryClient = useQueryClient();
  const [portions, setPortions] = useState(1);
  const ate = useMutation({ ...cookMealEatenMutation(), onSuccess: () => void queryClient.invalidateQueries() });
  const canLog = open && meal.cooked && !meal.eaten && meal.ingredients.length > 0;
  return (
    <li className="flex flex-col gap-2 rounded-xl bg-white/70 p-3">
      <div className="flex items-start justify-between gap-3">
        <span className="min-w-0">
          <span className="block text-[12px] leading-4 text-body">{t(`slot.${meal.slot}`)}</span>
          <span className="block text-[14px] font-medium leading-5">{meal.name}</span>
          <AllergyLine meal={meal} />
        </span>
        <span className={`flex shrink-0 items-center gap-1 text-[12px] font-medium leading-4 ${meal.eaten ? "text-fresh-ink" : "text-body"}`}>
          {meal.eaten ? <Check size={14} strokeWidth={1.5} aria-hidden /> : null}
          {meal.eaten ? t("logged") : meal.cooked ? (meal.cooked_by ? w("cookedBy", { name: meal.cooked_by }) : w("cooked")) : t("planned")}
        </span>
      </div>
      {canLog ? (
        <div className="flex flex-wrap items-center gap-2">
          <div role="group" aria-label={t("portions")} className="flex gap-1">
            {PORTIONS.map(([value, label]) => (
              <button
                key={value}
                type="button"
                aria-pressed={portions === value}
                onClick={() => setPortions(value)}
                className="h-11 min-w-11 cursor-pointer rounded-full border border-ink/8 bg-tile px-3 text-[13px] tabular-nums transition-[transform,background-color] hover:bg-pill active:scale-[0.97] aria-pressed:border-transparent aria-pressed:bg-ink aria-pressed:font-medium aria-pressed:text-white"
              >
                {label}
              </button>
            ))}
          </div>
          <button
            type="button"
            disabled={ate.isPending}
            aria-busy={ate.isPending}
            onClick={() => ate.mutate({ path: { meal_id: meal.id }, body: { portions } })}
            className="ml-auto flex h-11 cursor-pointer items-center rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.97] disabled:cursor-wait disabled:opacity-60"
          >
            {t("iAte")}
          </button>
        </div>
      ) : null}
      {ate.isError ? (
        <p role="alert" className="text-[12px] leading-4 text-rotten-ink">
          {t("ateFailed")}
        </p>
      ) : null}
    </li>
  );
}
