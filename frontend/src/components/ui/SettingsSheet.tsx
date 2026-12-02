"use client";

import { PillMark } from "@/components/ui/PillMark";
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, Check, ChefHat, ChevronLeft, ChevronRight, Copy, Lock, LogOut, RefreshCw, UserMinus, UserRound, Users, X, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import {
  householdsJoinHouseholdMutation,
  householdsLeaveHouseholdMutation,
  householdsReadHouseholdOptions,
  householdsRegenerateInviteCodeMutation,
  householdsRemoveMemberMutation,
  householdsRenameHouseholdMutation,
  usersReadKitchenProfileOptions,
  usersReadMeOptions,
  usersUpdateKitchenProfileMutation,
  usersUpdateMeMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { authLogout } from "@/lib/api/generated/sdk.gen";
import type { KitchenProfile } from "@/lib/api/generated/types.gen";
import { errorText, setSignedIn } from "@/lib/auth";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";
import { LOCALES, setLocale, useLocale, type Locale } from "@/lib/i18n";
import { useFoodStore } from "@/store/useFoodStore";
import { PushToggle } from "@/components/ui/PushToggle";

type Tool = NonNullable<KitchenProfile["equipment"]>[number];
// Same ids as the Recipe Wizard's first step; words from the "tools" messages
const TOOLS: Tool[] = ["pan", "airfryer", "microwave", "steamer", "ricecooker", "hob", "oven"];

const SMALL_BTN =
  "flex h-9 shrink-0 cursor-pointer items-center gap-1.5 rounded-full px-3.5 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50";
const CHIP =
  "h-9 cursor-pointer rounded-full border border-ink/8 bg-tile px-3.5 text-[13px] transition-[transform,background-color] hover:bg-pill active:scale-[0.97] aria-pressed:border-transparent aria-pressed:bg-ink aria-pressed:font-medium aria-pressed:text-white";

function Section({ title, lead, children }: { title: string; lead?: string; children: ReactNode }) {
  return (
    <section className="flex flex-col gap-3 rounded-3xl bg-white/70 p-4">
      <div>
        <h3 className="text-[15px] font-medium leading-5">{title}</h3>
        {lead ? <p className="mt-0.5 text-[12px] leading-4 text-body">{lead}</p> : null}
      </div>
      {children}
    </section>
  );
}

/** Saves a text field on blur or Enter, only when it changed. */
function InlineName({ label, value, min = 1, max, onSave, disabled }: { label: string; value: string; min?: number; max: number; onSave: (v: string) => void; disabled?: boolean }) {
  const save = (el: HTMLInputElement) => {
    const v = el.value.trim();
    if (v.length >= min && v !== value) onSave(v); // shorter than the API allows: put the saved name back
    else el.value = value;
  };
  return (
    <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5">
      {label}
      <input
        key={value} // a saved or refetched value resets the uncontrolled input
        defaultValue={value}
        maxLength={max}
        disabled={disabled}
        onBlur={(e) => save(e.currentTarget)}
        onKeyDown={(e) => e.key === "Enter" && e.currentTarget.blur()}
        className="field disabled:text-body"
      />
    </label>
  );
}

/** How many days before a best-before date the reminders come (2026-12-01; per member, from 8:00 local time). */
function Reminders() {
  const t = useTranslations("settings");
  const queryClient = useQueryClient();
  const me = useQuery(usersReadMeOptions());
  const update = useMutation({ ...usersUpdateMeMutation(), onSuccess: () => queryClient.invalidateQueries({ queryKey: usersReadMeOptions().queryKey }) });
  if (!me.data) return null;
  return (
    <label className="flex items-center justify-between gap-3 text-[13px] leading-5">
      <span>
        <span className="block font-medium">{t("remindBefore")}</span>
        <span className="block text-body">{t("remindBeforeLead")}</span>
      </span>
      <select
        value={me.data.reminder_days_before}
        disabled={update.isPending}
        onChange={(e) => update.mutate({ body: { reminder_days_before: Number(e.target.value) } })}
        className="field min-h-11! w-32 shrink-0 rounded-full! px-4 text-[13px]"
      >
        {[1, 2, 3].map((d) => (
          <option key={d} value={d}>
            {t("remindDays", { count: d })}
          </option>
        ))}
      </select>
    </label>
  );
}

function Account() {
  const t = useTranslations("settings");
  const queryClient = useQueryClient();
  const me = useQuery(usersReadMeOptions());
  const update = useMutation({ ...usersUpdateMeMutation(), onSuccess: () => queryClient.invalidateQueries() });
  if (!me.data) return null;
  const u = me.data;
  return (
    <>
      <Section title={t("account")} lead={u.email}>
        <InlineName label={t("name")} value={u.full_name} min={2} max={60} onSave={(full_name) => update.mutate({ body: { full_name } })} />
        <p className="text-[12px] leading-4 text-body">
          {t("signsInWith", { methods: [u.has_password && t("methodPassword"), u.google_linked && "Google"].filter(Boolean).join(t("or")) })}
        </p>
        <button
          type="button"
          // The cookie is httpOnly: only the backend can clear it. Signed out here even if that call fails (offline)
          onClick={() => {
            void authLogout().finally(() => {
              queryClient.clear();
              setSignedIn(false);
            });
          }}
          className={`${SMALL_BTN} w-fit bg-pill hover:bg-ink/10`}
        >
          <LogOut size={16} strokeWidth={1.5} aria-hidden /> {t("signOut")}
        </button>
      </Section>
      <Section title={t("privacy")} lead={t("privacyLead")}>
        <label className="flex cursor-pointer items-start gap-3 text-[13px] leading-5">
          <input
            type="checkbox"
            checked={u.consent_store_crops}
            disabled={update.isPending}
            onChange={(e) => update.mutate({ body: { consent_store_crops: e.target.checked } })}
            className="mt-0.5 size-5 shrink-0 cursor-pointer accent-ink"
          />
          <span>
            <span className="block font-medium">{t("consent")}</span>
            <span className="block text-body">{t("consentBody")}</span>
          </span>
        </label>
      </Section>
      {update.error ? <Failure error={update.error} /> : null}
    </>
  );
}

function Kitchen() {
  const t = useTranslations("settings");
  const tool = useTranslations("tools");
  const queryClient = useQueryClient();
  const profile = useQuery(usersReadKitchenProfileOptions());
  const update = useMutation({ ...usersUpdateKitchenProfileMutation(), onSuccess: () => queryClient.invalidateQueries() });
  if (!profile.data) return null;
  const tools = new Set(profile.data.equipment ?? []);
  const size = profile.data.household_size ?? 2;
  const toggle = (t: Tool) => {
    const next = new Set(tools);
    if (next.has(t)) next.delete(t);
    else next.add(t);
    update.mutate({ body: { equipment: [...next] } });
  };
  return (
    <Section title={t("kitchen")} lead={t("kitchenLead")}>
      <div role="group" aria-label={t("tools")} className="flex flex-wrap gap-2">
        {TOOLS.map((id) => (
          <button key={id} type="button" aria-pressed={tools.has(id)} onClick={() => toggle(id)} className={CHIP}>
            {tool(id)}
          </button>
        ))}
      </div>
      <div className="flex items-center justify-between gap-3 text-[13px] font-medium">
        <span id="people">{t("people")}</span>
        <div role="group" aria-labelledby="people" className="flex items-center gap-1 rounded-full bg-pill p-1">
          {([-1, 0, 1] as const).map((d) =>
            d === 0 ? (
              <output key={d} className="w-6 text-center tabular-nums">
                {size}
              </output>
            ) : (
              <button
                key={d}
                type="button"
                aria-label={d < 0 ? t("fewer") : t("more")}
                disabled={update.isPending || size + d < 1 || size + d > 20}
                onClick={() => update.mutate({ body: { household_size: size + d } })}
                className="size-8 cursor-pointer rounded-full text-[16px] hover:bg-white disabled:cursor-not-allowed disabled:opacity-40"
              >
                {d < 0 ? "−" : "+"}
              </button>
            ),
          )}
        </div>
      </div>
      {update.error ? <Failure error={update.error} /> : null}
    </Section>
  );
}

/** One list of the nutrition profile: chips to remove, a field to add (Enter). Saved at once. */
function TagList({ label, values, max, onChange, disabled }: { label: string; values: string[]; max: number; onChange: (v: string[]) => void; disabled?: boolean }) {
  const t = useTranslations("settings");
  const add = (el: HTMLInputElement) => {
    const v = el.value.trim().slice(0, max);
    if (v && !values.some((x) => x.toLowerCase() === v.toLowerCase())) onChange([...values, v]);
    el.value = "";
  };
  return (
    <div className="flex flex-col gap-1.5">
      <span className="text-[13px] font-medium">{label}</span>
      <ul className="flex flex-wrap gap-1.5">
        {values.map((v) => (
          <li key={v} className="inline-flex h-8 items-center gap-1 rounded-full bg-pill pl-3 pr-1 text-[13px] font-medium">
            {v}
            <button type="button" disabled={disabled} onClick={() => onChange(values.filter((x) => x !== v))} aria-label={t("removeTag", { value: v })} className="relative flex size-6 cursor-pointer items-center justify-center rounded-full before:absolute before:-inset-2.5 before:content-[''] hover:bg-white">
              <X size={14} strokeWidth={1.5} aria-hidden />
            </button>
          </li>
        ))}
        <li>
          <input
            aria-label={t("addTag", { list: label })}
            placeholder={t("addPlaceholder")}
            maxLength={max}
            disabled={disabled || values.length >= 20}
            enterKeyHint="done"
            onKeyDown={(e) => {
              if (e.key === "Enter") {
                e.preventDefault();
                add(e.currentTarget);
              }
            }}
            onBlur={(e) => add(e.currentTarget)}
            className="field h-8 w-32 rounded-full! px-3 text-[13px]"
          />
        </li>
      </ul>
    </div>
  );
}

/** What the kitchen assistant knows about you (2026-11-21: allergies, diet, goals; no health conditions). */
function Nutrition() {
  const t = useTranslations("settings");
  const queryClient = useQueryClient();
  const profile = useQuery(usersReadKitchenProfileOptions());
  const update = useMutation({ ...usersUpdateKitchenProfileMutation(), onSuccess: () => queryClient.invalidateQueries() });
  if (!profile.data) return null;
  const p = profile.data;
  return (
    <Section title={t("nutrition")} lead={t("nutritionLead")}>
      <TagList label={t("allergies")} values={p.allergies ?? []} max={60} disabled={update.isPending} onChange={(allergies) => update.mutate({ body: { allergies } })} />
      <TagList label={t("diet")} values={p.diet ?? []} max={60} disabled={update.isPending} onChange={(diet) => update.mutate({ body: { diet } })} />
      <TagList label={t("goals")} values={p.goals ?? []} max={80} disabled={update.isPending} onChange={(goals) => update.mutate({ body: { goals } })} />
      {update.error ? <Failure error={update.error} /> : null}
    </Section>
  );
}

function Household() {
  const t = useTranslations("settings");
  const queryClient = useQueryClient();
  const me = useQuery(usersReadMeOptions());
  const home = useQuery(householdsReadHouseholdOptions());
  const itemCount = useFoodStore((s) => s.items.length);
  const done = { onSuccess: () => queryClient.invalidateQueries() };
  const rename = useMutation({ ...householdsRenameHouseholdMutation(), ...done });
  const regenerate = useMutation({ ...householdsRegenerateInviteCodeMutation(), ...done });
  const join = useMutation({ ...householdsJoinHouseholdMutation(), ...done });
  const leave = useMutation({ ...householdsLeaveHouseholdMutation(), ...done });
  const remove = useMutation({ ...householdsRemoveMemberMutation(), ...done });
  const [copied, setCopied] = useState(false);
  if (!home.data || !me.data) return null;
  const h = home.data;
  const owner = me.data.household_role === "owner";
  const alone = h.members.length === 1;
  // Only someone alone in their own kitchen may join another (user rule 2026-11-27): a member leaves first, an owner
  // with members stays (and cannot leave while they have members)
  const canJoin = owner && alone;
  const error = rename.error ?? regenerate.error ?? join.error ?? leave.error ?? remove.error;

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
    const what = itemCount ? t("joinMoves", { count: itemCount }) : t("joinEmpty");
    if (code && window.confirm(t("joinConfirm", { code: code.toUpperCase(), what }))) join.mutate({ body: { code } });
  };

  return (
    <Section title={t("household")} lead={t("householdLead")}>
      <InlineName label={t("kitchenName")} value={h.name} max={80} disabled={!owner} onSave={(name) => rename.mutate({ body: { name } })} />

      <div className="flex flex-col gap-1.5">
        <span className="text-[13px] font-medium leading-5">{t("inviteCode")}</span>
        <div className="flex items-center gap-2">
          <output aria-label={t("inviteCode")} className="flex-1 rounded-xl bg-lime px-3 py-2 text-center font-mono text-[18px] font-medium tracking-[0.3em]">
            {h.invite_code}
          </output>
          <button type="button" onClick={copy} aria-label={t("copyCode")} className={`${SMALL_BTN} bg-pill hover:bg-ink/10`}>
            {copied ? <Check size={16} strokeWidth={1.5} aria-hidden /> : <Copy size={16} strokeWidth={1.5} aria-hidden />}
            {copied ? t("copied") : t("copy")}
          </button>
          {owner ? (
            <button
              type="button"
              onClick={() => window.confirm(t("newCodeConfirm")) && regenerate.mutate({})}
              aria-label={t("newCode")}
              className={`${SMALL_BTN} bg-pill px-2.5 hover:bg-ink/10`}
            >
              <RefreshCw size={16} strokeWidth={1.5} aria-hidden />
            </button>
          ) : null}
        </div>
        <p className="text-[12px] leading-4 text-body">{t("inviteHint")}</p>
      </div>

      <ul aria-label={t("members")} className="flex flex-col gap-1">
        {h.members.map((m) => (
          <li key={m.id} className="flex items-center gap-3 rounded-2xl bg-tile px-3 py-2">
            <span className="min-w-0 flex-1">
              <span className="block truncate text-[13px] font-medium leading-5">
                {m.full_name}
                {m.id === me.data.id ? <span className="font-normal text-body"> ({t("you")})</span> : null}
              </span>
              <span className="block truncate text-[12px] leading-4 text-body">{m.email}</span>
            </span>
            <span className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${m.role === "owner" ? "bg-lime" : "bg-pill text-body"}`}>
              {m.role === "owner" ? t("owner") : t("member")}
            </span>
            {owner && m.id !== me.data.id ? (
              <button
                type="button"
                aria-label={t("remove", { name: m.full_name })}
                onClick={() => window.confirm(t("removeConfirm", { name: m.full_name })) && remove.mutate({ path: { member_id: m.id } })}
                className="flex size-8 cursor-pointer items-center justify-center rounded-full text-rotten-ink hover:bg-rotten/10"
              >
                <UserMinus size={16} strokeWidth={1.5} aria-hidden />
              </button>
            ) : null}
          </li>
        ))}
      </ul>

      {canJoin ? (
        <form onSubmit={submitJoin} className="flex flex-col gap-1.5">
          <label htmlFor="join-code" className="text-[13px] font-medium leading-5">
            {t("join")}
          </label>
          <div className="flex gap-2">
            <input id="join-code" name="code" required minLength={6} maxLength={10} autoComplete="off" autoCapitalize="characters" placeholder="ABC123" className="field font-mono uppercase" />
            <button type="submit" disabled={join.isPending} className={`${SMALL_BTN} h-11 bg-ink px-4 text-white hover:bg-ink/85`}>
              {t("joinButton")}
            </button>
          </div>
        </form>
      ) : (
        // Why there is no join box, and the one way out
        <div className="flex flex-col gap-2 rounded-2xl bg-tile p-3">
          <p className="flex gap-2 text-[13px] leading-5 text-body">
            <Lock size={16} strokeWidth={1.5} aria-hidden className="mt-0.5 shrink-0" />
            {owner ? t("ownerLocked", { count: h.members.length - 1 }) : t("memberLocked", { name: h.name })}
          </p>
          {!owner ? (
            <button
              type="button"
              disabled={leave.isPending}
              onClick={() => window.confirm(t("leaveConfirm")) && leave.mutate({})}
              className={`${SMALL_BTN} w-fit bg-rotten/10 text-rotten-ink hover:bg-rotten/15`}
            >
              {t("leave")}
            </button>
          ) : null}
        </div>
      )}
      {error ? <Failure error={error} /> : null}
    </Section>
  );
}

function Failure({ error }: { error: unknown }) {
  return (
    <p role="alert" className="rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] leading-5 text-rotten-ink">
      {errorText(error)}
    </p>
  );
}

function Language() {
  const t = useTranslations("settings");
  const locale = useLocale();
  return (
    <Section title={t("language")}>
      <div role="group" aria-label={t("language")} className="relative flex gap-0.5 rounded-full bg-ink/6 p-1">
        <PillMark active={locale} />
        {(Object.keys(LOCALES) as Locale[]).map((l) => (
          <button
            key={l}
            type="button"
            lang={l}
            aria-pressed={locale === l}
            onClick={() => setLocale(l)}
            className="relative h-9 flex-1 cursor-pointer rounded-full text-[13px] font-medium transition-[transform,background-color] hover:bg-white/60 active:scale-[0.97] aria-pressed:hover:bg-transparent"
          >
            {LOCALES[l]}
          </button>
        ))}
      </div>
    </Section>
  );
}

type Group = "account" | "household" | "cooking" | "notifications";
const GROUPS: { id: Group; Icon: LucideIcon }[] = [
  { id: "account", Icon: UserRound },
  { id: "household", Icon: Users },
  { id: "cooking", Icon: ChefHat },
  { id: "notifications", Icon: Bell },
];

/** One group's sections (2026-12-01: the settings split into four groups with a menu). */
function GroupBody({ group }: { group: Group }) {
  const t = useTranslations("settings");
  if (group === "account")
    return (
      <>
        <Account />
        <Language />
      </>
    );
  if (group === "household") return <Household />;
  if (group === "cooking")
    return (
      <>
        <Kitchen />
        <Nutrition />
      </>
    );
  return (
    <Section title={t("notifications")} lead={t("notificationsLead")}>
      <PushToggle />
      <Reminders />
    </Section>
  );
}

/** Settings as a modal side sheet (<dialog> + showModal: focus trap, Escape and inert page for free). A menu of four
 * groups on the left and the chosen group on the right; on a phone the menu is a list and a group opens as its own
 * page with a back button. */
export function SettingsSheet({ open, onClose }: { open: boolean; onClose: () => void }) {
  const t = useTranslations("settings");
  const dialog = useRef<HTMLDialogElement>(null);
  const [group, setGroup] = useState<Group>("account");
  const [page, setPage] = useState(false); // phone: a group is open instead of the menu

  useEffect(() => {
    const d = dialog.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);

  useGSAP(
    () => {
      if (open) gsap.from(".sheet-body", { x: 32, autoAlpha: 0, duration: motionDuration(0.45), ease: POP, clearProps: "transform" });
    },
    { dependencies: [open], scope: dialog },
  );
  useGSAP(
    () => {
      if (open) gsap.from(".group-body > *", { y: 8, autoAlpha: 0, duration: motionDuration(0.3), stagger: 0.04, clearProps: "all" });
    },
    { dependencies: [open, group, page], scope: dialog },
  );

  const close = () => {
    setPage(false);
    onClose();
  };
  return (
    <dialog
      ref={dialog}
      aria-label={t("title")}
      onClose={close}
      // A click on the backdrop lands on the dialog element itself, not on the sheet inside it
      onClick={(e) => e.target === e.currentTarget && close()}
      className="m-0 ml-auto h-dvh max-h-dvh w-full max-w-md bg-transparent p-0 backdrop:bg-ink/25 backdrop:backdrop-blur-sm sm:max-w-3xl sm:p-3"
    >
      {open ? (
        <div className="sheet-body card flex h-full flex-col gap-3 p-4 pb-[max(1rem,env(safe-area-inset-bottom))] pt-[max(1rem,env(safe-area-inset-top))] max-sm:rounded-none">
          <div className="flex items-center gap-2">
            {page ? (
              <button type="button" onClick={() => setPage(false)} aria-label={t("back")} className="flex size-10 cursor-pointer items-center justify-center rounded-full hover:bg-white sm:hidden">
                <ChevronLeft size={20} strokeWidth={1.5} aria-hidden />
              </button>
            ) : null}
            <h2 className="flex-1 text-[17px] font-medium leading-6">
              {page ? <span className="sm:hidden">{t(`group.${group}`)}</span> : null}
              <span className={page ? "max-sm:hidden" : ""}>{t("title")}</span>
            </h2>
            <button type="button" autoFocus onClick={close} aria-label={t("close")} className="flex size-10 cursor-pointer items-center justify-center rounded-full hover:bg-white">
              <X size={20} strokeWidth={1.5} aria-hidden />
            </button>
          </div>
          <div className="flex min-h-0 flex-1 gap-4">
            <nav aria-label={t("title")} className={`flex shrink-0 flex-col gap-1 max-sm:flex-1 sm:w-52 ${page ? "max-sm:hidden" : ""}`}>
              {GROUPS.map(({ id, Icon }) => (
                <button
                  key={id}
                  type="button"
                  aria-current={group === id ? "page" : undefined}
                  onClick={() => {
                    setGroup(id);
                    setPage(true);
                  }}
                  className="flex min-h-14 cursor-pointer items-center gap-3 rounded-2xl px-3 text-left transition-colors hover:bg-white/70 sm:aria-[current=page]:bg-white sm:aria-[current=page]:shadow-sm"
                >
                  <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-tile">
                    <Icon size={18} strokeWidth={1.5} aria-hidden />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block text-[14px] font-medium leading-5">{t(`group.${id}`)}</span>
                    <span className="block truncate text-[12px] leading-4 text-body">{t(`groupLead.${id}`)}</span>
                  </span>
                  <ChevronRight size={16} strokeWidth={1.5} aria-hidden className="text-body sm:hidden" />
                </button>
              ))}
            </nav>
            {/* Only the content scrolls, so the title, close and menu stay put */}
            <section
              aria-label={t(`group.${group}`)}
              className={`group-body -mb-4 -mr-4 flex min-h-0 flex-1 flex-col gap-3 overflow-y-auto overscroll-contain pb-4 pr-4 masked-edges ${page ? "" : "max-sm:hidden"}`}
            >
              <GroupBody group={group} />
            </section>
          </div>
        </div>
      ) : null}
    </dialog>
  );
}
