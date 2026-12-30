"use client";

import { DeleteAccount } from "@/components/ui/DeleteAccount";
import { InstallApp } from "@/components/ui/InstallApp";
import { LanguageSwitch } from "@/components/ui/LanguageSwitch";
import { PillMark } from "@/components/ui/PillMark";
import { Body, Devices, GoogleLink, Password, ProfileCard } from "@/components/ui/Profile";
import { useEffect, useRef, useState, type ReactNode } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BarChart3, Bell, ChefHat, Compass, ChevronLeft, ChevronRight, LogOut, RotateCcw, ShieldCheck, UserRound, X, type LucideIcon } from "lucide-react";
import { useTranslations } from "next-intl";
import {
  usersReadKitchenProfileOptions,
  usersReadMeOptions,
  usersUpdateKitchenProfileMutation,
  usersUpdateMeMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { authLogout } from "@/lib/api/generated/sdk.gen";
import type { KitchenProfile } from "@/lib/api/generated/types.gen";
import { errorText, setSignedIn } from "@/lib/auth";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";
import { useInstallWay } from "@/lib/pwa";
import { setTheme, THEMES, useTheme } from "@/lib/theme";
import { dropPush, PushToggle } from "@/components/ui/PushToggle";
import { ConsumptionChart } from "@/components/ui/OverviewBento";
import { useSceneStore } from "@/store/useSceneStore";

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
        className="field min-h-11! w-auto min-w-32 shrink-0 whitespace-nowrap rounded-full! px-4 text-[13px]"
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
      <ProfileCard me={u} />
      <Body />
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
        {/* A new tab: the policy is a page of its own, and the 3D room would load again on the way back */}
        <Link href="/privacy" target="_blank" className="flex min-h-8 w-fit items-center text-[13px] font-medium leading-5 underline underline-offset-4">
          {t("privacyLink")}
        </Link>
      </Section>
      {update.error ? <Failure error={update.error} /> : null}
    </>
  );
}

