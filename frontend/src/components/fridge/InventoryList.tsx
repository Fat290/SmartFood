"use client";

import { createElement, useRef, useState, type ReactNode } from "react";
import { Plus, Search } from "lucide-react";
import { useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { leave, popIn, useGSAP, useListMotion } from "@/lib/motion";
import { foodIcon, useShelfLife } from "@/components/ui/FridgeInventory";
import { CardHead, StatusPill } from "@/components/ui/OverviewBento";
import { PillMark } from "@/components/ui/PillMark";
import { compartmentOf } from "@/components/fridge/compartments";
import { priorityOf } from "@/components/fridge/ExpiringPriority";
import { byUrgency, useFoodStore, type FoodItem } from "@/store/useFoodStore";
import { COMPARTMENTS, COMPARTMENT_IDS, useSceneStore, type Compartment } from "@/store/useSceneStore";

const FILTERS = ["all", "expiring", "scanned", "packaged"] as const;
type Filter = (typeof FILTERS)[number];
const SEGMENT =
  "relative h-9 shrink-0 cursor-pointer rounded-full px-3.5 text-[13px] font-medium transition-[transform,background-color,color] active:scale-[0.97] hover:bg-white/60 aria-pressed:hover:bg-transparent";

const ACTION =
  "h-11 shrink-0 cursor-pointer rounded-full border px-3.5 text-[13px] font-medium transition-[transform,background-color] active:scale-[0.97] hover:bg-pill disabled:opacity-50";

function Row({ item, selected, onSelect }: { item: FoodItem; selected: boolean; onSelect: () => void }) {
  const t = useTranslations("fridge");
  const shelfLife = useShelfLife();
  const life = shelfLife(item);
  const consumeFood = useFoodStore((s) => s.consumeFood);
  const discardFood = useFoodStore((s) => s.discardFood);
  const busy = useFoodStore((s) => s.busy);
  return (
    <li data-flip={item.id} className={`food-row flex flex-wrap items-center gap-2 rounded-2xl p-2 ${selected ? "bg-white shadow-pin" : "bg-tile"}`}>
      {/* The row opens the food in the Preservation Inspector */}
      <button type="button" onClick={onSelect} aria-pressed={selected} className="flex min-h-11 min-w-0 flex-1 cursor-pointer items-center gap-3 rounded-xl text-left">
        {/* An icon, not the scan photo: one photo holds several foods and no box is kept per entry, so every food
            of a scan would show the same picture */}
        <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-white">
          {createElement(foodIcon(item), { size: 18, strokeWidth: 1.5, "aria-hidden": true })}
        </span>
        <span className="min-w-0 flex-1">
          <span className="block truncate text-[15px] font-medium leading-5">{item.name}</span>
          <span className={`flex items-center gap-1.5 truncate text-[13px] font-medium leading-4 tabular-nums ${life.tone}`}>
            {life.tone === "text-soon-ink" ? <span aria-hidden className="size-1.5 shrink-0 rounded-full bg-soon" /> : null}
            {life.text}
          </span>
        </span>
        <span className="max-sm:hidden">
          <StatusPill state={item.freshness} />
        </span>
        <span className="w-12 shrink-0 text-right text-[14px] leading-5 tabular-nums">
          {item.quantity ?? 1}
          <span className="ml-0.5 text-[12px] text-body">{item.unit}</span>
        </span>
      </button>
      {/* Spoiled food is only thrown away, as in the calendar (food-safety rule: never offer "use" for it) */}
      <span className="flex gap-1.5">
        {item.freshness !== "Rotten" ? (
          <button type="button" disabled={busy} onClick={(e) => void leave(e.currentTarget.closest("li"), () => consumeFood(item.id)).catch(() => {})} className={`${ACTION} border-ink/8 bg-white`}>
            {t("useAll")}
          </button>
        ) : null}
        <button type="button" disabled={busy} onClick={(e) => void leave(e.currentTarget.closest("li"), () => discardFood(item.id)).catch(() => {})} className={`${ACTION} border-rotten/40 bg-white text-rotten-ink`}>
          {t("discard")}
        </button>
      </span>
    </li>
  );
}

/** The fridge studio's food list: filters, the compartment of the 3D pins, chunked by section (Miller), most
 * urgent first, each row opening the food in the Preservation Inspector. */
export function InventoryList({ items, selectedId, onSelect, switcher }: { items: FoodItem[]; selectedId: string | null; onSelect: (id: string) => void; switcher: ReactNode }) {
  const t = useTranslations("fridge");
  const L = useLabels();
  const root = useRef<HTMLElement>(null);
  const [filter, setFilter] = useState<Filter>("all");
  const [pantry, setPantry] = useState(false);
  const [query, setQuery] = useState("");
  const f = useTranslations("food");
  const compartment = useSceneStore((s) => s.compartment);
  const selectCompartment = useSceneStore((s) => s.selectCompartment);
  const setTab = useSceneStore((s) => s.setTab);

  const soon = new Set(priorityOf(items).map((i) => i.id));
  const shown = [...items]
    .filter((i) => (compartment ? compartmentOf(i) === compartment : pantry ? i.location === "Pantry" : true))
    .filter((i) => !query.trim() || i.name.toLowerCase().includes(query.trim().toLowerCase()))
    .filter((i) => filter === "all" || (filter === "expiring" ? soon.has(i.id) || i.freshness === "Rotten" : filter === "scanned" ? i.fromScan : i.category === "Dry Goods"))
    .sort(byUrgency);
  const groups = [...new Set(shown.map((i) => i.section ?? ""))].map((section) => ({ section, items: shown.filter((i) => (i.section ?? "") === section) }));
  const place = (c: Compartment | "pantry" | null) => {
    setPantry(c === "pantry");
    selectCompartment(c === "pantry" ? null : c);
  };

  // A new filter or compartment (a pin, the bar or the chips): the rows pop in, 30 ms apart
  useGSAP(() => void popIn(".food-row", { stagger: 0.03 }), { dependencies: [filter, compartment, pantry, query], scope: root });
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
        <div className="flex flex-wrap items-center gap-2 [&>[role=group]]:mb-0">
          {switcher}
          <label className="flex h-11 min-w-48 flex-1 items-center gap-2 rounded-full bg-tile px-4 text-body transition-colors focus-within:bg-pill">
          <Search size={16} strokeWidth={1.5} aria-hidden className="text-muted" />
          <input type="search" value={query} onChange={(e) => setQuery(e.target.value)} placeholder={f("search")} aria-label={f("search")} className="min-w-0 flex-1 bg-transparent text-[14px] text-ink outline-none placeholder:text-muted" />
          </label>
        </div>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div role="group" aria-label={t("filter")} className="relative flex w-fit max-w-full gap-0.5 overflow-x-auto rounded-full bg-ink/6 p-1 scrollbar-none">
            <PillMark active={filter} />
            {FILTERS.map((f) => (
              <button key={f} type="button" aria-pressed={filter === f} onClick={() => setFilter(f)} className={SEGMENT}>
                {t(`filters.${f}`)}
              </button>
            ))}
          </div>
        </div>
        {/* Phone only: on desktop the viewport's compartment bar and pins choose the compartment */}
        <div role="group" aria-label={t("compartments")} className="flex gap-1.5 overflow-x-auto scrollbar-none lg:hidden">
          {[null, ...COMPARTMENT_IDS, "pantry" as const].map((c) => {
            const active = c === "pantry" ? pantry : c === null ? !compartment && !pantry : compartment === c;
            return (
              <button
                key={c ?? "all"}
                type="button"
                aria-pressed={active}
                onClick={() => place(c)}
                className="h-11 shrink-0 cursor-pointer rounded-full border border-ink/8 px-3.5 text-[13px] font-medium transition-[background-color,color] hover:bg-white aria-pressed:border-ink aria-pressed:bg-ink aria-pressed:text-white"
              >
                {c === null ? t("everywhere") : c === "pantry" ? L.zone("Pantry") : `${COMPARTMENTS[c].n} ${L.compartment(c)}`}
              </button>
            );
          })}
        </div>
      </div>
      {/* No scroll box of its own: the whole right column scrolls (a short inner box under the KPI cards felt stuck) */}
      <div ref={list} className="relative flex flex-col gap-3 px-1 pb-1">
        {groups.length ? (
          groups.map((g) => (
            <div key={g.section} className="flex flex-col gap-1">
              <p className="flex justify-between px-2 text-[12px] font-medium leading-4 text-body">
                <span>{L.section(g.section)}</span>
                <span className="tabular-nums">{g.items.length}</span>
              </p>
              <ul className="flex flex-col gap-1">
                {g.items.map((item) => (
                  <Row key={item.id} item={item} selected={item.id === selectedId} onSelect={() => onSelect(item.id)} />
                ))}
              </ul>
            </div>
          ))
        ) : (
          <p className="rounded-2xl bg-tile px-4 py-6 text-center text-[13px] leading-5 text-body">{t("empty")}</p>
        )}
      </div>
    </section>
  );
}
