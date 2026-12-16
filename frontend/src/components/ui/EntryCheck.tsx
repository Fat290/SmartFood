"use client";

import { Bone } from "@/components/ui/Skeleton";
import { useShared } from "@/components/ui/Who";
import { useRef, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Camera } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import { foodKeyOf, useFoodName } from "@/components/ui/FreshnessCheck";
import { inventoryEntryHistoryOptions, visionCheckFreshnessMutation, visionListFreshnessFoodsOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { errorText } from "@/lib/auth";
import { useLabels } from "@/lib/i18n";
import { preparePhoto } from "@/lib/image";
import { FRESHNESS, useFoodStore, type FoodItem, type Freshness } from "@/store/useFoodStore";

const DOT: Record<Freshness, string> = { Fresh: "bg-fresh", "Semi-Fresh": "bg-semi", Rotten: "bg-rotten" };
/**
 * UC8 under an inventory row: the item's state history, and checking it again. A new photo goes to the freshness
 * model (the freshness tab's endpoint), which suggests a state only when it names this same food; the user taps the
 * state they agree with (human-in-the-loop), and that is what is saved, marked as a re-check. A food the model does not
 * know gets no photo.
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
  const foods = useQuery(visionListFreshnessFoodsOptions());
  const key = foodKeyOf(item);
  const judged = !!key && !!foods.data?.foods.includes(key);
  const name = useFoodName();
  const [pickError, setPickError] = useState<string | null>(null);
  const check = useMutation(visionCheckFreshnessMutation());
  const save = useMutation({
    mutationFn: (state: Freshness) => setFreshness(item.id, state, true),
    onSuccess: () => {
      check.reset();
      void history.refetch();
    },
  });

  const analysing = check.isPending;
  const same = check.data?.food === key; // another food in the photo: no suggestion (user decision 2026-12-16)
  const suggested = same ? (check.data?.freshness ?? null) : null;
  const problem = pickError ?? (check.error ? errorText(check.error) : save.error ? errorText(save.error) : null);

  async function start(f: File) {
    setPickError(null);
    const ready = await preparePhoto(f);
    if (typeof ready === "string") return setPickError(u(ready === "type" ? "photoType" : "photoSize"));
    check.mutate({ body: { file: ready } });
  }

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
          {judged ? (
            <>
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
                accept="image/jpeg,image/png,image/webp"
                hidden
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  e.target.value = "";
                  if (f) void start(f);
                }}
              />
            </>
          ) : null}
        </div>
        {check.data ? (
          <p role="status" className="text-[12px] leading-4">
            {!same
              ? check.data.food
                ? t("looksLike", { name: name(check.data.food) })
                : t("notKnown")
              : suggested
              ? t.rich("suggestion", {
                  state: L.state(suggested),
                  value: Math.round(check.data.confidence * 100),
                  b: (chunks) => <span className="font-medium">{chunks}</span>,
                  muted: (chunks) => <span className="text-body">{chunks}</span>,
                })
              : t("unsure", { value: Math.round(check.data.confidence * 100) })}
          </p>
        ) : foods.data && !judged ? (
          <p className="text-[12px] leading-4 text-body">{t("noModel", { name: item.name })}</p>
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
