"use client";

import { API_URL } from "@/lib/api/client-config";
import { Activity, Fragment, useEffect, useRef, useState, type CSSProperties, type PointerEvent, type ReactNode } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  advisoryListNotificationsOptions,
  shoppingListItemsOptions,
  shoppingListSuggestionsOptions,
  usersReadMeOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import {
  Bell,
  CalendarDays,
  ChefHat,
  Footprints,
  House,
  type LucideIcon,
  MessagesSquare,
  PanelsTopLeft,
  Refrigerator,
  RotateCcw,
  ScanLine,
  ShoppingCart,
  Users,
  UtensilsCrossed,
} from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import Image from "next/image";
import { KitchenCanvas } from "@/components/canvas/KitchenCanvas";
import { AIScanner } from "@/components/ui/AIScanner";
import { isoDay, MealLog } from "@/components/ui/MealLog";
import { MealJourney } from "@/components/ui/MealJourney";
import { FreshnessCheck } from "@/components/ui/FreshnessCheck";
import { ShoppingSheet } from "@/components/ui/ShoppingList";
import { KitchenSync } from "@/components/ui/KitchenSync";
import { ExpiryCalendar } from "@/components/ui/ExpiryCalendar";
import { CardHead, ConsumptionChart, LiquidBackdrop } from "@/components/ui/OverviewBento";
import { HomePanel } from "@/components/ui/HomePanel";
import { Onboarding } from "@/components/ui/Onboarding";
import { Tour } from "@/components/ui/Tour";
import { WeekMenu } from "@/components/ui/WeekMenu";
import { CookIdeas } from "@/components/ui/CookIdeas";
import { ScanHistory } from "@/components/ui/ScanHistory";
import { FridgeStudio } from "@/components/fridge/FridgeStudio";
import { glassMoving } from "@/lib/LiquidGlass";
import { useIsMobile, useIsShort } from "@/lib/useIsMobile";
import { openedAt } from "@/lib/pwa";
import { NotificationsSheet } from "@/components/ui/NotificationsSheet";
import { SettingsSheet } from "@/components/ui/SettingsSheet";
import { KitchenSheet } from "@/components/ui/KitchenSheet";
import { Photo, initials } from "@/components/ui/Who";
import { KitchenAssistant } from "@/components/ui/KitchenAssistant";
import { PillMark } from "@/components/ui/PillMark";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";
import { useFoodStore } from "@/store/useFoodStore";
import { panelOf, TAB_IDS, useSceneStore, type Sheet, type Tab } from "@/store/useSceneStore";

// Segmented control and pill nav share the reference look: a grey track, the chosen segment a lifted white pill (one
// PillMark that slides between the segments)
// No position in TRACK: a track that is `absolute` is already the PillMark's containing block, and a `relative` here
// would override it
const TRACK = "well flex gap-0.5 rounded-full bg-ink/6 p-1";
const SEGMENT =
  "relative h-9 shrink-0 cursor-pointer rounded-full px-3.5 text-[13px] font-medium transition-[transform,background-color,color] active:scale-[0.97] hover:bg-white/60 aria-pressed:hover:bg-transparent";
const ICON_BTN = "flex size-11 cursor-pointer items-center justify-center rounded-full transition-[transform,background-color] hover:bg-white/70 active:scale-[0.94]";


/** Loading and failure of the API, in one place: a list that cannot load, or the last action that failed. */
function ApiStatus() {
  const t = useTranslations("shell");
  const queryClient = useQueryClient();
  const error = useFoodStore((s) => s.error);
  if (!error) return null;
  return (
    <div role="alert" className="card pointer-events-auto flex items-center gap-3 border-rotten/30 px-4 py-3 text-[13px] font-medium leading-5 text-rotten-ink">
      <span className="min-w-0 flex-1">
        {t("unreachable", { url: API_URL })}
      </span>
      <button
        type="button"
        onClick={() => void queryClient.invalidateQueries()}
        className="h-9 shrink-0 cursor-pointer rounded-full bg-ink px-4 text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]"
      >
        {t("retry")}
      </button>
    </div>
  );
}

/** How many foods have an unread reminder (GET /advisory/notifications). */
function useUnread() {
  const notes = useQuery({ ...advisoryListNotificationsOptions(), refetchInterval: 5 * 60_000 });
  // One per food and kind, as the sheet shows them: the hourly job raises a new reminder every day
  return new Set((notes.data ?? []).filter((n) => !n.is_read).map((n) => `${n.inventory_entry_id ?? n.id}:${n.type}`)).size;
}

/** How many things the household still has to buy (GET /shopping/items), plus the food used up or thrown away that the
 * cart's sheet offers to buy again (user decision 2026-12-08; the sheet shows six). */
function useToBuy() {
  const list = useQuery(shoppingListItemsOptions());
  const ranOut = useQuery(shoppingListSuggestionsOptions());
  return (list.data ?? []).filter((i) => !i.is_done).length + Math.min(6, ranOut.data?.length ?? 0);
}

