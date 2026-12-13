# frontend

## Overview
The Smart Food Guardian web app: a Next.js (App Router) PWA with one main screen, a full-screen 3D kitchen with the interface floating over it. This contract covers the project's own configuration files, the service worker and offline page in `public/`, and links to the code below. `public/` has no contract file of its own because everything in it is served on the live site.

Server data comes from the FastAPI backend through a generated client; design tokens and rules are in `DESIGN.md`, working rules in `CLAUDE.md`.

## Interface
- Scripts `dev`, `build`, `start` run the app; `lint`, `test`, `test:cov` check it. [package.json:scripts]
- `pnpm gen:api` exports the backend schema to `openapi.json` (through uv in `../backend`) and regenerates the typed client in `src/lib/api/generated`. [package.json:gen:api] [openapi-ts.config.ts:output]
- `nextConfig` sets standalone output, `cacheComponents`, `partialPrefetching`, the allowed dev origins, the response headers and the Tailwind rule for Turbopack. [next.config.ts:nextConfig]
- Docker build args: `NEXT_PUBLIC_API_URL`, `NEXT_PUBLIC_GOOGLE_CLIENT_ID`, `NEXT_PUBLIC_VERSION`. The image serves port 3000. [Dockerfile:ARG] [Dockerfile:EXPOSE]
- The import alias `@/*` means `./src/*`, and Vitest repeats it. [tsconfig.json:paths] [vitest.config.mts:alias]
- Service worker events: `install` (caches the offline page), `activate` (drops old caches, takes over open pages), `fetch` (page navigations only), `push` (shows a reminder from `title`, `texts` by language, `body`, `url`), `notificationclick` (focuses or opens the app). [public/sw.js:addEventListener]
- `public/offline.html` is the self-contained "You are offline" page in English or Vietnamese. [public/offline.html:again]
- Static assets the code loads: `/models/kitchen_walkthrough.glb` with its light maps and panoramas, `/models/foods/*.glb`, `/models/kitchen_poster.webp`, the Draco decoder in `/draco/` (third-party), `/icons/` and `/demo/scan-sample.jpg`. [src/components/canvas/KitchenScene.tsx:MODEL_URL] [src/components/canvas/FridgeFoods.tsx:DRACO] [src/components/ui/AIScanner.tsx:SAMPLE_PHOTO]
- `public/blenders/` holds four old .blend files. No code loads them, but they are copied into the image and served like the rest of `public/`. [Dockerfile:/app/public]
- Code below this folder:
  - [src](./src/EGM.md): the application.
  - [scripts](./scripts/EGM.md): offline asset scripts (PWA icons, old Blender kitchen builders).

## Invariants
- Never hand-write types for backend responses and never edit the generated client: run `gen:api` after a schema change. [openapi-ts.config.ts:defineConfig] [eslint.config.mjs:globalIgnores]
- Any new external host must be added to the Content-Security-Policy. Images may come from this site, data and blob URLs, the API, Cloudinary, Open Food Facts and Google avatars; the only external script, style and frame origin is accounts.google.com. [next.config.ts:CSP]
- `'wasm-unsafe-eval'` must stay, or the 3D kitchen's decoder crashes the production page; `'unsafe-eval'` is for development only. [next.config.ts:CSP]
- `'unsafe-inline'` for scripts is a known shortcut: per-request nonces would turn off static and partial prerendering. [next.config.ts:CSP]
- No other site may frame the app, and only this site may use the camera; microphone and geolocation are blocked. [next.config.ts:SECURITY_HEADERS]
- `/sw.js` is served as JavaScript and never cached, so browsers always fetch the latest worker. [next.config.ts:headers]
- `output: "standalone"` is required: the image copies `.next/standalone` and starts `server.js` as the non-root user `node`. [next.config.ts:output] [Dockerfile:CMD]
- `NEXT_PUBLIC_*` values are compiled into the client bundle, so each domain needs its own image. [Dockerfile:ARG]
- `test:cov` fails below 80 % of lines. Only tests, `src/test`, the generated client, `KitchenScene.tsx`, `KitchenCanvas.tsx` and `FridgeFoods.tsx` are left out of coverage. [vitest.config.mts:thresholds] [vitest.config.mts:exclude]
- Raise the number in the cache name whenever `offline.html` changes, or phones keep the old page; everything in that page must stay inline. [public/sw.js:CACHE] [public/offline.html:style]
- Offline shows an error page only: no food data or photos are kept on the device, and API, image and script requests go straight to the network. [public/sw.js:OFFLINE]
- Activation must keep the `sfg-prefs` cache, where `src/lib/i18n.tsx` leaves the app language, because a worker cannot read localStorage. [public/sw.js:PREFS] [public/sw.js:language]
- The notification tag is the message body, so the same reminder sent twice replaces itself. [public/sw.js:tag]
- When a window is already open, a tapped notification focuses it and does not go to the notification's URL. [public/sw.js:matchAll]

## Side Effects
- Adds the security headers to every response. [next.config.ts:SECURITY_HEADERS]
- `gen:api` runs a backend Python script and rewrites `src/lib/api/generated`. [package.json:openapi:export]
- The service worker stores `/offline.html` in CacheStorage `sfg-offline-1`, deletes other old caches, and shows system notifications. [public/sw.js:CACHE] [public/sw.js:showNotification]
- The offline page reads localStorage `sfg.theme` and `sfg.locale`, and reloads when the connection returns. [public/offline.html:store]
- `next dev` lets phones on private addresses (`192.168.*.*`, `10.*.*.*`) load the app and, when no API URL is set, reach the API on port 8000. [next.config.ts:allowedDevOrigins] [next.config.ts:LAN_API]

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
