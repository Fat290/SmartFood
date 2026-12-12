import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

// Tests Before Commit (root CLAUDE.md rule 6): `pnpm test:cov` fails under 80 % of lines.
// Left out of coverage: the generated API client and files that only draw WebGL (checked with real-GPU screenshots)
export default defineConfig({
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
  test: {
    environment: "jsdom",
    setupFiles: ["./src/test/setup.ts"],
    include: ["src/**/*.test.{ts,tsx}"],
    restoreMocks: true,
    testTimeout: 15000, // whole screens: user-event typing plus polling take a few seconds
    coverage: {
      provider: "v8",
      include: ["src/**/*.{ts,tsx}"],
      exclude: [
        "src/**/*.test.{ts,tsx}",
        "src/test/**",
        "src/lib/api/generated/**",
        "src/components/canvas/KitchenScene.tsx",
        "src/components/canvas/KitchenCanvas.tsx",
        "src/components/canvas/FridgeFoods.tsx",
      ],
      thresholds: { lines: 80 },
    },
  },
});
