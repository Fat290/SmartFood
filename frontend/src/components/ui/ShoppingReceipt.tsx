"use client";

import { useEffect, useRef, useState } from "react";
import { Download, Share2 } from "lucide-react";
import { useFormatter, useTranslations } from "next-intl";
import type { ShoppingItemRead } from "@/lib/api/generated/types.gen";
import { useLabels } from "@/lib/i18n";
import { CATEGORIES } from "@/store/useFoodStore";

const W = 360; // CSS px; drawn at 2x so it stays sharp in a chat
const PAD = 24;
const INK = "#1c1c1e";
const BODY = "#616166";

type Line = { kind: "aisle"; text: string } | { kind: "item"; name: string; amount: string; who: string };

/** The shopping list as a supermarket-style receipt on a canvas: the aisles, an empty tick box per food with its
 * amount (and who wants it when several people share the list), the note, the total. Drawn on the device only. */
function draw(canvas: HTMLCanvasElement, head: { title: string; when: string }, lines: Line[], note: { label: string; text: string }, total: string) {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const font = getComputedStyle(document.body).fontFamily; // the app's own face, as next/font named it
  const f = (size: number, weight = 400) => `${weight} ${size}px ${font}`;
  const wrap = (text: string, width: number, size: number) => {
    ctx.font = f(size);
    const out: string[] = [];
    let line = "";
    for (const word of text.split(/\s+/).filter(Boolean)) {
      const next = line ? `${line} ${word}` : word;
      if (ctx.measureText(next).width > width && line) {
        out.push(line);
        line = word;
      } else line = next;
    }
    if (line) out.push(line);
    return out;
  };
  const fit = (text: string, width: number) => {
    if (ctx.measureText(text).width <= width) return text;
    let t = text;
    while (t && ctx.measureText(`${t}…`).width > width) t = t.slice(0, -1);
    return `${t}…`;
  };
  const noteLines = note.text.trim() ? wrap(note.text.trim(), W - PAD * 2, 13) : [];
  // The same steps the drawing below takes: header, rows, the rule, the note, the total, then a bottom margin
  const height =
    PAD + 86 + lines.reduce((h, l) => h + (l.kind === "aisle" ? 32 : l.who ? 42 : 28), 0) + 14 + (noteLines.length ? 24 + noteLines.length * 19 + 12 : 0) + 30 + 28;

  const scale = 2;
  canvas.width = W * scale;
  canvas.height = height * scale;
  canvas.style.aspectRatio = `${W} / ${height}`;
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  ctx.clearRect(0, 0, W, height);

  // Paper with a torn (zigzag) top and bottom edge
  const tooth = 6;
  ctx.beginPath();
  ctx.moveTo(0, tooth);
  for (let x = 0; x < W; x += tooth * 2) {
    ctx.lineTo(x + tooth, 0);
    ctx.lineTo(x + tooth * 2, tooth);
  }
  ctx.lineTo(W, height - tooth);
  for (let x = W; x > 0; x -= tooth * 2) {
    ctx.lineTo(x - tooth, height);
    ctx.lineTo(x - tooth * 2, height - tooth);
  }
  ctx.closePath();
  ctx.fillStyle = "#ffffff";
  ctx.fill();

  const dashed = (y: number) => {
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "rgba(16,16,20,0.25)";
    ctx.beginPath();
    ctx.moveTo(PAD, y);
    ctx.lineTo(W - PAD, y);
    ctx.stroke();
    ctx.restore();
  };

  let y = PAD + 8;
  ctx.textAlign = "center";
  ctx.textBaseline = "alphabetic";
  ctx.fillStyle = INK;
  ctx.font = f(15, 700);
  ctx.fillText("SMART FOOD GUARDIAN", W / 2, (y += 18));
  ctx.font = f(13, 500);
  ctx.fillText(head.title, W / 2, (y += 22));
  ctx.fillStyle = BODY;
  ctx.font = f(12);
  ctx.fillText(head.when, W / 2, (y += 18));
  y += 14;
  dashed(y);
  y += 6;

  ctx.textAlign = "left";
  for (const l of lines) {
    if (l.kind === "aisle") {
      ctx.fillStyle = BODY;
      ctx.font = f(12, 600);
      ctx.fillText(l.text, PAD, (y += 26));
      y += 6;
      continue;
    }
    const base = y + 20;
    ctx.strokeStyle = INK;
    ctx.lineWidth = 1.25;
    ctx.beginPath();
    ctx.roundRect(PAD, base - 11, 13, 13, 3);
    ctx.stroke();
    ctx.font = f(14, 500);
    const amountW = ctx.measureText(l.amount).width;
    ctx.fillStyle = INK;
    const name = fit(l.name, W - PAD * 2 - 24 - amountW - 16);
    ctx.fillText(name, PAD + 22, base);
    // dotted leader from the name to the amount, as on a till receipt
    const from = PAD + 22 + ctx.measureText(name).width + 6;
    const to = W - PAD - amountW - 6;
    ctx.fillStyle = "rgba(16,16,20,0.3)";
    for (let x = from; x < to; x += 5) ctx.fillRect(x, base - 1, 1.5, 1.5);
    ctx.fillStyle = INK;
    ctx.textAlign = "right";
    ctx.fillText(l.amount, W - PAD, base);
    ctx.textAlign = "left";
    if (l.who) {
      ctx.fillStyle = BODY;
      ctx.font = f(11);
      ctx.fillText(fit(l.who, W - PAD * 2 - 22), PAD + 22, base + 15);
    }
    y += l.who ? 42 : 28;
  }

  y += 14;
  dashed(y);
  if (noteLines.length) {
    ctx.fillStyle = INK;
    ctx.font = f(12, 600);
    ctx.fillText(note.label, PAD, (y += 24));
    ctx.font = f(13);
    for (const t of noteLines) ctx.fillText(t, PAD, (y += 19));
    y += 12;
    dashed(y);
  }
  ctx.fillStyle = INK;
  ctx.font = f(15, 700);
  ctx.textAlign = "center";
  ctx.fillText(total, W / 2, (y += 30));
}