/** The bell with its count; opens the notifications sheet. */
function NotifyButton({ onOpen }: { onOpen: () => void }) {
  const t = useTranslations("shell");
  const unread = useUnread();
  return (
    <button
      type="button"
      onClick={onOpen}
      aria-haspopup="dialog"
      aria-label={unread ? t("notificationsUnread", { count: unread }) : t("notifications")}
      data-tip={t("notifications")}
      className={`${ICON_BTN} relative`}
    >
      <Bell size={20} strokeWidth={1.5} aria-hidden />
      {unread ? (
        <span aria-hidden className="absolute right-1 top-1 flex h-4.5 min-w-4.5 items-center justify-center rounded-full border-2 border-canvas bg-rotten-strong px-1 text-[10px] font-medium leading-none tabular-nums text-paper">
          {unread > 9 ? "9+" : unread}
        </span>
      ) : null}
    </button>
  );
}

/** The cart with its count; opens the shopping sheet. */
function CartButton({ onOpen }: { onOpen: () => void }) {
  const t = useTranslations("shopping");
  const toBuy = useToBuy();
  return (
    <button type="button" onClick={onOpen} aria-haspopup="dialog" aria-label={toBuy ? t("openCount", { count: toBuy }) : t("open")} data-tip={t("title")} className={`${ICON_BTN} relative`}>
      <ShoppingCart size={20} strokeWidth={1.5} aria-hidden />
      {toBuy ? (
        <span aria-hidden className="absolute right-1 top-1 flex h-4.5 min-w-4.5 items-center justify-center rounded-full border-2 border-canvas bg-ink px-1 text-[10px] font-medium leading-none tabular-nums text-white">
          {toBuy > 9 ? "9+" : toBuy}
        </span>
      ) : null}
    </button>
  );
}

/** Picture or initials of the signed-in user; opens Settings. */
function ProfileButton({ onOpen }: { onOpen: () => void }) {
  const t = useTranslations("shell");
  const s = useTranslations("settings");
  const me = useQuery(usersReadMeOptions());
  return (
    <button
      type="button"
      onClick={onOpen}
      aria-label={me.data ? t("accountOf", { name: me.data.full_name }) : t("account")}
      data-tip={s("title")}
      className="relative flex size-9 cursor-pointer items-center justify-center rounded-full bg-lime text-[12px] font-medium transition-transform active:scale-[0.94]"
    >
      {initials(me.data?.full_name ?? "")}
      <Photo url={me.data?.avatar_url} />
    </button>
  );
}

/** The tools, top right (user decision 2026-12-08): at rest only the avatar shows, with a dot when a reminder or
 * something to buy waits. The pointer, the keyboard's focus or a tap opens the rest to its left; it closes 0.4 s after
 * the pointer leaves, on Escape, on a tap elsewhere, or once a button opened its sheet. `pinned` keeps it open (the
 * assistant is open, the tour points at it). */
function ToolBar({ mobile, pinned, avatar, children }: { mobile: boolean; pinned: boolean; avatar: ReactNode; children: ReactNode }) {
  const t = useTranslations("shell");
  const bar = useRef<HTMLSpanElement>(null);
  const closing = useRef<ReturnType<typeof setTimeout>>(undefined);
  const firstTap = useRef(false); // the tap that opened the bar must not also press the avatar under it
  const [shown, setShown] = useState(false);
  // The name of the button under the pointer, placed from the bar's right edge: that edge stays put while the bar opens
  const [tip, setTip] = useState<{ text: string; right: number } | null>(null);
  const waiting = useUnread() + useToBuy() > 0;
  const open = shown || pinned;

  const show = (on: boolean, after = 0) => {
    clearTimeout(closing.current);
    if (after) closing.current = setTimeout(() => setShown(on), after);
    else setShown(on);
    if (!on) setTip(null);
  };
  useEffect(() => () => clearTimeout(closing.current), []);
  // Touch has no pointer that leaves: a tap anywhere else closes it
  useEffect(() => {
    if (!shown) return;
    const away = (e: globalThis.PointerEvent) => {
      const target = e.target as Element;
      if (!bar.current?.contains(target) && !target.closest?.("[data-toaster]")) setShown(false); // closing a note is not "elsewhere"
    };
    document.addEventListener("pointerdown", away);
    return () => document.removeEventListener("pointerdown", away);
  }, [shown]);

  return (
    <span
      ref={bar}
      role="group"
      aria-label={t("tools")}
      data-tour="assistant"
      onPointerEnter={(e) => e.pointerType === "mouse" && show(true)}
      onPointerLeave={(e) => e.pointerType === "mouse" && show(false, 400)}
      onPointerOver={(e) => {
        const button = e.pointerType === "mouse" ? (e.target as Element).closest<HTMLElement>("[data-tip]") : null;
        const box = bar.current?.getBoundingClientRect();
        setTip(button && box ? { text: button.dataset.tip ?? "", right: box.right - button.getBoundingClientRect().left - button.offsetWidth / 2 } : null);
      }}
      onPointerDown={(e) => {
        if (e.pointerType === "mouse" || open) return;
        firstTap.current = Boolean((e.target as Element).closest("button"));
        show(true);
      }}
      onClickCapture={(e) => {
        if (!firstTap.current) return;
        firstTap.current = false;
        e.stopPropagation();
      }}
      onClick={(e) => (e.target as Element).closest("button") && show(false)}
      onFocus={(e) => e.target.matches(":focus-visible") && show(true)}
      onBlur={(e) => !e.currentTarget.contains(e.relatedTarget) && !e.currentTarget.matches(":hover") && show(false)}
      onKeyDown={(e) => {
        if (e.key !== "Escape" || !shown) return;
        show(false);
        (document.activeElement as HTMLElement | null)?.blur();
      }}
      className={`shell-in glass pointer-events-auto relative flex items-center rounded-full ${mobile ? "p-0.5 [&_button]:size-10" : "p-1.5"}`}
    >
      <span className={`grid transition-[grid-template-columns,opacity] duration-300 ease-out motion-reduce:transition-none ${open ? "grid-cols-[1fr] opacity-100" : "grid-cols-[0fr] opacity-0"}`}>
        {/* -ml / pl: room for the first button's focus ring inside the clip */}
        <span className={`-ml-1 flex min-w-0 items-center overflow-x-clip pl-1 ${mobile ? "" : "gap-0.5 pr-0.5"}`}>{children}</span>
      </span>
      <span className={`relative flex items-center justify-center ${mobile ? "" : "size-11"}`}>
        {avatar}
        {waiting && !open ? <span aria-hidden className="absolute right-0 top-0 size-2.5 rounded-full bg-rotten ring-2 ring-white" /> : null}
      </span>
      {tip && open ? (
        <span aria-hidden style={{ right: tip.right }} className="pointer-events-none absolute top-full mt-2 translate-x-1/2 whitespace-nowrap rounded-full bg-ink px-2.5 py-1 text-[12px] font-medium leading-4 text-white">
          {tip.text}
        </span>
      ) : null}
    </span>
  );
}

