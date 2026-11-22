"use client";

import { useEffect, useRef } from "react";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";

/** A detected object, in percent of the photo. */
export type ParticleBox = { x: number; y: number; w: number; h: number };

type Particle = {
  x: number; // current position
  y: number;
  tx: number; // home on the object's silhouette
  ty: number;
  r: number;
  a: number; // opacity
  c: number; // 0 = white (analysing), 1 = the photo's own colour (result)
  phase: number;
  speed: number;
  color: string;
};

const GATHER = 0.8; // seconds for the cloud to form the silhouettes
const RESOLVE = 0.7; // seconds for the cloud to dissolve into the photo
const MAX_PER_OBJECT = 3600;
const MAX_FRAME = 3600; // whole-photo mode, when there are no boxes

/**
 * The AI-is-thinking moment: the photo dims and each object becomes a dense, shimmering cloud of white particles in
 * the shape of the object itself (fuzzy edges, denser along the outline). When the analysis is done the particles take
 * on the photo's own colours and dissolve, and `onDone` fires so the detection boxes can lock on.
 *
 * Silhouettes: inside each box, pixels that differ from the box border's average colour count as the object
 * (simple background subtraction). With no boxes, the photo's strongest edges are used instead.
 * The photo must fill the canvas without cropping, so percents map straight onto pixels.
 */
