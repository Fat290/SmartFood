"use client";

import { useShared, Who } from "@/components/ui/Who";
import { RowsSkeleton } from "@/components/ui/Skeleton";
import { createElement, useEffect, useId, useRef, useState, type ReactNode } from "react";
import { Plus, Search, SlidersHorizontal } from "lucide-react";
import { useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { leave, popIn, useGSAP, useListMotion } from "@/lib/motion";
import { foodIcon, useShelfLife } from "@/components/ui/FridgeInventory";
import { CardHead, StatusPill } from "@/components/ui/OverviewBento";
import { compartmentOf } from "@/components/fridge/compartments";
import { priorityOf } from "@/components/fridge/ExpiringPriority";
import { byUrgency, useFoodStore, type FoodItem, type ItemState } from "@/store/useFoodStore";
import { COMPARTMENTS, COMPARTMENT_IDS, useSceneStore, type Compartment } from "@/store/useSceneStore";

// The quick state filter under the search (v6): the states that ask for something, with their dot
const STATUS: [ItemState, string][] = [
  ["Semi-Fresh", "bg-semi"],
  ["Rotten", "bg-rotten"],
  ["Unchecked", "bg-muted"],
];

// "mine" (the foods I put in) only in a shared kitchen
const FILTERS = ["all", "expiring", "scanned", "packaged", "mine"] as const;
type Filter = (typeof FILTERS)[number];

// A choice in the Filters box: the chosen one is ink (it reads at a glance on the white box)
const CHIP =
  "h-9 cursor-pointer rounded-full bg-tile px-3.5 text-[13px] font-medium transition-[transform,background-color,color] active:scale-[0.97] hover:bg-pill aria-pressed:bg-ink aria-pressed:text-white";

const ACTION =
  "h-11 shrink-0 cursor-pointer rounded-full border px-3.5 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97] hover:bg-pill disabled:opacity-50";

function Row({ item, selected, onSelect, shared, children }: { item: FoodItem; selected: boolean; onSelect: () => void; shared: boolean; children?: ReactNode }) {
  const t = useTranslations("fridge");
  const u = useTranslations("scanner"); // unit names
  const L = useLabels();
  const shelfLife = useShelfLife();
  const life = shelfLife(item);
  const c = compartmentOf(item);
  const inner = c && item.section !== COMPARTMENTS[c].sections[0] ? item.section : null;
  const consumeFood = useFoodStore((s) => s.consumeFood);
  const discardFood = useFoodStore((s) => s.discardFood);
  const busy = useFoodStore((s) => s.busy);
  // Opened (here, or from a Home "Check" button): the row goes to the top of the list, its inspector under it
  // ("nearest" left it at the foot of the phone sheet, under the tab bar)
  const row = useRef<HTMLLIElement>(null);
  useEffect(() => {
    if (selected) row.current?.scrollIntoView({ block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
  }, [selected]);
  return (
    <li ref={row} data-flip={item.id} className={`food-row @container flex scroll-mt-8 flex-wrap items-center gap-2 rounded-2xl p-2 ${selected ? "bg-white shadow-pin" : "bg-tile"}`}>
      {/* The row opens the food in the Preservation Inspector. Sized by the row, not the screen: in the 440 px desktop
          panel the buttons squeezed the name to "R…" (2026-12-05), so below 42 rem the controls go on a line of their own (32 until
          2026-12-11: on a tablet they cut "check it before use" short) */}
      <button type="button" onClick={onSelect} aria-expanded={selected} className="flex min-h-11 min-w-0 flex-1 cursor-pointer @max-2xl:basis-full items-center gap-3 rounded-xl text-left">
        {/* An icon, not the scan photo: one photo holds several foods and no box is kept per entry, so every food
            of a scan would show the same picture */}
        <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-white">
          {createElement(foodIcon(item), { size: 18, strokeWidth: 1.5, "aria-hidden": true })}
        </span>
        <span className="min-w-0 flex-1">
          <span className="flex items-center gap-1.5">
            <span className="truncate text-[15px] font-medium leading-5">{item.name}</span>
            {shared && item.addedBy ? <Who name={item.addedBy} size={18} /> : null}
          </span>
          {/* Inside the fridge, the crisper or the door shelf, then its days left (the list groups by freezer / fridge /
              pantry, so the main shelf and the freezer need no name). Not on a phone: the row is narrow and the days
              left or the discard advice must stay whole */}
          <span className="flex items-center gap-1.5 truncate text-[13px] font-medium leading-4 tabular-nums">
            {inner ? <span className="text-body @max-sm:hidden">{L.section(inner)} ·</span> : null}
            {life.tone === "text-soon-ink" ? <span aria-hidden className="size-1.5 shrink-0 rounded-full bg-soon" /> : null}
            <span className={life.tone}>{life.text}</span>
          </span>
        </span>
        <span className="@max-sm:hidden">
          <StatusPill state={item.freshness} />
        </span>
        <span className="w-12 shrink-0 text-right text-[14px] leading-5 tabular-nums">
          {item.quantity ?? 1}
          <span className="ml-0.5 text-[12px] text-body">{u(`unit.${item.unit}`)}</span>
        </span>
      </button>
      {/* Spoiled food is only thrown away, as in the calendar (food-safety rule: never offer "use" for it) */}
      <span className="flex gap-1.5 @max-2xl:ml-auto">
        {item.freshness !== "Rotten" ? (
          <button type="button" disabled={busy} onClick={(e) => void leave(e.currentTarget.closest("li"), () => consumeFood(item.id)).catch(() => {})} className={`${ACTION} border-ink/8 bg-white`}>
            {t("useAll")}
          </button>
        ) : null}
        <button type="button" disabled={busy} onClick={(e) => void leave(e.currentTarget.closest("li"), () => discardFood(item.id)).catch(() => {})} className={`${ACTION} border-rotten/40 bg-white text-rotten-ink`}>
          {t("discard")}
        </button>
      </span>
      {selected && children ? <div className="basis-full">{children}</div> : null}
    </li>
  );
}

/** The fridge studio's food list: filters, the compartment of the 3D pins, chunked by section (Miller), most
 * urgent first, each row opening the food in the Preservation Inspector. */
export function InventoryList({
  items,
  loading,
  selectedId,
  onSelect,
  detail,
}: {
  items: FoodItem[];
  loading: boolean;
  selectedId: string | null;
  onSelect: (id: string) => void;
  /** The picked food's inspector, shown under its row */
  detail?: ReactNode;
}) {
  const t = useTranslations("fridge");
  const L = useLabels();
  const root = useRef<HTMLElement>(null);
  const [filter, setFilter] = useState<Filter>("all");
  const [query, setQuery] = useState("");
  const f = useTranslations("food");
  const compartment = useSceneStore((s) => s.compartment);
  const [status, setStatus] = useState<ItemState | null>(null);
  const setTab = useSceneStore((s) => s.setTab);

  const { shared, meId } = useShared();
  const filterBox = useId();
  const active = filter !== "all" ? 1 : 0; // shown on the Filters button (the zone is picked on the tiles above)
  const soon = new Set(priorityOf(items).map((i) => i.id));
  const shown = [...items]
    .filter((i) => !compartment || compartmentOf(i) === compartment)
    .filter((i) => !query.trim() || i.name.toLowerCase().includes(query.trim().toLowerCase()))
    .filter((i) => !status || i.freshness === status)
    .filter((i) =>
      filter === "all" || (filter === "mine" ? i.addedById === meId : filter === "expiring" ? soon.has(i.id) || i.freshness === "Rotten" : filter === "scanned" ? i.fromScan : i.category === "Dry Goods"),
    )
    .sort(byUrgency);
  // Grouped by where it is (freezer, fridge, then the pantry and anything else), not by the fridge's inner sections
  const groupOf = (i: FoodItem) => compartmentOf(i) ?? i.location;
  const groups = [...COMPARTMENT_IDS, ...new Set(shown.map(groupOf))]
    .filter((g, k, all) => all.indexOf(g) === k)
    .map((g) => ({ g, items: shown.filter((i) => groupOf(i) === g) }))
    .filter((x) => x.items.length);
  const label = (g: string) => (g in COMPARTMENTS ? L.compartment(g as Compartment) : L.zone(g as FoodItem["location"]));

  // A new filter or compartment (a pin, the bar or the chips): the rows pop in, 30 ms apart
  useGSAP(() => void popIn(".food-row", { stagger: 0.03 }), { dependencies: [filter, compartment, query, status], scope: root });
  // Used up, thrown away or added: the other rows slide to their new place
  const list = useRef<HTMLDivElement>(null);
  useListMotion(list, items.map((i) => i.id).join());

  return (
    <section ref={root} aria-label={t("list")} className="bento-card card flex flex-col gap-3 p-2">
      <div className="flex flex-col gap-3 px-3 pt-3">
        <CardHead title={t("list")} lead={t("listLead", { count: shown.length })}>
          {/* The card's primary action: the black pill (2026-11-22, no more pink mesh here) */}
          <button type="button" onClick={() => setTab("scanner")} className="flex h-11 shrink-0 cursor-pointer items-center gap-1.5 rounded-full bg-ink px-4 text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.97]">
            <Plus size={18} strokeWidth={1.5} aria-hidden />
            {t("scanMore")}
          </button>
        </CardHead>
        {/* Search, and beside it one Filters box (2026-11-27) holding where (all / freezer / fridge, the same choice as the
            bar under the 3D fridge) and what kind; a popover tethered to its button (.use-menu), light-dismissed */}
        <div className="flex items-center gap-2">
          <label className="focus-ring flex h-11 min-w-0 flex-1 items-center gap-2 rounded-full bg-tile px-4 text-body transition-colors focus-within:bg-pill">
            <Search size={16} strokeWidth={1.5} aria-hidden className="text-muted" />
            <input type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={f("search")} aria-label={f("search")} className="min-w-0 flex-1 bg-transparent text-[14px] text-ink outline-none placeholder:text-muted" />
          </label>
          <button
            type="button"
            popoverTarget={filterBox}
            aria-label={active ? t("filtersOn", { count: active }) : t("filters.button")}
            className={`flex h-11 shrink-0 cursor-pointer items-center gap-2 rounded-full px-4 text-[14px] font-medium transition-[transform,background-color] active:scale-[0.97] ${active ? "bg-ink text-white hover:bg-ink/85" : "bg-tile hover:bg-pill"}`}
          >
            <SlidersHorizontal size={16} strokeWidth={1.5} aria-hidden />
            <span className="@max-md:hidden">{t("filters.button")}</span>
            {active ? <span className="flex size-5 items-center justify-center rounded-full bg-lime text-[12px] text-ink tabular-nums">{active}</span> : null}
          </button>
          <div id={filterBox} popover="auto" className="use-menu w-[min(20rem,calc(100vw-2rem))] rounded-2xl border-0 bg-white p-3 shadow-[0_16px_40px_-12px_rgb(16_16_20/0.3)] ring-1 ring-ink/6">
            <div className="flex flex-col gap-3">
              <div role="group" aria-label={t("filter")} className="flex flex-col gap-1.5">
                <span className="px-1 text-[12px] font-medium leading-4 text-body">{t("filters.kind")}</span>
                <div className="flex flex-wrap gap-1.5">
                  {FILTERS.filter((k) => k !== "mine" || shared).map((k) => (
                    <button key={k} type="button" aria-pressed={filter === k} onClick={() => setFilter(k)} className={CHIP}>
                      {t(`filters.${k}`)}
                    </button>
                  ))}
                </div>
              </div>
              <div className="flex justify-between gap-2 border-t border-ink/6 pt-2.5">
                <button
                  type="button"
                  disabled={!active}
                  onClick={() => setFilter("all")}
                  className="h-9 cursor-pointer rounded-full px-3 text-[13px] font-medium text-body hover:bg-pill disabled:cursor-default disabled:opacity-40"
                >
                  {t("filters.reset")}
                </button>
                <button type="button" popoverTarget={filterBox} popoverTargetAction="hide" className="h-9 cursor-pointer rounded-full bg-ink px-4 text-[13px] font-medium text-white hover:bg-ink/85">
                  {t("filters.done")}
                </button>
              </div>
            </div>
          </div>
        </div>
        <div role="group" aria-label={t("status")} className="flex flex-wrap gap-1.5">
          <button type="button" aria-pressed={status === null} onClick={() => setStatus(null)} className={CHIP}>
            {t("zoneAll")}
          </button>
          {STATUS.map(([state, dot]) => (
            <button key={state} type="button" aria-pressed={status === state} onClick={() => setStatus(status === state ? null : state)} className={`${CHIP} flex items-center gap-1.5`}>
              <span aria-hidden className={`size-2 rounded-full ${dot}`} />
              {L.state(state)}
            </button>
          ))}
        </div>
      </div>
      {/* No scroll box of its own: the whole right column scrolls (a short inner box under the KPI cards felt stuck) */}
      <div ref={list} className="relative flex flex-col gap-3 px-1 pb-1">
        {groups.length ? (
          groups.map((g) => (
            <div key={g.g} className="flex flex-col gap-1">
              <p className="flex justify-between px-2 text-[12px] font-medium leading-4 text-body">
                <span>{label(g.g)}</span>
                <span className="tabular-nums">{g.items.length}</span>
              </p>
              <ul className="flex flex-col gap-1">
                {g.items.map((item) => (
                  <Row key={item.id} item={item} shared={shared} selected={item.id === selectedId} onSelect={() => onSelect(item.id)}>
                    {item.id === selectedId ? detail : null}
                  </Row>
                ))}
              </ul>
            </div>
          ))
        ) : loading ? (
          <RowsSkeleton rows={5} />
        ) : (
          <p className="rounded-2xl bg-tile px-4 py-6 text-center text-[13px] leading-5 text-body">{t("empty")}</p>
        )}
      </div>
    </section>
  );
}