/** Export the list as a receipt picture: pick the foods, add a note for whoever shops, then share it (Zalo, Messenger…)
 * or save it. Only the foods still to buy are offered; all of them start picked. */
export function ShoppingReceipt({ items, showWho }: { items: ShoppingItemRead[]; showWho: boolean }) {
  const t = useTranslations("shopping");
  const u = useTranslations("scanner");
  const L = useLabels();
  const format = useFormatter();
  const canvas = useRef<HTMLCanvasElement>(null);
  const [left, setLeft] = useState<Set<string>>(new Set()); // foods taken off the receipt
  const [note, setNote] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [now] = useState(() => new Date());
  const picked = items.filter((i) => !left.has(i.id));
  const amount = (i: ShoppingItemRead) => `${i.quantity ?? 1} ${u(`unit.${i.unit ?? "pcs"}`)}`;
  const fileName = `${t("receiptFile")}-${now.toLocaleDateString("sv-SE")}.png`; // sv-SE: the local date as YYYY-MM-DD (toISOString is UTC)
  // Web Share with a file (phones, some desktops); elsewhere only the download button shows
  const [canShare] = useState(
    () => typeof navigator !== "undefined" && !!navigator.canShare?.({ files: [new File([""], "x.png", { type: "image/png" })] }),
  );

  useEffect(() => {
    if (!canvas.current) return;
    const lines: Line[] = [...CATEGORIES, ...new Set(picked.map((i) => i.category))]
      .filter((c, k, all) => all.indexOf(c) === k)
      .flatMap((c) => {
        const rows = picked.filter((i) => i.category === c);
        return rows.length
          ? [{ kind: "aisle" as const, text: L.category(c) }, ...rows.map((i) => ({ kind: "item" as const, name: i.name, amount: amount(i), who: showWho ? i.added_by.join(", ") : "" }))]
          : [];
      });
    const when = format.dateTime(now, { weekday: "long", day: "numeric", month: "numeric", year: "numeric", hour: "2-digit", minute: "2-digit" });
    // Wait for the web font, or the first picture is drawn in a fallback face
    void document.fonts.ready.then(() => canvas.current && draw(canvas.current, { title: t("title"), when }, lines, { label: t("noteHeading"), text: note }, t("total", { count: picked.length })));
  });

  // toBlob answers through its callback (it returns undefined), so no ?? fallback here
  const blob = () => new Promise<Blob | null>((ok) => (canvas.current ? canvas.current.toBlob(ok, "image/png") : ok(null)));
  const share = async () => {
    setError(null);
    const b = await blob();
    if (!b) return;
    try {
      await navigator.share({ files: [new File([b], fileName, { type: "image/png" })], title: t("title") });
    } catch (e) {
      if ((e as DOMException).name !== "AbortError") setError(t("shareFailed")); // closing the share sheet is not an error; shown in place: the sheet is modal
    }
  };
  const download = async () => {
    const b = await blob();
    if (!b) return;
    const url = URL.createObjectURL(b);
    const a = Object.assign(document.createElement("a"), { href: url, download: fileName });
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };

  return (
    <div className="flex flex-col gap-4">
      <div className="rounded-2xl bg-ink/6 p-4">
        <canvas ref={canvas} role="img" aria-label={t("receiptAlt", { count: picked.length })} className="mx-auto block w-full max-w-90 drop-shadow-[0_8px_16px_rgb(16_16_20/0.12)]" />
      </div>

      <section aria-labelledby="pick-title" className="flex flex-col gap-1.5">
        <h3 id="pick-title" className="px-1 text-[13px] font-medium leading-5">
          {t("pickItems")} <span className="font-normal tabular-nums text-body">{t("pickedOf", { picked: picked.length, all: items.length })}</span>
        </h3>
        <ul className="flex flex-col gap-1">
          {items.map((i) => (
            <li key={i.id}>
              <label className="flex min-h-11 cursor-pointer items-center gap-3 rounded-2xl bg-tile px-3 py-1.5 has-focus-visible:outline-2 has-focus-visible:outline-ink">
                <input
                  type="checkbox"
                  checked={!left.has(i.id)}
                  onChange={(e) =>
                    setLeft((s) => {
                      const next = new Set(s);
                      if (e.target.checked) next.delete(i.id);
                      else next.add(i.id);
                      return next;
                    })
                  }
                  className="size-5 shrink-0 cursor-pointer accent-ink"
                />
                <span className="min-w-0 flex-1 truncate text-[14px] font-medium">{i.name}</span>
                <span className="text-[13px] tabular-nums text-body">{amount(i)}</span>
              </label>
            </li>
          ))}
        </ul>
      </section>

      <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5">
        {t("noteLabel")}
        <textarea value={note} onChange={(e) => setNote(e.target.value)} maxLength={200} rows={2} placeholder={t("notePlaceholder")} className="field resize-y py-2.5" />
      </label>

      {error ? (
        <p role="alert" className="rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] leading-5 text-rotten-ink">
          {error}
        </p>
      ) : null}

      <div className="flex gap-2">
        {canShare ? (
          <button type="button" disabled={!picked.length} onClick={() => void share()} className="flex h-12 flex-1 cursor-pointer items-center justify-center gap-2 rounded-full bg-ink text-[14px] font-medium text-white transition-[transform,background-color] hover:bg-ink/85 active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-40">
            <Share2 size={18} strokeWidth={1.5} aria-hidden />
            {t("share")}
          </button>
        ) : null}
        <button
          type="button"
          disabled={!picked.length}
          onClick={() => void download()}
          className={`flex h-12 flex-1 cursor-pointer items-center justify-center gap-2 rounded-full text-[14px] font-medium transition-[transform,background-color] active:scale-[0.98] disabled:cursor-not-allowed disabled:opacity-40 ${canShare ? "bg-pill hover:bg-ink/10" : "bg-ink text-white hover:bg-ink/85"}`}
        >
          <Download size={18} strokeWidth={1.5} aria-hidden />
          {t("download")}
        </button>
      </div>
      {!picked.length ? <p className="-mt-2 text-center text-[12px] text-body">{t("nothingPicked")}</p> : null}
    </div>
  );
}
