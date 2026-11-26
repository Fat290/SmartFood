"use client";

import { useEffect, useRef } from "react";

// The card's four bands (light top, upper, saturated middle, deep bottom, as in the mesh-* CSS) at a few scores; the
// colours between are mixed linearly, so the card shifts hue with every point. The whole Use soon band (40-69) keeps
// the clear orange (user decision 2026-11-26): a green-to-orange mix there turned muddy brown. Contrast checked at each stop
// (DESIGN.md rule 4): ink on top/upper >= 7.3:1, white figure on middle >= 3.15:1, white text on deep >= 4.9:1
const STOPS: [number, [string, string, string, string]][] = [
  [100, ["#f2caa2", "#b8cf6a", "#46a446", "#2b7a33"]],
  [70, ["#f4d3a0", "#cfd25a", "#5e9e34", "#3f7f2a"]],
  [69, ["#f6d7b0", "#f2b25e", "#e8650f", "#b04c0c"]],
  [40, ["#f6d7b0", "#f2b25e", "#e8650f", "#b04c0c"]],
  [0, ["#f9cfdc", "#f08bb0", "#e04479", "#a8285a"]],
];
const rgb = (hex: string) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255);
const RGB = STOPS.map(([s, c]) => [s, c.map(rgb)] as const);

/** The 4 band colours for a score (0-100), flattened to 12 floats for the shader. */
export function paletteAt(score: number): number[] {
  const s = Math.min(100, Math.max(0, score));
  const i = RGB.findIndex(([at]) => s >= at); // first stop at or below the score
  const [hi, a] = RGB[Math.max(0, i - 1)];
  const [lo, b] = RGB[i];
  const k = hi === lo ? 0 : (s - lo) / (hi - lo);
  return b.flatMap((c, n) => c.map((v, j) => v + (a[n][j] - v) * k));
}

// The bands are bent by slow domain-warped fBm (noise bent by noise, after Inigo Quilez): big soft streaks that fold
// into each other inside the light top and the dark bottom. The band edges move only a little, so the ink title stays
// on the light top and the white figure on the saturated middle
const FRAGMENT = `
precision mediump float;
uniform vec2 u_res;
uniform float u_time;
uniform vec3 u_c[4];

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) {
  float v = 0.0, a = 0.5;
  for (int i = 0; i < 3; i++) { v += a * noise(p); p = p * 2.02 + vec2(1.7, 9.2); a *= 0.5; }
  return v / 0.875;
}
void main() {
  vec2 uv = gl_FragCoord.xy / u_res.y * 1.1;
  float t = u_time * 0.28;
  vec2 q = vec2(fbm(uv + vec2(0.0, t)), fbm(uv + vec2(5.2, -t)));
  vec2 r = vec2(fbm(uv + 2.0 * q + vec2(1.7, 9.2) + t), fbm(uv + 2.0 * q + vec2(8.3, 2.8) - 0.8 * t));
  float f = fbm(uv + 2.0 * r);
  float w = 1.0 - gl_FragCoord.y / u_res.y + 0.16 * (f - 0.5); // 0 at the top, edges wobble a little
  vec3 light = mix(u_c[0], u_c[1], clamp(smoothstep(0.0, 0.2, w) + 1.5 * (f - 0.5), 0.0, 1.0));
  vec3 dark = mix(u_c[2], u_c[3], clamp(smoothstep(0.45, 1.0, w) + 1.4 * (r.x - 0.5), 0.0, 1.0));
  vec3 col = mix(light, dark, smoothstep(0.14, 0.32, w));
  col += 0.13 * smoothstep(0.58, 0.82, f) * smoothstep(0.3, 1.0, w); // soft gloss, never on the light top
  gl_FragColor = vec4(col, 1.0);
}`;
const VERTEX = "attribute vec2 p; void main() { gl_Position = vec4(p, 0.0, 1.0); }";

/** Liquid colour behind a card's content: a small fragment shader on a canvas that fills its parent. Colours follow
 * `score` and glide to a new score. It draws only while on screen; under prefers-reduced-motion it draws one still
 * frame. */
export default function LiquidBackdrop({ score }: { score: number }) {
  const ref = useRef<HTMLCanvasElement>(null);
  const target = useRef(paletteAt(score));
  const redraw = useRef<() => void>(null);
  useEffect(() => {
    target.current = paletteAt(score);
    redraw.current?.();
  }, [score]);

  useEffect(() => {
    const canvas = ref.current;
    const gl = canvas?.getContext("webgl", { antialias: false, alpha: false, powerPreference: "low-power" });
    if (!canvas) return;
    if (!gl) {
      canvas.style.display = "none"; // no WebGL: the card's own CSS mesh shows instead
      return;
    }
    const shader = (type: number, src: string) => {
      const s = gl.createShader(type)!;
      gl.shaderSource(s, src);
      gl.compileShader(s);
      return s;
    };
    const program = gl.createProgram()!;
    gl.attachShader(program, shader(gl.VERTEX_SHADER, VERTEX));
    gl.attachShader(program, shader(gl.FRAGMENT_SHADER, FRAGMENT));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
      // The card's CSS mesh stays visible underneath; say why, so a driver problem is not silent
      console.error("LiquidBackdrop shader:", gl.getProgramInfoLog(program), gl.isContextLost() ? "(context lost)" : "");
      canvas.style.display = "none";
      return;
    }
    gl.useProgram(program);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); // one triangle covers it
    const at = gl.getAttribLocation(program, "p");
    gl.enableVertexAttribArray(at);
    gl.vertexAttribPointer(at, 2, gl.FLOAT, false, 0, 0);
    const uRes = gl.getUniformLocation(program, "u_res");
    const uTime = gl.getUniformLocation(program, "u_time");
    const uC = gl.getUniformLocation(program, "u_c");

    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const start = performance.now();
    const shown = new Float32Array(target.current);
    let frame = 0;
    let visible = true;
    const draw = (now: number) => {
      // Glide toward the score's colours (about 1 s); under reduced motion jump straight there
      target.current.forEach((v, i) => (shown[i] = still ? v : shown[i] + (v - shown[i]) * 0.06));
      gl.uniform3fv(uC, shown);
      gl.uniform1f(uTime, still ? 8 : (now - start) / 1000);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      frame = !still && visible ? requestAnimationFrame(draw) : 0;
    };
    redraw.current = () => {
      if (!frame) draw(performance.now()); // still frame or off screen: show the new colours once
    };
    const fit = () => {
      const dpr = Math.min(window.devicePixelRatio, 1.5);
      canvas.width = Math.max(1, Math.round(canvas.clientWidth * dpr));
      canvas.height = Math.max(1, Math.round(canvas.clientHeight * dpr));
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform2f(uRes, canvas.width, canvas.height);
      if (!frame) draw(performance.now());
    };
    const size = new ResizeObserver(fit);
    size.observe(canvas);
    // Off screen (the phone page scrolled past it): stop drawing, resume when it comes back
    const seen = new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      if (visible && !frame && !still) frame = requestAnimationFrame(draw);
    });
    seen.observe(canvas);
    fit();
    return () => {
      cancelAnimationFrame(frame);
      size.disconnect();
      seen.disconnect();
      redraw.current = null;
      // No loseContext() here: React (strict mode, fast refresh) runs this effect again on the same canvas, and a lost
      // context cannot compile the shader any more. The browser frees it with the canvas
    };
  }, []);

  return <canvas ref={ref} aria-hidden className="absolute inset-0 size-full" />;
}
