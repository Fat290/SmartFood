# frontend/src/app/privacy

## Overview
The route `/privacy`. The page is a thin wrapper: the policy itself is the `Privacy` component in `src/components/ui/Privacy.tsx`, and its words are under `privacy` in both language files.

## Interface
- `PrivacyPage()` renders `Privacy`; `metadata` sets the page's title and description. [page.tsx:PrivacyPage] [page.tsx:metadata]

## Invariants
- The page stays public, without `AuthGate`: Google's sign-in screen links to it, and people read it before they have an account. [page.tsx:PrivacyPage]

## Side Effects
- None

## Verification
- Run: `cd frontend && pnpm tsc --noEmit && pnpm lint && pnpm test:cov`
- On this Windows machine start Vitest from PowerShell, not Git Bash.