export function ScanParticles({
  src,
  boxes,
  minDuration = 1.6,
  onDone,
}: {
  src: string;
  boxes: ParticleBox[];
  minDuration?: number;
  onDone: () => void;
}) {
  const canvas = useRef<HTMLCanvasElement>(null);
  const done = useRef(onDone);
  useEffect(() => {
    done.current = onDone;
  });

  useGSAP(
    (_, contextSafe) => {
      const c = canvas.current;
      const ctx = c?.getContext("2d");
      // Reduced motion: no particles, the result arrives at once
      if (!c || !ctx || motionDuration(1) === 0) {
        done.current();
        return;
      }
      const { width, height } = c.getBoundingClientRect();
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      c.width = Math.round(width * dpr);
      c.height = Math.round(height * dpr);
      ctx.scale(dpr, dpr);

      const particles: Particle[] = [];
      const veil = { a: 0 };
      const clock = { t: 0 };
      const draw = () => {
        clock.t += gsap.ticker.deltaRatio(60) / 60;
        const t = clock.t;
        ctx.clearRect(0, 0, width, height);
        // Near-black: the reference look is pure white grains on a dark ground, with no photo colour bleeding through
        ctx.fillStyle = `rgb(14 15 18 / ${0.9 * veil.a})`;
        ctx.fillRect(0, 0, width, height);
        ctx.fillStyle = "#ffffff";
        for (const p of particles) {
          if (p.a < 0.01) continue;
          // Shimmer: each grain twinkles and drifts a fraction of a pixel around its home
          const tw = 0.55 + 0.45 * Math.sin(t * p.speed + p.phase);
          const x = p.x + Math.sin(t * 1.7 + p.phase) * 0.6;
          const y = p.y + Math.cos(t * 1.3 + p.phase) * 0.6;
          if (p.c < 1) {
            ctx.globalAlpha = p.a * tw * (1 - p.c);
            ctx.fillRect(x, y, p.r, p.r);
          }
          if (p.c > 0) {
            ctx.globalAlpha = p.a * p.c;
            ctx.fillStyle = p.color;
            ctx.fillRect(x, y, p.r, p.r);
            ctx.fillStyle = "#ffffff";
          }
        }
        ctx.globalAlpha = 1;
      };

      const start = contextSafe!((img: HTMLImageElement) => {
        const W = Math.max(1, Math.round(width));
        const H = Math.max(1, Math.round(height));
        const off = document.createElement("canvas");
        off.width = W;
        off.height = H;
        const octx = off.getContext("2d", { willReadFrequently: true })!;
        octx.drawImage(img, 0, 0, W, H);
        const px = octx.getImageData(0, 0, W, H).data;
        const at = (x: number, y: number) => (Math.min(H - 1, Math.max(0, y)) * W + Math.min(W - 1, Math.max(0, x))) * 4;
        const rgb = (i: number) => `rgb(${px[i]} ${px[i + 1]} ${px[i + 2]})`;
        const gauss = () => (Math.random() + Math.random() + Math.random() - 1.5) * 1.6;

        const add = (hx: number, hy: number, cx: number, cy: number) => {
          const ang = Math.random() * Math.PI * 2;
          const dist = 30 + Math.random() * 80;
          particles.push({
            x: cx + Math.cos(ang) * dist,
            y: cy + Math.sin(ang) * dist,
            tx: hx,
            ty: hy,
            r: Math.random() < 0.8 ? 1.1 : 1.7,
            a: 0,
            c: 0,
            phase: Math.random() * Math.PI * 2,
            speed: 2 + Math.random() * 5,
            color: rgb(at(Math.round(hx), Math.round(hy))),
          });
        };

        if (boxes.length) {
          for (const b of boxes) {
            const x0 = Math.round((b.x / 100) * W), y0 = Math.round((b.y / 100) * H);
            const x1 = Math.round(((b.x + b.w) / 100) * W), y1 = Math.round(((b.y + b.h) / 100) * H);
            // Background = average colour along the box border
            let br = 0, bg = 0, bb = 0, n = 0;
            for (let x = x0; x <= x1; x += 2) for (const y of [y0, y1]) { const i = at(x, y); br += px[i]; bg += px[i + 1]; bb += px[i + 2]; n++; }
            for (let y = y0; y <= y1; y += 2) for (const x of [x0, x1]) { const i = at(x, y); br += px[i]; bg += px[i + 1]; bb += px[i + 2]; n++; }
            br /= n; bg /= n; bb /= n;
            const fg = (x: number, y: number) => { const i = at(x, y); return Math.abs(px[i] - br) + Math.abs(px[i + 1] - bg) + Math.abs(px[i + 2] - bb) > 70; };
            const inside: [number, number][] = [], edge: [number, number][] = [];
            // An inscribed ellipse with a soft rim keeps the box corners (background) out of the silhouette
            const ecx = (x0 + x1) / 2, ecy = (y0 + y1) / 2, erx = (x1 - x0) / 2, ery = (y1 - y0) / 2;
            const inEllipse = (x: number, y: number) => ((x - ecx) / erx) ** 2 + ((y - ecy) / ery) ** 2 < 0.92 + Math.random() * 0.16;
            for (let y = y0 + 1; y < y1; y++)
              for (let x = x0 + 1; x < x1; x++) {
                if (!fg(x, y) || !inEllipse(x, y)) continue;
                inside.push([x, y]);
                if (!fg(x - 2, y) || !fg(x + 2, y) || !fg(x, y - 2) || !fg(x, y + 2)) edge.push([x, y]);
              }
            const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
            if (inside.length < 40) {
              // Nothing stands out from the background: fall back to a soft ellipse
              for (let i = 0; i < 600; i++) { const a = Math.random() * Math.PI * 2, r = Math.sqrt(Math.random()) * 0.45; add(cx + Math.cos(a) * r * (x1 - x0), cy + Math.sin(a) * r * (y1 - y0), cx, cy); }
              continue;
            }
            const count = Math.min(MAX_PER_OBJECT, Math.round(inside.length * 1.1));
            for (let i = 0; i < count; i++) {
              // 40 % on the outline: the reference look is a dense rim around a lighter fill
              const [hx, hy] = (i % 5 < 2 && edge.length ? edge : inside)[Math.floor(Math.random() * (i % 5 < 2 && edge.length ? edge.length : inside.length))];
              add(hx + gauss(), hy + gauss(), cx, cy);
            }
          }
        } else {
          // Whole photo: the strongest luminance edges, so the scene's outlines appear in grains
          const lum = (x: number, y: number) => { const i = at(x, y); return 0.3 * px[i] + 0.59 * px[i + 1] + 0.11 * px[i + 2]; };
          const cand: [number, number, number][] = [];
          for (let y = 2; y < H - 2; y += 2)
            for (let x = 2; x < W - 2; x += 2) {
              const g = Math.abs(lum(x + 2, y) - lum(x - 2, y)) + Math.abs(lum(x, y + 2) - lum(x, y - 2));
              if (g > 40) cand.push([x, y, g]);
            }
          cand.sort((a, b) => b[2] - a[2]);
          const pool = cand.slice(0, MAX_FRAME * 2);
          for (let i = 0; i < Math.min(MAX_FRAME, pool.length * 2); i++) { const [hx, hy] = pool[Math.floor(Math.random() * pool.length)]; add(hx + gauss(), hy + gauss(), W / 2, H / 2); }
        }

        const tl = gsap.timeline({ onComplete: () => gsap.ticker.remove(draw) });
        tl.to(veil, { a: 1, duration: 0.35, ease: "power2.out" }, 0);
        // Gather: grains rush in from a loose cloud and settle on the silhouette
        for (const p of particles) {
          const d = Math.random() * 0.35;
          tl.to(p, { a: 0.65 + Math.random() * 0.35, duration: 0.3 }, 0.1 + d).to(p, { x: p.tx, y: p.ty, duration: GATHER, ease: "expo.out" }, 0.1 + d);
        }
        // Hold while the analysis runs, then resolve: colour in, veil lifts, grains fade into the photo
        const resolveAt = Math.max(minDuration, 0.1 + 0.35 + GATHER);
        tl.call(() => done.current(), [], resolveAt + 0.15)
          .to(particles, { c: 1, duration: 0.3, ease: "power1.out", stagger: { amount: 0.2 } }, resolveAt)
          .to(veil, { a: 0, duration: RESOLVE, ease: "power2.inOut" }, resolveAt + 0.1)
          .to(particles, { a: 0, duration: 0.4, ease: "power1.in", stagger: { amount: 0.25, from: "random" } }, resolveAt + 0.3);
        gsap.ticker.add(draw);
      });

      const img = new Image();
      img.src = src;
      let cancelled = false;
      img
        .decode()
        .then(() => !cancelled && start(img))
        .catch(() => !cancelled && done.current()); // a photo that fails to decode still gets its (empty) result
      return () => {
        cancelled = true;
        gsap.ticker.remove(draw);
      };
    },
    { dependencies: [src, boxes, minDuration], revertOnUpdate: true },
  );

  return <canvas ref={canvas} aria-hidden className="pointer-events-none absolute inset-0 size-full" />;
}
