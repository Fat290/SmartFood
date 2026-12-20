import type { NextConfig } from "next";

// sec-5.3 (2026-11-26): where the page may load code, styles, images and API calls from.
// shortcut: scripts keep 'unsafe-inline' because Next.js inlines its RSC payload scripts and a per-request nonce
// would turn off the static / partial prerendering (cacheComponents); move to nonces if the pages become dynamic
const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const DEV = process.env.NODE_ENV !== "production";
// Dev on a phone over Wi-Fi (http://192.168.x.x:3000): the API is the same machine on port 8000 (client-config.ts)
const LAN_API = DEV && !process.env.NEXT_PUBLIC_API_URL ? " http://*:8000" : "";
const CSP = [
  "default-src 'self'",
  // wasm-unsafe-eval: the 3D kitchen's meshopt decoder compiles WebAssembly (without it the production page crashes;
  // dev hid it behind unsafe-eval). It allows wasm only, not JS eval
  `script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval'${DEV ? " 'unsafe-eval'" : ""} https://accounts.google.com`, // dev: React refresh evals
  "style-src 'self' 'unsafe-inline' https://accounts.google.com",
  // Photos: blob previews, local media from the backend, Cloudinary, Open Food Facts product shots, Google avatars,
  // recipe library photos (TheMealDB, Bách hoá Xanh)
  `img-src 'self' data: blob: ${API}${LAN_API} https://res.cloudinary.com https://images.openfoodfacts.org https://*.googleusercontent.com https://www.themealdb.com https://cdn.tgdd.vn https://cdnv2.tgdd.vn`,
  // blob: the 3D kitchen's GLB textures and the scan photo preview are read back from blob URLs; dev: hot reload socket
  `connect-src 'self' blob: ${API}${LAN_API} https://accounts.google.com${DEV ? " ws: wss:" : ""}`,
  "frame-src https://accounts.google.com", // the Google sign-in button and popup
  "font-src 'self' data:",
  "worker-src 'self' blob:",
  "manifest-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'", // no other site may frame the app (clickjacking)
].join("; ");
const SECURITY_HEADERS = [
  { key: "Content-Security-Policy", value: CSP },
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
  { key: "Permissions-Policy", value: "camera=(self), microphone=(), geolocation=()" },
];

const nextConfig: NextConfig = {
  /* config options here */
  // Docker image (deploy-5.0): .next/standalone holds a minimal server.js with only the node_modules it needs
  output: "standalone",
  cacheComponents: true,
  // next dev serves its client code only to localhost unless listed: a phone on the home Wi-Fi got the server HTML but
  // no JS, so the app stayed on its loading skeleton (the 3D kitchen never loaded). Private LAN addresses only
  allowedDevOrigins: ["192.168.*.*", "10.*.*.*"],
  partialPrefetching: true,
  // Service worker (PWA guide): always fetch the latest version, served as JavaScript
  async headers() {
    return [
      { source: "/:path*", headers: SECURITY_HEADERS },
      {
        source: "/sw.js",
        headers: [
          { key: "Content-Type", value: "application/javascript; charset=utf-8" },
          { key: "Cache-Control", value: "no-cache, no-store, must-revalidate" },
        ],
      },
    ];
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
