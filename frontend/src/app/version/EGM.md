# frontend/src/app/version

## Overview
The route `GET /version`. An open page asks it now and then whether a newer build is live.

## Interface
- `GET()` returns JSON `{ version }`, taken from `NEXT_PUBLIC_VERSION`, or an empty string when it is not set. [route.ts:GET]

## Invariants
- Keep the key `version`: `watchVersion` compares it with the version compiled into the open page. [route.ts:GET] [../../lib/pwa.ts:watchVersion]

## Side Effects
- None

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
