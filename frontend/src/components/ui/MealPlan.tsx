"use client";

import { useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Clock, Plus } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { usersReadKitchenProfileOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { recipesPlanWeek, shoppingAddItem } from "@/lib/api/generated/sdk.gen";
import type { IngredientRead } from "@/lib/api/generated/types.gen";
import { popIn, useGSAP } from "@/lib/motion";

const BTN = "flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-2xl px-5 text-[14px] font-medium transition-[transform,background-color,opacity] active:scale-[0.97]";

/** Week menu: one dinner a day from POST /recipes/plan, using up what spoils first, for the tools and household size
 * saved in Settings. Not stored: every stock change invalidates the queries, so the plan follows the kitchen. */
export function MealPlan() {
  const t = useTranslations("mealPlan");
  const r = useTranslations("recipes");
  const locale = useLocale();
  const queryClient = useQueryClient();
  const profile = useQuery(usersReadKitchenProfileOptions());
  const body = { available_equipment: profile.data?.equipment ?? [], servings: profile.data?.household_size ?? 2, days: 7 };
  const plan = useQuery({
    queryKey: ["recipesPlanWeek", body],
    queryFn: async () => (await recipesPlanWeek({ body, throwOnError: true })).data,
    enabled: !profile.isPending,
  });

  // Every missing ingredient of the week once; amounts of the same food in the same unit add up
  const missing = new Map<string, IngredientRead>();
  for (const d of plan.data?.days ?? [])
    for (const u of d.meal?.missing_ingredients ?? []) {
      const seen = missing.get(u.food_item_id);
      const sum = seen && seen.unit === u.unit && seen.quantity !== null && u.quantity !== null ? seen.quantity + u.quantity : seen?.quantity;
      missing.set(u.food_item_id, seen ? { ...seen, quantity: sum ?? null } : u);
    }
  const toList = useMutation({
    mutationFn: () =>
      Promise.all(
        [...missing.values()].map((u) =>
          shoppingAddItem({ body: { name: u.name, food_item_id: u.food_item_id, quantity: u.quantity, unit: u.unit, source: "recipe" }, throwOnError: true }),
        ),
      ),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [{ _id: "shoppingListItems" }] }),
  });

  const root = useRef<HTMLDivElement>(null);
  // The week pops in day by day once it is planned; opening a day pops its steps in
  useGSAP(() => void (plan.isSuccess && popIn(".plan-in", { stagger: 0.05 })), { dependencies: [plan.isSuccess], scope: root });
  const { contextSafe } = useGSAP({ scope: root });
  const steps = contextSafe((d: HTMLDetailsElement) => void (d.open && popIn(d.querySelectorAll(".plan-step"), { stagger: 0.05 }, { y: 8 })));

  if (plan.isPending) return <p role="status" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("planning")}</p>;
  if (plan.isError) return <p role="alert" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-rotten-ink">{r("failed")}</p>;

  const weekday = new Intl.DateTimeFormat(locale, { weekday: "short" });
  return (
    <div ref={root} className="flex flex-col gap-4">
      {plan.data.unplanned.length ? (
        <div className="plan-in flex flex-col gap-2 rounded-2xl bg-tile p-3">
          <p className="text-[12px] font-medium leading-4 text-body">{t("unplanned")}</p>
          <ul className="flex flex-wrap gap-1">
            {plan.data.unplanned.map((u) => (
              <li key={u.entry_id} className="flex items-center gap-1.5 rounded-full bg-white py-1.5 pl-2.5 pr-3 text-[12px] font-medium">
                <span aria-hidden className="size-2 rounded-full bg-semi" />
                {u.name}
              </li>
            ))}
          </ul>
        </div>
      ) : null}

      <ol className="flex flex-col gap-1">
        {plan.data.days.map((d, i) => {
          const [y, m, day] = d.day.split("-").map(Number);
          const date = new Date(y, m - 1, day); // local midnight: `new Date("YYYY-MM-DD")` is UTC and can shift the weekday
          const meal = d.meal;
          return (
            <li key={d.day} className="plan-in flex gap-3 rounded-2xl bg-tile p-3">
              <span className={`flex w-11 shrink-0 flex-col items-center gap-0.5 pt-0.5 ${i === 0 ? "text-ink" : "text-body"}`}>
                <span className="text-[12px] leading-4">{i === 0 ? t("today") : weekday.format(date)}</span>
                <span className="text-[20px] font-light leading-6 tabular-nums">{day}</span>
              </span>
              {meal ? (
                <details onToggle={(e) => steps(e.currentTarget)} className="group min-w-0 flex-1">
                  <summary className="flex cursor-pointer list-none flex-col gap-1.5 [&::-webkit-details-marker]:hidden">
                    <span className="text-[15px] font-medium leading-5">{meal.name}</span>
                    <span className="flex items-center gap-1.5 text-[12px] text-body">
                      <Clock size={14} strokeWidth={1.5} aria-hidden />
                      {r("timeFor", { minutes: meal.prep_time_minutes, servings: meal.servings })}
                    </span>
                    <span className="flex flex-wrap gap-x-3 gap-y-1 text-[12px] leading-4">
                      {[...meal.matched_ingredients, ...meal.missing_ingredients].map((u) => (
                        <span key={u.food_item_id} className={`flex items-center gap-1.5 ${u.use_soon ? "text-semi-ink" : u.entry_id ? "text-body" : "text-muted"}`}>
                          <span aria-hidden className={`size-1.5 rounded-full ${u.use_soon ? "bg-semi" : u.entry_id ? "bg-fresh" : "bg-ink/20"}`} />
                          {u.name}
                          {u.use_soon ? ` · ${r("useSoon")}` : u.entry_id ? "" : ` · ${r("toBuy")}`}
                        </span>
                      ))}
                    </span>
                    <span className="text-[12px] text-muted group-open:hidden">{t("showSteps")}</span>
                  </summary>
                  <ol className="mt-3 flex flex-col gap-2 border-t border-ink/8 pt-3 text-[13px] leading-5">
                    {meal.instructions.map((s, n) => (
                      <li key={s} className="plan-step flex gap-2">
                        <span className="font-medium text-muted">{n + 1}</span>
                        {s}
                      </li>
                    ))}
                  </ol>
                </details>
              ) : (
                <p className="flex-1 self-center text-[13px] leading-5 text-muted">{t("noMeal")}</p>
              )}
            </li>
          );
        })}
      </ol>

      {missing.size ? (
        <button
          type="button"
          onClick={() => toList.mutate()}
          disabled={toList.isPending || toList.isSuccess}
          className={`${BTN} border border-ink/8 bg-white text-[13px] hover:bg-pill disabled:opacity-60`}
        >
          {toList.isSuccess ? <Check size={16} strokeWidth={1.5} aria-hidden /> : <Plus size={16} strokeWidth={1.5} aria-hidden />}
          {toList.isSuccess ? r("onList") : t("addMissing", { count: missing.size })}
        </button>
      ) : null}
      <p className="px-2 text-[12px] leading-4 text-muted">{t("note")}</p>
    </div>
  );
}
