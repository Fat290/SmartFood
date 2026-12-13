"use client";

import { Bone } from "@/components/ui/Skeleton";
import { useShared } from "@/components/ui/Who";
import { useRef, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Camera } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import { inventoryEntryHistoryOptions, visionCreateScanMutation, visionGetScanOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import type { ScanItemRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { useLabels } from "@/lib/i18n";
import { FRESHNESS, useFoodStore, type FoodItem, type Freshness } from "@/store/useFoodStore";

const DOT: Record<Freshness, string> = { Fresh: "bg-fresh", "Semi-Fresh": "bg-semi", Rotten: "bg-rotten" };
const WAITING = ["pending", "processing"];

/** The most confident detection of this item: the same catalogue food ("Cà chua" is Tomato), or a name that holds the
 * other's whole words. Never another food's box: its state would be suggested for this one. */
function pick(items: ScanItemRead[], item: FoodItem): ScanItemRead | undefined {
  const words = (name: string) => ` ${name.trim().toLowerCase()} `;
  const n = words(item.name);
  return items
    .filter((i) => (item.foodItemId && i.food_item_id === item.foodItemId) || words(i.name).includes(n) || n.includes(words(i.name)))
    .sort((a, b) => b.detection_confidence - a.detection_confidence)[0];
}

/**
 * UC8 under an inventory row: the item's state history, and checking it again. A new photo only suggests a state;
 * the user taps the state they agree with (human-in-the-loop), and that is what is saved, marked as a re-check.
 */
export function EntryCheck({ item }: { item: FoodItem }) {
  const { shared } = useShared();
  const u = useTranslations("scanner");
  const t = useTranslations("entryCheck");
  const L = useLabels();
  const format = useFormatter();
  const setFreshness = useFoodStore((s) => s.setFreshness);
  const history = useQuery(inventoryEntryHistoryOptions({ path: { entry_id: item.id } }));
  const file = useRef<HTMLInputElement>(null);
  const [scanId, setScanId] = useState<string | null>(null);
  const upload = useMutation({ ...visionCreateScanMutation(), onSuccess: (s) => setScanId(s.id) });
  const scan = useQuery({
    ...visionGetScanOptions({ path: { scan_id: scanId ?? "" } }),
    enabled: scanId !== null,
    refetchInterval: (q) => (q.state.data && !WAITING.includes(q.state.data.status) ? false : 1000),
  });
  const save = useMutation({
    mutationFn: (state: Freshness) => setFreshness(item.id, state, true),
    onSuccess: () => {
      setScanId(null);
      void history.refetch();
    },
  });

  const analysing = upload.isPending || (scanId !== null && (!scan.data || WAITING.includes(scan.data.status)));
  const found = scan.data?.status === "done" ? pick(scan.data.items, item) : undefined;
  const suggested = found?.freshness ?? null;
  const problem = upload.error
    ? errorText(upload.error)
    : scan.data?.status === "failed"
      ? (scan.data.error_message ?? t("unreadable"))
      : scan.data?.status === "done" && !found
        ? t(scan.data.items.length ? "notThisFood" : "nothingFound", { name: item.name })
        : save.error
          ? errorText(save.error)
          : null;

  return (
    <div className="flex basis-full flex-col gap-3 rounded-xl bg-white/70 p-3">
      <section aria-label={t("historyOf", { name: item.name })}>
        <h4 className="pb-1.5 text-[12px] font-medium leading-4 text-body">{t("history")}</h4>
        {history.data?.length ? (
          <ol className="flex flex-col gap-1.5 border-l border-ink/10 pl-3">
            {history.data.map((e, i) => (
              <li key={i} className="relative text-[12px] leading-4">
                <span
                  aria-hidden
                  className={`absolute -left-[17px] top-1 size-2 rounded-full ring-2 ring-white ${e.freshness_state ? DOT[e.freshness_state] : e.kind === "discarded" ? "bg-rotten" : "bg-ink/40"}`}
                />
                <span className="font-medium">
                  {e.freshness_state ? L.state(e.freshness_state) : t(e.kind === "used" ? "usedSome" : "threwSome", { amount: `${e.quantity ?? ""} ${e.unit ? u(`unit.${e.unit}`) : ""}`.trim() })}
                </span>
                <span className="text-body">
                  {" "}
                  {e.source ? `· ${t(`source.${e.source}`)} ` : ""}
                  {shared && e.by ? `· ${e.by} ` : ""}· {format.dateTime(new Date(e.recorded_at), { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" })}
                </span>
              </li>
            ))}
          </ol>
        ) : (
          history.isPending ? <Bone className="h-3 w-1/2" /> : <p className="text-[12px] leading-4 text-body">{t("never")}</p>
        )}
      </section>

      <section aria-label={t("recheckOf", { name: item.name })} className="flex flex-col gap-2">
        <div className="flex items-center justify-between gap-2">
          <h4 className="text-[12px] font-medium leading-4 text-body">{t("recheck")}</h4>
          <button
            type="button"
            disabled={analysing}
            onClick={() => file.current?.click()}
            className="flex h-9 cursor-pointer items-center gap-1.5 rounded-full bg-pill px-3 text-[12px] font-medium transition-[transform,background-color] hover:bg-ink/10 active:scale-[0.97] disabled:cursor-wait disabled:opacity-60"
          >
            <Camera size={16} strokeWidth={1.5} aria-hidden />
            {analysing ? t("analysing") : t("newPhoto")}
          </button>
          <input
            ref={file}
            type="file"
            accept="image/*"
            capture="environment"
            hidden
            onChange={(e) => {
              const f = e.target.files?.[0];
              e.target.value = "";
              if (f) upload.mutate({ body: { file: f } });
            }}
          />
        </div>
        {found ? (
          <p role="status" className="text-[12px] leading-4">
            {t.rich("suggestion", {
              state: suggested ? L.state(suggested) : t("unclear"),
              name: found.name,
              b: (chunks) => <span className="font-medium">{chunks}</span>,
              muted: (chunks) => <span className="text-body">{chunks}</span>,
            })}
          </p>
        ) : null}
        <div role="group" aria-label={t("stateNow")} className="grid grid-cols-3 gap-1">
          {FRESHNESS.map((s) => (
            <button
              key={s}
              type="button"
              disabled={save.isPending || analysing}
              onClick={() => save.mutate(s)}
              className={`flex h-10 cursor-pointer items-center justify-center gap-1.5 rounded-lg border text-[12px] font-medium transition-[transform,background-color] active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50 ${
                suggested === s ? "border-ink bg-white" : "border-ink/8 bg-tile hover:bg-pill"
              }`}
            >
              <span aria-hidden className={`size-2 rounded-full ${DOT[s]}`} />
              {L.state(s)}
            </button>
          ))}
        </div>
        {suggested === "Rotten" ? <p className="text-[12px] font-medium leading-4 text-rotten-ink">{L.advice("Rotten")}</p> : null}
        {problem ? (
          <p role="alert" className="text-[12px] leading-4 text-rotten-ink">
            {problem}
          </p>
        ) : null}
      </section>
    </div>
  );
}