// The nav (DESIGN.md v5): five destinations, each its own station in the room; Scan, the main action, is the round
// liquid button beside it and moves no camera
const NAV: { tab: Tab; Icon: LucideIcon }[] = [
  { tab: "overview", Icon: House },
  { tab: "inventory", Icon: Refrigerator },
  { tab: "calendar", Icon: CalendarDays },
  { tab: "meals", Icon: UtensilsCrossed },
  { tab: "recipes", Icon: ChefHat },
];

/** Scan: a green liquid pill with its name beside the desktop nav, an icon-only drop beside the phone tab bar. */
function ScanButton({ mobile }: { mobile: boolean }) {
  const t = useTranslations("shell");
  const tab = useSceneStore((s) => s.tab);
  const setTab = useSceneStore((s) => s.setTab);
  return (
    <button
      type="button"
      aria-current={tab === "scanner" ? "page" : undefined}
      data-tour="scan"
      onClick={() => setTab("scanner")}
      className={`pointer-events-auto relative isolate flex shrink-0 cursor-pointer items-center justify-center overflow-hidden rounded-full bg-fresh text-paper shadow-[0_10px_28px_-10px_rgb(16_16_20/0.35)] transition-transform active:scale-[0.92] aria-[current=page]:ring-2 aria-[current=page]:ring-ink aria-[current=page]:ring-offset-2 ${
        mobile ? "size-16 short:size-14" : "h-12 gap-2 px-5"
      }`}
    >
      <span aria-hidden className="pointer-events-none absolute inset-0 -z-10">
        {/* Green liquid, the colour of a fresh fridge (user decision 2026-12-05; was pink) */}
        <LiquidBackdrop score={100} />
      </span>
      {/* The liquid's light greens left the white label at 2.7:1 (measured 2026-12-09): a green shade over it */}
      <span aria-hidden className="pointer-events-none absolute inset-0 -z-10 bg-[#123d18]/40" />
      {/* Glass over the liquid: a light catch at the top left and a clear rim, so it reads as a drop, not a disc */}
      <span aria-hidden className="pointer-events-none absolute inset-0 -z-10 rounded-full bg-[radial-gradient(90%_60%_at_35%_8%,rgb(255_255_255/0.35),transparent_60%)] shadow-[inset_0_1px_1px_rgb(255_255_255/0.85),inset_0_0_0_1px_rgb(255_255_255/0.3)]" />
      <ScanLine size={mobile ? 22 : 18} strokeWidth={1.5} aria-hidden />
      <span className={mobile ? "sr-only" : "text-[14px] font-semibold"}>{t("bar.scanner")}</span>
    </button>
  );
}

/** Desktop nav: icon and name per tab on clear glass, the open one an ink pill (user decision 2026-12-01). */
function TopNav() {
  const t = useTranslations("shell");
  const tab = useSceneStore((s) => s.tab);
  const setTab = useSceneStore((s) => s.setTab);
  return (
    <nav aria-label={t("sections")} className="glass flex items-center gap-1 rounded-full p-1">
      <ul data-tour="tabs" className="relative flex w-max gap-0.5">
        <li aria-hidden className="contents">
          <PillMark active={tab} look="bg-ink shadow-lift" />
        </li>
        {NAV.map(({ tab: id, Icon }) => (
          <li key={id}>
            <button
              type="button"
              aria-current={tab === id ? "page" : undefined}
              onClick={() => setTab(id)}
              className="relative flex h-12 cursor-pointer items-center gap-2 whitespace-nowrap rounded-full px-4 text-[14px] font-medium transition-[transform,background-color,color] hover:bg-white/60 active:scale-[0.97] aria-[current=page]:text-white aria-[current=page]:hover:bg-transparent"
            >
              <Icon size={18} strokeWidth={1.5} aria-hidden />
              {t(`bar.${id}`)}
            </button>
          </li>
        ))}
      </ul>
      <ScanButton mobile={false} />
    </nav>
  );
}

