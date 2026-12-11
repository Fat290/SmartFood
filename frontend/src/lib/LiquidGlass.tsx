"use client";

import { useEffect, useState } from "react";

// Light, Apple-like (user decision 2026-12-01): the backdrop bends only in a band at the rim, with a small colour
// split there; the light blur keeps text on the pane readable over the 3D kitchen
const BEND = 36; // feDisplacementMap scale: the backdrop at the very rim is read from BEND / 2 px further out
const SPLIT = 4; // green and blue bend this much further: the colour fringe
const EDGE = 0.3; // the bending band, as a share of the shorter side
const FINISH = "blur(4px) saturate(170%) brightness(var(--glass-lift))"; // the small glass bars only
const FINISH_BIG = "blur(10px) saturate(180%) brightness(var(--glass-lift))"; // the one big pane (`panel`): more blur, its text sits over the room
const RIM = 40; // the widest bending band in px: a big pane bends at its rim, not over a third of itself
// Lag fix (2026-12-02): anything moving (the drifting page colour, the liquid score card, the 3D kitchen) makes Chrome
// redo every pane's filter each frame, and the colour split's three displacements on the big cards took the page to
// ~20 fps (47 ms a frame, measured). Cards now bend once, without the split and the blur (20 ms desktop, 8.6 ms phone);
// the small `glass` bars keep the split

// One colour channel of a displaced copy each, at a third of its alpha, so the three add up to the backdrop's own
// alpha (a `screen` blend grew the alpha and greyed a pane over a half-clear backdrop: one inside a refracting card);
// the sum is a third as bright, so the last step multiplies the colour by 3
const CHANNELS = [
  ["r", 0, "1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.3333 0"],
  ["g", SPLIT, "0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 0.3333 0"],
  ["b", SPLIT * 2, "0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 0.3333 0"],
] as const;

/** The displacement map of a w x h pane with corner radius r, drawn pixel by pixel on a canvas (an SVG image drawn
 * the same way lost its blend and blur inside feImage, so the whole pane bent). Red holds the x push, green the y
 * push, 128 = none: inside a band at the rim each pixel is pushed along the outward normal of the rounded shape,
 * strongest at the rim and fading to none, so the middle stays clear. */
