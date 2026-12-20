"use client";

import { useEffect, useRef, useState, type ReactNode } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CalendarDays, Camera, Check, ChevronDown, Image as ImageIcon, Keyboard, Minus, Pencil, Plus, Trash2, Undo2, Upload } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import { useLabels } from "@/lib/i18n";
import { foodIcon } from "@/components/ui/FridgeInventory";
import { ScanParticles, type ParticleBox } from "@/components/ui/ScanParticles";
import {
  storageListLocationsOptions,
  visionConfirmScanMutation,
  visionCreateScanMutation,
  visionFindFoodNamesOptions,
  visionGetScanOptions,
  visionStoreByHandMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { BoxRead, ConfirmItem, ConfirmResponse, FoodSuggestionRead, ScanItemRead, ZoneAdviceRead } from "@/lib/api/generated/types.gen";
import { gsap, motionDuration, POP, popIn, useGSAP } from "@/lib/motion";
import { CATEGORIES, LOCATIONS, type FoodLocation } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";
import { errorText } from "@/lib/auth";
import { toast } from "@/lib/toast";
import { preparePhoto } from "@/lib/image";

/** A row on the review list: an AI detection (assessmentId) or an item the user added by hand. The shopping scan judges
 * no freshness (user decision 2026-12-15): that is the freshness tab's job, so a row has no state. */
type Row = {
  id: string;
  assessmentId?: string;
  foodItemId?: string | null;
  name: string;
  category: string;
  bestBefore: string; // "" lets the backend use the catalogue shelf life
  confidence?: number;
  confirmed: boolean;
  zone: FoodLocation;
  suggestedZone?: FoodLocation;
  storage: ZoneAdviceRead[]; // USDA FoodKeeper per zone, from the backend
  unit: NonNullable<ConfirmItem["unit"]>;
  dateTouched?: boolean; // the user picked a date: a zone change no longer replaces it
  mergedIds: string[]; // other detections of the same food shown as this row ("Apple x 10")
  quantity: number;
  boxes: BoxRead[]; // where each detection of this row is on the photo, drawn only while the row is picked
};

const SAMPLE_PHOTO = "/demo/scan-sample.jpg";
// FoodKeeper's date for a zone, "" when it has none (the backend then uses the catalogue default)
const zoneDate = (storage: ZoneAdviceRead[], zone: FoodLocation) => storage.find((z) => z.zone === zone)?.use_by ?? "";
const WAITING = ["pending", "processing"];

const fromItem = (i: ScanItemRead): Row => ({
  id: i.assessment_id,
  assessmentId: i.assessment_id,
  foodItemId: i.food_item_id,
  name: i.name.charAt(0).toUpperCase() + i.name.slice(1), // detector classes and some Gemini names come lowercase
  category: i.category ?? "Other",
  bestBefore: zoneDate(i.storage, i.suggested_zone),
  confidence: Math.min(i.detection_confidence, i.freshness_confidence ?? i.detection_confidence),
  zone: i.suggested_zone,
  suggestedZone: i.suggested_zone,
  storage: i.storage,
  // Rule 1 human-in-the-loop: the backend decides which detections the user must confirm
  confirmed: !i.needs_confirmation,
  mergedIds: [],
  quantity: 1,
  unit: i.default_unit ?? "pcs",
  boxes: [i.box],
});

// A row the user types in: added under a scan's result, or in typing mode without a photo
let typedRows = 0; // ids of typed rows: two added in the same millisecond must not share one
const blankRow = (): Row => ({ id: `typed-${++typedRows}`, name: "", category: "Other", bestBefore: "", confirmed: true, zone: "Fridge", storage: [], mergedIds: [], quantity: 1, unit: "pcs", boxes: [] });

const UNITS = ["pcs", "g", "kg", "ml", "l", "pack", "bunch", "bulb"] as const satisfies readonly Row["unit"][];
const LOW_CONFIDENCE = 0.6; // under this the card shows its one warning pill

/** Same food is one row with a count: a market photo gives 29 detections but about 6 foods. */
function groupItems(items: ScanItemRead[]): Row[] {
  const rows = new Map<string, Row>();
  for (const i of items) {
    const key = i.name.trim().toLowerCase();
    const row = rows.get(key);
    if (!row) {
      rows.set(key, fromItem(i));
      continue;
    }
    const next = fromItem(i);
    rows.set(key, {
      ...row,
      mergedIds: [...row.mergedIds, i.assessment_id],
      quantity: row.quantity + 1,
      boxes: [...row.boxes, i.box],
      confidence: Math.min(row.confidence ?? 1, next.confidence ?? 1),
      confirmed: row.confirmed && next.confirmed,
    });
  }
  return [...rows.values()];
}

/** Names offered while a typed row's name changes: catalogue foods, Vietnamese names and USDA FoodKeeper titles, from
 * the backend once the user stops typing for a moment. Chips under the row, so nothing floats over the list. */
function FoodSuggestions({ q, onPick }: { q: string; onPick: (food: FoodSuggestionRead) => void }) {
  const t = useTranslations("scanner");
  const [term, setTerm] = useState(q.trim());
  useEffect(() => {
    const id = setTimeout(() => setTerm(q.trim()), 250);
    return () => clearTimeout(id);
  }, [q]);
  const found = useQuery({ ...visionFindFoodNamesOptions({ query: { q: term } }), enabled: term.length >= 2 });
  if (term.length < 2 || !found.data?.length) return null;
  return (
    <ul aria-label={t("suggestions")} className="flex flex-wrap gap-1.5 border-t border-ink/6 pt-2">
      {found.data.map((f) => (
        <li key={f.name} className="min-w-0 max-w-full">
          <button
            type="button"
            onClick={() => onPick(f)}
            title={f.name}
            className="flex h-8 max-w-full cursor-pointer items-center rounded-full bg-white/80 px-3 text-[13px] ring-1 ring-ink/8 transition-colors hover:bg-pill"
          >
            <span className="truncate">{f.name}</span>
          </button>
        </li>
      ))}
    </ul>
  );
}

// Stable references: `boxes` is a useGSAP dependency of ScanParticles, and a fresh [] on every render (upload done,
// each status poll) would tear the particle cloud down and rebuild it from scratch
const NO_BOXES: ParticleBox[] = [];
const noop = () => {};

/** 02_AI_Scanner: upload, the backend analyses in the background (polled), the user reviews and confirms.
 * `aside` (the scan history) sits under the photo on desktop and after the review list on a phone. */
export function AIScanner({ aside }: { aside?: ReactNode }) {
  const t = useTranslations("scanner");
  const format = useFormatter();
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
  const [typing, setTyping] = useState(false); // typing items in without a photo (user decision 2026-12-19)
  const [naming, setNaming] = useState<string | null>(null); // the typed row whose name suggestions show
  const [saved, setSaved] = useState<number | null>(null);
  const [undo, setUndo] = useState<string[] | null>(null); // the rows the last Confirm all ticked

  const upload = useMutation({ ...visionCreateScanMutation(), onSuccess: (scan) => setScanId(scan.id) });
  const scan = useQuery({
    ...visionGetScanOptions({ path: { scan_id: scanId ?? "" } }),
    enabled: scanId !== null,
    refetchInterval: (q) => (q.state.data && !WAITING.includes(q.state.data.status) ? false : 1000),
  });
  const storage = useQuery(storageListLocationsOptions());
  const found = scan.data?.status === "done" ? scan.data.items.length : null;
  // The AI finished: a note, useful when you are on another tab while it works
  useEffect(() => {
    if (scanId && found !== null) toast({ tone: "info", key: "toast.scanReady", values: { count: found } });
  }, [scanId, found]);
  const stored = (res: ConfirmResponse) => {
    queryClient.invalidateQueries();
    setSaved(res.entries.length);
    reset(null);
  };
  const confirm = useMutation({ ...visionConfirmScanMutation(), onSuccess: stored });
  const byHand = useMutation({ ...visionStoreByHandMutation(), onSuccess: stored });
  const saving = confirm.isPending || byHand.isPending;

  const status = upload.isPending ? "uploading" : (scan.data?.status ?? (scanId ? "pending" : null));
  const analysing = status === "uploading" || (status !== null && WAITING.includes(status));
  const [pickError, setPickError] = useState<string | null>(null); // a file refused before upload (lib/image.ts)
  const failed = pickError || upload.error || status === "failed";
  const rows: Row[] = [
    ...groupItems(scan.data?.status === "done" ? scan.data.items : [])
      .filter((r) => !removed.includes(r.id))
      .map((r) => ({ ...r, ...edits[r.id] })),
    ...manual,
  ];
  const [picked, setPicked] = useState<string | null>(null); // the row whose boxes are drawn on the photo
  const pickedBoxes = rows.find((r) => r.id === picked)?.boxes ?? [];
  // "Confirm all" ticks what the user has looked over
  const easy = rows.filter((r) => r.assessmentId !== undefined && !r.confirmed);

  useEffect(() => {
    if (!photo || photo.sample) return;
    const url = photo.url;
    return () => URL.revokeObjectURL(url);
  }, [photo]);

  useGSAP(
    () => {
      if (photo) gsap.fromTo(".scan-photo", { autoAlpha: 0, scale: 1.06 }, { autoAlpha: 1, scale: 1, duration: motionDuration(0.6), ease: POP });
    },
    { dependencies: [photo?.scan], scope: root },
  );

  // While the backend works a light line sweeps down the photo, over and over (endless, so never under reduced motion)
  useGSAP(
    () => {
      if (analysing && motionDuration(1)) gsap.fromTo(".scan-sweep", { yPercent: -100 }, { yPercent: 100, duration: 1.8, ease: "power1.inOut", repeat: -1 });
    },
    { dependencies: [analysing, photo?.scan], scope: root },
  );

  // The analysis resolved: every box locks on one after another, holds, then clears (a row's boxes come back when it
  // is tapped); the review rows pop in from the right
  useGSAP(
    () => {
      if (!photo || analysing) return;
      gsap
        .timeline()
        .fromTo(".lock-box", { autoAlpha: 0, scale: 1.25 }, { autoAlpha: 1, scale: 1, duration: motionDuration(0.4), ease: POP, stagger: 0.08 })
        .to(".lock-box", { autoAlpha: 0, duration: motionDuration(0.4), delay: motionDuration(0.9) });
      popIn(".scan-row", { stagger: 0.06, delay: motionDuration(0.15) }, { x: 20, y: 0 });
    },
    { dependencies: [photo?.scan, analysing], scope: root },
  );
  // A tapped row: its boxes spring onto the photo
  useGSAP(() => void (picked && popIn(".pick-box", { stagger: 0.05 }, { scale: 1.2, y: 0 })), { dependencies: [picked], scope: root });

  function reset(next: { url: string; sample: boolean } | null) {
    setScanId(null);
    setPicked(null);
    setEdits({});
    setUndo(null);
    setRemoved([]);
    setManual([]);
    setTyping(false);
    setNaming(null);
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
    const typed = typing ? manual.filter((r) => r.name.trim()) : []; // rows typed before the photo stay, stored with the scan
    reset({ url: sample ? SAMPLE_PHOTO : URL.createObjectURL(ready), sample });
    setManual(typed);
    upload.mutate({ body: { file: ready } });
  }

  async function startSample() {
    const blob = await (await fetch(SAMPLE_PHOTO)).blob();
    start(new File([blob], "sample.jpg", { type: blob.type || "image/jpeg" }), true);
  }

  function startTyping() {
    setSaved(null);
    setPickError(null);
    const typed = manual.filter((r) => r.name.trim()); // what was typed stays (a failed scan, a second tap)
    reset(null);
    setTyping(true);
    setManual([...typed, blankRow()]);
  }

  // A picked name brings its catalogue food, unit and category when it has them, and FoodKeeper's zone and date
  const pick = (r: Row, f: FoodSuggestionRead) => {
    setNaming(null);
    update(r.id, {
      name: f.name,
      foodItemId: f.food_item_id,
      category: f.category ?? r.category,
      unit: f.default_unit ?? r.unit,
      storage: f.storage,
      zone: f.suggested_zone,
      suggestedZone: f.suggested_zone,
      bestBefore: zoneDate(f.storage, f.suggested_zone),
      dateTouched: false,
    });
  };

  const update = (id: string, patch: Partial<Row>) => {
    if ("confirmed" in patch) setUndo(null);
    if (manual.some((r) => r.id === id)) setManual((rs) => rs.map((r) => (r.id === id ? { ...r, ...patch } : r)));
    else setEdits((e) => ({ ...e, [id]: { ...e[id], ...patch } }));
  };
  const remove = (id: string) => {
    if (manual.some((r) => r.id === id)) setManual((rs) => rs.filter((r) => r.id !== id));
    else setRemoved((ids) => [...ids, id]);
  };

  const unnamed = rows.some((r) => !r.name.trim());
  const unconfirmed = rows.some((r) => !r.confirmed);
  const sections = storage.data?.flatMap((l) => l.sections) ?? [];
  const sectionOf = (z: FoodLocation) => sections.find((s) => s.zone === z);
  const noPlace = rows.some((r) => !sectionOf(r.zone));
  const blocked = unnamed || unconfirmed || noPlace || analysing || saving;

  function save() {
    if (noPlace) return;
    const items = rows.map(
      (r): ConfirmItem => ({
          assessment_id: r.assessmentId ?? null,
          merged_assessment_ids: r.mergedIds,
          name: r.name.trim(),
          food_item_id: r.foodItemId ?? null,
          storage_section_id: sectionOf(r.zone)!.id,
          quantity: r.quantity,
          unit: r.unit,
          expiry_date: r.bestBefore || null,
          freshness: null,
          category: r.category,
        }),
    );
    if (scanId) confirm.mutate({ path: { scan_id: scanId }, body: { items } });
    else if (typing) byHand.mutate({ body: { items } });
  }

  const statusText = failed
    ? (pickError ?? scan.data?.error_message ?? (upload.error && "detail" in upload.error ? errorText(upload.error) : t("uploadFailed")))
    : saved !== null
      ? t("saved", { count: saved })
      : analysing
        ? t("reading")
        : photo
          ? t("nothing")
          : t("start");

  return (
    // Desktop: fills the panel; the left column stays put, only the item list scrolls, the save button stays in view
    <div ref={root} className="grid grid-cols-[minmax(0,1fr)] gap-4 @2xl:min-h-0 @2xl:flex-1 @2xl:grid-cols-[minmax(0,460fr)_minmax(0,554fr)]">
      {/* Left: camera / photo, then the scan history */}
      <div className="flex flex-col gap-2 @2xl:-my-4 @2xl:min-h-0 @2xl:overflow-y-auto @2xl:overscroll-contain @2xl:masked-edges">
        <div className="drawer-row relative aspect-4/3 shrink-0 overflow-hidden rounded-2xl bg-tile">
          {photo ? (
            <>
              {/* eslint-disable-next-line @next/next/no-img-element -- local blob or a fixed sample, nothing to optimise */}
              <img src={photo.url} alt={photo.sample ? t("sampleAlt") : t("yourPhoto")} className="scan-photo absolute inset-0 size-full object-cover" />
              {/* Particles stand in while the backend works; minDuration far beyond any analysis keeps them until the
                  result arrives, then the component unmounts */}
              {analysing ? <ScanParticles key={photo.scan} src={photo.url} boxes={NO_BOXES} minDuration={600} onDone={noop} /> : null}
              {analysing ? (
                <span aria-hidden className="scan-sweep pointer-events-none absolute inset-0 bg-[linear-gradient(to_bottom,transparent_70%,rgb(255_255_255/0.35)_97%,white_100%)]" />
              ) : null}
              {analysing ? (
                <span role="status" className="absolute bottom-3 left-1/2 flex -translate-x-1/2 items-center gap-2 rounded-full bg-ink/80 px-3 py-1.5 text-[12px] leading-4 text-white">
                  <span aria-hidden className="size-1.5 animate-pulse rounded-full bg-fresh" />
                  {t("readingItems")}
                </span>
              ) : null}
              {!analysing
                ? rows.flatMap((r) => r.boxes).map((b, k) => (
                    <span
                      key={`lock-${k}`}
                      aria-hidden
                      className="lock-box pointer-events-none invisible absolute rounded-md border-2 border-white shadow-[0_0_0_2px_rgb(28_28_30/0.55)]"
                      style={{ left: `${b.x * 100}%`, top: `${b.y * 100}%`, width: `${b.width * 100}%`, height: `${b.height * 100}%` }}
                    />
                  ))
                : null}
              {!analysing
                ? pickedBoxes.map((b, k) => (
                    <span
                      key={`${picked}-${k}`}
                      aria-hidden
                      className="pick-box pointer-events-none absolute rounded-md border-2 border-white shadow-[0_0_0_2px_rgb(28_28_30/0.55)]"
                      style={{ left: `${b.x * 100}%`, top: `${b.y * 100}%`, width: `${b.width * 100}%`, height: `${b.height * 100}%` }}
                    />
                  ))
                : null}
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
        <div className="drawer-row grid shrink-0 grid-cols-[repeat(auto-fit,minmax(11rem,1fr))] gap-2">
          <label className="flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-xl border border-ink/8 bg-tile px-4 text-[14px] font-medium transition-[transform,background-color] hover:bg-pill active:scale-[0.97] has-focus-visible:outline-2 has-focus-visible:outline-ink">
            <input
              type="file"
              accept="image/jpeg,image/png,image/webp"
              className="sr-only"
              disabled={analysing}
              onChange={(e) => {
                const file = e.target.files?.[0];
                e.target.value = ""; // the same file can be picked again
                if (file) start(file, false);
              }}
            />
            <Upload size={16} strokeWidth={1.5} aria-hidden />
            {/* no capture attribute: a phone offers camera or photo library (user, 2026-12-15) */}
            {photo && !photo.sample ? t("retake") : t("takeOrUpload")}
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
          <button
            type="button"
            disabled={analysing}
            aria-pressed={typing}
            onClick={startTyping}
            className="flex min-h-11 cursor-pointer items-center justify-center gap-2 rounded-xl border border-ink/8 bg-tile px-4 text-[14px] font-medium transition-[transform,background-color] hover:bg-pill active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Keyboard size={16} strokeWidth={1.5} aria-hidden />
            {t("typeIn")}
          </button>
        </div>
        {aside ? <div className="mt-4 @max-2xl:hidden">{aside}</div> : null}
      </div>

      {/* Right: review list. Only the list scrolls on desktop; head and save button stay */}
      <div className="flex flex-col gap-2 @2xl:min-h-0">
        <div className="drawer-row flex min-h-8 flex-wrap items-center gap-2 px-2 text-[12px] font-medium leading-4 text-body">
          <span className="mr-auto">{rows.length ? t("review", { count: rows.length }) : t("items")}</span>
          {undo ? (
            // Undo the last Confirm all: exactly the rows it ticked go back to unconfirmed
            <button
              type="button"
              onClick={() => {
                setEdits((e) => ({ ...e, ...Object.fromEntries(undo.map((id) => [id, { ...e[id], confirmed: false }])) }));
                setUndo(null);
              }}
              className="flex min-h-8 shrink-0 cursor-pointer items-center gap-1.5 whitespace-nowrap rounded-full bg-ink/6 px-3 text-ink transition-colors hover:bg-pill"
            >
              <Undo2 size={14} strokeWidth={1.5} aria-hidden />
              {t("undoConfirm", { count: undo.length })}
            </button>
          ) : easy.length ? (
            <button
              type="button"
              onClick={() => {
                setEdits((e) => ({ ...e, ...Object.fromEntries(easy.map((r) => [r.id, { ...e[r.id], confirmed: true }])) }));
                setUndo(easy.map((r) => r.id));
              }}
              className="flex min-h-8 shrink-0 cursor-pointer items-center gap-1.5 whitespace-nowrap rounded-full bg-ink/6 px-3 text-ink transition-colors hover:bg-pill"
            >
              <Check size={14} strokeWidth={1.5} aria-hidden />
              {t("confirmAll", { count: easy.length })}
            </button>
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
        {rows.length ? (
          <ul className="flex flex-col gap-1.5 @2xl:min-h-0 @2xl:flex-1 @2xl:overflow-y-auto @2xl:overscroll-contain @2xl:masked-edges">
            {rows.map((r) => {
              const Icon = foodIcon(r);
              const name = r.name || t("thisItem");
              const review = r.assessmentId !== undefined && !r.confirmed && (r.confidence ?? 1) < LOW_CONFIDENCE;
              // One pill at most under the name: a low-confidence item asks for a second look
              const warning = review ? { dot: "bg-semi", ink: "text-semi-ink", text: t("aiReview", { value: Math.round((r.confidence ?? 0) * 100) }) } : null;
              const step = (by: number) => update(r.id, { quantity: Math.max(1, Math.min(999, r.quantity + by)) });
              const pillBox = "focus-ring relative flex h-9 shrink-0 items-center gap-1.5 rounded-full bg-white/80 pl-3 pr-8 ring-1 ring-ink/8";
              // Laid over its pill, clear (not opacity 0, which would hide the styled list too); the pill shows the value
              const pillSelect = "absolute inset-0 cursor-pointer appearance-none rounded-full border-0 bg-transparent p-0 text-transparent [&::picker-icon]:hidden";
              const chevron = <ChevronDown size={14} strokeWidth={1.5} aria-hidden className="pointer-events-none absolute right-3 text-body" />;
              return (
                <li
                  key={r.id}
                  onClick={() => setPicked(r.id)}
                  onFocusCapture={() => setPicked(r.id)}
                  className={`scan-row drawer-row flex flex-col gap-2 rounded-2xl p-2.5 ring-1 ring-inset ${
                    review ? "bg-tile ring-semi/40" : picked === r.id && r.boxes.length ? "bg-tile ring-ink/20" : "bg-tile ring-transparent"
                  }`}
                >
                  {/* Row 1: tick, thumbnail, name with its one pill; amount, unit and remove on the right */}
                  <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
                    {r.assessmentId !== undefined ? (
                      // Rule 1 human-in-the-loop: every detection is ticked by the user before it is stored
                      <label className="relative flex size-6 shrink-0 cursor-pointer items-center justify-center">
                        <input
                          type="checkbox"
                          checked={r.confirmed}
                          onChange={(e) => update(r.id, { confirmed: e.target.checked })}
                          aria-label={t("confirmItem", { name })}
                          // The look follows the state, not :checked: the row could be confirmed (its Review pill gone) while
                          // a browser kept painting the restyled box empty
                          className={`size-5 cursor-pointer appearance-none rounded-[6px] border transition-colors ${r.confirmed ? "border-ink bg-ink" : "border-ink/25 bg-white"}`}
                        />
                        {r.confirmed ? <Check size={14} strokeWidth={2.5} aria-hidden className="pointer-events-none absolute text-white" /> : null}
                      </label>
                    ) : null}
                    <span aria-hidden className="flex size-12 shrink-0 items-center justify-center rounded-[12px] bg-white/80 text-body">
                      <Icon size={20} strokeWidth={1.5} />
                    </span>
                    <div className="flex min-w-24 flex-1 flex-col items-start gap-1">
                      <label className="focus-ring flex min-w-0 max-w-full items-center gap-1.5 rounded-lg px-1 focus-within:bg-white/70">
                        <input
                          value={r.name}
                          onChange={(e) => {
                            update(r.id, { name: e.target.value, foodItemId: null });
                            if (r.assessmentId === undefined) setNaming(r.id);
                          }}
                          aria-label={t("foodName")}
                          placeholder={t("name")}
                          maxLength={100}
                          className="h-8 min-w-12 max-w-full bg-transparent text-[15px] font-medium leading-5 outline-none [field-sizing:content] placeholder:font-normal placeholder:text-muted"
                        />
                        <Pencil size={14} strokeWidth={1.5} aria-hidden className="shrink-0 text-muted" />
                      </label>
                      {warning ? (
                        <span className={`ml-1 flex h-6 items-center gap-1.5 whitespace-nowrap rounded-full bg-white/80 px-2 text-[12px] font-medium leading-4 ring-1 ring-ink/8 ${warning.ink}`}>
                          <span aria-hidden className={`size-2 rounded-full ${warning.dot}`} />
                          {warning.text}
                        </span>
                      ) : null}
                    </div>
                    <div className="ml-auto flex shrink-0 items-center gap-2">
                      <div className="flex h-9 items-center rounded-full bg-white/80 ring-1 ring-ink/8" role="group" aria-label={t("quantityOf", { name })}>
                        <button
                          type="button"
                          onClick={() => step(-1)}
                          disabled={r.quantity <= 1}
                          aria-label={t("less", { name })}
                          className="flex size-9 cursor-pointer items-center justify-center rounded-full text-ink transition-colors hover:bg-pill disabled:cursor-not-allowed disabled:text-muted"
                        >
                          <Minus size={14} strokeWidth={1.5} aria-hidden />
                        </button>
                        <span aria-live="polite" className="min-w-6 text-center text-[14px] tabular-nums">
                          {r.quantity}
                        </span>
                        <button
                          type="button"
                          onClick={() => step(1)}
                          disabled={r.quantity >= 999}
                          aria-label={t("more", { name })}
                          className="flex size-9 cursor-pointer items-center justify-center rounded-full text-ink transition-colors hover:bg-pill disabled:cursor-not-allowed disabled:text-muted"
                        >
                          <Plus size={14} strokeWidth={1.5} aria-hidden />
                        </button>
                      </div>
                      <label className={pillBox}>
                        <span className="text-[12px] font-medium">{t(`unit.${r.unit}`)}</span>
                        <select aria-label={t("unitOf", { name })} value={r.unit} onChange={(e) => update(r.id, { unit: e.target.value as Row["unit"] })} className={pillSelect}>
                          {UNITS.map((u) => (
                            <option key={u} value={u}>
                              {t(`unit.${u}`)}
                            </option>
                          ))}
                        </select>
                        {chevron}
                      </label>
                      <button
                        type="button"
                        aria-label={t("remove", { name })}
                        onClick={() => remove(r.id)}
                        className="flex size-9 shrink-0 cursor-pointer items-center justify-center rounded-full text-body transition-colors hover:bg-pill hover:text-rotten-ink"
                      >
                        <Trash2 size={18} strokeWidth={1.5} aria-hidden />
                      </button>
                    </div>
                  </div>

                  {/* Row 2: where it goes, category, and the best-before date USDA FoodKeeper suggests there */}
                  <div className="flex flex-wrap items-center gap-2 border-t border-ink/6 pt-2">
                    <label className={pillBox}>
                      <span className="text-[12px] font-medium">{L.zone(r.zone)}</span>
                      <select
                        aria-label={t("zoneOf", { name })}
                        value={r.zone}
                        // A new zone brings FoodKeeper's date for it, unless the user picked their own
                        onChange={(e) => {
                          const z = e.target.value as FoodLocation;
                          update(r.id, { zone: z, ...(r.dateTouched ? {} : { bestBefore: zoneDate(r.storage, z) }) });
                        }}
                        className={pillSelect}
                      >
                        {LOCATIONS.map((l) => (
                          <option key={l} value={l}>
                            {L.zone(l)}
                            {l === r.suggestedZone ? ` (${t("suggested")})` : ""}
                          </option>
                        ))}
                      </select>
                      {chevron}
                    </label>
                    <label className={pillBox}>
                      <span className="text-[12px] font-medium">{L.category(r.category)}</span>
                      <select aria-label={t("categoryOf", { name })} value={r.category} onChange={(e) => update(r.id, { category: e.target.value })} className={pillSelect}>
                        {CATEGORIES.map((c) => (
                          <option key={c} value={c}>
                            {L.category(c)}
                          </option>
                        ))}
                      </select>
                      {chevron}
                    </label>
                    {/* Best before: FoodKeeper's date for this zone until the user picks another */}
                    <label className={`${pillBox} pr-3!`}>
                        <CalendarDays size={14} strokeWidth={1.5} aria-hidden className="text-body" />
                        <span className="text-[12px] font-medium tabular-nums">
                          {r.bestBefore ? format.dateTime(new Date(`${r.bestBefore}T00:00`), { day: "2-digit", month: "2-digit" }) : t("noDate")}
                        </span>
                        <input
                          type="date"
                          value={r.bestBefore}
                          onChange={(e) => update(r.id, { bestBefore: e.target.value, dateTouched: true })}
                          onClick={(e) => e.currentTarget.showPicker?.()}
                          aria-label={t("bestBeforeOf", { name })}
                          className="absolute inset-0 cursor-pointer opacity-0"
                        />
                      </label>
                  </div>
                  {naming === r.id ? <FoodSuggestions q={r.name} onPick={(f) => pick(r, f)} /> : null}
                </li>
              );
            })}
          </ul>
        ) : null}
        {(photo && !analysing && scan.data?.status === "done") || typing ? (
          <button
            type="button"
            onClick={() => setManual((rs) => [...rs, blankRow()])}
            className="drawer-row flex min-h-10 shrink-0 cursor-pointer items-center justify-center gap-2 rounded-2xl border border-dashed border-ink/15 text-[13px] text-body transition-colors hover:bg-tile"
          >
            <Plus size={16} strokeWidth={1.5} aria-hidden />
            {t("addItem")}
          </button>
        ) : null}
        {rows.length ? (
          <button
            type="button"
            disabled={blocked}
            onClick={save}
            className="drawer-row flex min-h-11 shrink-0 cursor-pointer items-center justify-center gap-2 rounded-2xl bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
          >
            <Check size={16} strokeWidth={1.5} aria-hidden />
            {saving
              ? t("saving")
              : unconfirmed
                ? t("confirmFirst")
                : unnamed
                  ? t("nameFirst")
                  : t("save", { count: rows.length })}
          </button>
        ) : null}
        {aside ? <div className="mt-4 @2xl:hidden">{aside}</div> : null}
      </div>
    </div>
  );
}
