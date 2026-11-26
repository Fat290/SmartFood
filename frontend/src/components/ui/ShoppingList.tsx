"use client";

import { useRef, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Plus, Trash2 } from "lucide-react";
import { useTranslations } from "next-intl";
import {
  shoppingAddItemMutation,
  shoppingBuyItemMutation,
  shoppingDeleteItemMutation,
  shoppingListItemsOptions,
  shoppingListSuggestionsOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { ShoppingItemRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { useLabels } from "@/lib/i18n";
import { gsap, leave, motionDuration, popIn, useGSAP, useListMotion } from "@/lib/motion";
import { LOCATIONS, type FoodLocation } from "@/store/useFoodStore";

const ROW = "flex items-center gap-2 rounded-2xl bg-tile py-1.5 pl-1.5 pr-2";
const ICON_BTN =
  "flex size-10 shrink-0 cursor-pointer items-center justify-center rounded-lg transition-[transform,background-color,color] active:scale-[0.94] disabled:cursor-wait disabled:opacity-50";

const amount = (i: Pick<ShoppingItemRead, "quantity" | "unit">) => (i.quantity ? `${i.quantity}${i.unit ? ` ${i.unit}` : ""}` : null);

/**
 * The household's shopping list. Ticking an item off ("Bought") puts it straight into stock in its zone, not yet
 * checked; foods that ran out or were thrown away lately are offered as one-tap suggestions.
 */
export function ShoppingList() {
  const t = useTranslations("shopping");
  const L = useLabels();
  const queryClient = useQueryClient();
  const refresh = { onSuccess: () => queryClient.invalidateQueries() };
  const list = useQuery(shoppingListItemsOptions());
  const suggestions = useQuery(shoppingListSuggestionsOptions());
  const add = useMutation({ ...shoppingAddItemMutation(), ...refresh });
  const buy = useMutation({ ...shoppingBuyItemMutation(), ...refresh });
  const remove = useMutation({ ...shoppingDeleteItemMutation(), ...refresh });
  const [zone, setZone] = useState<FoodLocation>("Fridge");
  const error = add.error ?? buy.error ?? remove.error;

  const items = list.data ?? [];
  const root = useRef<HTMLDivElement>(null);
  // The list pops in once it has loaded; then a bought item slides down into Bought and the rest close up
  useGSAP(() => void (list.isSuccess && popIn(".shop-in", { stagger: 0.04 })), { dependencies: [list.isSuccess], scope: root });
  useListMotion(root, items.map((i) => `${i.id}${i.is_done}`).join());
  const { contextSafe } = useGSAP({ scope: root });
  // The tick stamps in before the item moves to Bought
  const tick = contextSafe((el: HTMLElement) =>
    gsap.fromTo(el, { scale: 0.6, color: "#ffffff", backgroundColor: "#1c1c1e" }, { scale: 1, duration: motionDuration(0.45), ease: "back.out(3)" }),
  );
  const open = items.filter((i) => !i.is_done);
  const done = items.filter((i) => i.is_done);

  const submit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = e.currentTarget;
    const name = String(new FormData(form).get("name")).trim();
    if (!name) return;
    add.mutate({ body: { name, zone } }, { onSuccess: () => form.reset() });
  };

  return (
    <div ref={root} className="relative flex flex-col gap-3">
      <form onSubmit={submit} className="flex gap-2">
        <input name="name" required maxLength={100} placeholder={t("addPlaceholder")} aria-label={t("add")} autoComplete="off" className="field min-w-0 flex-1" />
        <select aria-label={t("goesIn")} value={zone} onChange={(e) => setZone(e.target.value as FoodLocation)} className="field w-26! shrink-0">
          {LOCATIONS.map((l) => (
            <option key={l} value={l}>
              {L.zone(l)}
            </option>
          ))}
        </select>
        <button type="submit" disabled={add.isPending} aria-label={t("addButton")} className={`${ICON_BTN} size-11 rounded-full bg-ink text-white hover:bg-ink/85`}>
          <Plus size={18} strokeWidth={1.5} aria-hidden />
        </button>
      </form>

      {suggestions.data?.length ? (
        <section aria-label={t("ranOut")} className="flex flex-col gap-1.5">
          <h3 className="px-1 text-[12px] font-medium leading-4 text-body">{t("ranOut")}</h3>
          <div className="flex flex-wrap gap-1.5">
            {suggestions.data.slice(0, 8).map((s) => (
              <button
                key={s.name}
                type="button"
                disabled={add.isPending}
                onClick={() =>
                  add.mutate({ body: { name: s.name, food_item_id: s.food_item_id, unit: s.unit, zone: s.zone, source: s.outcome === "discarded" ? "discarded" : "used_up" } })
                }
                className="shop-in flex h-9 cursor-pointer items-center gap-1.5 rounded-full border border-ink/8 bg-tile px-3 text-[12px] transition-[transform,background-color] hover:bg-pill active:scale-[0.97]"
              >
                <Plus size={14} strokeWidth={1.5} aria-hidden />
                {s.name}
                <span className={s.outcome === "discarded" ? "text-rotten-ink" : "text-body"}>· {s.outcome === "discarded" ? t("thrownAway") : t("usedUp")}</span>
              </button>
            ))}
          </div>
        </section>
      ) : null}

      {error ? (
        <p role="alert" className="rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] leading-5 text-rotten-ink">
          {errorText(error)}
        </p>
      ) : null}

      {open.length === 0 && done.length === 0 ? (
        <p className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{list.isPending ? t("loading") : t("empty")}</p>
      ) : null}

      <ul aria-label={t("toBuy")} className="flex flex-col gap-1">
        {open.map((i) => (
          <li key={i.id} data-flip={i.id} className={`shop-in ${ROW}`}>
            <button
              type="button"
              disabled={buy.isPending}
              onClick={(e) => {
                tick(e.currentTarget);
                buy.mutate({ path: { item_id: i.id }, body: {} });
              }}
              aria-label={t("bought", { name: i.name, zone: L.zone(i.zone) })}
              className={`${ICON_BTN} border border-ink/15 bg-white text-transparent hover:text-ink/40`}
            >
              <Check size={18} strokeWidth={2} aria-hidden />
            </button>
            <span className="min-w-0 flex-1">
              <span className="block truncate text-[14px] font-medium leading-5">{i.name}</span>
              <span className="block truncate text-[12px] leading-4 text-body">
                {[L.zone(i.zone), amount(i), i.source === "manual" ? null : t(`source.${i.source}`)].filter(Boolean).join(" · ")}
              </span>
            </span>
            <button type="button" onClick={(e) => void leave(e.currentTarget.closest("li"), () => remove.mutateAsync({ path: { item_id: i.id } })).catch(() => {})} aria-label={t("remove", { name: i.name })} className={`${ICON_BTN} text-muted hover:bg-pill hover:text-rotten-ink`}>
              <Trash2 size={16} strokeWidth={1.5} aria-hidden />
            </button>
          </li>
        ))}
      </ul>

      {done.length ? (
        <section aria-label={t("boughtTitle")} className="flex flex-col gap-1">
          <h3 className="px-1 text-[12px] font-medium leading-4 text-body">{t("boughtLead")}</h3>
          <ul className="flex flex-col gap-1">
            {done.map((i) => (
              <li key={i.id} data-flip={i.id} className={`shop-in ${ROW} [&>*]:opacity-70`}>
                <span className={`${ICON_BTN} cursor-default bg-ink text-white`}>
                  <Check size={18} strokeWidth={2} aria-hidden />
                </span>
                <span className="min-w-0 flex-1 truncate text-[14px] leading-5 line-through decoration-ink/30">{i.name}</span>
                <span className="text-[12px] text-body">{L.zone(i.zone)}</span>
              </li>
            ))}
          </ul>
        </section>
      ) : null}
    </div>
  );
}
