"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Copy, Lock, LogOut, Pencil, Plus, RefreshCw, ShoppingCart, Trash2, UserMinus, Utensils, X, type LucideIcon } from "lucide-react";
import { useFormatter, useNow, useTranslations } from "next-intl";
import {
  householdsJoinHouseholdMutation,
  householdsLeaveHouseholdMutation,
  householdsReadHouseholdOptions,
  householdsRegenerateInviteCodeMutation,
  householdsRemoveMemberMutation,
  householdsRenameHouseholdMutation,
  inventoryKitchenActivityOptions,
  usersReadMeOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { ActivityRead } from "@/lib/api/generated/types.gen";
import { activityLines, type ActivityLine } from "@/lib/activity";
import { errorText } from "@/lib/auth";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";
import { isoDay } from "@/components/ui/MealLog";
import { RowsSkeleton } from "@/components/ui/Skeleton";
import { Who } from "@/components/ui/Who";
import { useFoodStore } from "@/store/useFoodStore";

const CARD = "flex flex-col gap-3 rounded-3xl bg-white/70 p-4";
const PILL_BTN =
  "flex h-9 shrink-0 cursor-pointer items-center gap-1.5 rounded-full px-3.5 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50";

const KIND: Record<ActivityRead["kind"], { Icon: LucideIcon; tone: string }> = {
  added: { Icon: Plus, tone: "bg-fresh/12 text-fresh-ink" },
  used: { Icon: Utensils, tone: "bg-ink/6" },
  discarded: { Icon: Trash2, tone: "bg-rotten/10 text-rotten-ink" },
  cart: { Icon: ShoppingCart, tone: "bg-lime" },
};

/** What the kitchen's people did in the last 7 days, newest first, a heading per day (user decision 2026-12-08). */
function Feed({ lines, meId, loading }: { lines: ActivityLine[]; meId: string; loading: boolean }) {
  const t = useTranslations("kitchen");
  const u = useTranslations("scanner"); // unit names
  const format = useFormatter();
  const now = useNow({ updateInterval: 60_000 }); // "10 minutes ago" needs a now of its own (next-intl)
  const today = isoDay(now);
  const yesterday = isoDay(new Date(now.getTime() - 86_400_000));
  const days: { day: string; lines: ActivityLine[] }[] = [];
  for (const line of lines) {
    const day = isoDay(new Date(line.at));
    const last = days.at(-1);
    if (last?.day === day) last.lines.push(line);
    else days.push({ day, lines: [line] });
  }

  return (
    <section aria-labelledby="kitchen-feed" className={`${CARD} shrink-0 md:min-h-full`}>
      <div>
        <h3 id="kitchen-feed" className="text-[15px] font-medium leading-5">{t("activity")}</h3>
        <p className="mt-0.5 text-[12px] leading-4 text-body">{t("activityLead")}</p>
      </div>
      {loading ? <RowsSkeleton rows={5} /> : days.length === 0 ? <p className="rounded-2xl bg-tile px-3 py-6 text-center text-[13px] leading-5 text-body">{t("empty")}</p> : null}
      {days.map(({ day, lines }) => (
        <div key={day} className="flex flex-col gap-1.5">
          <h4 className="px-1 text-[12px] font-medium leading-4 text-body">
            {day === today ? t("today") : day === yesterday ? t("yesterday") : format.dateTime(new Date(`${day}T12:00`), { weekday: "long", day: "numeric", month: "numeric" })}
          </h4>
          <ul className="flex flex-col gap-1.5">
            {lines.map((line) => {
              const { Icon, tone } = KIND[line.kind];
              const what = line.names.length > 2 ? t("more", { names: line.names.slice(0, 2).join(", "), count: line.names.length - 2 }) : line.names.join(", ");
              const when = new Date(line.at);
              const amount = line.count === 1 && line.quantity !== null ? `${format.number(line.quantity)} ${line.unit ? u(`unit.${line.unit}`) : ""}`.trim() : null;
              return (
                <li key={`${line.at}${line.kind}${line.userId}`} className="flex gap-3 rounded-2xl bg-tile px-3 py-2.5">
                  <span aria-hidden className={`mt-0.5 flex size-8 shrink-0 items-center justify-center rounded-full ${tone}`}>
                    <Icon size={16} strokeWidth={1.5} />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block text-[13px] leading-5">
                      <span className="font-medium">{line.userId === meId ? t("youDid") : (line.by ?? t("someone"))}</span> {t(`did.${line.kind}`, { what })}
                    </span>
                    <span className="block text-[12px] leading-4 tabular-nums text-body">
                      {amount ? `${amount} · ` : ""}
                      {day === today ? format.relativeTime(when, now) : format.dateTime(when, { hour: "numeric", minute: "2-digit" })}
                    </span>
                  </span>
                </li>
              );
            })}
          </ul>
        </div>
      ))}
    </section>
  );
}

/** The kitchen itself on the left (name, invite code, members with what each did in 30 days, joining or leaving), its
 * feed on the right; one column on a phone. Moved out of Settings (user decision 2026-12-08). */
function Kitchen() {
  const t = useTranslations("kitchen");
  const s = useTranslations("settings"); // the words this screen had as a group of Settings
  const queryClient = useQueryClient();
  const me = useQuery(usersReadMeOptions());
  const home = useQuery(householdsReadHouseholdOptions());
  const feed = useQuery(inventoryKitchenActivityOptions());
  const itemCount = useFoodStore((st) => st.items.length);
  const done = { onSuccess: () => queryClient.invalidateQueries() };
  const rename = useMutation({ ...householdsRenameHouseholdMutation(), ...done });
  const regenerate = useMutation({ ...householdsRegenerateInviteCodeMutation(), ...done });
  const join = useMutation({ ...householdsJoinHouseholdMutation(), ...done });
  const leave = useMutation({ ...householdsLeaveHouseholdMutation(), ...done });
  const remove = useMutation({ ...householdsRemoveMemberMutation(), ...done });
  const [copied, setCopied] = useState(false);
  if (!home.data || !me.data) return null;
  const h = home.data;
  const meId = me.data.id;
  const owner = me.data.household_role === "owner";
  const alone = h.members.length === 1;
  // Only someone alone in their own kitchen may join another (user rule 2026-11-27): a member leaves first, an owner
  // with members stays (and cannot leave while they have members)
  const canJoin = owner && alone;
  const error = rename.error ?? regenerate.error ?? join.error ?? leave.error ?? remove.error;

  const saveName = (el: HTMLInputElement) => {
    const name = el.value.trim();
    if (name && name !== h.name) rename.mutate({ body: { name } });
    else el.value = h.name; // empty: put the saved name back
  };
  const copy = async () => {
    try {
      await navigator.clipboard.writeText(h.invite_code);
      setCopied(true);
      setTimeout(() => setCopied(false), 1500);
    } catch {
      // clipboard blocked: the code stays visible to read out
    }
  };
  const submitJoin = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const code = String(new FormData(e.currentTarget).get("code")).trim();
    const what = itemCount ? s("joinMoves", { count: itemCount }) : s("joinEmpty");
    if (code && window.confirm(s("joinConfirm", { code: code.toUpperCase(), what }))) join.mutate({ body: { code } });
  };

  return (
    // DESIGN.md masked edges: each column scrolls on its own without a scrollbar (one column, one scroll on a phone);
    // the negative margins take the fades up to the title and down to the sheet's edge
    <div className="-mb-4 -mt-3 flex min-h-0 flex-1 gap-3 max-md:flex-col max-md:overflow-y-auto max-md:overscroll-contain max-md:masked-edges">
      <div className="flex shrink-0 flex-col gap-3 md:w-88 md:overflow-y-auto md:overscroll-contain md:masked-edges">
        <section className={CARD}>
          <label className="flex flex-col gap-1">
            <span className="text-[12px] font-medium leading-4 text-body">{s("kitchenName")}</span>
            <span className="flex items-center gap-2">
              <input
                key={h.name} // a saved or refetched name resets the uncontrolled input
                defaultValue={h.name}
                maxLength={80}
                readOnly={!owner}
                onBlur={(e) => saveName(e.currentTarget)}
                onKeyDown={(e) => e.key === "Enter" && e.currentTarget.blur()}
                className="min-w-0 flex-1 truncate rounded-lg bg-transparent text-[24px] leading-8 outline-offset-4 read-only:cursor-default"
              />
              {owner ? (
                <span aria-hidden className="flex size-9 shrink-0 cursor-pointer items-center justify-center rounded-full bg-white">
                  <Pencil size={16} strokeWidth={1.5} />
                </span>
              ) : null}
            </span>
          </label>
          <p className="flex items-center gap-2.5 text-[13px] leading-5 text-body">
            <span aria-hidden className="flex shrink-0 gap-1">
              {h.members.slice(0, 4).map((m) => (
                <Who key={m.id} name={m.full_name} photo={m.avatar_url} size={28} />
              ))}
            </span>
            {alone ? t("alone") : t("sharing", { count: h.members.length })}
          </p>
        </section>

        <section className={CARD}>
          <div className="flex items-center gap-2">
            <h3 className="min-w-0 flex-1 text-[15px] font-medium leading-5">{s("inviteCode")}</h3>
            {owner ? (
              <button type="button" disabled={regenerate.isPending} onClick={() => window.confirm(s("newCodeConfirm")) && regenerate.mutate({})} className={`${PILL_BTN} bg-white hover:bg-white/60`}>
                <RefreshCw size={14} strokeWidth={1.5} aria-hidden />
                {t("newCode")}
              </button>
            ) : null}
          </div>
          {/* pl: the tracking also trails the last letter, which would push the code off centre */}
          <output aria-label={s("inviteCode")} className="flex h-18 items-center justify-center rounded-2xl bg-lime pl-[0.3em] font-mono text-[28px] font-medium tracking-[0.3em]">
            {h.invite_code}
          </output>
          <button
            type="button"
            onClick={copy}
            className="flex h-11 cursor-pointer items-center justify-center gap-2 rounded-full bg-ink text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]"
          >
            {copied ? <Check size={16} strokeWidth={1.5} aria-hidden /> : <Copy size={16} strokeWidth={1.5} aria-hidden />}
            {copied ? s("copied") : s("copyCode")}
          </button>
          <p className="text-[12px] leading-4 text-body">{s("inviteHint")}</p>
        </section>

        <section aria-labelledby="kitchen-members" className="flex flex-col gap-1.5">
          <h3 id="kitchen-members" className="flex items-center gap-2 px-1 text-[15px] font-medium leading-5">
            {s("members")}
            <span className="rounded-full bg-pill px-2 py-0.5 text-[12px] leading-4 tabular-nums">{h.members.length}</span>
          </h3>
          <ul className="flex flex-col gap-1.5">
            {h.members.map((m) => {
              const did = feed.data?.members.find((a) => a.user_id === m.id);
              return (
                <li key={m.id} className="flex items-center gap-3 rounded-2xl bg-white/70 px-3 py-2.5">
                  <span aria-hidden className="flex shrink-0">
                    <Who name={m.full_name} photo={m.avatar_url} size={40} />
                  </span>
                  <span className="min-w-0 flex-1">
                    {/* The role sits beside the name, so the email and the counts keep the row's whole width */}
                    <span className="flex items-center gap-2">
                      <span className="truncate text-[14px] font-medium leading-5">
                        {m.full_name}
                        {m.id === meId ? <span className="font-normal text-body"> ({s("you")})</span> : null}
                      </span>
                      <span className={`shrink-0 rounded-full px-2 py-0.5 text-[12px] font-medium leading-4 ${m.role === "owner" ? "bg-lime" : "bg-pill text-body"}`}>
                        {m.role === "owner" ? s("owner") : s("member")}
                      </span>
                    </span>
                    <span className="block truncate text-[12px] leading-4 text-body">{m.email}</span>
                    {did ? <span className="mt-0.5 block text-[12px] leading-4 tabular-nums text-body">{t("stats", { added: did.added, used: did.used, discarded: did.discarded })}</span> : null}
                  </span>
                  {owner && m.id !== meId ? (
                    <button
                      type="button"
                      aria-label={s("remove", { name: m.full_name })}
                      onClick={() => window.confirm(s("removeConfirm", { name: m.full_name })) && remove.mutate({ path: { member_id: m.id } })}
                      className="flex size-9 shrink-0 cursor-pointer items-center justify-center rounded-full text-rotten-ink hover:bg-rotten/10"
                    >
                      <UserMinus size={16} strokeWidth={1.5} aria-hidden />
                    </button>
                  ) : null}
                </li>
              );
            })}
          </ul>
        </section>

        {canJoin ? (
          <form onSubmit={submitJoin} className={CARD}>
            <label htmlFor="join-code" className="text-[15px] font-medium leading-5">
              {s("join")}
            </label>
            <div className="flex gap-2">
              <input id="join-code" name="code" required minLength={6} maxLength={10} autoComplete="off" autoCapitalize="characters" placeholder="ABC123" className="field font-mono uppercase" />
              <button type="submit" disabled={join.isPending} className={`${PILL_BTN} h-11 bg-ink px-5 text-white hover:bg-ink/85`}>
                {s("joinButton")}
              </button>
            </div>
            <p className="text-[12px] leading-4 text-body">{itemCount ? s("joinMoves", { count: itemCount }) : s("joinEmpty")}</p>
          </form>
        ) : (
          // Why there is no join box, and the one way out
          <div className="flex flex-col gap-3 px-1">
            <p className="flex gap-2 text-[13px] leading-5 text-body">
              <Lock size={16} strokeWidth={1.5} aria-hidden className="mt-0.5 shrink-0" />
              {owner ? s("ownerLocked", { count: h.members.length - 1 }) : s("memberLocked", { name: h.name })}
            </p>
            {!owner ? (
              <button
                type="button"
                disabled={leave.isPending}
                onClick={() => window.confirm(s("leaveConfirm")) && leave.mutate({})}
                className={`${PILL_BTN} h-11 justify-center border border-rotten/40 bg-white text-rotten-ink hover:bg-rotten/10`}
              >
                <LogOut size={16} strokeWidth={1.5} aria-hidden />
                {s("leave")}
              </button>
            ) : null}
          </div>
        )}
        {error ? (
          <p role="alert" className="rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] leading-5 text-rotten-ink">
            {errorText(error)}
          </p>
        ) : null}
      </div>

      <div className="flex flex-col max-md:shrink-0 md:min-h-0 md:flex-1 md:overflow-y-auto md:overscroll-contain md:masked-edges">
        <Feed lines={activityLines(feed.data?.events ?? [])} meId={meId} loading={feed.isPending} />
      </div>
    </div>
  );
}