// Phone tab bar (DESIGN.md, Mobile; floating pill since 2026-11-26): the five destinations under a sliding white pill,
// floating over the sheet, with the Scan drop beside it. Icons only (user decision 2026-12-05), the names stay for screen
// readers; a tablet has the room to show them. Held sideways, it sits under the room, left of the panel (2026-12-11)
function BottomBar() {
  const t = useTranslations("shell");
  const tab = useSceneStore((s) => s.tab);
  const setTab = useSceneStore((s) => s.setTab);
  return (
    <nav aria-label={t("sections")} className="pointer-events-none fixed inset-x-0 bottom-0 z-30 flex items-center justify-center gap-2 px-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] short:right-[calc(var(--panel)+0.75rem)] short:pl-[max(0.75rem,env(safe-area-inset-left))]">
      <ul data-tour="tabs" className="glass pointer-events-auto relative flex h-16 min-w-0 flex-1 rounded-full p-1 md:flex-none short:h-14 short:flex-1">
        <li aria-hidden className="contents">
          <PillMark active={tab} look="bg-white/90 shadow-[inset_0_1px_0_rgb(255_255_255),0_2px_8px_rgb(16_16_20/0.14)] dark:bg-[#4a4641] dark:shadow-none" />
        </li>
        {NAV.map(({ tab: id, Icon }) => (
          <li key={id} className="flex min-w-0 flex-1 md:flex-none short:flex-1">
            <button
              type="button"
              aria-current={tab === id ? "page" : undefined}
              onClick={() => setTab(id)}
              className="relative flex min-w-0 flex-1 cursor-pointer items-center justify-center rounded-full text-ink/75 transition-[color,transform] active:scale-[0.94] aria-[current=page]:text-ink"
            >
              <span data-pill className="flex h-14 w-full max-w-16 items-center justify-center rounded-full md:max-w-none md:gap-1.5 md:px-3 short:h-12 short:px-0">
                <Icon size={22} strokeWidth={tab === id ? 2 : 1.5} aria-hidden className="shrink-0" />
                <span className="whitespace-nowrap text-[14px] font-medium max-md:sr-only short:sr-only">{t(`bar.${id}`)}</span>
              </span>
            </button>
          </li>
        ))}
      </ul>
      <ScanButton mobile />
    </nav>
  );
}

/** The panel's content for a tab: a head, then the part that scrolls under masked edges. `fill`: the child scrolls
 * its own parts instead (the scanner keeps its photo and save button in view). Without a `lead` the child draws its own
 * head (the calendar, the Cook tab). */
function Panel({ title, lead, fill, children }: { title: string; lead?: string; fill?: boolean; children: ReactNode }) {
  return (
    <section aria-label={title} className="flex min-h-0 flex-1 flex-col">
      {lead ? (
        <div className="px-5 pt-5">
          <CardHead title={title} lead={lead} />
        </div>
      ) : null}
      <div className={fill ? "flex min-h-0 flex-1 flex-col px-5 pb-5 pt-4" : "min-h-0 flex-1 overflow-y-auto overscroll-contain px-5 masked-edges"}>
        {children}
      </div>
    </section>
  );
}

/** Content with no head of its own (Home, the fridge studio): cards in a scrolling column. */
const Scroll = ({ children }: { children: ReactNode }) => (
  <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-3 masked-edges">{children}</div>
);

/** A two-way switch in the panel head: the chosen side is a lifted white pill. */
function Switch<T extends string>({ label, value, options, onChange }: { label: string; value: T; options: [T, string][]; onChange: (v: T) => void }) {
  return (
    <div role="group" aria-label={label} className={`${TRACK} relative mb-3 w-fit max-w-full`}>
      <PillMark active={value} />
      {options.map(([v, text]) => (
        <button key={v} type="button" aria-pressed={value === v} onClick={() => onChange(v)} className={SEGMENT}>
          {text}
        </button>
      ))}
    </div>
  );
}

function RecipesPanel() {
  const t = useTranslations("shell");
  const view = useSceneStore((s) => s.cookView); // in the store: the calendar opens the week, and it widens the panel
  const setView = useSceneStore((s) => s.setCookView);
  // The switch stands in the same place over both views (no title above it)
  const views = <Switch label={t("recipesView")} value={view} onChange={setView} options={[["today", t("recipesToday")], ["week", t("weekTitle")]]} />;
  return (
    <Panel title={view === "today" ? t("recipesTitle") : t("weekTitle")}>
      {view === "today" ? (
        <>
          {views}
          <CookIdeas />
        </>
      ) : (
        <WeekMenu lead={views} />
      )}
    </Panel>
  );
}

/** Meals: one day of the log, or the month journey of dish photos (a tile opens its day) */
function MealsPanel() {
  const t = useTranslations("shell");
  const [view, setView] = useState<"day" | "journey">("day");
  const [day, setDay] = useState(() => isoDay(new Date()));
  return (
    <Panel title={t("mealsTitle")} lead={t("mealsLead")}>
      <Switch label={t("mealsView")} value={view} onChange={setView} options={[["day", t("mealsDay")], ["journey", t("mealsJourney")]]} />
      {view === "day" ? (
        <MealLog day={day} onDay={setDay} />
      ) : (
        <MealJourney
          onPick={(d) => {
            setDay(d);
            setView("day");
          }}
        />
      )}
    </Panel>
  );
}