function displacementMap(w: number, h: number, r: number): string {
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d");
  if (!ctx) return "";
  const img = ctx.createImageData(w, h);
  const band = Math.max(4, Math.min(Math.min(w, h) * EDGE, RIM));
  const hx = w / 2 - r;
  const hy = h / 2 - r;
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      // Signed distance to the rounded rectangle (negative inside) and its outward normal
      const px = x + 0.5 - w / 2;
      const py = y + 0.5 - h / 2;
      const qx = Math.abs(px) - hx;
      const qy = Math.abs(py) - hy;
      let nx = 0;
      let ny = 0;
      let inside: number;
      if (qx > 0 && qy > 0) {
        const len = Math.hypot(qx, qy);
        inside = r - len;
        nx = (qx / len) * Math.sign(px);
        ny = (qy / len) * Math.sign(py);
      } else if (qx > qy) {
        inside = r - qx;
        nx = Math.sign(px);
      } else {
        inside = r - qy;
        ny = Math.sign(py);
      }
      const push = inside > 0 && inside < band ? (1 - inside / band) ** 2 : 0;
      const i = (y * w + x) * 4;
      img.data[i] = 128 + 127 * nx * push;
      img.data[i + 1] = 128 + 127 * ny * push;
      img.data[i + 2] = 128;
      img.data[i + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  return canvas.toDataURL();
}

// The small floating `glass` bars (nav, phone tab bar, angle and compartment bars) and the big panes that sit over
// the room on their own (user 2026-12-08): `panel` (the right panel, the phone sheet) and a card in a `data-glass`
// wrapper (Home's chart on desktop). Cards inside a pane never bend: their backdrop is the pane. Never in a <dialog>
const PANES = ".glass, .panel, [data-glass] > .card";
const skip = (el: Element) => !!el.closest("dialog");

type Box = { w: number; h: number; r: number; big: boolean };
// Sizes go to 4 px steps, so panes of nearly one size share a filter and a window resize redraws few maps
const step = (v: number) => Math.max(4, Math.round(v / 4) * 4);
const keyOf = ({ w, h, r, big }: Box) => `${big ? "big-" : ""}${w}x${h}x${Math.round(r)}`;
const maps = new Map<string, string>(); // a map per pane size, drawn once

// The big pane bends only at rest (user 2026-12-08): bending it on every frame took a camera flight from 88 to
// 49 fps on a laptop and slowed the phone sheet under the finger, so while something moves it only blurs
const big = new Map<HTMLElement, string>(); // each big pane and its bending filter
let rest = 0; // the timer that brings the bend back; 0 = at rest
let run = 0;
let last = 0;
/** Call on every 3D frame and every move of the phone sheet. `hold`: a movement known to go on for that many ms
 * (the sheet sliding to its snap). Without it the bend goes only on the third frame in a row: one redraw (a hover
 * outline) is not worth a flicker of the rim. */
export function glassMoving(hold = 0) {
  const now = performance.now();
  run = now - last < 100 ? run + 1 : 1;
  last = now;
  if (!hold && run < 3) return;
  if (!rest) for (const el of big.keys()) el.style.backdropFilter = FINISH_BIG;
  clearTimeout(rest);
  rest = window.setTimeout(() => {
    rest = 0;
    for (const [el, filter] of big) el.style.backdropFilter = filter;
  }, hold || 200);
}

/** Real refraction for every glass surface, mounted once (Providers): each card and `glass` bar gets a
 * displacement map at its own size as its backdrop-filter; panes of the same size share one filter. New panes are
 * found as they mount (MutationObserver) and follow their size (ResizeObserver). Chromium only: Safari and Firefox do
 * not run url() filters in backdrop-filter, so there the `glass` blur stays and cards stay clear. */
export function LiquidGlass() {
  const [boxes, setBoxes] = useState<Box[]>([]);

  useEffect(() => {
    // By the UA string: userAgentData exists only over HTTPS or localhost, so a phone on Wi-Fi (http://<IP>:3000) got
    // no refraction at all (user 2026-12-08). Chrome on iOS is WebKit and calls itself CriOS, so it stays out
    if (!/Chrome\//.test(navigator.userAgent)) return;
    const panes = new Map<HTMLElement, Box>();
    const publish = () => {
      for (const el of panes.keys()) {
        if (el.isConnected) continue;
        panes.delete(el);
        big.delete(el);
      }
      const unique = new Map([...panes.values()].filter((b) => b.w).map((b) => [keyOf(b), b]));
      for (const key of maps.keys()) if (!unique.has(key)) maps.delete(key);
      setBoxes((old) => (old.map(keyOf).join() === [...unique.keys()].join() ? old : [...unique.values()]));
    };
    // A size is applied once it has held for 120 ms: dragging the window edge would redraw every map on every frame
    const changed = new Set<HTMLElement>();
    let timer = 0;
    const apply = () => {
      for (const el of changed) {
        const w = el.offsetWidth;
        const h = el.offsetHeight;
        if (!w || !h) continue; // hidden at this size (a phone-only or desktop-only bar)
        const r = Math.min(parseFloat(getComputedStyle(el).borderTopLeftRadius) || 0, h / 2, w / 2);
        const box = { w: step(w), h: step(h), r, big: !el.classList.contains("glass") };
        panes.set(el, box);
        const filter = `url(#glass-${keyOf(box)}) ${box.big ? FINISH_BIG : FINISH}`;
        if (box.big) big.set(el, filter);
        el.style.backdropFilter = box.big && rest ? FINISH_BIG : filter;
      }
      changed.clear();
      publish();
    };
    const resize = new ResizeObserver((entries) => {
      for (const { target } of entries) changed.add(target as HTMLElement);
      clearTimeout(timer);
      timer = window.setTimeout(apply, 120);
    });
    const scan = () => {
      document.querySelectorAll<HTMLElement>(PANES).forEach((el) => {
        if (!panes.has(el) && !skip(el)) {
          panes.set(el, { w: 0, h: 0, r: 0, big: false }); // measured by the first ResizeObserver call
          resize.observe(el);
        }
      });
      publish();
    };
    const added = new MutationObserver(scan);
    added.observe(document.body, { childList: true, subtree: true });
    scan();
    return () => {
      clearTimeout(timer);
      added.disconnect();
      resize.disconnect();
    };
  }, []);

  return (
    <svg aria-hidden width="0" height="0" className="pointer-events-none fixed size-0">
      {boxes.map((box) => {
        const key = keyOf(box);
        if (!maps.has(key)) maps.set(key, displacementMap(box.w, box.h, box.r));
        return (
          <filter key={key} id={`glass-${key}`} colorInterpolationFilters="sRGB">
            <feImage href={maps.get(key)} x="0" y="0" width={box.w} height={box.h} preserveAspectRatio="none" result="map" />
            {box.big ? (
              // One bend, no colour split: three displacements over a pane this size took the page to ~20 fps
              <feDisplacementMap in="SourceGraphic" in2="map" scale={BEND} xChannelSelector="R" yChannelSelector="G" />
            ) : (
              <>
                {CHANNELS.map(([c, extra, matrix]) => [
                  <feDisplacementMap key={`d${c}`} in="SourceGraphic" in2="map" scale={BEND - extra} xChannelSelector="R" yChannelSelector="G" result={`d${c}`} />,
                  <feColorMatrix key={c} in={`d${c}`} type="matrix" values={matrix} result={c} />,
                ])}
                <feComposite in="r" in2="g" operator="arithmetic" k2="1" k3="1" result="rg" />
                <feComposite in="rg" in2="b" operator="arithmetic" k2="1" k3="1" result="rgb" />
                <feComponentTransfer in="rgb">
                  <feFuncR type="linear" slope="3" />
                  <feFuncG type="linear" slope="3" />
                  <feFuncB type="linear" slope="3" />
                </feComponentTransfer>
              </>
            )}
          </filter>
        );
      })}
    </svg>
  );
}
