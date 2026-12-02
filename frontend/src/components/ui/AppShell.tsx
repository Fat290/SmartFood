"use client";

import { API_URL } from "@/lib/api/client-config";
import { useRef, useState, type CSSProperties, type ReactNode } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  advisoryListNotificationsOptions,
  shoppingListItemsOptions,
  usersReadMeOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { Bell, CalendarDays, ChefHat, House, Leaf, type LucideIcon, MessagesSquare, Refrigerator, ScanLine, ShoppingCart, UtensilsCrossed } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { KitchenCanvas } from "@/components/canvas/KitchenCanvas";
import { AIScanner } from "@/components/ui/AIScanner";
import { MealLog } from "@/components/ui/MealLog";
import { BarcodeAdd } from "@/components/ui/BarcodeAdd";
import { ShoppingSheet } from "@/components/ui/ShoppingList";
import { KitchenSync } from "@/components/ui/KitchenSync";
import { ExpiryCalendar } from "@/components/ui/ExpiryCalendar";
import { CardHead, LiquidBackdrop, OverviewBento } from "@/components/ui/OverviewBento";
import { MealPlan } from "@/components/ui/MealPlan";
import { RecipeWizard } from "@/components/ui/RecipeWizard";
import { ScanHistory } from "@/components/ui/ScanHistory";
import { CompartmentBar } from "@/components/fridge/CompartmentBar";
import { FridgeStudio } from "@/components/fridge/FridgeStudio";
import { NotificationsSheet } from "@/components/ui/NotificationsSheet";
import { SettingsSheet } from "@/components/ui/SettingsSheet";
import { KitchenAssistant } from "@/components/ui/KitchenAssistant";
import { PillMark } from "@/components/ui/PillMark";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";
import { useFoodStore } from "@/store/useFoodStore";
import {
  ANGLES,
  COMPARTMENTS,
  HOTSPOTS,
  TABS,
  TAB_IDS,
  useSceneStore,
  viewOf,
  type Angle,
  type Hotspot,
  type Tab,
} from "@/store/useSceneStore";

// Segmented control and pill nav share the reference look: a grey track, the chosen segment a lifted white pill (one
// PillMark that slides between the segments)
// No position in TRACK: a track that is `absolute` is already the PillMark's containing block, and a `relative` here
// would override it
const TRACK = "flex gap-0.5 rounded-full bg-ink/6 p-1";
const SEGMENT =
  "relative h-9 shrink-0 cursor-pointer rounded-full px-3.5 text-[13px] font-medium transition-[transform,background-color,color] active:scale-[0.97] hover:bg-white/60 aria-pressed:hover:bg-transparent";
const ICON_BTN = "flex size-11 cursor-pointer items-center justify-center rounded-full transition-[transform,background-color] hover:bg-white active:scale-[0.94]";