function ScannerPanel({ column }: { column: boolean }) {
  const t = useTranslations("shell");
  // Shopping (Gemini names and counts) and freshness (one food's classifier, nothing stored); barcode removed (user, 2026-12-15)
  const mode = useSceneStore((s) => s.scanMode);
  const setMode = useSceneStore((s) => s.setScanMode);
  const copy = { photo: ["scannerTitle", "scannerLead"], freshness: ["freshnessTitle", "freshnessLead"] } as const;
  return (
    // A phone scrolls as one column: the scanner's own scroll parts are for the desktop panel
    <Panel title={t(copy[mode][0])} lead={t(copy[mode][1])} fill={mode === "photo" && !column}>
      <Switch label={t("scanMode")} value={mode} onChange={setMode} options={[["photo", t("photo")], ["freshness", t("freshness")]]} />
      {mode === "photo" ? <AIScanner aside={<ScanHistory />} /> : <FreshnessCheck />}
    </Panel>
  );
}

/** Every tab opened so far stays mounted, hidden when another is open (user report 2026-12-20: a half-done scan, the
 * Cook steps or a search were lost on the way back). `Activity` keeps the state and stops the effects while hidden. */
function TabContent({ mobile, short }: { mobile: boolean; short: boolean }) {
  const tab = useSceneStore((s) => s.tab);
  const [seen, setSeen] = useState<Tab[]>([tab]);
  if (!seen.includes(tab)) setSeen([...seen, tab]); // first visit: mounted from now on
  return seen.map((id) => (
    <Activity key={id} mode={id === tab ? "visible" : "hidden"}>
      <TabPane tab={id} mobile={mobile} short={short} />
    </Activity>
  ));
}

/** `mobile`: in the sheet; `short`: in the low side panel of a phone held sideways, where a tab scrolls as one column. */
function TabPane({ tab, mobile, short }: { tab: Tab; mobile: boolean; short: boolean }) {
  const t = useTranslations("shell");
  switch (tab) {
    case "overview":
      return (
        <Scroll>
          <div className={`px-2 ${mobile ? "pb-4 pt-1" : "py-4"}`}>
            <HomePanel />
          </div>
        </Scroll>
      );
    case "inventory":
      // Fridge Preservation Studio (2026-11-21); its zone tiles filter the list (v6)
      return (
        <Scroll>
          <div className={mobile ? "pb-3" : "py-3"}>
            <FridgeStudio />
          </div>
        </Scroll>
      );
    case "calendar":
      return (
        <Panel title={t("calendarTitle")}>
          <ExpiryCalendar />
        </Panel>
      );
    case "scanner":
      return <ScannerPanel column={mobile || short} />;
    case "meals":
      return <MealsPanel />;
    case "recipes":
      return <RecipesPanel />;
  }
}

/** Home: steps into explore mode, the HUD out of the way (2026-12-05). */
function ExploreButton({ className = "", long = false }: { className?: string; long?: boolean }) {
  const t = useTranslations("shell");
  const h = useTranslations("home");
  const setExplore = useSceneStore((s) => s.setExplore);
  return (
    <button
      type="button"
      aria-label={t("exploreLabel")}
      onClick={() => setExplore(true)}
      className={`glass flex h-11 cursor-pointer items-center gap-2 rounded-full pl-3.5 pr-4 text-[13px] font-medium transition-transform active:scale-[0.97] ${className}`}
    >
      <Footprints size={16} strokeWidth={1.5} aria-hidden />
      {long ? h("explore") : t("explore")}
    </button>
  );
}

