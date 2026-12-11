"use client";

import { createElement, useEffect, useRef, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, Check, Lightbulb, Minus, Plus, ScanLine, Share2, Trash2, X } from "lucide-react";
import { useTranslations } from "next-intl";
import {
  shoppingAddIdeaMutation,
  shoppingAddItemMutation,
  shoppingAskIdeasMutation,
  shoppingDeleteItemMutation,
  shoppingDismissIdeaMutation,
  shoppingListIdeasOptions,
  shoppingListItemsOptions,
  shoppingListSuggestionsOptions,
  shoppingUpdateItemMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { IdeaRead, ShoppingItemRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { useLabels } from "@/lib/i18n";
import { gsap, leave, motionDuration, POP, popIn, useGSAP, useListMotion } from "@/lib/motion";
import { foodIcon } from "@/components/ui/FridgeInventory";
import { Bone, RowsSkeleton } from "@/components/ui/Skeleton";
import { ShoppingReceipt } from "@/components/ui/ShoppingReceipt";
import { Who } from "@/components/ui/Who";
import { useSceneStore } from "@/store/useSceneStore";
import { CATEGORIES, type FoodItem } from "@/store/useFoodStore";

const ICON_BTN =
  "flex size-9 shrink-0 cursor-pointer items-center justify-center rounded-full transition-[transform,background-color,color] active:scale-[0.94] disabled:cursor-wait disabled:opacity-50";
// One step of the −/+ per unit: whole pieces, 100 g / ml, half a kilo or litre
const STEP: Record<string, number> = { g: 100, ml: 100, kg: 0.5, l: 0.5 };

/** A −/+ amount with its unit; the minus stops at one step. */
function Stepper({ value, unit, label, onChange, disabled }: { value: number; unit: string; label: string; onChange: (n: number) => void; disabled?: boolean }) {
  const t = useTranslations("shopping");
  const u = useTranslations("scanner");
  const step = STEP[unit] ?? 1;
  return (
    <span role="group" aria-label={label} className="flex h-9 shrink-0 items-center rounded-full bg-white/80 ring-1 ring-inset ring-ink/8">
      <button type="button" disabled={disabled || value <= step} onClick={() => onChange(+(value - step).toFixed(2))} aria-label={t("less")} className={`${ICON_BTN} hover:bg-pill`}>
        <Minus size={14} strokeWidth={1.5} aria-hidden />
      </button>
      <span className="min-w-12 text-center text-[13px] font-medium tabular-nums">
        {value} <span className="font-normal text-body">{u(`unit.${unit}`)}</span>
      </span>
      <button type="button" disabled={disabled} onClick={() => onChange(+(value + step).toFixed(2))} aria-label={t("more")} className={`${ICON_BTN} hover:bg-pill`}>
        <Plus size={14} strokeWidth={1.5} aria-hidden />
      </button>
    </span>
  );
}

/** One AI idea: what, how much (changeable before adding), why; add it to the shared list or drop it. */
function IdeaCard({ idea, onAdd, onDismiss, busy }: { idea: IdeaRead; onAdd: (q: number) => void; onDismiss: () => void; busy: boolean }) {
  const t = useTranslations("shopping");
  const L = useLabels();
  const [qty, setQty] = useState(idea.quantity);
  return (
    <li className="idea-in flex w-56 shrink-0 snap-start flex-col gap-2 rounded-2xl bg-white/80 p-2.5 ring-1 ring-inset ring-ink/6">
      <div className="flex items-start gap-2">
        <span aria-hidden className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-tile">
          {createElement(foodIcon({ name: idea.name, category: idea.category as FoodItem["category"] }), { size: 18, strokeWidth: 1.5 })}
        </span>
        <span className="min-w-0 flex-1">
          <span className="block truncate text-[14px] font-medium leading-5">{idea.name}</span>
          <span className="block text-[12px] leading-4 text-body">{L.category(idea.category)}</span>
        </span>
        <button type="button" onClick={onDismiss} disabled={busy} aria-label={t("dismissIdea", { name: idea.name })} className={`${ICON_BTN} -mr-1 -mt-1 size-8 text-muted hover:bg-pill hover:text-ink`}>
          <X size={14} strokeWidth={1.5} aria-hidden />
        </button>
      </div>
      {idea.reason ? <p className="line-clamp-2 min-h-8 text-[12px] leading-4 text-body">{idea.reason}</p> : <span className="min-h-8" />}
      <div className="flex items-center justify-between gap-1">
        <Stepper value={qty} unit={idea.unit} label={t("amountOf", { name: idea.name })} onChange={setQty} disabled={busy} />
        <button type="button" disabled={busy} onClick={() => onAdd(qty)} aria-label={t("addIdea", { name: idea.name })} className={`${ICON_BTN} bg-ink text-white hover:bg-ink/85`}>
          <Plus size={16} strokeWidth={1.5} aria-hidden />
        </button>
      </div>
    </li>
  );
}

/** A row of the cart: tick bought, the food, who wants it, how much, remove. */
function CartRow({ item, showWho }: { item: ShoppingItemRead; showWho: boolean }) {
  const t = useTranslations("shopping");
  const queryClient = useQueryClient();
  const refresh = { onSuccess: () => queryClient.invalidateQueries() };
  const update = useMutation({ ...shoppingUpdateItemMutation(), ...refresh });
  const remove = useMutation({ ...shoppingDeleteItemMutation(), ...refresh });
  const done = item.is_done;
  return (
    <li data-flip={item.id} className={`cart-row flex items-center gap-2.5 rounded-2xl py-1.5 pl-1.5 pr-1 ${done ? "bg-transparent" : "bg-tile"}`}>
      <button
        type="button"
        disabled={update.isPending}
        onClick={(e) => {
          if (!done) gsap.fromTo(e.currentTarget, { scale: 0.6 }, { scale: 1, duration: motionDuration(0.4), ease: POP });
          update.mutate({ path: { item_id: item.id }, body: { is_done: !done } });
        }}
        aria-pressed={done}
        aria-label={done ? t("unmark", { name: item.name }) : t("markBought", { name: item.name })}
        className={`${ICON_BTN} size-8 border ${done ? "border-ink bg-ink text-white" : "border-ink/20 bg-white text-transparent hover:text-ink/30"}`}
      >
        <Check size={16} strokeWidth={2.25} aria-hidden />
      </button>
      {/* Under 416 px the row has no room for it: the name was cut to "Xà l…" */}
      <span aria-hidden className={`flex size-11 shrink-0 items-center justify-center rounded-xl bg-white max-[26rem]:hidden ${done ? "opacity-60" : ""}`}>
        {createElement(foodIcon({ name: item.name, category: item.category as FoodItem["category"] }), { size: 20, strokeWidth: 1.5 })}
      </span>
      <span className={`min-w-0 flex-1 ${done ? "opacity-60" : ""}`}>
        <span className={`block truncate text-[14px] font-medium leading-5 ${done ? "line-through decoration-ink/30" : ""}`}>{item.name}</span>
        <span className="flex items-center gap-1.5 text-[12px] leading-4 text-body">
          {item.source === "manual" ? null : <span className="truncate">{t(`source.${item.source}`)}</span>}
          {showWho && item.added_by.length ? (
            <span className="flex -space-x-1" title={t("addedBy", { names: item.added_by.join(", ") })} aria-label={t("addedBy", { names: item.added_by.join(", ") })}>
              {item.added_by.slice(0, 3).map((n) => (
                <Who key={n} name={n} />
              ))}
            </span>
          ) : null}
        </span>
      </span>
      {done ? (
        <span className="text-[12px] tabular-nums text-body">{item.quantity ?? 1}</span>
      ) : (
        <Stepper
          value={item.quantity ?? 1}
          unit={item.unit ?? "pcs"}
          label={t("amountOf", { name: item.name })}
          disabled={update.isPending}
          onChange={(q) => update.mutate({ path: { item_id: item.id }, body: { quantity: q, unit: item.unit ?? "pcs" } })}
        />
      )}
      <button
        type="button"
        onClick={(e) => void leave(e.currentTarget.closest("li"), () => remove.mutateAsync({ path: { item_id: item.id } })).catch(() => {})}
        aria-label={t("remove", { name: item.name })}
        className={`${ICON_BTN} text-muted hover:bg-pill hover:text-rotten-ink`}
      >
        <Trash2 size={16} strokeWidth={1.5} aria-hidden />
      </button>
    </li>
  );
}

/** The household's shared cart (2026-11-27): grouped by aisle, each person's own AI ideas on top, the bought items
 * at the foot with one scan to put them into the fridge (a stored scan takes them off the list). */
function Cart() {
  const t = useTranslations("shopping");
  const L = useLabels();
  const queryClient = useQueryClient();
  const refresh = { onSuccess: () => queryClient.invalidateQueries() };
  const list = useQuery(shoppingListItemsOptions());
  const ranOut = useQuery(shoppingListSuggestionsOptions());
  const ideas = useQuery(shoppingListIdeasOptions());
  const add = useMutation({ ...shoppingAddItemMutation(), ...refresh });
  const ask = useMutation({ ...shoppingAskIdeasMutation(), ...refresh });
  const addIdea = useMutation({ ...shoppingAddIdeaMutation(), ...refresh });
  const dismiss = useMutation({ ...shoppingDismissIdeaMutation(), ...refresh });
  const error = add.error ?? ask.error ?? addIdea.error ?? dismiss.error;

  const items = list.data ?? [];
  const open = items.filter((i) => !i.is_done);
  const done = items.filter((i) => i.is_done);
  // Who added what shows only when more than one person uses the list
  const showWho = new Set(items.flatMap((i) => i.added_by)).size > 1;
  const aisles = [...CATEGORIES, ...new Set(open.map((i) => i.category))]
    .filter((c, k, all) => all.indexOf(c) === k)
    .map((c) => ({ c, rows: open.filter((i) => i.category === c) }))
    .filter((g) => g.rows.length);

  const root = useRef<HTMLDivElement>(null);
  // A mouse cannot drag an overflow box sideways (touch and trackpads can): drag the ideas strip by hand. Past 4 px it
  // is a drag, the strip takes the pointer (so the card under it gets no click) and snapping waits until it is let go
  const drag = useRef<{ x: number; left: number; moved: boolean } | null>(null);
  const strip = {
    onPointerDown: (e: React.PointerEvent<HTMLUListElement>) => {
      if (e.pointerType === "mouse" && e.button === 0) drag.current = { x: e.clientX, left: e.currentTarget.scrollLeft, moved: false };
    },
    onPointerMove: (e: React.PointerEvent<HTMLUListElement>) => {
      const d = drag.current;
      if (!d) return;
      const dx = e.clientX - d.x;
      if (!d.moved) {
        if (Math.abs(dx) < 4) return;
        d.moved = true;
        e.currentTarget.setPointerCapture(e.pointerId);
        e.currentTarget.style.scrollSnapType = "none";
      }
      e.currentTarget.scrollLeft = d.left - dx;
    },
    onPointerUp: (e: React.PointerEvent<HTMLUListElement>) => {
      drag.current = null;
      e.currentTarget.style.scrollSnapType = "";
    },
  };
  useGSAP(() => void (list.isSuccess && popIn(".cart-row", { stagger: 0.035 })), { dependencies: [list.isSuccess], scope: root });
  useGSAP(() => void (ideas.data?.ideas.length && popIn(".idea-in", { stagger: 0.06 }, { x: 24, y: 0 })), { dependencies: [ideas.data?.ideas.length], scope: root });
  useListMotion(root, items.map((i) => `${i.id}${i.is_done}`).join());

  const submit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const form = e.currentTarget;
    const name = String(new FormData(form).get("name")).trim();
    if (name) add.mutate({ body: { name } }, { onSuccess: () => form.reset() });
  };

  return (
    <div ref={root} className="relative flex flex-col gap-4">
      <form onSubmit={submit} className="flex gap-2">
        <input name="name" required maxLength={100} placeholder={t("addPlaceholder")} aria-label={t("add")} autoComplete="off" className="field min-w-0 flex-1 rounded-full! px-4" />
        <button type="submit" disabled={add.isPending} aria-label={t("addButton")} className={`${ICON_BTN} size-11 bg-ink text-white hover:bg-ink/85`}>
          <Plus size={18} strokeWidth={1.5} aria-hidden />
        </button>
      </form>

      {/* The user's own AI ideas: a button asks once a day (it hides after), each card is added with a tap */}
      <section aria-labelledby="ideas-title" className="flex flex-col gap-2">
        <div className="flex items-center gap-2 px-1">
          <h3 id="ideas-title" className="mr-auto text-[13px] font-medium leading-5">
            {t("ideasTitle")}
          </h3>
          {ideas.data?.can_ask ? (
            <button
              type="button"
              disabled={ask.isPending}
              onClick={() => ask.mutate({ headers: {} })}
              className="flex h-9 cursor-pointer items-center gap-1.5 rounded-full bg-ink px-3.5 text-[13px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97] disabled:cursor-wait disabled:opacity-60"
            >
              <Lightbulb size={15} strokeWidth={1.5} aria-hidden />
              {ask.isPending ? t("asking") : t("askIdeas")}
            </button>
          ) : null}
        </div>
        {ask.isPending ? (
          <div role="status" aria-label={t("asking")} className="skeleton-in flex gap-2 overflow-hidden">
            {[0, 1, 2].map((k) => (
              <Bone key={k} i={k} className="h-40 w-56 shrink-0 rounded-2xl" />
            ))}
          </div>
        ) : ideas.data?.ideas.length ? (
          // Inside the content edges (bled to the sheet's edges, the next card was cut by the sheet's corner); the right
          // edge fades so the strip reads as one that scrolls on
          <ul
            {...strip}
            onPointerCancel={strip.onPointerUp}
            className="flex cursor-grab snap-x snap-mandatory gap-2 overflow-x-auto pb-1 pr-8 scrollbar-none select-none active:cursor-grabbing [mask-image:linear-gradient(to_right,black_calc(100%-32px),transparent)]"
          >
            {ideas.data.ideas.map((i) => (
              <IdeaCard
                key={i.id}
                idea={i}
                busy={addIdea.isPending || dismiss.isPending}
                onAdd={(q) => addIdea.mutate({ path: { idea_id: i.id }, body: { quantity: q } })}
                onDismiss={() => dismiss.mutate({ path: { idea_id: i.id } })}
              />
            ))}
          </ul>
        ) : (
          // Unreachable ideas say so, not "you had today's" (an old API answered 404 and the button just vanished)
          <p className={`px-1 text-[12px] leading-4 ${ideas.isError ? "text-rotten-ink" : "text-body"}`}>
            {ideas.isError ? errorText(ideas.error) : ideas.isPending ? null : ideas.data?.can_ask ? t("ideasEmpty") : t("ideasTomorrow")}
          </p>
        )}
        {ranOut.data?.length ? (
          <div className="flex flex-wrap gap-1.5 px-1">
            {ranOut.data.slice(0, 6).map((s) => (
              <button
                key={s.name}
                type="button"
                disabled={add.isPending}
                onClick={() => add.mutate({ body: { name: s.name, food_item_id: s.food_item_id, unit: s.unit, zone: s.zone, source: s.outcome === "discarded" ? "discarded" : "used_up" } })}
                className="flex h-8 cursor-pointer items-center gap-1 rounded-full border border-ink/8 bg-white/70 px-2.5 text-[12px] transition-[transform,background-color] hover:bg-white active:scale-[0.97]"
              >
                <Plus size={13} strokeWidth={1.5} aria-hidden />
                {s.name}
                <span className={s.outcome === "discarded" ? "text-rotten-ink" : "text-body"}>· {s.outcome === "discarded" ? t("thrownAway") : t("usedUp")}</span>
              </button>
            ))}
          </div>
        ) : null}
      </section>

      {error ? (
        <p role="alert" className="rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] leading-5 text-rotten-ink">
          {errorText(error)}
        </p>
      ) : null}

      {list.isPending ? (
        <RowsSkeleton rows={4} />
      ) : !items.length ? (
        <p className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("empty")}</p>
      ) : null}

      {aisles.map((g) => (
        <section key={g.c} aria-label={L.category(g.c)} className="flex flex-col gap-1.5">
          <h3 className="flex items-center gap-2 border-b border-dashed border-ink/12 px-1 pb-1.5 text-[13px] font-medium leading-5">
            {L.category(g.c)}
            <span className="text-[12px] font-normal tabular-nums text-body">{g.rows.length}</span>
          </h3>
          <ul className="flex flex-col gap-1">
            {g.rows.map((i) => (
              <CartRow key={i.id} item={i} showWho={showWho} />
            ))}
          </ul>
        </section>
      ))}

      {done.length ? (
        <section aria-labelledby="bought-title" className="flex flex-col gap-1.5 rounded-2xl bg-tile p-2">
          <div className="flex flex-wrap items-center gap-2 px-1 pt-1">
            <span className="min-w-0">
              <h3 id="bought-title" className="text-[13px] font-medium leading-5">
                {t("boughtTitle")} <span className="font-normal tabular-nums text-body">{done.length}</span>
              </h3>
              <p className="text-[12px] leading-4 text-body">{t("boughtLead")}</p>
            </span>
          </div>
          <ul className="flex flex-col">
            {done.map((i) => (
              <CartRow key={i.id} item={i} showWho={showWho} />
            ))}
          </ul>
        </section>
      ) : null}
    </div>
  );
}

