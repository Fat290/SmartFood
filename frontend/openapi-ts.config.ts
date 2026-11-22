import { defineConfig } from "@hey-api/openapi-ts";

// `pnpm gen:api`: backend schema (openapi.json, written by backend/scripts/export_openapi.py) -> typed SDK and
// TanStack Query options. Never hand-write backend response types (CLAUDE.md rule 2); regenerate after a schema change
export default defineConfig({
  input: "./openapi.json",
  output: "src/lib/api/generated",
  plugins: [
    { name: "@hey-api/client-fetch", runtimeConfigPath: "./src/lib/api/client-config" },
    "@tanstack/react-query",
  ],
});
