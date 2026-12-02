"use client";

import { useEffect, useState } from "react";

// Light, Apple-like (user decision 2026-12-01): the backdrop bends only in a band at the rim, with a small colour
// split there; the light blur keeps text on the pane readable over the 3D kitchen
const BEND = 36; // feDisplacementMap scale: the backdrop at the very rim is read from BEND / 2 px further out
const SPLIT = 4; // green and blue bend this much further: the colour fringe
const EDGE = 0.3; // the bending band, as a share of the shorter side
const FINISH = "blur(4px) saturate(170%)"; // the small glass bars only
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

type Chromium = Navigator & { userAgentData?: { brands: { brand: string }[] } };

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
  const band = Math.max(4, Math.min(w, h) * EDGE);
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

// Every glass surface of the app (user decision 2026-12-01, "the whole app"): cards and the floating `glass` bars.
// Not inside a <dialog> (sheets stay solid so the page behind never shows through their text) and not the mesh cards
// (opaque colour: nothing to bend, only cost)
const PANES = ".card, .glass";
const skip = (el: Element) => !!el.closest("dialog") || /mesh-/.test(el.className);

type Box = { w: number; h: number; r: number; lite: boolean }; // lite: a card (one displacement, no split)
// Sizes go to 4 px steps, so panes of nearly one size share a filter and a window resize redraws few maps
const step = (v: number) => Math.max(4, Math.round(v / 4) * 4);
const keyOf = ({ w, h, r, lite }: Box) => `${w}x${h}x${Math.round(r)}${lite ? "l" : ""}`;
const maps = new Map<string, string>(); // a map per pane size, drawn once

/** Real refraction for every glass surface, mounted once (Providers): each card and `glass` bar gets a
 * displacement map at its own size as its backdrop-filter; panes of the same size share one filter. New panes are
 * found as they mount (MutationObserver) and follow their size (ResizeObserver). Chromium only: Safari and Firefox do
 * not run url() filters in backdrop-filter, so there the `glass` blur stays and cards stay clear. */
export function LiquidGlass() {
  const [boxes, setBoxes] = useState<Box[]>([]);

  useEffect(() => {
    if (!(navigator as Chromium).userAgentData?.brands.some((b) => b.brand === "Chromium")) return;
    const panes = new Map<HTMLElement, Box>();
    const publish = () => {
      for (const el of panes.keys()) if (!el.isConnected) panes.delete(el);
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
        const lite = !el.classList.contains("glass");
        const box = { w: step(w), h: step(h), r, lite };
        panes.set(el, box);
        el.style.backdropFilter = lite ? `url(#glass-${keyOf(box)})` : `url(#glass-${keyOf(box)}) ${FINISH}`;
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
          panes.set(el, { w: 0, h: 0, r: 0, lite: true }); // measured by the first ResizeObserver call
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
            {box.lite ? <feDisplacementMap in="SourceGraphic" in2="map" scale={BEND} xChannelSelector="R" yChannelSelector="G" /> : null}
            {box.lite ? null : CHANNELS.map(([c, extra, matrix]) => [
              <feDisplacementMap key={`d${c}`} in="SourceGraphic" in2="map" scale={BEND - extra} xChannelSelector="R" yChannelSelector="G" result={`d${c}`} />,
              <feColorMatrix key={c} in={`d${c}`} type="matrix" values={matrix} result={c} />,
            ])}
            {box.lite ? null : (
              <>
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