/** Explore mode's own controls: how to move, back to the Home angle, the panels back (Esc too). */
function ExploreBar({ mobile }: { mobile: boolean }) {
  const t = useTranslations("shell");
  const setExplore = useSceneStore((s) => s.setExplore);
  const recenter = useSceneStore((s) => s.recenter);
  useEffect(() => {
    const key = (e: KeyboardEvent) => e.key === "Escape" && setExplore(false);
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [setExplore]);
  return (
    <div
      className={`fixed left-1/2 z-20 flex -translate-x-1/2 flex-col items-center gap-2 ${
        mobile ? "bottom-[calc(6rem+env(safe-area-inset-bottom))]" : "bottom-6"
      }`}
    >
      <p className="glass whitespace-nowrap rounded-full px-3.5 py-2 text-[12px] font-medium leading-4">{t(mobile ? "exploreHintTouch" : "exploreHint")}</p>
      <div className="glass flex items-center gap-1 rounded-full p-1">
        <button type="button" onClick={recenter} aria-label={t("exploreReset")} title={t("exploreReset")} className={ICON_BTN}>
          <RotateCcw size={18} strokeWidth={1.5} aria-hidden />
        </button>
        <button
          type="button"
          onClick={() => setExplore(false)}
          className="flex h-11 cursor-pointer items-center gap-2 rounded-full bg-ink px-4 text-[13px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]"
        >
          <PanelsTopLeft size={16} strokeWidth={1.5} aria-hidden />
          {t("exploreExit")}
        </button>
      </div>
    </div>
  );
}

/** Phone, Home: the Explore button floats over the room while the sheet peeks. A component of its own, so a new snap
 * renders this alone: read in the shell, it rendered the whole app at the moment the sheet was let go (a stall
 * before the sheet moved, user 2026-12-08). */
function PeekExplore() {
  const peek = useSceneStore((s) => s.sheet === "peek");
  return peek ? <ExploreButton className="fixed bottom-[calc(14.75rem+env(safe-area-inset-bottom))] right-3 z-10" /> : null;
}

// Phone sheet snaps (DESIGN.md v5, Mobile): how far the sheet, always as tall as at full, is pushed down. Moved by
// transform, not height (2026-12-05: animating the height reflowed the whole tab on every frame of a drag)
const SNAP: Record<Sheet, string> = {
  peek: "calc(100dvh - 21rem - env(safe-area-inset-bottom))", // a 132 px strip over the tab bar
  half: "calc(48dvh - 7rem)", // 52 % of the screen
  full: "0px", // top at 112 px
};
const SNAPS = Object.keys(SNAP) as Sheet[];
// The same in px for a sheet of height h on a screen vh tall, to pick the snap a drag ends nearest to
const snapPx = (snap: Sheet, h: number, vh: number) => (snap === "peek" ? h - 216 : snap === "half" ? h - vh * 0.52 : 0);

/** Phone: the tab's content in a frosted sheet over the room, between three snaps. Below full, a vertical swipe
 * anywhere on it moves the sheet (its content scrolls only at full, like a maps app); at full the handle brings it
 * down. A tap on the handle steps it up; a flick goes one snap in its direction. */
function BottomSheet({ children }: { children: ReactNode }) {
  const t = useTranslations("shell");
  const sheet = useSceneStore((s) => s.sheet);
  const setSheet = useSceneStore((s) => s.setSheet);
  const ref = useRef<HTMLDivElement>(null);
  const drag = useRef<{ y: number; from: number; at: number; time: number; v: number; on: boolean } | null>(null);

  const down = (e: PointerEvent<HTMLDivElement>) => {
    const el = ref.current;
    if (!el || (e.pointerType === "mouse" && e.button !== 0)) return;
    const onHandle = (e.target as HTMLElement).closest("[data-handle]");
    if (sheet === "full" && !onHandle) return; // at full the content scrolls
    const from = new DOMMatrixReadOnly(getComputedStyle(el).transform).m42;
    drag.current = { y: e.clientY, from, at: from, time: e.timeStamp, v: 0, on: false };
  };
  const move = (e: PointerEvent<HTMLDivElement>) => {
    const d = drag.current;
    const el = ref.current;
    if (!d || !el) return;
    if (!d.on) {
      if (Math.abs(e.clientY - d.y) < 6) return; // a tap stays a tap: buttons inside still get their click
      d.on = true;
      d.y = e.clientY; // the drag starts here: counting those 6 px made the sheet jump
      el.setPointerCapture(e.pointerId);
      el.style.transition = "none";
    }
    const at = Math.min(Math.max(d.from + e.clientY - d.y, 0), el.offsetHeight - 120);
    d.v = (at - d.at) / Math.max(e.timeStamp - d.time, 1); // px per ms, + is down
    d.at = at;
    d.time = e.timeStamp;
    el.style.transform = `translateY(${at}px)`;
    glassMoving(200); // the sheet only blurs under the finger
  };
  const up = () => {
    const d = drag.current;
    const el = ref.current;
    drag.current = null;
    if (!d?.on || !el) return;
    const offsets = SNAPS.map((snap) => snapPx(snap, el.offsetHeight, window.innerHeight));
    let best = 0;
    offsets.forEach((o, i) => (Math.abs(o - d.at) < Math.abs(offsets[best] - d.at) ? (best = i) : null));
    // A flick (faster than 0.5 px/ms) goes one snap on in its direction from where it started
    if (Math.abs(d.v) > 0.5) {
      const start = SNAPS.indexOf(sheet);
      best = Math.min(Math.max(start + (d.v < 0 ? 1 : -1), 0), SNAPS.length - 1);
    }
    el.style.transition = "";
    el.style.transform = `translateY(${SNAP[SNAPS[best]]})`;
    glassMoving(450); // and while it slides to its snap (400 ms)
    setSheet(SNAPS[best]);
  };

  return (
    <div
      ref={ref}
      onPointerDown={down}
      onPointerMove={move}
      onPointerUp={up}
      onPointerCancel={up}
      style={{ transform: `translateY(${SNAP[sheet]})` }}
      // Below full the browser may only pan sideways inside (pill tracks), so a vertical swipe is ours
      className={`panel hud fixed inset-x-0 bottom-0 z-10 flex h-[calc(100dvh-7rem)] flex-col rounded-b-none md:mx-auto md:max-w-160 pb-[calc(5.5rem+env(safe-area-inset-bottom))] transition-transform duration-[400ms] ease-[cubic-bezier(0.22,1,0.36,1)] ${
        sheet === "full" ? "" : "touch-pan-x [&_*]:touch-pan-x"
      }`}
    >
      <button
        type="button"
        data-handle
        aria-label={t("sheet")}
        onClick={() => {
          glassMoving(450);
          setSheet(sheet === "peek" ? "half" : sheet === "half" ? "full" : "half");
        }}
        // The band above the edge takes the swipe that lands a little high: it turned the room instead (user 2026-12-08)
        className="relative flex h-9 w-full shrink-0 cursor-grab touch-none items-center justify-center before:absolute before:inset-x-0 before:-top-6 before:h-6"
      >
        <span aria-hidden className="h-1.5 w-12 rounded-full bg-ink/30" />
      </button>
      {children}
    </div>
  );
}

/** "/", the only route: the 3D kitchen fills the screen and the HUD floats over it in frosted glass (DESIGN.md v5). */
export function AppShell() {
  const format = useFormatter();
  const mobile = useIsMobile();
  const short = useIsShort();
  const small = mobile || short;
  const root = useRef<HTMLDivElement>(null);
  const panel = useRef<HTMLDivElement>(null);
  const tab = useSceneStore((s) => s.tab);
  const explore = useSceneStore((s) => s.explore);
  const cookView = useSceneStore((s) => s.cookView);
  const stocked = useFoodStore((s) => s.items.length > 0); // an empty kitchen shows how to begin, not a chart
  const prevTab = useRef(tab);
  const [settings, setSettings] = useState(false);
  const [notes, setNotes] = useState(false);
  const [chat, setChat] = useState(false);
  const [cart, setCart] = useState(() => openedAt() === "cart"); // rendered in the browser only (AuthGate)
  const [kitchen, setKitchen] = useState(false);
  const touring = useSceneStore((s) => s.tour !== null);
  const c = useTranslations("chat");
  const k = useTranslations("kitchen");
  const today = format.dateTime(new Date(), { weekday: "long", day: "numeric", month: "long" });

  // A shortcut on the app's icon (app/manifest.ts) opens a tab, the freshness check, the fridge's expiring food or this
  // week's menu (to tick what was cooked); the address is then put back, so a reload starts at Home
  useEffect(() => {
    const at = openedAt();
    if (!at) return;
    const scene = useSceneStore.getState();
    if (at === "week") scene.openWeek();
    else if (at === "freshness" || at === "expiring") {
      scene.setTab(at === "freshness" ? "scanner" : "inventory");
      if (at === "freshness") scene.setScanMode("freshness");
      else scene.setFridgeFilter("expiring");
    } else if ((TAB_IDS as string[]).includes(at)) scene.setTab(at as Tab);
    window.history.replaceState(null, "", "/");
  }, []);

  // Opening: the bars drop in, then the panes pop up 18 px with a small overshoot, 60 ms apart; the camera flies in on
  // its own once the model loads
  useGSAP(
    () => {
      gsap.from(".shell-in", { autoAlpha: 0, y: -12, duration: motionDuration(0.5), stagger: 0.06, ease: "power3.out" });
      gsap.from(".bento-card, .hud-in", { autoAlpha: 0, y: 18, scale: 0.97, duration: motionDuration(0.6), stagger: 0.06, delay: motionDuration(0.3), ease: POP });
    },
    { scope: root },
  );

  // Horizontal spatial slide: the new content comes in from the side of the tab you moved towards
  useGSAP(
    () => {
      const dir = Math.sign(TAB_IDS.indexOf(tab) - TAB_IDS.indexOf(prevTab.current));
      prevTab.current = tab;
      if (!dir) return;
      gsap.fromTo(panel.current, { x: 32 * dir, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration: motionDuration(0.32), ease: "power3.out", clearProps: "transform" });
    },
    { dependencies: [tab], scope: panel },
  );

  const tools = (
    <>
      <NotifyButton onOpen={() => setNotes(true)} />
      <CartButton onOpen={() => setCart(true)} />
      {/* The assistant lives with the tools (2026-11-22): a floating button covered the end of every list */}
      <button type="button" onClick={() => setChat(true)} aria-label={c("open")} aria-pressed={chat} data-tip={c("title")} className={`${ICON_BTN} aria-pressed:bg-ink aria-pressed:text-white`}>
        <MessagesSquare size={20} strokeWidth={1.5} aria-hidden />
      </button>
      {/* The shared kitchen is a screen of its own (2026-12-08; was a group of Settings) */}
      <button type="button" onClick={() => setKitchen(true)} aria-haspopup="dialog" aria-label={k("title")} data-tip={k("title")} className={ICON_BTN}>
        <Users size={20} strokeWidth={1.5} aria-hidden />
      </button>
    </>
  );
  const content = (
    // @container: what is inside lays itself out by the panel it is in, not by the screen (2026-12-11)
    <div ref={panel} className="@container flex min-h-0 flex-1 flex-col">
      <TabContent mobile={mobile} short={short} />
    </div>
  );

  return (
    // --panel: the right panel's width for this tab; the nav, the bento and the room's framing (KitchenScene) follow it
    <div ref={root} style={{ "--panel": short ? "min(26rem, 52vw)" : `${panelOf(tab, cookView)}px` } as CSSProperties} className="fixed inset-0 overflow-hidden">
      {/* A small blurred still of the room lies under the canvas: the glass has something to frost while the 3D
          room loads (on a flat canvas every pane read as plain white), and the drawn room then covers it */}
      <div className="absolute inset-0 bg-[url(/models/kitchen_poster.webp)] bg-cover bg-center">
        <KitchenCanvas />
      </div>

      {/* Brand chip, top left; on a phone the tools sit beside it */}
      <header className="pointer-events-none fixed inset-x-3 top-[max(0.75rem,env(safe-area-inset-top))] z-20 flex items-center gap-2 short:left-[max(0.75rem,env(safe-area-inset-left))] short:right-[calc(var(--panel)+1.5rem)] lg:inset-x-6 lg:top-6">
        <div className="shell-in glass pointer-events-auto flex h-14 min-w-0 items-center gap-3 rounded-full pl-2 pr-5 max-lg:mr-auto max-lg:h-12 max-lg:pr-4 max-sm:size-12 max-sm:justify-center max-sm:p-0 short:size-12 short:justify-center short:p-0 lg:max-xl:size-14 lg:max-xl:justify-center lg:max-xl:p-0">
          <Image src="/icons/mark-128.png" alt="" unoptimized width={40} height={40} priority className="size-10 shrink-0 rounded-full max-lg:size-8" />
          {/* Phone, and where the nav needs the room: the logo alone (user decision 2026-12-05); the name stays for
              screen readers */}
          <span className="min-w-0 max-sm:sr-only short:sr-only lg:max-xl:sr-only">
            <h1 className="truncate text-[15px] font-medium leading-5">Smart Food Guardian</h1>
            <p className="truncate text-[12px] font-medium leading-4 text-ink">{today}</p>
          </span>
        </div>
        {/* Tools top right (v6: the left rail is gone), the assistant among them */}
        <span inert={explore} className={`ml-auto transition-opacity duration-300 ${explore ? "opacity-0" : ""}`}>
          {/* No gear: the avatar opens Settings (2026-11-27) */}
          <ToolBar mobile={small} pinned={chat || touring} avatar={<ProfileButton onOpen={() => setSettings(true)} />}>
            {tools}
          </ToolBar>
        </span>
      </header>

      {/* Keyed: without it React reuses the nav's wrapper, with the shift GSAP wrote on it, for the sheet's, and a window
          made narrow drew the sheet half off screen (2026-12-12) */}
      {mobile ? (
        <Fragment key="phone">
          {/* Explore mode fades the HUD out (inert: no focus, no clicks); the room and the tab bar stay */}
          <div inert={explore} className={`transition-opacity duration-300 ${explore ? "opacity-0" : ""}`}>
            <BottomSheet>{content}</BottomSheet>
            {tab === "overview" ? <PeekExplore /> : null}
          </div>
          <BottomBar />
        </Fragment>
      ) : (
        <Fragment key="desk">
          {/* The nav centred at the top, between the brand chip and the tools (v6); below 1280 px it follows the logo,
              where centred it covered the chip (2026-12-11) */}
          {short ? (
            <BottomBar />
          ) : (
            <div className="shell-in fixed left-1/2 top-6 z-20 -translate-x-1/2 lg:max-xl:left-22 lg:max-xl:translate-x-0">
              <TopNav />
            </div>
          )}
          {/* Explore mode fades the HUD out (inert: no focus, no clicks); the brand chip and the nav stay */}
          <div inert={explore} className={`transition-opacity duration-300 ${explore ? "opacity-0" : ""}`}>
            <aside className="hud-in panel hud fixed right-6 top-24 z-10 flex max-h-[calc(100dvh-7.5rem)] w-[min(var(--panel),calc(100vw-3rem))] flex-col overflow-hidden short:bottom-3 short:right-[max(0.75rem,env(safe-area-inset-right))] short:top-3 short:max-h-none">
              {content}
            </aside>
            {tab === "overview" ? <ExploreButton long={!short} className="fixed bottom-6 left-6 z-10 short:bottom-20 short:left-[max(0.75rem,env(safe-area-inset-left))]" /> : null}
            {/* Home: used vs thrown away in a glass panel of its own, over the room (user decision 2026-12-08) */}
            {tab === "overview" && stocked && !short ? (
              <aside data-glass className="hud-in fixed bottom-20 left-6 z-10 w-104 max-w-[calc(100vw-3rem)]">
                <ConsumptionChart />
              </aside>
            ) : null}
          </div>
        </Fragment>
      )}

      {explore ? <ExploreBar mobile={small} /> : null}

      {/* Over the room, clear of the panel's head */}
      <div className="pointer-events-none fixed left-1/2 top-20 z-30 w-[min(32rem,calc(100vw-1.5rem))] -translate-x-1/2 short:left-3 short:w-[calc(100vw-var(--panel)-2.25rem)] short:translate-x-0 lg:left-6 lg:top-24 lg:w-[min(28rem,max(20rem,calc(100vw-var(--panel)-10rem)))] lg:translate-x-0">
        <ApiStatus />
      </div>
      <KitchenAssistant open={chat} onOpenChange={setChat} />
      <SettingsSheet open={settings} onClose={() => setSettings(false)} />
      <KitchenSheet open={kitchen} onClose={() => setKitchen(false)} />
      <NotificationsSheet open={notes} onClose={() => setNotes(false)} />
      <ShoppingSheet open={cart} onClose={() => setCart(false)} />
      <KitchenSync />
      <Onboarding />
      <Tour />
    </div>
  );
}