/** The cart as a sheet from the right (from the rail on desktop, the top bar on a phone), like Notifications. */
export function ShoppingSheet({ open, onClose }: { open: boolean; onClose: () => void }) {
  const t = useTranslations("shopping");
  const dialog = useRef<HTMLDialogElement>(null);
  const list = useQuery(shoppingListItemsOptions());
  const open_ = (list.data ?? []).filter((i) => !i.is_done);
  const toBuy = open_.length;
  const setTab = useSceneStore((s) => s.setTab);
  const [view, setView] = useState<"cart" | "receipt">("cart"); // the receipt to send replaces the cart in the sheet
  // Closing goes back to the cart, so the sheet always opens on it
  const close = () => {
    setView("cart");
    onClose();
  };

  useEffect(() => {
    const d = dialog.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);
  useGSAP(() => void (open && gsap.from(".cart-body", { x: 32, autoAlpha: 0, duration: motionDuration(0.45), ease: POP, clearProps: "transform" })), {
    dependencies: [open],
    scope: dialog,
  });

  return (
    <dialog
      ref={dialog}
      aria-labelledby="cart-title"
      onClose={close}
      onClick={(e) => e.target === e.currentTarget && close()}
      className="m-0 ml-auto h-dvh max-h-dvh w-full max-w-md bg-transparent p-0 backdrop:bg-coal/25 dark:backdrop:bg-coal/50 backdrop:backdrop-blur-sm [&:modal]:overscroll-contain sm:p-3"
    >
      {open ? (
        <div className="cart-body card flex h-full flex-col gap-3 p-4 pb-[max(1rem,env(safe-area-inset-bottom))] pt-[max(1rem,env(safe-area-inset-top))] max-sm:rounded-none">
          <div className="flex items-center gap-1">
            {view === "receipt" ? (
              <button type="button" onClick={() => setView("cart")} aria-label={t("back")} className="-ml-2 flex size-10 cursor-pointer items-center justify-center rounded-full hover:bg-white">
                <ArrowLeft size={20} strokeWidth={1.5} aria-hidden />
              </button>
            ) : null}
            <div className="min-w-0 flex-1">
              <h2 id="cart-title" className="text-[17px] font-medium leading-6">
                {view === "receipt" ? t("exportTitle") : t("title")}
              </h2>
              <p className="text-[12px] font-medium leading-4 text-body">{view === "receipt" ? t("exportLead") : t("lead", { count: toBuy })}</p>
            </div>
            {view === "cart" ? (
              <button type="button" disabled={!toBuy} onClick={() => setView("receipt")} aria-label={t("export")} title={t("export")} className="flex size-10 cursor-pointer items-center justify-center rounded-full hover:bg-white disabled:cursor-not-allowed disabled:opacity-40">
                <Share2 size={19} strokeWidth={1.5} aria-hidden />
              </button>
            ) : null}
            <button type="button" autoFocus onClick={close} aria-label={t("close")} className="flex size-10 cursor-pointer items-center justify-center rounded-full hover:bg-white">
              <X size={20} strokeWidth={1.5} aria-hidden />
            </button>
          </div>
          <div className="-mx-4 min-h-0 flex-1 overflow-y-auto overscroll-contain px-4 masked-edges">
            {view === "receipt" ? <ShoppingReceipt items={open_} showWho={new Set((list.data ?? []).flatMap((i) => i.added_by)).size > 1} /> : <Cart />}
          </div>
          {/* Always here on the cart, list or not: what was bought goes into the fridge through a scan, which picks its place */}
          <button
            hidden={view === "receipt"}
            type="button"
            onClick={() => {
              close();
              setTab("scanner");
            }}
            className="flex h-12 shrink-0 cursor-pointer items-center justify-center gap-2 rounded-full bg-ink text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.98]"
          >
            <ScanLine size={18} strokeWidth={1.5} aria-hidden />
            {t("scanBought")}
          </button>
        </div>
      ) : null}
    </dialog>
  );
}
