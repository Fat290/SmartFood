# frontend/src/components

## Overview
Every React component of the app, in three groups. `ui` holds the shell and almost every screen; it mounts `canvas` once behind the interface and shows `fridge` as the Fridge tab. The groups talk to each other mainly through the two stores in `src/store`, not through props.

## Subdirectories & Boundaries
- canvas: [./canvas/EGM.md](./canvas/EGM.md) - The WebGL parts: the 3D kitchen with its moving doors and real foods, and the animated colour background.
- fridge: [./fridge/EGM.md](./fridge/EGM.md) - The Fridge tab: compartments, food list, inspector, health score.
- ui: [./ui/EGM.md](./ui/EGM.md) - The app shell, sign-in, scanner, calendar, meals, cooking, week menu, shopping, reminders, assistant and settings.

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
