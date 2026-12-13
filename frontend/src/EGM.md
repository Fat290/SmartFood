# frontend/src

## Overview
All application code. A request for `/` goes through the root layout and `Providers` in `app`, then the sign-in gate, then `AppShell` in `components/ui`, which draws the 3D kitchen (`components/canvas`) and one panel per tab. Server data lives in TanStack Query through the generated client in `lib/api`; `store` holds the food view model and what is open on screen.

Two folders hold no code contract: `i18n` has the English and Vietnamese texts (`en.json`, `vi.json`), loaded by `lib/i18n.tsx`, and `test` has the Vitest setup, render helper and API fixtures.

## Subdirectories & Boundaries
- app: [./app/EGM.md](./app/EGM.md) - Routes, root layout, design tokens, PWA manifest, and the providers with the API interceptors.
- components: [./components/EGM.md](./components/EGM.md) - Every React component: the 3D kitchen, the Fridge tab, and the rest of the interface.
- lib: [./lib/EGM.md](./lib/EGM.md) - Helpers without a screen of their own: session flag, language, theme, motion, notes, week-menu rules, PWA, API client settings.
- store: [./store/EGM.md](./store/EGM.md) - The food list and its actions over TanStack Query, and the Zustand store of tabs, camera stations and open panes.

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
