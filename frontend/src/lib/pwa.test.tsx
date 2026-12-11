import { readFileSync } from "node:fs";
import { join } from "node:path";
import { act, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import manifest from "@/app/manifest";
import { GET } from "@/app/version/route";
import { InstallCard } from "@/components/ui/InstallApp";
import { Toaster } from "@/components/ui/Toaster";
import { isIos, openedAt, watchVersion } from "@/lib/pwa";
import { useToasts } from "@/lib/toast";
import { TAB_IDS } from "@/store/useSceneStore";
import { mockApi, renderApp } from "@/test/render";

const file = (name: string) => readFileSync(join(process.cwd(), "public", name), "utf8");
const ua = (value: string, touch = 0) => {
  vi.spyOn(navigator, "userAgent", "get").mockReturnValue(value);
  Object.defineProperty(navigator, "maxTouchPoints", { configurable: true, value: touch });
};

afterEach(() => {
  act(() => void window.dispatchEvent(new Event("appinstalled"))); // no prompt left over for the next test
  useToasts.setState({ list: [] });
  window.history.replaceState(null, "", "/");
});

describe("install", () => {
  it("offers nothing until the browser can install, then opens its dialog once", async () => {
    renderApp(<InstallCard />);
    expect(screen.queryByRole("button")).toBeNull();
    const prompt = vi.fn(async () => {});
    const event = Object.assign(new Event("beforeinstallprompt", { cancelable: true }), { prompt });
    act(() => void window.dispatchEvent(event));
    expect(event.defaultPrevented).toBe(true);
    await userEvent.click(screen.getByRole("button", { name: "Install app" }));
    expect(prompt).toHaveBeenCalledOnce();
    expect(screen.queryByRole("button", { name: "Install app" })).toBeNull();
  });

  it("explains the two taps on an iPhone and stays closed once closed", async () => {
    ua("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) Version/18.0 Safari/604.1", 5);
    const { unmount } = renderApp(<InstallCard />);
    expect(screen.getByText(/Add to Home Screen/)).toBeTruthy();
    await userEvent.click(screen.getByRole("button", { name: /^Close/ }));
    expect(screen.queryByText(/Add to Home Screen/)).toBeNull();
    unmount();
    renderApp(<InstallCard />);
    expect(screen.queryByText(/Add to Home Screen/)).toBeNull();
  });

  it("tells an iPad from a Mac by its touch screen", () => {
    const mac = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Version/18.0 Safari/605.1.15";
    ua(mac, 5);
    expect(isIos()).toBe(true);
    ua(mac, 0);
    expect(isIos()).toBe(false);
  });

  it("every shortcut on the icon opens something the app knows", () => {
    const targets = manifest().shortcuts!.map((s) => {
      window.history.replaceState(null, "", s.url);
      return openedAt()!;
    });
    expect(targets).toEqual(["scanner", "inventory", "cart"]);
    expect(targets.every((t) => t === "cart" || (TAB_IDS as string[]).includes(t))).toBe(true);
  });
});

describe("new version", () => {
  const back = () => document.dispatchEvent(new Event("visibilitychange")); // the app comes back on screen

  it("says so once, with a Reload button that stays", async () => {
    const calls = mockApi({ "GET /version": { version: "b" } });
    renderApp(<Toaster />);
    const stop = watchVersion("a")!;
    act(back);
    expect(await screen.findByText("A new version of the app is ready")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Reload", hidden: true })).toBeTruthy();
    expect(document.querySelector(".toast-bar")).toBeNull(); // no 5 s clock
    act(back);
    expect(calls).toHaveLength(1);
    stop();
  });

  it("keeps quiet on the same version, offline, and in development", async () => {
    const calls = mockApi({ "GET /version": { version: "a" } });
    const stop = watchVersion("a")!;
    back();
    await waitFor(() => expect(calls).toHaveLength(1));
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("offline")));
    back();
    await act(async () => {});
    expect(useToasts.getState().list).toEqual([]);
    stop();
    expect(watchVersion(undefined)).toBeUndefined();
    expect(await GET().json()).toEqual({ version: "" });
  });
});

describe("service worker", () => {
  /** public/sw.js run against a stand-in worker scope; returns its listeners. */
  function worker(fetchImpl: () => Promise<unknown>) {
    const on: Record<string, (e: unknown) => void> = {};
    const add = vi.fn(async () => {});
    const caches = { open: async () => ({ add }), keys: async () => ["sfg-offline-0", "sfg-offline-1"], delete: vi.fn(async () => true), match: async (url: string) => `cached ${url}` };
    const self = { addEventListener: (type: string, fn: (e: unknown) => void) => (on[type] = fn), skipWaiting: vi.fn(), clients: { claim: vi.fn(async () => {}) } };
    new Function("self", "caches", "fetch", "Request", file("sw.js"))(self, caches, fetchImpl, class { constructor(public url: string) {} });
    return { on, add, caches };
  }
  const open = async (w: ReturnType<typeof worker>, mode: string) => {
    let answer: Promise<unknown> | undefined;
    w.on.fetch({ request: { mode }, respondWith: (p: Promise<unknown>) => (answer = p) });
    return answer;
  };

  it("keeps only the offline page and drops older copies", async () => {
    const w = worker(async () => "live");
    const waits: Promise<unknown>[] = [];
    const event = { waitUntil: (p: Promise<unknown>) => waits.push(p) };
    w.on.install(event);
    w.on.activate(event);
    await Promise.all(waits);
    expect(w.add).toHaveBeenCalledExactlyOnceWith(expect.objectContaining({ url: "/offline.html" }));
    expect(w.caches.delete).toHaveBeenCalledExactlyOnceWith("sfg-offline-0");
  });

  it("shows it only when a page cannot be reached; the API is never touched", async () => {
    expect(await open(worker(async () => "live"), "navigate")).toBe("live");
    const down = worker(async () => Promise.reject(new TypeError("offline")));
    expect(await open(down, "navigate")).toBe("cached /offline.html");
    expect(await open(down, "cors")).toBeUndefined();
  });

  it("the offline page loads nothing else: there is no network to load it from", () => {
    expect(file("offline.html")).not.toMatch(/(src|href)=|url\(|@import/);
  });
});
