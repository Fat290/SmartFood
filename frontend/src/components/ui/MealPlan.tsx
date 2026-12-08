"use client";

import { useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Plus, Timer } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { cookCookWeekOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { shoppingAddItem } from "@/lib/api/generated/sdk.gen";
import type { CookIngredientRead } from "@/lib/api/generated/types.gen";
import { popIn, useGSAP } from "@/lib/motion";

const BTN = "flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-full px-5 text-[14px] font-medium transition-[transform,background-color,opacity] active:scale-[0.97]";

/** Week menu (2026-12-05): the AI's dishes laid over the next seven dinners by code (GET /cook/week) so food that
 * spoils first is eaten first; the use-soon food no dinner uses is listed apart. Follows the kitchen on every change. */
export function MealPlan() {
  const t = useTranslations("mealPlan");
  const c = useTranslations("cook");
  const locale = useLocale();
  const queryClient = useQueryClient();
  const plan = useQuery(cookCookWeekOptions());

  // Every ingredient to buy for the week once; amounts of the same name in the same unit add up
  const missing = new Map<string, CookIngredientRead>();
  for (const d of plan.data?.days ?? [])
    for (const i of d.dish?.ingredients ?? []) {
      if (i.entry_id || i.staple) continue;
      const key = i.label.trim().toLowerCase();
      const seen = missing.get(key);
      const same = seen && seen.unit === i.unit && seen.quantity !== null && i.quantity !== null;
      missing.set(key, seen ? { ...seen, quantity: same ? seen.quantity! + i.quantity! : seen.quantity } : i);
    }
  const toList = useMutation({
    mutationFn: () =>
      Promise.all([...missing.values()].map((i) => shoppingAddItem({ body: { name: i.label, quantity: i.quantity, unit: i.unit, source: "recipe" }, throwOnError: true }))),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: [{ _id: "shoppingListItems" }] }),
  });

  const root = useRef<HTMLDivElement>(null);
  useGSAP(() => void (plan.isSuccess && popIn(".plan-in", { stagger: 0.05 })), { dependencies: [plan.isSuccess], scope: root });
  const { contextSafe } = useGSAP({ scope: root });
  const steps = contextSafe((d: HTMLDetailsElement) => void (d.open && popIn(d.querySelectorAll(".plan-step"), { stagger: 0.05 }, { y: 8 })));

  if (plan.isPending) return <p role="status" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("planning")}</p>;
  if (plan.isError) return <p role="alert" className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-rotten-ink">{c("failed")}</p>;

  const weekday = new Intl.DateTimeFormat(locale, { weekday: "short" });
  const planned = plan.data.days.some((d) => d.dish);
  return (
    <div ref={root} className="flex flex-col gap-4">
      {plan.data.leftovers.length ? (
        <div className="plan-in flex flex-col gap-2 rounded-2xl bg-tile p-3">
          <p className="text-[12px] font-medium leading-4 text-body">{t("unplanned")}</p>
          <ul className="flex flex-wrap gap-1">
            {[...new Map(plan.data.leftovers.map((u) => [u.name, plan.data.leftovers.filter((v) => v.name === u.name).length]))].map(([name, count]) => (
              <li key={name} className="flex items-center gap-1.5 rounded-full bg-white py-1.5 pl-2.5 pr-3 text-[12px] font-medium">
                <span aria-hidden className="size-2 rounded-full bg-semi" />
                {name}
                {count > 1 ? <span className="text-body">×{count}</span> : null}
              </li>
            ))}
          </ul>
        </div>
      ) : null}
      {!planned ? <p className="plan-in rounded-2xl bg-tile p-3 text-[13px] leading-5 text-body">{t("noDishes")}</p> : null}

      <ol className="flex flex-col gap-1">
        {plan.data.days.map((d, i) => {
          const [y, m, day] = d.day.split("-").map(Number);
          const date = new Date(y, m - 1, day); // local midnight: `new Date("YYYY-MM-DD")` is UTC and can shift the weekday
          const dish = d.dish;
          return (
            <li key={d.day} className="plan-in flex gap-3 rounded-2xl bg-tile p-3">
              <span className={`flex w-11 shrink-0 flex-col items-center gap-0.5 pt-0.5 ${i === 0 ? "text-ink" : "text-body"}`}>
                <span className="text-[12px] leading-4">{i === 0 ? t("today") : weekday.format(date)}</span>
                <span className="text-[20px] font-light leading-6 tabular-nums">{day}</span>
              </span>
              {dish ? (
                <details onToggle={(e) => steps(e.currentTarget)} className="group min-w-0 flex-1">
                  <summary className="flex cursor-pointer list-none flex-col gap-1.5 [&::-webkit-details-marker]:hidden">
                    <span className="text-[15px] font-medium leading-5">{dish.name}</span>
                    <span className="flex items-center gap-1.5 text-[12px] text-body">
                      <Timer size={13} strokeWidth={1.5} aria-hidden />
                      {c("minutes", { minutes: dish.minutes })} · {c("forPeople", { count: dish.servings })}
                    </span>
                    <span className="flex flex-wrap gap-x-3 gap-y-1 text-[12px] leading-4">
                      {dish.ingredients
                        .filter((u) => !u.staple || u.entry_id)
                        .map((u, n) => (
                          <span key={n} className={`flex items-center gap-1.5 ${u.use_soon ? "text-semi-ink" : u.entry_id ? "text-body" : "text-muted"}`}>
                            <span aria-hidden className={`size-1.5 rounded-full ${u.use_soon ? "bg-semi" : u.entry_id ? "bg-fresh" : "bg-ink/20"}`} />
                            {u.label}
                            {u.use_soon ? ` · ${c("useSoon")}` : u.entry_id ? "" : ` · ${t("toBuy")}`}
                          </span>
                        ))}
                    </span>
                    <span className="text-[12px] text-muted group-open:hidden">{t("showSteps")}</span>
                  </summary>
                  <ol className="mt-3 flex flex-col gap-2 border-t border-ink/8 pt-3 text-[13px] leading-5">
                    {dish.steps.map((s, n) => (
                      <li key={n} className="plan-step flex gap-2">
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
          className={`${BTN} bg-white text-[13px] ring-1 ring-inset ring-ink/8 hover:bg-pill disabled:opacity-60`}
        >
          {toList.isSuccess ? <Check size={16} strokeWidth={1.5} aria-hidden /> : <Plus size={16} strokeWidth={1.5} aria-hidden />}
          {toList.isSuccess ? c("inCart") : t("addMissing", { count: missing.size })}
        </button>
      ) : null}
      <p className="px-2 text-[12px] leading-4 text-muted">{t("note")}</p>
    </div>
  );
}
