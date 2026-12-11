// The deploy config (rule 6): the production headers, and the compose / Caddy files the VPS runs
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it, vi } from "vitest";

const root = (file: string) => readFileSync(join(process.cwd(), "..", file), "utf8").replaceAll("\r", ""); // vitest runs in frontend/

describe("deploy config", () => {
  it("production CSP lets the meshopt decoder compile WebAssembly but allows no JS eval", async () => {
    vi.stubEnv("NODE_ENV", "production");
    vi.resetModules();
    const config = (await import("../../next.config")).default;
    expect(config.output).toBe("standalone");
    const rules = await config.headers!();
    const csp = rules[0].headers.find((h) => h.key === "Content-Security-Policy")!.value;
    expect(csp).toContain("'wasm-unsafe-eval'");
    expect(csp).not.toContain("'unsafe-eval'");
    expect(csp).toContain("frame-ancestors 'none'");
    vi.unstubAllEnvs();
  });

  it("only Caddy publishes ports; the database stays inside the compose network", () => {
    const services = root("docker-compose.prod.yml").split(/\n(?= {2}\w[\w-]*:\n)/);
    const withPorts = services.filter((s) => /\n {4}ports:/.test(s)).map((s) => s.trim().split(":")[0]);
    expect(withPorts).toEqual(["caddy"]);
  });

  it("every NEXT_PUBLIC value the image takes is given by the workflow, the version included", () => {
    const args = [...root("frontend/Dockerfile").matchAll(/^ARG (\w+)$/gm)].map((m) => m[1]);
    expect(args).toContain("NEXT_PUBLIC_VERSION");
    const workflow = root(".github/workflows/ci.yml");
    for (const arg of args) expect(workflow).toContain(`${arg}=`);
  });

  it("Caddy does not compress /api, which would hold back the assistant's server-sent events", () => {
    const caddy = root("Caddyfile");
    const api = caddy.slice(caddy.indexOf("handle /api/*"), caddy.indexOf("}", caddy.indexOf("handle /api/*")));
    expect(api).toContain("reverse_proxy backend:8000");
    expect(api).not.toContain("encode");
  });
});
