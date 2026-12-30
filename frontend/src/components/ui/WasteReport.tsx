"use client";

import { Who } from "@/components/ui/Who";
import { Bone, RowsSkeleton } from "@/components/ui/Skeleton";
import { useEffect, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ChevronLeft, ChevronRight, Download, X } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import { inventoryWasteReportOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { inventoryWasteReportCsv } from "@/lib/api/generated/sdk.gen";
import { useLabels } from "@/lib/i18n";
import { gsap, motionDuration, POP, popIn, useGSAP } from "@/lib/motion";
import { useSwipe } from "@/lib/useSwipe";
import { Count } from "@/components/ui/Count";

const monthKey = (d: Date) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}`;
const shift = (key: string, by: number) => {
  const [y, m] = key.split("-").map(Number);
  return monthKey(new Date(y, m - 1 + by, 1));
};
const firstOf = (key: string) => {
  const [y, m] = key.split("-").map(Number);
  return new Date(y, m - 1, 1);
};
const NAV = "flex size-10 cursor-pointer items-center justify-center rounded-full transition-[transform,background-color] hover:bg-pill active:scale-[0.94] disabled:cursor-not-allowed disabled:opacity-40";

/** Monthly waste report (GET /inventory/report) in a modal dialog, with the month's records as CSV. */
export function WasteReport({ open, onClose }: { open: boolean; onClose: () => void }) {
  const t = useTranslations("report");
  const L = useLabels();
  const format = useFormatter();
  const label = (key: string) => format.dateTime(firstOf(key), { month: "long", year: "numeric" });
  const dialog = useRef<HTMLDialogElement>(null);
  const [month, setMonth] = useState(() => monthKey(new Date()));
  const [csvError, setCsvError] = useState<string | null>(null);
  const report = useQuery({ ...inventoryWasteReportOptions({ query: { month } }), enabled: open, placeholderData: (prev) => prev });
  const r = report.data;
  const thisMonth = monthKey(new Date());
  const swipe = useSwipe((by) => by < 0 || month < thisMonth, (by) => setMonth((m) => shift(m, by)));

  useEffect(() => {
    const d = dialog.current;
    if (!d) return;
    if (open && !d.open) d.showModal();
    if (!open && d.open) d.close();
  }, [open]);

  const download = async () => {
    setCsvError(null);
    try {
      // The generated SDK: same auth and base URL as every other call; the body read as a file
      const { data } = await inventoryWasteReportCsv({ query: { month }, parseAs: "blob", throwOnError: true });
      const url = URL.createObjectURL(data as unknown as Blob);
      const a = Object.assign(document.createElement("a"), { href: url, download: `waste-${month}.csv` });
      a.click();
      URL.revokeObjectURL(url);
    } catch {
      setCsvError(t("csvFailed"));
    }
  };

  const total = r ? r.used + r.discarded : 0;
  // Opening: the card springs up; then the parts pop in one by one and the bars grow from zero, again for a new month
  useGSAP(
    () => void (open && gsap.fromTo(".report-card", { scale: 0.92, autoAlpha: 0 }, { scale: 1, autoAlpha: 1, duration: motionDuration(0.45), ease: POP })),
    { dependencies: [open], scope: dialog },
  );
  useGSAP(
    () => {
      if (!open || !total) return;
      popIn(".report-in", { stagger: 0.06, delay: motionDuration(0.1) });
      // fromTo to the bar's own size, killing the last run: a `from` started while one still runs (new data within the
      // second) takes the half-grown size as its end and leaves the bar stuck there
      const to = (_: number, el: HTMLElement) => el.dataset.size!;
      gsap.fromTo(".bar-x", { width: 0 }, { width: to, overwrite: true, duration: motionDuration(0.8), ease: POP, stagger: 0.04, delay: motionDuration(0.25) });
      gsap.fromTo(".bar-y", { height: 0 }, { height: to, overwrite: true, duration: motionDuration(0.8), ease: POP, stagger: 0.05, delay: motionDuration(0.3) });
    },
    { dependencies: [open, r], scope: dialog }, // r, not month: the old month stays on screen until the new one loads
  );
  const maxCat = Math.max(1, ...(r?.by_category ?? []).map((c) => c.used + c.discarded));
  const maxMember = Math.max(1, ...(r?.by_member ?? []).map((m) => m.used + m.discarded));
  const maxWeek = Math.max(1, ...(r?.weeks ?? []).map((w) => w.used + w.discarded));

  return (
    <dialog
      ref={dialog}
      aria-label={t("title")}
      onClose={onClose}
      onClick={(e) => e.target === e.currentTarget && onClose()}
      className="m-auto w-[min(36rem,calc(100%-2rem))] bg-transparent p-0 backdrop:bg-coal/25 dark:backdrop:bg-coal/50 backdrop:backdrop-blur-sm"
    >
      {open ? (
        <div className="report-card card flex max-h-[85dvh] flex-col gap-4 p-5">
          <div className="flex items-center gap-1">
            <h2 className="flex-1 text-[17px] font-medium leading-6">{t("title")}</h2>
            <button type="button" autoFocus onClick={onClose} aria-label={t("close")} className={NAV}>
              <X size={20} strokeWidth={1.5} aria-hidden />
            </button>
          </div>
          <div className="flex items-center gap-1 rounded-full bg-ink/6 p-1">
            <button type="button" onClick={() => setMonth((m) => shift(m, -1))} aria-label={t("prev")} className={NAV}>
              <ChevronLeft size={18} strokeWidth={1.5} aria-hidden />
            </button>
            <p aria-live="polite" className="flex-1 text-center text-[14px] font-medium">
              {label(month)}
            </p>
            <button type="button" disabled={month >= thisMonth} onClick={() => setMonth((m) => shift(m, 1))} aria-label={t("next")} className={NAV}>
              <ChevronRight size={18} strokeWidth={1.5} aria-hidden />
            </button>
          </div>

          {/* Header and month switch stay put; the report scrolls under a faded edge */}
          <div ref={swipe} className="-mx-5 -mb-5 -mt-4 flex min-h-0 flex-col gap-4 overflow-y-auto overscroll-contain px-5 masked-edges">
          {!r ? (
            report.isError ? (
              <p className="rounded-2xl bg-tile p-4 text-[13px] text-body">{t("failed")}</p>
            ) : (
              <span role="status" aria-label={t("loading")} className="skeleton-in flex flex-col gap-4">
                <span className="grid grid-cols-3 gap-1">
                  {[0, 1, 2].map((k) => (
                    <Bone key={k} i={k} className="h-18 rounded-2xl" />
                  ))}
                </span>
                <span className="flex h-40 items-end gap-2 rounded-2xl bg-tile p-4">
                  {[40, 70, 55, 90, 35, 65, 80].map((h, k) => (
                    <Bone key={k} i={k + 2} className="flex-1 rounded-md" style={{ height: `${h}%` }} />
                  ))}
                </span>
                <RowsSkeleton rows={2} from={6} />
              </span>
            )
          ) : total === 0 ? (
            <p className="rounded-2xl bg-tile p-4 text-[13px] leading-5 text-body">{t("empty", { month: label(month) })}</p>
          ) : (
            <>
              <dl className="grid grid-cols-3 gap-1">
                {(
                  [
                    [t("used"), r.used, "", ""],
                    [t("thrown"), r.discarded, "text-rotten-ink", ""],
                    [t("rate"), Math.round((r.waste_rate ?? 0) * 100), (r.waste_rate ?? 0) > 0.25 ? "text-rotten-ink" : "", "%"],
                  ] as const
                ).map(([k, v, tone, unit]) => (
                  <div key={k} className="report-in flex flex-col-reverse gap-1 rounded-2xl bg-tile p-3">
                    <dd className={`text-[30px] font-light leading-none tabular-nums ${tone}`}>
                      <Count value={v} />
                      {unit}
                    </dd>
                    <dt className="text-[12px] font-medium leading-4 text-body">{k}</dt>
                  </div>
                ))}
              </dl>
              <p className="-mt-2 px-1 text-[12px] leading-4 text-muted">{t("countNote")}</p>

              <section aria-label={t("byCategory")} className="report-in flex flex-col gap-2">
                <h3 className="px-1 text-[13px] font-medium">{t("byCategory")}</h3>
                <ul className="flex flex-col gap-2">
                  {r.by_category.map((c) => (
                    <li key={c.category} className="grid grid-cols-[7rem_1fr_auto] items-center gap-2 text-[12px]">
                      <span className="truncate">{L.category(c.category)}</span>
                      <span aria-hidden className="flex h-2 overflow-hidden rounded-full bg-ink/6">
                        <Bar axis="x" value={c.used} max={maxCat} className="bg-fresh" />
                        <Bar axis="x" value={c.discarded} max={maxCat} className="bg-rotten" />
                      </span>
                      <span className="tabular-nums text-body">
                        {t("usedN", { count: c.used })} · <span className={c.discarded ? "text-rotten-ink" : ""}>{t("thrownN", { count: c.discarded })}</span>
                      </span>
                    </li>
                  ))}
                </ul>
              </section>

              {r.by_member.length > 1 ? (
                // Shared kitchen: who recorded what this month. Counts only, never a score or a rank
                <section aria-label={t("byMember")} className="report-in flex flex-col gap-2">
                  <h3 className="px-1 text-[13px] font-medium">{t("byMember")}</h3>
                  <ul className="flex flex-col gap-2">
                    {r.by_member.map((m) => (
                      <li key={m.name} className="grid grid-cols-[7rem_1fr_auto] items-center gap-2 text-[12px]">
                        <span className="flex min-w-0 items-center gap-1.5">
                          <Who name={m.name} size={20} />
                          <span className="truncate">{m.name}</span>
                        </span>
                        <span aria-hidden className="flex h-2 overflow-hidden rounded-full bg-ink/6">
                          <Bar axis="x" value={m.used} max={maxMember} className="bg-fresh" />
                          <Bar axis="x" value={m.discarded} max={maxMember} className="bg-rotten" />
                        </span>
                        <span className="tabular-nums text-body">
                          {t("usedN", { count: m.used })} · <span className={m.discarded ? "text-rotten-ink" : ""}>{t("thrownN", { count: m.discarded })}</span>
                        </span>
                      </li>
                    ))}
                  </ul>
                </section>
              ) : null}

              {r.top_discarded.length ? (
                <section aria-label={t("top")} className="report-in flex flex-col gap-1.5">
                  <h3 className="px-1 text-[13px] font-medium">{t("top")}</h3>
                  <ol className="flex flex-col gap-1">
                    {r.top_discarded.map((f) => (
                      <li key={f.name} className="flex justify-between rounded-xl bg-tile px-3 py-2 text-[13px]">
                        <span>{f.name}</span>
                        <span className="tabular-nums text-rotten-ink">{f.times}×</span>
                      </li>
                    ))}
                  </ol>
                  <p className="px-1 text-[12px] leading-4 text-body">{t("topTip")}</p>
                </section>
              ) : null}

              <section aria-label={t("perWeek")} className="report-in flex flex-col gap-1.5">
                <h3 className="px-1 text-[13px] font-medium">{t("perWeek")}</h3>
                <div className="flex h-24 gap-2" role="img" aria-label={r.weeks.map((w) => t("weekAria", { week: w.week_start, used: w.used, thrown: w.discarded })).join("; ")}>
                  {r.weeks.map((w) => (
                    <div key={w.week_start} className="flex flex-1 flex-col items-center gap-1">
                      <div className="flex w-full max-w-8 flex-1 flex-col justify-end overflow-hidden rounded-md">
                        <Bar axis="y" value={w.discarded} max={maxWeek} className="bg-rotten" />
                        <Bar axis="y" value={w.used} max={maxWeek} className="bg-fresh" />
                      </div>
                      <span className="text-[12px] tabular-nums text-body">{format.dateTime(new Date(`${w.week_start}T12:00:00`), { day: "numeric", month: "short" })}</span>
                    </div>
                  ))}
                </div>
              </section>
            </>
          )}

          <button
            type="button"
            onClick={download}
            disabled={!total}
            className="flex h-11 cursor-pointer items-center justify-center gap-2 rounded-full bg-ink text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-40"
          >
            <Download size={18} strokeWidth={1.5} aria-hidden /> {t("csv")}
          </button>
          {csvError ? (
            <p role="alert" className="text-[12px] text-rotten-ink">
              {csvError}
            </p>
          ) : null}
          </div>
        </div>
      ) : null}
    </dialog>
  );
}

/** One part of a chart bar; `data-size` is what the opening tween grows it to */
function Bar({ axis, value, max, className }: { axis: "x" | "y"; value: number; max: number; className: string }) {
  const size = `${(value / max) * 100}%`;
  return <span className={`bar-${axis} ${className}`} data-size={size} style={axis === "x" ? { width: size } : { height: size }} />;
}
