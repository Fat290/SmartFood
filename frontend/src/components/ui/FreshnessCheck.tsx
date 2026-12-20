"use client";

import { useEffect, useRef, useState, type PointerEvent } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Apple, Beef, Camera, Upload } from "lucide-react";
import { useTranslations } from "next-intl";
import { Bone } from "@/components/ui/Skeleton";
import { PRIMARY } from "@/components/ui/HomePanel";
import { PillMark } from "@/components/ui/PillMark";
import { visionCheckFreshnessMutation, visionListFreshnessFoodsOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import type { FreshnessCheckRead, VisionListFreshnessFoodsData } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { useLabels } from "@/lib/i18n";
import { preparePhoto } from "@/lib/image";
import type { FoodItem, Freshness } from "@/store/useFoodStore";

/** The words that name each food the freshness model (backend manifest `types`) may know, in a kitchen item's name
 * (English and Vietnamese, whole words, an English plural too). */
const WORDS: Record<string, string[]> = {
  apple: ["apple", "táo"],
  banana: ["banana", "chuối"],
  "bell pepper": ["bell pepper", "ớt chuông", "capsicum"],
  "bitter gourd": ["bitter gourd", "bitter melon", "mướp đắng", "khổ qua"],
  carrot: ["carrot", "cà rốt"],
  cucumber: ["cucumber", "dưa chuột", "dưa leo"],
  grape: ["grape", "nho"],
  guava: ["guava", "ổi"],
  jujube: ["jujube", "táo tàu", "táo ta"],
  kaki: ["kaki", "persimmon", "hồng"],
  lime: ["lime", "chanh"],
  mango: ["mango", "xoài"],
  orange: ["orange", "cam"],
  papaya: ["papaya", "đu đủ"],
  peach: ["peach", "đào"],
  pear: ["pear", "lê"],
  pomegranate: ["pomegranate", "lựu"],
  potato: ["potato", "khoai tây"],
  strawberry: ["strawberry", "dâu tây"],
  tomato: ["tomato", "cà chua"],
  watermelon: ["watermelon", "dưa hấu"],
};

/** The model's key for a kitchen item, or null when it names none of the foods. The longest match wins, so "táo tàu"
 * is a jujube, not an apple. Meat is not matched: its re-check waits (user decision 2026-12-18). */
export function foodKeyOf(item: Pick<FoodItem, "name" | "category">): string | null {
  if (item.category === "Meat" || item.category === "Seafood") return null;
  const name = ` ${item.name.trim().toLowerCase()} `;
  const hit = (w: string) => [w, `${w}s`, `${w}es`].some((v) => name.includes(` ${v} `));
  let best: [string, number] | null = null;
  for (const [key, words] of Object.entries(WORDS)) {
    for (const w of words) if (hit(w) && (!best || w.length > best[1])) best = [key, w.length];
  }
  return best?.[0] ?? null;
}

/** A model key as the user reads it, in their language. */
export function useFoodName() {
  const t = useTranslations("freshness");
  return (key: string) => (t.has(`food.${key}`) ? t(`food.${key}`) : key);
}

const DOT: Record<Freshness, string> = { Fresh: "bg-fresh", "Semi-Fresh": "bg-semi", Rotten: "bg-rotten" };
const INK: Record<Freshness, string> = { Fresh: "text-fresh-ink", "Semi-Fresh": "text-semi-ink", Rotten: "text-rotten-ink" };
const TRACK = "well relative flex w-fit max-w-full gap-0.5 rounded-full bg-ink/6 p-1";
const SEGMENT =
  "relative flex h-9 shrink-0 cursor-pointer items-center gap-1.5 rounded-full px-3.5 text-[13px] font-medium transition-[transform,background-color] hover:bg-white/60 active:scale-[0.97] aria-pressed:hover:bg-transparent";

/** The model's verdict: the food it named, then hard-coded advice from the state (rule 4.1), "Unclear" under 0.7, and
 * both probabilities. A food it does not know (other) gets no state. */
export function FreshnessResult({ result }: { result: FreshnessCheckRead }) {
  const t = useTranslations("freshness");
  const L = useLabels();
  const name = useFoodName();
  const s = result.freshness;
  if (result.food === null)
    return (
      <div role="status" className="flex flex-col gap-1">
        <p className="text-[20px] leading-7">{t("other")}</p>
        <p className="text-[13px] leading-5 text-body">{t("otherDetail")}</p>
      </div>
    );
  return (
    <div role="status" className="flex flex-col gap-2">
      <p className="flex items-baseline gap-2 text-[15px] font-medium leading-5">
        {name(result.food)}
        <span className="text-[12px] font-normal tabular-nums text-body">{t("sure", { value: Math.round(result.food_confidence * 100) })}</span>
      </p>
      {result.food === "meat" ? <p className="-mt-1 text-[12px] leading-4 text-body">{t("meatSource")}</p> : null}
      <p className={`flex items-center gap-2 text-[20px] leading-7 ${s ? INK[s] : "text-body"}`}>
        <span aria-hidden className={`size-2.5 rounded-full ${s ? DOT[s] : "bg-ink/40"}`} />
        {s === null ? t("unclear") : s === "Fresh" ? L.state(s) : L.advice(s)}
      </p>
      <p className="text-[13px] leading-5">{s === null ? t("unsure", { value: Math.round(result.confidence * 100) }) : t(`detail.${s}`)}</p>
      <p className="pt-1 text-[12px] leading-4 text-body">{t("scores")}</p>
      <ul className="flex flex-col gap-1">
        {result.probabilities.map((p) => (
          <li key={p.state} className="grid grid-cols-[5rem_minmax(0,1fr)_3rem] items-center gap-2 text-[12px] leading-4">
            <span className="text-body">{L.state(p.state)}</span>
            <span className="h-1.5 overflow-hidden rounded-full bg-ink/6">
              <span className={`block h-full rounded-full ${DOT[p.state]}`} style={{ width: `${p.probability * 100}%` }} />
            </span>
            <span className="text-right tabular-nums">{Math.round(p.probability * 100)} %</span>
          </li>
        ))}
      </ul>
      <p className="pt-1 text-[12px] leading-4 text-body">{t("viewOnly")}</p>
    </div>
  );
}

/**
 * The freshness tab (user decision 2026-12-16): two groups. Fruit and veg: photograph one piece, and one model names it
 * and judges it Fresh or Rotten in a square of `guide` of the photo's shorter side, in the middle until the user taps
 * the photo to move it or drags a handle to resize it (user decision 2026-12-16: corners change both sides, the middle of
 * an edge one, each side at least `smallest` of the shorter side, judged again on letting go); a food it does not know is
 * Other and gets no state. Meat (user decision 2026-12-18): the same, with the meat model; a fish is Other there.
 * Nothing is stored.
 */
// Where each handle sits and which side it changes (x the width, y the height). The dots sit 8 px inside the frame's
// edge, so they stay whole when the frame fills the photo
const HANDLES = [
  { at: "-left-3.5 -top-3.5 cursor-nwse-resize", x: true, y: true },
  { at: "-right-3.5 -top-3.5 cursor-nesw-resize", x: true, y: true },
  { at: "-bottom-3.5 -left-3.5 cursor-nesw-resize", x: true, y: true },
  { at: "-bottom-3.5 -right-3.5 cursor-nwse-resize", x: true, y: true },
  { at: "-top-3.5 left-1/2 -translate-x-1/2 cursor-ns-resize", x: false, y: true },
  { at: "-bottom-3.5 left-1/2 -translate-x-1/2 cursor-ns-resize", x: false, y: true },
  { at: "-left-3.5 top-1/2 -translate-y-1/2 cursor-ew-resize", x: true, y: false },
  { at: "-right-3.5 top-1/2 -translate-y-1/2 cursor-ew-resize", x: true, y: false },
];
type Frame = { w: number; h: number }; // shares of the photo's width and height
type Group = NonNullable<NonNullable<VisionListFreshnessFoodsData["query"]>["group"]>;

export function FreshnessCheck() {
  const t = useTranslations("freshness");
  const u = useTranslations("scanner");
  const name = useFoodName();
  const [group, setGroup] = useState<Group>("produce");
  const foods = useQuery(visionListFreshnessFoodsOptions({ query: { group } }));
  // The Meat tab only while the server has a meat model (user decision 2026-12-20: the model is taken out, the code stays)
  const meat = (useQuery(visionListFreshnessFoodsOptions({ query: { group: "meat" } })).data?.foods.length ?? 0) > 0;
  const Icon = group === "produce" ? Apple : Beef;
  const [photo, setPhoto] = useState<{ url: string; file: File; w: number; h: number } | null>(null);
  const [at, setAt] = useState({ x: 0.5, y: 0.5 }); // centre of the judged frame, as shares of the photo
  const [sized, setSized] = useState<Frame | null>(null); // its size once the user changed it; null: the guide square
  const grabbed = useRef<Frame | null>(null); // the size when a handle was grabbed, while one is dragged
  const [dragging, setDragging] = useState(false); // the frame follows the pointer without its glide
  const box = useRef<HTMLDivElement>(null);
  const [pickError, setPickError] = useState<string | null>(null);
  const check = useMutation(visionCheckFreshnessMutation());
  const guide = foods.data?.guide ?? 0.7;
  const list = foods.data?.foods ?? [];
  const ready = list.length > 0;

  const url = photo?.url;
  useEffect(() => (url ? () => URL.revokeObjectURL(url) : undefined), [url]);

  // A share of the photo's shorter side as shares of its width and height; until the photo has loaded, of a square
  const share = (s: number): Frame => (photo ? { w: (s * Math.min(photo.w, photo.h)) / photo.w, h: (s * Math.min(photo.w, photo.h)) / photo.h } : { w: s, h: s });
  const frame = sized ?? share(guide);
  const least = share(foods.data?.smallest ?? 0.3);
  const fit = (f: Frame): Frame => ({ w: Math.min(Math.max(f.w, least.w), 1), h: Math.min(Math.max(f.h, least.h), 1) });
  const { w: sw, h: sh } = frame;
  const clamp = (v: number, half: number) => Math.min(Math.max(v, half), 1 - half);

  async function start(file: File) {
    setPickError(null);
    const prepared = await preparePhoto(file);
    if (typeof prepared === "string") return setPickError(u(prepared === "type" ? "photoType" : "photoSize"));
    setPhoto({ url: URL.createObjectURL(prepared), file: prepared, w: 1, h: 1 });
    setAt({ x: 0.5, y: 0.5 });
    setSized(null);
    check.mutate({ body: { file: prepared, group } });
  }

  /** Another group: its own model, so the photo and the verdict of the other one go. */
  function pick(g: Group) {
    setGroup(g);
    setPhoto(null);
    setPickError(null);
    check.reset();
  }

  /** Move the frame to `to` with size `f` (kept inside the photo); `judge` asks the classifier again for it. */
  function move(to: { x: number; y: number }, judge: boolean, f = frame) {
    const next = { x: clamp(to.x, f.w / 2), y: clamp(to.y, f.h / 2) };
    setAt(next);
    setSized(f);
    if (judge && photo) check.mutate({ body: { file: photo.file, group, ...next, width: f.w, height: f.h } });
  }

  // A handle: the frame grows or shrinks about its centre as far as the pointer is from it, in the sides the handle
  // changes, and is judged again when let go, if its size changed. The phone sheet never sees these moves (it took
  // them for a drag of the sheet)
  const grip = (handle: (typeof HANDLES)[number]) => ({
    onPointerDown: (e: PointerEvent<HTMLElement>) => {
      e.stopPropagation();
      if (check.isPending) return;
      e.currentTarget.setPointerCapture?.(e.pointerId);
      grabbed.current = frame;
      setDragging(true);
    },
    onPointerMove: (e: PointerEvent<HTMLElement>) => {
      e.stopPropagation();
      const r = box.current?.getBoundingClientRect();
      if (!grabbed.current || !r?.width) return;
      const w = handle.x ? (2 * Math.abs(e.clientX - r.left - at.x * r.width)) / r.width : frame.w;
      const h = handle.y ? (2 * Math.abs(e.clientY - r.top - at.y * r.height)) / r.height : frame.h;
      move(at, false, fit({ w, h }));
    },
    onPointerUp: () => {
      const was = grabbed.current;
      if (was && (was.w !== frame.w || was.h !== frame.h)) move(at, true);
      grabbed.current = null;
      setDragging(false);
    },
  });

  const problem = pickError ?? (check.error ? errorText(check.error) : null);
  const shoot = (label: string) => (
    <label className={`${PRIMARY} has-focus-visible:outline-2 has-focus-visible:outline-ink ${ready && !check.isPending ? "" : "pointer-events-none opacity-40"}`}>
      <input
        type="file"
        accept="image/jpeg,image/png,image/webp"
        className="sr-only"
        disabled={!ready || check.isPending}
        onChange={(e) => {
          const f = e.target.files?.[0];
          e.target.value = ""; // the same file can be picked again
          if (f) void start(f);
        }}
      />
      {photo ? <Camera size={16} strokeWidth={1.5} aria-hidden /> : <Upload size={16} strokeWidth={1.5} aria-hidden />}
      {label}
    </label>
  );

  return (
    <div className="flex flex-col gap-3">
      {meat ? (
        <div role="group" aria-label={t("group")} className={TRACK}>
          <PillMark active={group} />
          {(["produce", "meat"] as const).map((g) => (
            <button key={g} type="button" aria-pressed={group === g} onClick={() => pick(g)} className={SEGMENT}>
              {g === "produce" ? <Apple size={16} strokeWidth={1.5} aria-hidden /> : <Beef size={16} strokeWidth={1.5} aria-hidden />}
              {t(g === "produce" ? "groupProduce" : "groupMeat")}
            </button>
          ))}
        </div>
      ) : null}

      {foods.isPending ? (
        <Bone className="aspect-square w-full max-w-80 self-center rounded-2xl" />
      ) : !ready ? (
        <p className="rounded-2xl bg-tile p-3 text-[13px] leading-5 text-body">{t(group === "produce" ? "noModels" : "noMeatModel")}</p>
      ) : (
        <>
          {/* The whole photo at its own shape (a square before one is taken), so the dashed square sits exactly on
              what the classifier judges; a tap moves it there and judges again (arrow keys move it, Enter judges) */}
          <div
            ref={box}
            className="relative mx-auto w-full overflow-hidden rounded-2xl bg-tile"
            style={{ aspectRatio: photo ? `${photo.w} / ${photo.h}` : "1", width: `min(100%, ${photo ? (20 * photo.w) / photo.h : 20}rem)` }}
          >
            {photo ? (
              <>
                {/* eslint-disable-next-line @next/next/no-img-element -- local blob, nothing to optimise */}
                <img
                  src={photo.url}
                  alt={u("yourPhoto")}
                  className="absolute inset-0 size-full object-cover"
                  onLoad={(e) => {
                    const { naturalWidth: w, naturalHeight: h } = e.currentTarget;
                    if (w && h) setPhoto((p) => (p && p.url === photo.url ? { ...p, w, h } : p));
                  }}
                />
                <button
                  type="button"
                  aria-label={t("moveFrame")}
                  disabled={check.isPending}
                  onClick={(e) => {
                    const r = e.currentTarget.getBoundingClientRect();
                    // detail 0: Enter or Space, which judges the square where the arrow keys left it
                    move(e.detail && r.width ? { x: (e.clientX - r.left) / r.width, y: (e.clientY - r.top) / r.height } : at, true);
                  }}
                  onKeyDown={(e) => {
                    const step = { ArrowLeft: [-0.1, 0], ArrowRight: [0.1, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] }[e.key];
                    const grow = { "+": 0.1, "=": 0.1, "-": -0.1 }[e.key];
                    if (!step && !grow) return;
                    e.preventDefault();
                    if (step) move({ x: at.x + step[0], y: at.y + step[1] }, false);
                    else move(at, false, fit({ w: sw + share(grow!).w, h: sh + share(grow!).h }));
                  }}
                  className="absolute inset-0 cursor-crosshair rounded-2xl focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-ink disabled:cursor-wait"
                />
              </>
            ) : null}
            <span
              aria-hidden
              className={`pointer-events-none absolute flex items-center justify-center rounded-xl border-2 border-dashed ${dragging ? "" : "transition-[left,top] duration-200"} ${photo ? "border-white shadow-[0_0_0_2px_rgb(28_28_30/0.45)]" : "border-ink/50"}`}
              style={{ left: `${(clamp(at.x, sw / 2) - sw / 2) * 100}%`, top: `${(clamp(at.y, sh / 2) - sh / 2) * 100}%`, width: `${sw * 100}%`, height: `${sh * 100}%` }}
            >
              {photo ? null : <Icon size={32} strokeWidth={1.5} className="text-body" />}
              {/* 44 px to grab, a 16 px dot to see; the keyboard has + and - on the photo instead. touch-action inline:
                  the sheet's pan-x on every child would beat a class */}
              {photo
                ? HANDLES.map((handle) => {
                    const g = grip(handle);
                    return (
                      <span key={handle.at} {...g} onPointerCancel={g.onPointerUp} style={{ touchAction: "none" }} className={`pointer-events-auto absolute flex size-11 items-center justify-center ${handle.at}`}>
                        <span className="size-4 rounded-full border-2 border-white bg-ink shadow-[0_1px_4px_rgb(0_0_0/0.35)]" />
                      </span>
                    );
                  })
                : null}
            </span>
            {photo ? null : <p className="absolute inset-x-0 bottom-[7%] text-center text-[12px] leading-4 text-body">{t(group === "produce" ? "placeOne" : "placeMeat")}</p>}
          </div>
          {photo ? <p className="-mt-1 text-center text-[12px] leading-4 text-body">{t("tapToMove")}</p> : null}

          {check.isPending ? (
            <div aria-hidden className="flex flex-col gap-2">
              <Bone className="h-6 w-2/5" />
              <Bone i={1} className="h-4 w-3/4" />
              <Bone i={2} className="h-12 w-full" />
            </div>
          ) : check.data ? (
            <FreshnessResult result={check.data} />
          ) : (
            <p className="text-[12px] leading-4 text-body">{t("hint")}</p>
          )}

          {problem ? (
            <p role="alert" className="text-[12px] leading-4 text-rotten-ink">
              {problem}
            </p>
          ) : null}

          {shoot(check.data ? t("another") : u("takeOrUpload"))}
          <p className="text-[12px] leading-4 text-body">
            {group === "produce" ? t("knows", { count: list.length, list: list.map(name).join(", ") }) : t("knowsMeat")}
          </p>
        </>
      )}
    </div>
  );
}