/** Sign-in methods, devices and deleting the account: a group of its own (user request 2026-12-22). */
function Security() {
  const t = useTranslations("settings");
  const queryClient = useQueryClient();
  const me = useQuery(usersReadMeOptions()).data;
  if (!me) return null;
  return (
    <>
      <Section title={t("signInTitle")}>
        <Password me={me} />
        <GoogleLink me={me} />
        <Devices />
        <button
          type="button"
          // The cookie is httpOnly: only the backend can clear it. Signed out here even if that call fails (offline).
          // The push subscription goes first, while the session still allows it
          onClick={() => {
            void dropPush()
              .catch(() => undefined)
              .then(() => authLogout())
              .finally(() => {
                queryClient.clear();
                setSignedIn(false);
              });
          }}
          className={`${SMALL_BTN} w-fit bg-pill hover:bg-ink/10`}
        >
          <LogOut size={16} strokeWidth={1.5} aria-hidden /> {t("signOut")}
        </button>
      </Section>
      <Section title={t("deleteTitle")} lead={t("deleteLead")}>
        <DeleteAccount />
      </Section>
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

function Failure({ error }: { error: unknown }) {
  return (
    <p role="alert" className="rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] leading-5 text-rotten-ink">
      {errorText(error)}
    </p>
  );
}

function Language() {
  const t = useTranslations("settings");
  return (
    <Section title={t("language")}>
      <LanguageSwitch />
    </Section>
  );
}

/** Gone once installed, and in browsers that cannot install. */
function Install() {
  const t = useTranslations("install");
  return useInstallWay() ? (
    <Section title={t("title")} lead={t("lead")}>
      <InstallApp />
    </Section>
  ) : null;
}

const THEME_LABEL = { system: "themeSystem", light: "themeLight", dark: "themeDark" } as const;

/** Device / Light / Dark, the same segmented control as the language */
function Appearance() {
  const t = useTranslations("settings");
  const theme = useTheme();
  return (
    <Section title={t("theme")}>
      <div role="group" aria-label={t("theme")} className="relative flex gap-0.5 rounded-full bg-ink/6 well p-1">
        <PillMark active={theme} />
        {THEMES.map((m) => (
          <button
            key={m}
            type="button"
            aria-pressed={theme === m}
            onClick={() => setTheme(m)}
            className="relative h-9 flex-1 cursor-pointer rounded-full text-[13px] font-medium transition-[transform,background-color] hover:bg-white/60 active:scale-[0.97] aria-pressed:hover:bg-transparent"
          >
            {t(THEME_LABEL[m])}
          </button>
        ))}
      </div>
    </Section>
  );
}

type Group = "account" | "security" | "cooking" | "notifications" | "report";
const GROUPS: { id: Group; Icon: LucideIcon }[] = [
  { id: "account", Icon: UserRound },
  { id: "security", Icon: ShieldCheck },
  { id: "cooking", Icon: ChefHat },
  { id: "notifications", Icon: Bell },
  { id: "report", Icon: BarChart3 },
];

/** One group's sections (2026-12-01: the settings split into groups with a menu; Security since 2026-12-22). */
function GroupBody({ group, onClose }: { group: Group; onClose: () => void }) {
  const t = useTranslations("settings");
  if (group === "account")
    return (
      <>
        <Account />
        <Language />
        <Appearance />
        <Install />
        <Section title={t("tourTitle")} lead={t("tourLead")}>
          <button
            type="button"
            onClick={() => {
              onClose();
              useSceneStore.getState().setTour(0);
            }}
            className="flex h-11 w-fit cursor-pointer items-center gap-2 rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-transform active:scale-[0.97]"
          >
            <Compass size={16} strokeWidth={1.5} aria-hidden />
            {t("tour")}
          </button>
        </Section>
      </>
    );
  if (group === "security") return <Security />;
  if (group === "report") return <ConsumptionChart />;
  if (group === "cooking")
    return (
      <>
        <Kitchen />
        <Nutrition />
        <Section title={t("onboardingTitle")} lead={t("onboardingLead")}>
          <button
            type="button"
            onClick={() => {
              onClose();
              useSceneStore.getState().setOnboarding(true);
            }}
            className="flex h-11 w-fit cursor-pointer items-center gap-2 rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-transform active:scale-[0.97]"
          >
            <RotateCcw size={16} strokeWidth={1.5} aria-hidden />
            {t("onboarding")}
          </button>
        </Section>
      </>
    );
  return (
    <Section title={t("notifications")} lead={t("notificationsLead")}>
      <PushToggle />
      <Reminders />
    </Section>
  );
}

/** Settings as a modal side sheet (<dialog> + showModal: focus trap, Escape and inert page for free). A menu of the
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
      // React hands on the close of a dialog inside this one (password, delete account): only its own counts
      onClose={(e) => e.target === e.currentTarget && close()}
      // A click on the backdrop lands on the dialog element itself, not on the sheet inside it
      onClick={(e) => e.target === e.currentTarget && close()}
      className="m-0 ml-auto h-dvh max-h-dvh w-full max-w-md bg-transparent p-0 backdrop:bg-coal/25 dark:backdrop:bg-coal/50 backdrop:backdrop-blur-sm sm:max-w-3xl sm:p-3"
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
                  className="flex min-h-14 cursor-pointer items-center gap-3 rounded-2xl px-3 py-1.5 text-left transition-colors hover:bg-white/70 sm:aria-[current=page]:bg-white sm:aria-[current=page]:shadow-sm dark:hover:bg-white dark:sm:aria-[current=page]:bg-[#4a4641]"
                >
                  <span className="flex size-9 shrink-0 items-center justify-center rounded-full bg-tile">
                    <Icon size={18} strokeWidth={1.5} aria-hidden />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="block text-[14px] font-medium leading-5">{t(`group.${id}`)}</span>
                    <span className="block text-[12px] leading-4 text-body">{t(`groupLead.${id}`)}</span>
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
              <GroupBody group={group} onClose={close} />
            </section>
          </div>
        </div>
      ) : null}
    </dialog>
  );
}
