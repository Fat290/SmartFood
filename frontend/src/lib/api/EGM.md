# frontend/src/lib/api

## Overview
Settings of the API client. The client itself is the subfolder `generated/`: code written by `pnpm gen:api` from `openapi.json` (typed functions in `sdk.gen.ts`, response types in `types.gen.ts`, TanStack Query options in `@tanstack/react-query.gen.ts`). It is never edited by hand and has no contract of its own.

## Interface
- `API_URL`: the backend's address. `NEXT_PUBLIC_API_URL` if set, else port 8000 on the machine the page came from. [client-config.ts:API_URL]
- `createClientConfig(config)`: the settings the generated client loads at start. [client-config.ts:createClientConfig]

## Invariants
- Never edit `generated/`, and never hand-write types for backend responses: change the backend schema and run `pnpm gen:api`. [../../../openapi-ts.config.ts:defineConfig]
- Generated paths already carry `/api/v1`, so `API_URL` must not. [client-config.ts:createClientConfig]
- Every request keeps `credentials: "include"`, so the httpOnly session cookie is sent. [client-config.ts:credentials]
- The fallback uses the page's own host name, not localhost, so a phone on Wi-Fi reaches the PC's backend. [client-config.ts:API_URL]

## Side Effects
- Every call of the generated client goes to `API_URL` with cookies. [client-config.ts:createClientConfig]
- A 401 outside /auth, or on its two routes for someone signed in (sessions, change-password), renews the session once (one renewal at a time) and the request is sent again; the app sees a 401 only when the session is over. A renewal failing for another reason is passed on as that failure. [client-config.ts:fetchSignedIn] [client-config.ts:renewSession]
- Reads the page's address when the module loads in the browser. [client-config.ts:API_URL]

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
