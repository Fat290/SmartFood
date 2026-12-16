# frontend/src/app

## Overview
The Next.js App Router folder: the main page, the root layout, the 404 page, the PWA manifest, the global stylesheet with the design tokens, and the client-side providers where every API answer passes through one interceptor.

## Interface
- `/`: `HomePage()` renders `AppShell` inside `AuthGate`, inside a `Suspense` with a skeleton. [page.tsx:HomePage]
- `RootLayout({ children })` sets the fonts (Be Vietnam Pro, Doto), the theme script and `Providers`; `metadata` and `viewport` set the title and the theme colour. [layout.tsx:RootLayout] [layout.tsx:viewport]
- `Providers({ children })` supplies TanStack Query and the language, and mounts `Toaster` and `LiquidGlass`. [providers.tsx:Providers]
- `manifest()` returns the PWA manifest with four shortcuts: `/?open=freshness` (Scan, freshness check), `/?open=expiring` (Fridge, expiring filter), `/?open=week` (this week's menu) and `/?open=meals`. [manifest.ts:manifest]
- `NotFoundPage()` is the 404 page. [not-found.tsx:NotFoundPage]
- Colour tokens: surfaces and text (`--color-canvas`, `--color-pill`, `--color-tile`, `--color-ink`, `--color-body`, `--color-muted`, `--color-lime`, `--color-paper`, `--color-coal`), and states (`--color-fresh`, `--color-semi`, `--color-rotten`, `--color-soon`, each with an `-ink` step for text). [globals.css:--color-canvas] [globals.css:--color-fresh-ink]
- Utilities for surfaces (`card`, `panel`, `glass`, `well`, `field`, `focus-ring`, `skeleton`) and gradients (`mesh-fresh`, `mesh-ripe`, `mesh-spoil`, `mesh-scan`), and the variants `dark` and `short` (a phone held sideways). [globals.css:card] [globals.css:mesh-fresh] [globals.css:short]
- Routes with their own contract:
  - [privacy](./privacy/EGM.md): the public privacy policy.
  - [version](./version/EGM.md): the version that is live now.

## Invariants
- `AppShell` must stay inside `AuthGate`, so a signed-out user gets the sign-in screen. [page.tsx:AuthGate]
- The `Suspense` on the main page is needed: the tabs read today's date, so the page renders per request. [page.tsx:Suspense]
- The interceptors are registered once per page: a hot reload ejects the old pair first, or every note would show twice. [providers.tsx:__sfgInterceptors]
- The result note of every write comes from this one interceptor; `GET` requests never show one. It reads a clone of the response, because the original goes to the caller. [providers.tsx:responseId] [providers.tsx:clone]
- A 401 while signed in signs the user out, and shows an error note only for paths that start with `/auth/`. [providers.tsx:setSignedIn]
- There is one `QueryClient` per tab, with a `staleTime` of 30 s and one retry. [providers.tsx:QueryClient]
- `suppressHydrationWarning` stays on the html and body elements: the theme script and browser extensions change them before React starts. [layout.tsx:suppressHydrationWarning]
- The Doto font is for figures, never for words. [layout.tsx:doto]
- Text in a state colour uses the `-ink` step, which keeps at least 4.5:1 contrast. [globals.css:--color-fresh-ink]
- `white` is a surface token that turns charcoal in dark mode: text that must stay white uses `--color-paper`, ink that must stay dark uses `--color-coal`. [globals.css:--color-paper] [globals.css:--color-coal]
- A card inside `.hud` or `.panel` must not add a second backdrop blur. [globals.css:.hud]
- The `short` variant and `SHORT` in `src/lib/useIsMobile.ts` must say the same sizes. [globals.css:short]
- A toast's bar runs for 5 s, also under reduced motion, because its end closes the note. [globals.css:.toast-bar]

## Side Effects
- Sets `Accept-Language` to the app's language on every call of the generated client. [providers.tsx:requestId]
- Shows toasts for the result of writes, and writes the signed-in flag on a 401. [providers.tsx:responseId]
- Registers the service worker `/sw.js` and starts the new-version watcher on mount. [providers.tsx:serviceWorker] [providers.tsx:watchVersion]
- Keeps the interceptor ids on `globalThis`. [providers.tsx:registered]
- Runs an inline script in the document head that adds the `dark` class before React loads. [layout.tsx:THEME_SCRIPT]

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