/** The shared kitchen as a screen of its own, opened from the tool bar (user decision 2026-12-08): a modal side sheet
 * like Settings (<dialog> + showModal: focus trap, Escape and inert page for free). */
export function KitchenSheet({ open, onClose }: { open: boolean; onClose: () => void }) {
  const t = useTranslations("kitchen");
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const d = dialog.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);

  useGSAP(
    () => {
      if (open) gsap.from(".kitchen-body", { x: 32, autoAlpha: 0, duration: motionDuration(0.45), ease: POP, clearProps: "transform" });
    },
    { dependencies: [open], scope: dialog },
  );

  return (
    <dialog
      ref={dialog}
      aria-labelledby="kitchen-title"
      onClose={onClose}
      // A click on the backdrop lands on the dialog element itself, not on the sheet inside it
      onClick={(e) => e.target === e.currentTarget && onClose()}
      className="m-0 ml-auto h-dvh max-h-dvh w-full max-w-md bg-transparent p-0 backdrop:bg-coal/25 dark:backdrop:bg-coal/50 backdrop:backdrop-blur-sm [&:modal]:overscroll-contain sm:p-3 md:max-w-3xl"
    >
      {open ? (
        <div className="kitchen-body card flex h-full flex-col gap-3 p-4 pb-[max(1rem,env(safe-area-inset-bottom))] pt-[max(1rem,env(safe-area-inset-top))] max-sm:rounded-none">
          <div className="flex items-center gap-2">
            <h2 id="kitchen-title" className="flex-1 text-[17px] font-medium leading-6">
              {t("title")}
            </h2>
            <button type="button" autoFocus onClick={onClose} aria-label={t("close")} className="flex size-10 cursor-pointer items-center justify-center rounded-full hover:bg-white">
              <X size={20} strokeWidth={1.5} aria-hidden />
            </button>
          </div>
          <Kitchen />
        </div>
      ) : null}
    </dialog>
  );
}
