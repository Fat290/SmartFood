// Shared test helpers: render inside the app's providers, and answer the API from a table instead of the network
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import type { ReactElement } from "react";
import { vi } from "vitest";
import { I18nProvider, type Locale } from "@/lib/i18n";

/** Render with React Query (no retries, nothing cached between tests) and the app's messages in `locale`. */
export function renderApp(ui: ReactElement, { locale = "en" as Locale } = {}) {
  localStorage.setItem("sfg.locale", locale);
  const client = new QueryClient({ defaultOptions: { queries: { retry: false, gcTime: 0 }, mutations: { retry: false } } });
  return { client, ...render(<QueryClientProvider client={client}>
    <I18nProvider>{ui}</I18nProvider>
  </QueryClientProvider>) };
}

export type Call = { method: string; path: string; query: URLSearchParams; body: unknown };
type Answer = unknown | ((call: Call) => unknown);

/** A reply with a status other than 200. */
export const status = (code: number, body: unknown = {}) => ({ __status: code, body });

/** A server-sent event stream (the assistant's replies): one `data:` line per event. */
export const sse = (events: unknown[]) =>
  new Response(events.map((e) => `data: ${JSON.stringify(e)}

`).join(""), { headers: { "Content-Type": "text/event-stream" } });

/** Click every enabled button inside `root` once (a sweep through a screen's controls); returns how many. */
export async function sweep(root: HTMLElement, skip: RegExp = /^$/) {
  const { fireEvent, act } = await import("@testing-library/react");
  let n = 0;
  for (const b of [...root.querySelectorAll<HTMLButtonElement>("button:not([disabled])")]) {
    if (!b.isConnected || skip.test(b.getAttribute("aria-label") ?? b.textContent ?? "")) continue;
    await act(async () => {
      fireEvent.click(b);
    });
    n++;
  }
  return n;
}

/** Stub fetch: `routes` maps "GET /inventory/items" (the path after /api/v1, no query) to a JSON body, a function of
 * the call, or `status(code, body)`. An unlisted route answers 404. Returns every call made, in order. */
export function mockApi(routes: Record<string, Answer> = {}) {
  const calls: Call[] = [];
  vi.stubGlobal(
    "fetch",
    vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
      const req = input instanceof Request ? input : new Request(new URL(String(input), location.href), init); // relative: /demo files
      const url = new URL(req.url);
      const path = url.pathname.replace(/^\/api\/v1/, "");
      const text = req.method === "GET" || req.method === "HEAD" ? "" : await req.clone().text();
      let body: unknown = text;
      try {
        body = text ? JSON.parse(text) : undefined;
      } catch {
        // form data (photo uploads) stays as text
      }
      const call = { method: req.method, path, query: url.searchParams, body };
      calls.push(call);
      const key = Object.keys(routes).find((k) => {
        const [m, p] = k.split(" ");
        return m === req.method && new RegExp(`^${p.replace(/:[^/]+/g, "[^/]+")}$`).test(path);
      });
      if (!key) return Response.json({ detail: `no mock for ${req.method} ${path}` }, { status: 404 });
      const answer = routes[key];
      const value = typeof answer === "function" ? await (answer as (c: Call) => unknown)(call) : answer;
      if (value instanceof Response) return value;
      if (value && typeof value === "object" && "__status" in value) {
        const v = value as { __status: number; body: unknown };
        return v.__status === 204 ? new Response(null, { status: 204 }) : Response.json(v.body, { status: v.__status });
      }
      return value === undefined ? new Response(null, { status: 204 }) : Response.json(value);
    }),
  );
  return calls;
}

/** Stand-in 2D and WebGL contexts for one test (setup.ts puts the null one back): every call is recorded in `drawn`
 * and answers something harmless, so drawing code runs to the end. */
export function fakeCanvas() {
  const drawn: string[] = [];
  const fake = (answers: Record<string, unknown>) =>
    new Proxy({} as Record<string | symbol, unknown>, {
      get: (own, key) =>
        key in own
          ? own[key]
          : (...args: unknown[]) => {
              drawn.push(String(key));
              const a = answers[key as string];
              return typeof a === "function" ? a(...args) : (a ?? 1);
            },
      set: (own, key, value) => ((own[key] = value), true),
    });
  const pixels = (w: number, h: number) => ({ width: w, height: h, data: new Uint8ClampedArray(w * h * 4).fill(200) });
  HTMLCanvasElement.prototype.getContext = function (kind: string) {
    return kind === "2d"
      ? fake({ measureText: (t: string) => ({ width: t.length * 7 }), createImageData: pixels, getImageData: (_x: number, _y: number, w: number, h: number) => pixels(w, h) })
      : fake({ getProgramParameter: true, getShaderParameter: true });
  } as never;
  return drawn;
}
