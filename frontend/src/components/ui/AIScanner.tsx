"use client";

import { useEffect, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Camera, Check, Image as ImageIcon, Plus, Trash2, Upload } from "lucide-react";
import { useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { foodIcon, FRESH_DOT } from "@/components/ui/FridgeInventory";
import { ScanParticles, type ParticleBox } from "@/components/ui/ScanParticles";
import {
  storageListLocationsOptions,
  visionConfirmScanMutation,
  visionCreateScanMutation,
  visionGetScanOptions,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { ScanItemRead } from "@/lib/api/generated/types.gen";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";
import { CATEGORIES, FRESHNESS, LOCATIONS, type FoodLocation, type Freshness } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";
import { errorText } from "@/lib/auth";
import { preparePhoto } from "@/lib/image";

type Box = { x: number; y: number; w: number; h: number; tag: "above" | "below" }; // percent of the photo
/** A row on the review list: an AI detection (assessmentId) or an item the user added by hand. */
type Row = {
  id: string;
  assessmentId?: string;
  foodItemId?: string | null;
  name: string;
  category: string;
  freshness: Freshness | null; // null: not judged from the photo (packaged, dry goods)
  bestBefore: string; // "" lets the backend use the catalogue shelf life
  confidence?: number;
  box?: Box;
  confirmed: boolean;
};

const SAMPLE_PHOTO = "/demo/scan-sample.jpg";
const BOX_STROKE: Record<Freshness, string> = { Fresh: "border-fresh", "Semi-Fresh": "border-semi", Rotten: "border-rotten" };
const WAITING = ["pending", "processing"];

const fromItem = (i: ScanItemRead): Row => ({
  id: i.assessment_id,
  assessmentId: i.assessment_id,
  foodItemId: i.food_item_id,
  name: i.name,
  category: i.category ?? "Other",
  freshness: i.freshness ?? null,
  bestBefore: "",
  confidence: Math.min(i.detection_confidence, i.freshness_confidence ?? i.detection_confidence),
  box: { x: i.box.x * 100, y: i.box.y * 100, w: i.box.width * 100, h: i.box.height * 100, tag: i.box.y > 0.08 ? "above" : "below" },
  // Rule 1 human-in-the-loop: the backend decides which detections the user must confirm
  confirmed: !i.needs_confirmation,
});

// Stable references: `boxes` is a useGSAP dependency of ScanParticles, and a fresh [] on every render (upload done,
// each status poll) would tear the particle cloud down and rebuild it from scratch
const NO_BOXES: ParticleBox[] = [];
const noop = () => {};

/** 02_AI_Scanner: upload, the backend analyses in the background (polled), the user reviews and confirms. */
export function AIScanner() {
  const t = useTranslations("scanner");
  const L = useLabels();
  const root = useRef<HTMLDivElement>(null);
  const queryClient = useQueryClient();
  const setTab = useSceneStore((s) => s.setTab);
  const [photo, setPhoto] = useState<{ url: string; sample: boolean; scan: number } | null>(null);
  const [scanId, setScanId] = useState<string | null>(null);
  // The review list is the scan's detections plus the user's edits, removals and hand-added rows
  const [edits, setEdits] = useState<Record<string, Partial<Row>>>({});
  const [removed, setRemoved] = useState<string[]>([]);
  const [manual, setManual] = useState<Row[]>([]);
  const [zone, setZone] = useState<FoodLocation>("Fridge");
  const [saved, setSaved] = useState<number | null>(null);

  const upload = useMutation({ ...visionCreateScanMutation(), onSuccess: (scan) => setScanId(scan.id) });
  const scan = useQuery({
    ...visionGetScanOptions({ path: { scan_id: scanId ?? "" } }),
    enabled: scanId !== null,
    refetchInterval: (q) => (q.state.data && !WAITING.includes(q.state.data.status) ? false : 1000),
  });
  const storage = useQuery(storageListLocationsOptions());
  const confirm = useMutation({
    ...visionConfirmScanMutation(),
    onSuccess: (res) => {
      queryClient.invalidateQueries();
      setSaved(res.entries.length);
      reset(null);
    },
  });

  const status = upload.isPending ? "uploading" : (scan.data?.status ?? (scanId ? "pending" : null));
  const analysing = status === "uploading" || (status !== null && WAITING.includes(status));
  const [pickError, setPickError] = useState<string | null>(null); // a file refused before upload (lib/image.ts)
  const failed = pickError || upload.error || status === "failed";
  const rows: Row[] = [
    ...(scan.data?.status === "done" ? scan.data.items : [])
      .filter((i) => !removed.includes(i.assessment_id))
      .map((i) => ({ ...fromItem(i), ...edits[i.assessment_id] })),
    ...manual,
  ];

  useEffect(() => {
    if (!photo || photo.sample) return;
    const url = photo.url;
    return () => URL.revokeObjectURL(url);
  }, [photo]);

  useGSAP(
    () => {
      if (photo) gsap.fromTo(".scan-photo", { autoAlpha: 0, scale: 1.03 }, { autoAlpha: 1, scale: 1, duration: motionDuration(0.5), ease: "power3.out" });
    },
    { dependencies: [photo?.scan], scope: root },
  );

  // The analysis resolved: each box locks on with a small overshoot, its tag follows, then the review rows land
  useGSAP(
    () => {
      if (!photo || analysing) return;
      const tl = gsap.timeline({ defaults: { duration: motionDuration(0.35), ease: "power3.out" } });
      tl.fromTo(".scan-box", { autoAlpha: 0, scale: 1.25 }, { autoAlpha: 1, scale: 1, stagger: 0.08, ease: "back.out(2)" })
        .fromTo(".scan-tag", { autoAlpha: 0, y: 6 }, { autoAlpha: 1, y: 0, stagger: 0.08 }, "<0.1")
        .fromTo(".scan-row", { autoAlpha: 0, x: 12 }, { autoAlpha: 1, x: 0, stagger: 0.06 }, "<");
    },
    { dependencies: [photo?.scan, analysing], scope: root },
  );

  function reset(next: { url: string; sample: boolean } | null) {
    setScanId(null);
    setEdits({});
    setRemoved([]);
    setManual([]);
    upload.reset();
    setPhoto(next ? { ...next, scan: Date.now() } : null);
  }

  async function start(file: File, sample: boolean) {
    setSaved(null);
    setPickError(null);
    const ready = await preparePhoto(file);
    if (typeof ready === "string") {
      reset(null);
      setPickError(t(ready === "type" ? "photoType" : "photoSize"));
      return;
    }
    reset({ url: sample ? SAMPLE_PHOTO : URL.createObjectURL(ready), sample });
    upload.mutate({ body: { file: ready } });
  }

  async function startSample() {
    const blob = await (await fetch(SAMPLE_PHOTO)).blob();
    start(new File([blob], "sample.jpg", { type: blob.type || "image/jpeg" }), true);
  }

  const update = (id: string, patch: Partial<Row>) => {
    if (manual.some((r) => r.id === id)) setManual((rs) => rs.map((r) => (r.id === id ? { ...r, ...patch } : r)));
    else setEdits((e) => ({ ...e, [id]: { ...e[id], ...patch } }));
  };
  const remove = (id: string) => {
    if (manual.some((r) => r.id === id)) setManual((rs) => rs.filter((r) => r.id !== id));
    else setRemoved((ids) => [...ids, id]);
  };

  const keep = rows.filter((r) => r.freshness !== "Rotten"); // spoiled food is never stored (the backend refuses it too)
  const unnamed = rows.some((r) => !r.name.trim());
  const unconfirmed = rows.some((r) => !r.confirmed);
  const section = storage.data?.flatMap((l) => l.sections).find((s) => s.zone === zone);
  const blocked = unnamed || unconfirmed || !section || confirm.isPending;

  function save() {
    if (!scanId || !section) return;
    confirm.mutate({
      path: { scan_id: scanId },
      body: {
        items: keep.map((r) => ({
          assessment_id: r.assessmentId ?? null,
          name: r.name.trim(),
          food_item_id: r.foodItemId ?? null,
          storage_section_id: section.id,
          quantity: 1,
          // Catalogue foods take their own unit; the backend needs one for anything else
          unit: r.foodItemId ? null : "pcs",
          expiry_date: r.bestBefore || null,
          freshness: r.freshness,
          category: r.category,
        })),
      },
    });
  }

  const statusText = failed
    ? (pickError ?? scan.data?.error_message ?? (upload.error && "detail" in upload.error ? errorText(upload.error) : t("uploadFailed")))
    : saved !== null
      ? t("saved", { count: saved, zone: L.zone(zone) })
      : analysing
        ? t("reading")
        : photo
          ? t("nothing")
          : t("start");

  return (
    <div ref={root} className="grid gap-2 lg:grid-cols-[minmax(0,560fr)_minmax(0,454fr)]">
      {/* Left: camera / photo with the detection overlay */}
      <div className="flex flex-col gap-2">
        <div className="drawer-row relative aspect-4/3 overflow-hidden rounded-2xl bg-tile">
          {photo ? (
            <>
              {/* eslint-disable-next-line @next/next/no-img-element -- local blob or a fixed sample, nothing to optimise */}
              <img src={photo.url} alt={photo.sample ? t("sampleAlt") : t("yourPhoto")} className="scan-photo absolute inset-0 size-full object-cover" />
              {/* Particles stand in while the backend works; minDuration far beyond any analysis keeps them until the
                  result arrives, then the component unmounts and the boxes lock on */}
              {analysing ? <ScanParticles key={photo.scan} src={photo.url} boxes={NO_BOXES} minDuration={600} onDone={noop} /> : null}
              {analysing ? (
                <span role="status" className="absolute bottom-3 left-1/2 flex -translate-x-1/2 items-center gap-2 rounded-full bg-ink/80 px-3 py-1.5 text-[12px] leading-4 text-white">
                  <span aria-hidden className="size-1.5 rounded-full bg-fresh" />
                  {t("readingItems")}
                </span>
              ) : null}
              {rows.map((r) =>
                r.box ? (
                  <div key={r.id} className="absolute" style={{ left: `${r.box.x}%`, top: `${r.box.y}%`, width: `${r.box.w}%`, height: `${r.box.h}%` }}>
                    <div className={`scan-box absolute inset-0 rounded-md border-2 ${r.freshness ? BOX_STROKE[r.freshness] : "border-white"}`} />
                    <span
                      className={`scan-tag absolute flex items-center gap-1.5 whitespace-nowrap rounded-full bg-ink/85 py-1 pl-2 pr-2.5 text-[12px] leading-4 text-white ${
                        r.box.tag === "above" ? "bottom-full left-0 mb-1" : "left-0 top-full mt-1"
                      }`}
                    >
                      {r.freshness ? <span aria-hidden className={`size-1.5 rounded-full ${FRESH_DOT[r.freshness]}`} /> : null}
                      {r.name}
                      {r.freshness ? ` · ${L.state(r.freshness)}` : ""}
                    </span>
                  </div>
                ) : null,
              )}
              {photo.sample ? <span className="absolute right-2 top-2 rounded-full bg-white/85 px-2.5 py-1 text-[12px] font-medium">{t("sample")}</span> : null}
            </>
          ) : (
            <div className="flex size-full flex-col items-center justify-center gap-3 p-6 text-center">
              <span className="flex size-14 items-center justify-center rounded-2xl bg-tile">
                <Camera size={24} strokeWidth={1.5} aria-hidden />
              </span>
              <p className="max-w-64 text-[13px] leading-5 text-body">{t("empty")}</p>
            </div>
          )}
        </div>
        <div className="drawer-row grid grid-cols-2 gap-2">
          <label className="flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-xl border border-ink/8 bg-tile px-4 text-[14px] font-medium transition-[transform,background-color] hover:bg-pill active:scale-[0.97] has-focus-visible:outline-2 has-focus-visible:outline-ink">
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              capture="environment"
              className="sr-only"
              disabled={analysing}
              onChange={(e) => {
                const file = e.target.files?.[0];
                e.target.value = ""; // the same file can be picked again
                if (file) start(file, false);
              }}
            />
            <Upload size={16} strokeWidth={1.5} aria-hidden />
            {photo && !photo.sample ? (
              t("retake")
            ) : (
              <>
                {/* capture="environment": a phone opens the rear camera straight away */}
                <span className="lg:hidden">{t("take")}</span>
                <span className="max-lg:hidden">{t("takeOrUpload")}</span>
              </>
            )}
          </label>
          <button
            type="button"
            disabled={analysing}
            onClick={startSample}
            className="flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-xl border border-ink/8 bg-tile px-4 text-[14px] font-medium transition-[transform,background-color] hover:bg-pill active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50"
          >
            <ImageIcon size={16} strokeWidth={1.5} aria-hidden />
            {t("trySample")}
          </button>
        </div>
        {/* Privacy notice (decided 2026-11-19): what leaves the device, and that nothing is stored without a confirm */}
        <p className="drawer-row px-2 text-[12px] leading-4 text-body">
          {t("privacy")}
        </p>
      </div>

      {/* Right: review list */}
      <div className="flex min-h-0 flex-col gap-1">
        <div className="drawer-row flex items-center justify-between gap-2 px-2 pb-1 text-[12px] leading-4">
          <span className="font-medium text-body">{rows.length ? t("review", { count: rows.length }) : t("items")}</span>
          {rows.length ? (
            <label className="flex items-center gap-1.5 text-body">
              {t("storeIn")}
              <select value={zone} onChange={(e) => setZone(e.target.value as FoodLocation)} className="field min-h-8! w-24 rounded-lg text-[12px]">
                {LOCATIONS.map((l) => (
                  <option key={l} value={l}>
                    {L.zone(l)}
                  </option>
                ))}
              </select>
            </label>
          ) : null}
        </div>
        {rows.length === 0 ? (
          <p className={`drawer-row rounded-2xl bg-tile p-4 text-[13px] leading-5 ${failed ? "text-rotten-ink" : "text-body"}`} role="status">
            {statusText}
            {saved !== null ? (
              <button type="button" onClick={() => setTab("inventory")} className="ml-2 cursor-pointer underline underline-offset-4">
                {t("openFridge")}
              </button>
            ) : null}
          </p>
        ) : null}
        <ul className="flex flex-col gap-1">
          {rows.map((r) => {
            const Icon = foodIcon(r);
            const mustConfirm = r.assessmentId !== undefined && !r.confirmed;
            return (
              <li key={r.id} className={`scan-row drawer-row flex flex-col gap-2 rounded-2xl bg-tile p-2 ${mustConfirm ? "ring-1 ring-semi" : ""}`}>
                <div className="flex items-center gap-2">
                  <label className="flex h-9 min-w-0 flex-1 items-center gap-2 rounded-lg bg-ink/4 px-2 focus-within:bg-pill focus-within:ring-1 focus-within:ring-ink/10">
                    <Icon size={16} strokeWidth={1.5} aria-hidden className="shrink-0 text-body" />
                    <input
                      value={r.name}
                      onChange={(e) => update(r.id, { name: e.target.value, foodItemId: null })}
                      aria-label={t("foodName")}
                      placeholder={t("name")}
                      maxLength={100}
                      className="min-w-0 flex-1 bg-transparent text-[15px] font-medium outline-none placeholder:font-normal placeholder:text-muted"
                    />
                  </label>
                  {r.freshness === "Fresh" || r.freshness === null ? (
                    <input
                      type="date"
                      value={r.bestBefore}
                      onChange={(e) => update(r.id, { bestBefore: e.target.value })}
                      aria-label={t("bestBeforeFor", { name: r.name || t("thisItem") })}
                      className="h-9 w-36 shrink-0 rounded-lg bg-ink/4 px-2 text-[13px] outline-none focus:bg-white focus:ring-1 focus:ring-ink/10"
                    />
                  ) : (
                    // Food-safety rule: no date promise for Use soon, and Spoiled is discarded, not stored
                    <span className={`flex h-9 w-36 shrink-0 items-center rounded-lg px-2 text-[12px] ${r.freshness === "Rotten" ? "text-rotten-ink" : "text-semi-ink"}`}>
                      {L.advice(r.freshness)}
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-2 pl-1">
                  {r.assessmentId !== undefined ? (
                    <label className={`flex min-h-9 flex-1 cursor-pointer items-center gap-2 whitespace-nowrap text-[12px] font-medium ${r.confirmed ? "text-body" : "text-semi-ink"}`}>
                      <input type="checkbox" checked={r.confirmed} onChange={(e) => update(r.id, { confirmed: e.target.checked })} className="size-4 shrink-0 accent-ink" />
                      {r.confirmed ? t("confirmed") : t("confirm")}
                      {r.confidence !== undefined ? ` · ${Math.round(r.confidence * 100)}%` : ""}
                    </label>
                  ) : (
                    <span className="flex-1 text-[12px] text-muted">{t("byHand")}</span>
                  )}
                  <select aria-label={t("categoryOf", { name: r.name || t("thisItem") })} value={r.category} onChange={(e) => update(r.id, { category: e.target.value })} className="field min-h-9! w-28 rounded-lg text-[12px]">
                    {CATEGORIES.map((c) => (
                      <option key={c} value={c}>
                        {L.category(c)}
                      </option>
                    ))}
                  </select>
                  <select
                    aria-label={t("freshnessOf", { name: r.name || t("thisItem") })}
                    value={r.freshness ?? ""}
                    onChange={(e) => update(r.id, { freshness: (e.target.value || null) as Freshness | null })}
                    className="field min-h-9! w-28 rounded-lg text-[12px]"
                  >
                    {FRESHNESS.map((s) => (
                      <option key={s} value={s}>
                        {L.state(s)}
                      </option>
                    ))}
                    <option value="">{L.state("Unchecked")}</option>
                  </select>
                  <button
                    type="button"
                    aria-label={t("remove", { name: r.name || t("thisItem") })}
                    onClick={() => remove(r.id)}
                    className="flex size-9 shrink-0 cursor-pointer items-center justify-center rounded-lg text-muted transition-colors hover:bg-pill hover:text-rotten-ink"
                  >
                    <Trash2 size={15} strokeWidth={1.5} aria-hidden />
                  </button>
                </div>
              </li>
            );
          })}
        </ul>
        {photo && !analysing && scan.data?.status === "done" ? (
          <button
            type="button"
            onClick={() => setManual((rs) => [...rs, { id: Date.now().toString(36), name: "", category: "Other", freshness: null, bestBefore: "", confirmed: true }])}
            className="drawer-row flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-2xl border border-dashed border-ink/15 text-[13px] text-body transition-colors hover:bg-tile"
          >
            <Plus size={16} strokeWidth={1.5} aria-hidden />
            {t("addItem")}
          </button>
        ) : null}
        {confirm.error ? (
          <p role="alert" className="px-2 text-[12px] leading-4 text-rotten-ink">
            {"detail" in (confirm.error as object) ? errorText(confirm.error) : t("saveFailed")}
          </p>
        ) : null}
        <div className="min-h-2 flex-1" />
        {rows.length ? (
          <button
            type="button"
            disabled={blocked || keep.length === 0}
            onClick={save}
            className="drawer-row flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-2xl bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
          >
            <Check size={16} strokeWidth={1.5} aria-hidden />
            {confirm.isPending
              ? t("saving")
              : unconfirmed
                ? t("confirmFirst")
                : unnamed
                  ? t("nameFirst")
                  : t("save", { count: keep.length, zone: L.zone(zone) })}
          </button>
        ) : null}
      </div>
    </div>
  );
}