/** Loading and failure of the API, in one place: a list that cannot load, or the last action that failed. */
function ApiStatus() {
  const t = useTranslations("shell");
  const queryClient = useQueryClient();
  const error = useFoodStore((s) => s.error);
  if (!error) return null;
  return (
    <div role="alert" className="card flex items-center gap-3 border-rotten/30 px-4 py-3 text-[13px] font-medium leading-5 text-rotten-ink">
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

/** The bell: how many foods have an unread reminder (GET /advisory/notifications); opens the notifications sheet. */
function NotifyButton({ onOpen }: { onOpen: () => void }) {
  const t = useTranslations("shell");
  const notes = useQuery({ ...advisoryListNotificationsOptions(), refetchInterval: 5 * 60_000 });
  // One per food and kind, as the sheet shows them: the hourly job raises a new reminder every day
  const unread = new Set((notes.data ?? []).filter((n) => !n.is_read).map((n) => `${n.inventory_entry_id ?? n.id}:${n.type}`)).size;
  return (
    <button
      type="button"
      onClick={onOpen}
      aria-haspopup="dialog"
      aria-label={unread ? t("notificationsUnread", { count: unread }) : t("notifications")}
      className={`${ICON_BTN} relative`}
    >
      <Bell size={20} strokeWidth={1.5} aria-hidden />
      {unread ? (
        <span aria-hidden className="absolute right-1 top-1 flex h-4.5 min-w-4.5 items-center justify-center rounded-full border-2 border-canvas bg-rotten px-1 text-[10px] font-medium leading-none tabular-nums text-white">
          {unread > 9 ? "9+" : unread}
        </span>
      ) : null}
    </button>
  );
}

/** The cart: how many things the household still has to buy (GET /shopping/items); opens the shopping sheet. */
function CartButton({ onOpen }: { onOpen: () => void }) {
  const t = useTranslations("shopping");
  const list = useQuery(shoppingListItemsOptions());
  const toBuy = (list.data ?? []).filter((i) => !i.is_done).length;
  return (
    <button type="button" onClick={onOpen} aria-haspopup="dialog" aria-label={toBuy ? t("openCount", { count: toBuy }) : t("open")} className={`${ICON_BTN} relative`}>
      <ShoppingCart size={20} strokeWidth={1.5} aria-hidden />
      {toBuy ? (
        <span aria-hidden className="absolute right-1 top-1 flex h-4.5 min-w-4.5 items-center justify-center rounded-full border-2 border-canvas bg-ink px-1 text-[10px] font-medium leading-none tabular-nums text-white">
          {toBuy > 9 ? "9+" : toBuy}
        </span>
      ) : null}
    </button>
  );
}

/** Initials of the signed-in user; opens Settings. */
function ProfileButton({ onOpen }: { onOpen: () => void }) {
  const t = useTranslations("shell");
  const me = useQuery(usersReadMeOptions());
  const initials = (me.data?.full_name ?? "")
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((w) => w[0]?.toUpperCase())
    .join("");
  return (
    <button
      type="button"
      onClick={onOpen}
      aria-label={me.data ? t("accountOf", { name: me.data.full_name }) : t("account")}
      className="flex size-9 cursor-pointer items-center justify-center rounded-full bg-lime text-[12px] font-medium transition-transform active:scale-[0.94]"
    >
      {initials || "·"}
    </button>
  );
}

/** The 3D studio card: the canvas, its caption and the one control the current view needs. */
function StudioCard() {
  const t = useTranslations("shell");
  const L = useLabels();
  const view = useSceneStore(viewOf);
  const tab = useSceneStore((s) => s.tab);
  const angle = useSceneStore((s) => s.angle);
  const setAngle = useSceneStore((s) => s.setAngle);
  const setTab = useSceneStore((s) => s.setTab);
  // Pinned views are numbered like their pins ("01 Fridge"); the rest have a caption of their own
  const pin = view in HOTSPOTS ? HOTSPOTS[view as Hotspot] : null;
  const picked = useSceneStore((st) => st.compartment);
  const compartment = tab === "inventory" ? picked : null; // the compartment the studio is filtered to
  const title = compartment
    ? `${COMPARTMENTS[compartment].n} ${L.compartment(compartment)}`
    : tab === "inventory"
      ? t("caption.studio")
      : pin
        ? `${pin.n} ${L.hotspot(view as Hotspot)}`
        : t(`caption.${view}`);
  const lead = t(
    compartment === "pantry" ? "captionLead.pantry" : compartment ? "captionLead.compartment" : tab === "inventory" ? "captionLead.studio" : `captionLead.${view}`,
  );
  const home = tab === "overview";

  return (
    // Phone: the hero of Home (a tap opens the fridge studio) and the fridge of the Inventory tab; hidden elsewhere
    <div className="card studio-glow relative h-[52dvh] overflow-hidden lg:h-auto lg:min-h-0 lg:flex-1">
      <KitchenCanvas />
      <p className="glass pointer-events-none absolute left-3 top-3 rounded-2xl px-3.5 py-2.5">
        <span className="block text-[15px] font-medium leading-5">{title}</span>
        <span className="block text-[12px] font-medium leading-4 text-body">
          {home ? (
            <>
              <span className="lg:hidden">{t("tapToExplore")}</span>
              <span className="max-lg:hidden">{lead}</span>
            </>
          ) : (
            lead
          )}
        </span>
      </p>
      {home ? (
        // Phone preview: one big target over the canvas, so a swipe here scrolls the page instead of orbiting
        <button type="button" onClick={() => setTab("inventory")} aria-label={t("open3d")} className="absolute inset-0 z-20 cursor-pointer lg:hidden" />
      ) : null}
      {tab === "inventory" ? (
        // Fridge studio: the compartments with their set temperature and contents
        <CompartmentBar />
      ) : home ? (
        // Clear glass like the tab bar; the chosen angle is an ink pill with white text (2026-12-01)
        <div
          role="group"
          aria-label={t("viewAngle")}
          className="glass absolute bottom-4 left-1/2 flex w-max max-w-[calc(100%-1.5rem)] -translate-x-1/2 gap-0.5 overflow-x-auto rounded-full p-1 scrollbar-none max-lg:hidden"
        >
          <PillMark active={angle} look="bg-ink shadow-lift" />
          {(Object.keys(ANGLES) as Angle[]).map((a) => (
            <button key={a} type="button" aria-pressed={angle === a} onClick={() => setAngle(a)} className={`${SEGMENT} aria-pressed:text-white`}>
              {L.angle(a)}
            </button>
          ))}
        </div>
      ) : null}
    </div>
  );
}

// Phone tab bar (DESIGN.md, Mobile; floating pill since 2026-11-26): five destinations in a white pill floating over the
// thumb zone, the chosen one under a sliding grey pill; Scan, the main action, is its own liquid circle beside it (six
// items in one bar left the raised Scan off centre). 3D Kitchen has no slot: it opens from the Home preview
const BAR: { tab: Tab; Icon: LucideIcon }[] = [
  { tab: "overview", Icon: House },
  { tab: "inventory", Icon: Refrigerator },
  { tab: "calendar", Icon: CalendarDays },
  { tab: "meals", Icon: UtensilsCrossed },
  { tab: "recipes", Icon: ChefHat },
];

function BottomBar() {
  const t = useTranslations("shell");
  const tab = useSceneStore((s) => s.tab);
  const setTab = useSceneStore((s) => s.setTab);
  return (
    // Liquid glass (2026-11-27): the content scrolls on under the clear bar; LiquidGlass makes it refract (2026-12-01)
    <nav aria-label={t("sections")} className="pointer-events-none fixed inset-x-0 bottom-0 z-30 flex items-center gap-2 px-3 pb-[max(0.75rem,env(safe-area-inset-bottom))] lg:hidden">
      <ul className="glass pointer-events-auto relative flex h-14 min-w-0 flex-1 rounded-full p-1">
        <li aria-hidden className="contents">
          <PillMark active={tab} look="bg-white/90 shadow-[inset_0_1px_0_rgb(255_255_255),0_2px_8px_rgb(16_16_20/0.14)]" />
        </li>
        {BAR.map(({ tab: id, Icon }) => (
          <li key={id} className="flex min-w-0 flex-1">
            <button
              type="button"
              aria-current={tab === id ? "page" : undefined}
              aria-label={t(`bar.${id}`)}
              onClick={() => setTab(id)}
              className="relative flex min-w-0 flex-1 cursor-pointer items-center justify-center rounded-full text-ink/75 transition-[color,transform] active:scale-[0.94] aria-[current=page]:text-ink"
            >
              {/* Icons only (user decision 2026-11-27); the name is the aria-label. The pill wraps the icon in a 56 x 40
                  capsule: around a whole 57 px tab it was nearly round */}
              <span data-pill className="flex h-10 w-14 items-center justify-center">
                <Icon size={24} strokeWidth={tab === id ? 2 : 1.5} aria-hidden />
              </span>
            </button>
          </li>
        ))}
      </ul>
      <button
        type="button"
        aria-current={tab === "scanner" ? "page" : undefined}
        aria-label={t("bar.scanner")}
        onClick={() => setTab("scanner")}
        className="pointer-events-auto relative isolate flex size-14 shrink-0 cursor-pointer items-center justify-center overflow-hidden rounded-full bg-rotten text-white shadow-[0_10px_28px_-10px_rgb(16_16_20/0.35)] transition-transform active:scale-[0.92]"
      >
        <span aria-hidden className="pointer-events-none absolute inset-0 -z-10">
          <LiquidBackdrop score={0} />
        </span>
        {/* Glass over the liquid: a light catch at the top left and a clear rim, so it reads as a drop, not a disc */}
        <span aria-hidden className="pointer-events-none absolute inset-0 -z-10 rounded-full bg-[radial-gradient(90%_60%_at_35%_8%,rgb(255_255_255/0.55),transparent_60%)] shadow-[inset_0_1px_1px_rgb(255_255_255/0.85),inset_0_0_0_1px_rgb(255_255_255/0.3)]" />
        <ScanLine size={24} strokeWidth={1.75} aria-hidden />
      </button>
    </nav>
  );
}

function Panel({ title, lead, fill, children }: { title: string; lead: string; fill?: boolean; children: ReactNode }) {
  return (
    <section aria-label={title} className="bento-card card flex flex-col gap-4 p-5 lg:h-full">
      <CardHead title={title} lead={lead} />
      {/* Desktop only: the card scrolls inside the fixed-height row. On a phone the page scrolls; a scroll box here
          (with overscroll-contain) would swallow the swipe and the page would never move. `fill`: the child scrolls
          its own parts instead (the scanner keeps its photo and save button in view) */}
      <div className={fill ? "flex flex-col lg:min-h-0 lg:flex-1" : "lg:min-h-0 lg:flex-1 lg:overflow-y-auto lg:overscroll-contain lg:masked-edges"}>
        {children}
      </div>
    </section>
  );
}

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

// Fridge Preservation Studio (2026-11-21); the shopping list moved to its own cart sheet (2026-11-27)
const InventoryPanel = () => <FridgeStudio />;

function RecipesPanel() {
  const t = useTranslations("shell");
  const [view, setView] = useState<"today" | "week">("today");
  return (
    <Panel title={view === "today" ? t("recipesTitle") : t("weekTitle")} lead={view === "today" ? t("recipesLead") : t("weekLead")}>
      <Switch label={t("recipesView")} value={view} onChange={setView} options={[["today", t("recipesToday")], ["week", t("weekTitle")]]} />
      {view === "today" ? <RecipeWizard /> : <MealPlan />}
    </Panel>
  );
}

function ScannerPanel() {
  const t = useTranslations("shell");
  const [mode, setMode] = useState<"photo" | "barcode">("photo");
  return (
    <Panel
      title={mode === "photo" ? t("scannerTitle") : t("barcodeTitle")}
      lead={mode === "photo" ? t("scannerLead") : t("barcodeLead")}
      fill={mode === "photo"}
    >
      <Switch label={t("scanMode")} value={mode} onChange={setMode} options={[["photo", t("photo")], ["barcode", t("barcodeTitle")]]} />
      {mode === "photo" ? (
        <AIScanner aside={<ScanHistory />} />
      ) : (
        <BarcodeAdd />
      )}
    </Panel>
  );
}

function TabContent() {
  const t = useTranslations("shell");
  const tab = useSceneStore((s) => s.tab);
  switch (tab) {
    case "overview":
      return <OverviewBento />;
    case "inventory":
      return <InventoryPanel />;
    case "calendar":
      return (
        <Panel title={t("calendarTitle")} lead={t("calendarLead")}>
          <ExpiryCalendar />
        </Panel>
      );
    case "scanner":
      return <ScannerPanel />;
    case "meals":
      return (
        <Panel title={t("mealsTitle")} lead={t("mealsLead")}>
          <MealLog />
        </Panel>
      );
    case "recipes":
      return <RecipesPanel />;
  }
}

/** "/", the only route: left rail, pill nav, the 3D studio card and the active tab (DESIGN.md, Layout). */
export function AppShell() {
  const t = useTranslations("shell");
  const L = useLabels();
  const format = useFormatter();
  const root = useRef<HTMLDivElement>(null);
  const panel = useRef<HTMLDivElement>(null);
  const tab = useSceneStore((s) => s.tab);
  const setTab = useSceneStore((s) => s.setTab);
  const prevTab = useRef(tab);
  const [settings, setSettings] = useState(false);
  const [notes, setNotes] = useState(false);
  const [chat, setChat] = useState(false);
  const [cart, setCart] = useState(false);
  const c = useTranslations("chat");
  const today = format.dateTime(new Date(), { weekday: "long", day: "numeric", month: "long" });

  // Opening: the top bar, then the cards pop up 18 px with a small overshoot, 60 ms apart; the camera flies in on its
  // own once the model loads
  useGSAP(
    () => {
      gsap.from(".shell-in", { autoAlpha: 0, y: -12, duration: motionDuration(0.5), stagger: 0.06, ease: "power3.out" });
      gsap.from(".bento-card", { autoAlpha: 0, y: 18, scale: 0.97, duration: motionDuration(0.6), stagger: 0.06, delay: motionDuration(0.1), ease: POP });
    },
    { scope: root },
  );

  // Horizontal spatial slide: the new content comes in from the side of the tab you moved towards
  useGSAP(
    () => {
      const dir = Math.sign(TAB_IDS.indexOf(tab) - TAB_IDS.indexOf(prevTab.current));
      prevTab.current = tab;
      if (!dir) return;
      const duration = motionDuration(0.32);
      gsap.fromTo(panel.current, { x: 32 * dir, autoAlpha: 0 }, { x: 0, autoAlpha: 1, duration, ease: "power3.out", clearProps: "transform" });
      gsap.fromTo(".bento-card", { autoAlpha: 0, x: 24 * dir, scale: 0.97 }, { autoAlpha: 1, x: 0, scale: 1, duration: motionDuration(0.5), stagger: 0.05, ease: POP });
    },
    { dependencies: [tab], scope: panel },
  );

  return (
    // overflow-x clip: a tab sliding in from the right (x +32 px) widened the page past the screen for a moment, and the
    // phone browser re-fit its viewport, so the fixed tab bar jumped (Meals, Cook). clip, not hidden: no scroll box
    <div ref={root} className="flex min-h-dvh overflow-x-clip lg:h-dvh lg:overflow-hidden">
      <aside aria-label={t("tools")} className="shell-in relative z-30 hidden w-14 shrink-0 flex-col items-center gap-2 py-4 lg:flex">
        <span aria-hidden className="mb-4 flex size-10 items-center justify-center rounded-full bg-ink text-white">
          <Leaf size={20} strokeWidth={1.5} />
        </span>
        <NotifyButton onOpen={() => setNotes(true)} />
        <CartButton onOpen={() => setCart(true)} />
        {/* No gear: the avatar at the foot opens the same Settings (2026-11-27) */}
        {/* The assistant lives in the rail (2026-11-22): a floating button covered the end of every list */}
        <span className="group relative">
          <button type="button" onClick={() => setChat(true)} aria-label={c("open")} aria-pressed={chat} className={`${ICON_BTN} aria-pressed:bg-ink aria-pressed:text-white`}>
            <MessagesSquare size={20} strokeWidth={1.5} aria-hidden />
          </button>
          <span aria-hidden className="pointer-events-none absolute left-full top-1/2 ml-2 -translate-y-1/2 whitespace-nowrap rounded-full bg-ink px-2.5 py-1 text-[12px] font-medium text-white opacity-0 transition-opacity group-hover:opacity-100 group-has-focus-visible:opacity-100">
            {c("title")}
          </span>
        </span>
        <span className="mt-auto">
          <ProfileButton onOpen={() => setSettings(true)} />
        </span>
      </aside>

      {/* Phone: room at the bottom for the tab bar and the home indicator, at the top for the notch */}
      <div className="flex min-w-0 flex-1 flex-col gap-4 p-4 pb-[calc(6rem+env(safe-area-inset-bottom))] pt-[max(1rem,env(safe-area-inset-top))] lg:p-4 lg:pl-0">
        {/* z-30 with the rail: GSAP leaves a transform on both (a stacking context), the bell panel must sit above the cards */}
        <header className="shell-in relative z-30 flex items-center gap-3 lg:h-14 lg:justify-between">
          <div className="mr-auto min-w-0 lg:mr-0 lg:w-56">
            <h1 className="truncate text-[15px] font-medium leading-5">Smart Food Guardian</h1>
            <p className="text-[12px] font-medium leading-4 text-body">{today}</p>
          </div>
          <span className="flex items-center gap-1 lg:hidden">
            <button type="button" onClick={() => setChat(true)} aria-label={c("open")} className={ICON_BTN}>
              <MessagesSquare size={20} strokeWidth={1.5} aria-hidden />
            </button>
            <CartButton onOpen={() => setCart(true)} />
            <NotifyButton onOpen={() => setNotes(true)} />
            <ProfileButton onOpen={() => setSettings(true)} />
          </span>
          {/* Clear refracting glass; the open tab is an ink pill with white text (user decision 2026-12-01) */}
          <nav aria-label={t("sections")} className="hidden lg:block">
            <ul className="glass relative flex w-max gap-0.5 rounded-full p-1">
              <li aria-hidden className="contents">
                <PillMark active={tab} look="bg-ink shadow-lift" />
              </li>
              {TAB_IDS.map((id) => (
                <li key={id}>
                  <button
                    type="button"
                    aria-current={tab === id ? "page" : undefined}
                    onClick={() => setTab(id)}
                    className="relative h-10 cursor-pointer whitespace-nowrap rounded-full px-4 text-[14px] font-medium transition-[transform,background-color,color] hover:bg-white/60 active:scale-[0.97] aria-[current=page]:text-white aria-[current=page]:hover:bg-transparent"
                  >
                    {L.tab(id)}
                  </button>
                </li>
              ))}
            </ul>
          </nav>
          <span aria-hidden className="hidden w-56 lg:block" />
        </header>
        <ApiStatus />

        <div className="flex flex-col gap-4 lg:min-h-0 lg:flex-1 lg:flex-row">
          <div
            // The split moves per tab in one step (the canvas only resizes, never remounts). No flex-basis transition:
            // it resized the WebGL canvas and its post-processing buffers on every frame of the tween (the tab-switch jank)
            style={{ "--split": TABS[tab].split } as CSSProperties}
            className={`flex flex-col gap-4 lg:min-h-0 lg:shrink-0 lg:basis-(--split) ${
              tab === "overview" || tab === "inventory" ? "" : "max-lg:hidden" // phone: Home and the fridge studio keep the 3D card
            }`}
          >
            <StudioCard />
          </div>
          {/* -my-4 cancels masked-edges' py-4, so the cards still line up with the studio card while the fades sit
              in the gutter above and the page padding below */}
          <div ref={panel} className="min-w-0 lg:-my-4 lg:min-h-0 lg:flex-1 lg:overflow-y-auto lg:masked-edges">
            <TabContent />
          </div>
        </div>
      </div>
      <BottomBar />
      <KitchenAssistant open={chat} onOpenChange={setChat} />
      <SettingsSheet open={settings} onClose={() => setSettings(false)} />
      <NotificationsSheet open={notes} onClose={() => setNotes(false)} />
      <ShoppingSheet open={cart} onClose={() => setCart(false)} />
      <KitchenSync />
    </div>
  );
}
