"use client";

import { RowsSkeleton } from "@/components/ui/Skeleton";
import { createElement, useEffect, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, CheckCheck, ChefHat, X } from "lucide-react";
import { useFormatter, useNow, useTranslations } from "next-intl";
import {
  advisoryListNotificationsOptions,
  advisoryMarkAllNotificationsReadMutation,
  advisoryMarkNotificationReadMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { NotificationRead, PlannedMealRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { PillMark } from "@/components/ui/PillMark";
import { useLabels } from "@/lib/i18n";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";
import { mealsByFood, planAhead } from "@/lib/plan";
import { isoDay } from "@/components/ui/MealLog";
import { useWhen } from "@/components/ui/WeekPanes";
import { foodIcon, useShelfLife } from "@/components/ui/FridgeInventory";
import { useFoodStore, type FoodItem } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

/** Most urgent first: what to throw away, what to use today, what is near its date, what to look at again. */
// "handled": the food is no longer in stock (used, thrown away or removed elsewhere), so only "seen" is left
const GROUPS = ["spoiled", "useSoon", "expiring", "recheck", "other", "handled"] as const;
type Group = (typeof GROUPS)[number];
const DOT: Record<Group, string> = { spoiled: "bg-rotten", useSoon: "bg-semi", expiring: "bg-semi/60", recheck: "bg-ink/40", other: "bg-ink/20", handled: "bg-fresh" };
const BTN = "h-9 cursor-pointer rounded-full px-3.5 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50";

/** One reminder per food and kind: the scheduler raises a new one every day, the latest stands for all of them. */
type Card = { note: NotificationRead; ids: string[]; item?: FoodItem; group: Group };

function groupOf(n: NotificationRead, item?: FoodItem): Group {
  if (n.inventory_entry_id && !item) return "handled";
  if (n.type === "spoilage_alert") return "spoiled";
  if (n.type === "recheck_reminder") return "recheck";
  if (n.type === "expiry_reminder") return item?.freshness === "Semi-Fresh" ? "useSoon" : "expiring";
  return "other";
}

function cardsOf(notes: NotificationRead[], items: FoodItem[]): Card[] {
  const byKey = new Map<string, Card>();
  for (const n of notes) {
    // Newest first from the API, so the first one of a key is the one shown
    const key = `${n.inventory_entry_id ?? n.id}:${n.type}`;
    const known = byKey.get(key);
    if (known) {
      known.ids.push(n.id);
      if (!n.is_read) known.note = { ...known.note, is_read: false }; // any unread copy keeps the card unread
      continue;
    }
    const item = items.find((i) => i.id === n.inventory_entry_id);
    byKey.set(key, { note: n, ids: [n.id], item, group: groupOf(n, item) });
  }
  return [...byKey.values()];
}

/** The food's name from a stored reminder ("Milk is spoiled: ...", "Tomato: use soon", "Rice reaches ..."): the
 * entry is gone, so the message is all that is left of it. */
const nameOf = (message: string) => message.split(/:| is | reaches | expires | was /)[0].trim(); // "reaches": reminders stored before 2026-12-22

/** `meal`: the coming meal of the week menu that uses this food. */
function NoteCard({ card, meal, onDone, onLeave }: { card: Card; meal?: PlannedMealRead; onDone: (ids: string[]) => Promise<void>; onLeave: () => void }) {
  const t = useTranslations("notifications");
  const L = useLabels();
  const format = useFormatter();
  const now = useNow({ updateInterval: 60_000 }); // "2 hours ago" needs a now of its own (next-intl)
  const shelfLife = useShelfLife();
  const consumeFood = useFoodStore((s) => s.consumeFood);
  const discardFood = useFoodStore((s) => s.discardFood);
  const setFreshness = useFoodStore((s) => s.setFreshness);
  const setTab = useSceneStore((s) => s.setTab);
  const openWeek = useSceneStore((s) => s.openWeek);
  const when = useWhen();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const { note, item, group } = card;
  const life = item ? shelfLife(item) : null;

  const run = async (action: () => Promise<unknown>) => {
    setBusy(true);
    setError(null);
    try {
      await action();
      await onDone(card.ids);
    } catch (e) {
      setError(errorText(e));
    } finally {
      setBusy(false);
    }
  };
  // "Show": the reminder is seen, the food is in the inventory tab
  const show = () =>
    run(async () => {
      setTab("inventory");
      onLeave();
    });

  return (
    <li className={`flex flex-col gap-2 rounded-2xl p-3 ${note.is_read ? "bg-tile" : "bg-white shadow-pin"}`}>
      <div className="flex items-start gap-3">
        <span className="relative flex size-10 shrink-0 items-center justify-center rounded-full bg-tile">
          {createElement(item ? foodIcon(item) : Check, { size: 18, strokeWidth: 1.5, "aria-hidden": true })}
          <span aria-hidden className={`absolute -right-0.5 -top-0.5 size-3 rounded-full border-2 border-white ${DOT[group]}`} />
        </span>
        <div className="min-w-0 flex-1">
          <p className="flex items-baseline justify-between gap-2">
            <span className="truncate text-[15px] font-medium leading-5">{item?.name ?? nameOf(note.message)}</span>
            <time dateTime={note.scheduled_at} className="shrink-0 text-[12px] leading-4 text-body">
              {format.relativeTime(new Date(note.scheduled_at), now)}
            </time>
          </p>
          {/* Rule 1: the line is the app's fixed advice from the item's current state, never generated text */}
          <p className={`text-[13px] leading-5 ${item ? (life?.tone ?? "text-body") : "text-body"}`}>
            {item ? `${L.zone(item.location)} · ${group === "recheck" ? t("recheckLine") : (life?.text ?? "")}` : t("handledLine")}
          </p>
        </div>
      </div>
      {meal ? (
        <button
          type="button"
          onClick={() => {
            openWeek({ kind: "meal", id: meal.id }, meal.day);
            onLeave();
          }}
          className="-my-1 ml-13 flex min-h-9 w-fit max-w-full cursor-pointer items-center gap-1.5 text-left text-[13px] font-medium leading-4 text-fresh-ink"
        >
          <ChefHat size={15} strokeWidth={1.5} aria-hidden className="shrink-0" />
          <span className="min-w-0">{t("planned", { when: when(meal.day, meal.slot), name: meal.name })}</span>
        </button>
      ) : null}
      {item ? (
        <div className="flex flex-wrap justify-end gap-1.5">
          {group === "spoiled" ? (
            <button type="button" disabled={busy} onClick={() => run(() => discardFood(item.id))} className={`${BTN} bg-rotten-strong text-paper hover:bg-rotten-strong/85`}>
              {t("discard")}
            </button>
          ) : group === "recheck" ? (
            <>
              <button type="button" disabled={busy} onClick={() => run(() => setFreshness(item.id, "Rotten", true))} className={`${BTN} bg-pill hover:bg-ink/10`}>
                {t("nowSpoiled")}
              </button>
              <button type="button" disabled={busy} onClick={() => run(() => setFreshness(item.id, "Semi-Fresh", true))} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
                {t("stillGood")}
              </button>
            </>
          ) : (
            <button type="button" disabled={busy} onClick={() => run(() => consumeFood(item.id))} className={`${BTN} bg-ink text-white hover:bg-ink/85`}>
              {t("used")}
            </button>
          )}
          <button type="button" disabled={busy} onClick={show} className={`${BTN} bg-pill hover:bg-ink/10`}>
            {t("show")}
          </button>
        </div>
      ) : !note.is_read ? (
        // The food is gone already (used, thrown away or removed elsewhere): only mark it seen
        <div className="flex justify-end">
          <button type="button" disabled={busy} onClick={() => run(async () => undefined)} className={`${BTN} bg-pill hover:bg-ink/10`}>
            {t("markRead")}
          </button>
        </div>
      ) : null}
      {error ? <p role="alert" className="text-[12px] leading-4 text-rotten-ink">{error}</p> : null}
    </li>
  );
}

/** Reminders (UC4), grouped by how urgent they are, each with the action it asks for. Opens from the bell. */
export function NotificationsSheet({ open, onClose }: { open: boolean; onClose: () => void }) {
  const t = useTranslations("notifications");
  const queryClient = useQueryClient();
  const dialog = useRef<HTMLDialogElement>(null);
  const [view, setView] = useState<"todo" | "all">("todo");
  const notes = useQuery({ ...advisoryListNotificationsOptions(), refetchInterval: 5 * 60_000 });
  const items = useFoodStore((s) => s.items);
  const plan = useQuery({ ...planAhead(), enabled: open });
  const byFood = mealsByFood(plan.data?.meals ?? [], isoDay(new Date()));
  const markOne = useMutation(advisoryMarkNotificationReadMutation());
  const markAll = useMutation({ ...advisoryMarkAllNotificationsReadMutation(), onSuccess: () => queryClient.invalidateQueries() });

  useEffect(() => {
    const d = dialog.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);

  useGSAP(
    () => {
      if (open) gsap.from(".notes-body", { x: 32, autoAlpha: 0, duration: motionDuration(0.45), ease: POP, clearProps: "transform" });
    },
    { dependencies: [open], scope: dialog },
  );

  const cards = cardsOf(notes.data ?? [], items);
  const unread = cards.filter((c) => !c.note.is_read);
  const read = cards.filter((c) => c.note.is_read);
  const todo = unread.filter((c) => c.group !== "handled").length; // foods still in the kitchen that need something
  // Acting on a reminder marks every copy of it read (one a day per food and kind)
  const done = async (ids: string[]) => {
    await Promise.all(ids.map((id) => markOne.mutateAsync({ path: { notification_id: id } })));
    await queryClient.invalidateQueries();
  };

  const section = (list: Card[], part: "unread" | "read") =>
    GROUPS.map((g) => {
      const inGroup = list.filter((c) => c.group === g);
      if (!inGroup.length) return null;
      return (
        <section key={`${part}-${g}`} aria-labelledby={`notes-${part}-${g}`} className="flex flex-col gap-1.5">
          <h3 id={`notes-${part}-${g}`} className="flex items-center gap-2 px-1 text-[12px] font-medium uppercase leading-4 tracking-[0.04em] text-body">
            <span aria-hidden className={`size-2 rounded-full ${DOT[g]}`} />
            {t(`group.${g}`)} · {inGroup.length}
          </h3>
          <ul className="flex flex-col gap-1.5">
            {inGroup.map((c) => (
              <NoteCard key={c.ids[0]} card={c} meal={c.item && byFood.get(c.item.id)} onDone={done} onLeave={onClose} />
            ))}
          </ul>
        </section>
      );
    });

  return (
    <dialog
      ref={dialog}
      aria-labelledby="notes-title"
      onClose={onClose}
      // A click on the backdrop lands on the dialog element itself, not on the sheet inside it
      onClick={(e) => e.target === e.currentTarget && onClose()}
      className="m-0 ml-auto h-dvh max-h-dvh w-full max-w-md bg-transparent p-0 backdrop:bg-coal/25 dark:backdrop:bg-coal/50 backdrop:backdrop-blur-sm [&:modal]:overscroll-contain sm:p-3"
    >
      {open ? (
        <div className="notes-body card flex h-full flex-col gap-3 p-4 pb-[max(1rem,env(safe-area-inset-bottom))] pt-[max(1rem,env(safe-area-inset-top))] max-sm:rounded-none">
          <div className="flex items-center gap-2">
            <div className="min-w-0 flex-1">
              <h2 id="notes-title" className="text-[17px] font-medium leading-6">{t("title")}</h2>
              <p className="text-[12px] font-medium leading-4 text-body">{todo ? t("toHandle", { count: todo }) : t("allClear")}</p>
            </div>
            {unread.length ? (
              <button type="button" disabled={markAll.isPending} onClick={() => markAll.mutate({})} className={`${BTN} flex shrink-0 items-center gap-1.5 bg-pill hover:bg-ink/10`}>
                <CheckCheck size={16} strokeWidth={1.5} aria-hidden />
                <span className="max-[25rem]:sr-only">{t("markAll")}</span>
              </button>
            ) : null}
            <button type="button" autoFocus onClick={onClose} aria-label={t("close")} className="flex size-10 cursor-pointer items-center justify-center rounded-full hover:bg-white">
              <X size={20} strokeWidth={1.5} aria-hidden />
            </button>
          </div>
          <div role="group" aria-label={t("filter")} className="relative flex w-fit gap-0.5 rounded-full bg-ink/6 well p-1">
            <PillMark active={view} />
            {(["todo", "all"] as const).map((v) => (
              <button key={v} type="button" aria-pressed={view === v} onClick={() => setView(v)} className="relative h-9 cursor-pointer rounded-full px-3.5 text-[13px] font-medium transition-[background-color] hover:bg-white/60 aria-pressed:hover:bg-transparent">
                {t(`view.${v}`, { count: v === "todo" ? unread.length : cards.length })}
              </button>
            ))}
          </div>
          {/* Only the list scrolls, so the title and the actions stay put */}
          <div className="-mx-4 -mb-4 flex min-h-0 flex-1 flex-col gap-4 overflow-y-auto overscroll-contain px-4 masked-edges">
            {notes.isPending ? <RowsSkeleton rows={4} /> : null}
            {!notes.isPending && !unread.length && (view === "todo" || !read.length) ? (
              <div className="flex flex-col items-center gap-2 rounded-3xl bg-tile px-6 py-10 text-center">
                <span className="flex size-12 items-center justify-center rounded-full bg-fresh/15 text-fresh-ink">
                  <Check size={22} strokeWidth={1.5} aria-hidden />
                </span>
                <p className="text-[15px] font-medium leading-5">{t("emptyTitle")}</p>
                <p className="text-[13px] leading-5 text-body">{t("emptyLead")}</p>
              </div>
            ) : null}
            {section(unread, "unread")}
            {view === "all" && read.length ? (
              <>
                <p className="border-t border-ink/6 px-1 pt-3 text-[12px] font-medium leading-4 text-body">{t("read", { count: read.length })}</p>
                {section(read, "read")}
              </>
            ) : null}
          </div>
        </div>
      ) : null}
    </dialog>
  );
}
