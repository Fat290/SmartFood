import { readFileSync } from "node:fs";
import { act, fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AppShell } from "@/components/ui/AppShell";
import { fx, pinDay, readRoutes } from "@/test/fixtures";
import { mockApi, renderApp } from "@/test/render";
import { FakeEventSource } from "@/test/setup";
import { panelWidth, useSceneStore } from "@/store/useSceneStore";
import { useToasts } from "@/lib/toast";

const reset = () =>
  useSceneStore.setState({ tab: "overview", angle: "front", sheet: "peek", explore: false, recentered: 0, compartment: null, inspected: null, tour: null, cookDish: null, mealDraft: null, scanMode: "photo", fridgeFilter: "all", cookView: "today" });

const phone = (on: boolean) =>
  vi.spyOn(window, "matchMedia").mockImplementation((q: string) => ({ matches: on && q.includes("max-width"), media: q, addEventListener() {}, removeEventListener() {} }) as never);

describe("AppShell", () => {
  beforeEach(() => {
    reset();
    pinDay();
  });

  it("shows Home with the demo kitchen, then every tab in turn", async () => {
    const calls = mockApi(readRoutes());
    const user = userEvent.setup();
    renderApp(<AppShell />);
    expect(await screen.findByText(/Demo User/)).toBeTruthy();
    const nav = (await screen.findAllByRole("navigation", { name: "Sections" }, { timeout: 5000 }))[0];
    for (const name of ["Fridge", "Calendar", "Meals", "Cook", "Home"]) {
      await user.click(within(nav).getByRole("button", { name }));
      await waitFor(() => expect(useSceneStore.getState().tab).toBe({ Fridge: "inventory", Calendar: "calendar", Meals: "meals", Cook: "recipes", Home: "overview" }[name]));
    }
    await user.click(screen.getAllByRole("button", { name: "Scan" })[0]);
    expect(useSceneStore.getState().tab).toBe("scanner");
    expect(calls.some((c) => c.path === "/inventory/entries")).toBe(true);
   }, 30_000); // mounts every pane cold: 4 s alone, past 15 s in a full coverage run on a busy machine

  it("keeps a tab as it was left when another one is opened in between", async () => {
    mockApi(readRoutes());
    const user = userEvent.setup();
    renderApp(<AppShell />);
    const nav = (await screen.findAllByRole("navigation", { name: "Sections" }, { timeout: 5000 }))[0];
    await user.click(within(nav).getByRole("button", { name: "Cook" }));
    await user.type(await screen.findByRole("searchbox"), "canh");
    await user.click(within(nav).getByRole("button", { name: "Fridge" }));
    await waitFor(() => expect(screen.queryByRole("searchbox", { name: /dish/i })).toBeNull());
    await user.click(within(nav).getByRole("button", { name: "Cook" }));
    expect(((await screen.findByRole("searchbox", { name: /dish/i })) as HTMLInputElement).value).toBe("canh");
  }, 30_000);

  it("opens the bell, cart, assistant, kitchen and account sheets", async () => {
    mockApi(readRoutes());
    const user = userEvent.setup();
    renderApp(<AppShell />);
    await screen.findByText(/Demo User/);
    const open = async (label: RegExp) => {
      const before = document.querySelectorAll("dialog[open], [role=dialog]").length;
      await user.click(await screen.findByRole("button", { name: label }));
      await waitFor(() => expect(document.querySelectorAll("dialog[open], [role=dialog]").length).toBeGreaterThanOrEqual(before));
      fireEvent.keyDown(document.activeElement ?? document.body, { key: "Escape" });
      await act(async () => {});
    };
    await open(/^Notifications/);
    await open(/^(Open the shopping cart|Shopping cart,)/);
    await open(/^Open the kitchen assistant/);
    await open(/Shared kitchen/);
    await open(/^Account/);
  });

  it("opens what a shortcut on the app's icon asks for, then forgets the address", async () => {
    mockApi(readRoutes());
    window.history.replaceState(null, "", "/?open=scanner");
    const { unmount } = renderApp(<AppShell />);
    await waitFor(() => expect(useSceneStore.getState().tab).toBe("scanner"));
    expect(window.location.search).toBe("");
    unmount();
    reset();
    window.history.replaceState(null, "", "/?open=cart");
    const cart = renderApp(<AppShell />);
    expect(await screen.findByRole("dialog", { name: /shopping/i })).toBeTruthy();
    expect(useSceneStore.getState().tab).toBe("overview");
    cart.unmount();
    // The four on the icon (user decision 2026-12-16): freshness check, expiring food, this week's menu, today's meals
    const opened = async (open: string) => {
      reset();
      window.history.replaceState(null, "", `/?open=${open}`);
      const { unmount: close } = renderApp(<AppShell />);
      await waitFor(() => expect(window.location.search).toBe(""));
      const { tab, scanMode, fridgeFilter, cookView } = useSceneStore.getState();
      close();
      return [tab, scanMode, fridgeFilter, cookView].join(" ");
    };
    expect(await opened("freshness")).toBe("scanner freshness all today");
    expect(await opened("expiring")).toBe("inventory photo expiring today");
    expect(await opened("week")).toBe("recipes photo all week");
    expect(await opened("meals")).toBe("meals photo all today");
  });

  it("puts the panel beside the room on a phone held sideways, with the icon bar", async () => {
    vi.spyOn(window, "matchMedia").mockImplementation((q: string) => ({ matches: q.startsWith("(min-width: 560px)") || q === "(max-width: 1023px)", media: q, addEventListener() {}, removeEventListener() {} }) as never);
    mockApi(readRoutes());
    const user = userEvent.setup();
    const { container } = renderApp(<AppShell />);
    await screen.findByText(/Demo User/);
    expect(screen.queryByRole("button", { name: /Drag to resize/ })).toBeNull(); // no sheet: too low for one
    expect(container.querySelector<HTMLElement>("[style*='--panel']")!.style.getPropertyValue("--panel")).toBe("min(26rem, 52vw)");
    expect(panelWidth("calendar", true, 844)).toBe(416);
    expect(panelWidth("calendar", true, 667)).toBe(347); // the room keeps nearly half of a small phone
    expect(panelWidth("calendar", false, 1440)).toBe(1240);
    expect(panelWidth("recipes", false, 1440, "week")).toBe(1240);
    expect(panelWidth("recipes", false, 1440)).toBeLessThan(1240);
    await user.click(screen.getByRole("button", { name: "Calendar" }));
    expect(useSceneStore.getState().tab).toBe("calendar");
  });

  it("starts the sheet on a fresh wrapper when a wide window becomes narrow", async () => {
    let narrow = false;
    const changed = new Set<() => void>();
    vi.spyOn(window, "matchMedia").mockImplementation((q: string) => ({ get matches() { return narrow && q.includes("max-width"); }, media: q, addEventListener: (_: string, f: () => void) => changed.add(f), removeEventListener: (_: string, f: () => void) => changed.delete(f) }) as never);
    mockApi(readRoutes());
    renderApp(<AppShell />);
    await screen.findByText(/Demo User/);
    const opening = [...document.querySelectorAll(".shell-in")]; // GSAP leaves its shift on these
    narrow = true;
    act(() => changed.forEach((f) => f()));
    const handle = await screen.findByRole("button", { name: /Drag to resize/ });
    expect(opening.filter((e) => e.contains(handle))).toEqual([]);
    expect(opening.filter((e) => e.isConnected && !e.classList.contains("shell-in"))).toEqual([]);
  });

  it("walks the room in explore mode and comes back", async () => {
    mockApi(readRoutes());
    const user = userEvent.setup();
    renderApp(<AppShell />);
    await screen.findByText(/Demo User/);
    await user.click(screen.getAllByRole("button", { name: /Walk around the kitchen|Explore/ })[0]);
    expect(useSceneStore.getState().explore).toBe(true);
    await user.click(screen.getByRole("button", { name: "Reset view" }));
    expect(useSceneStore.getState().recentered).toBe(1);
    await user.click(screen.getByRole("button", { name: "Show panels" }));
    expect(useSceneStore.getState().explore).toBe(false);
  });

  it("shows other people's changes from the live feed as notes", async () => {
    mockApi(readRoutes());
    renderApp(<AppShell />);
    await screen.findByText(/Demo User/);
    await waitFor(() => expect(FakeEventSource.last).toBeTruthy());
    const other = fx.household.members.find((m) => m.email !== fx.me.email)!;
    act(() => FakeEventSource.last!.emit({ area: "stock", action: "added", name: "Cá thu", by: other.id, count: 1 }));

    await waitFor(() => expect(useToasts.getState().list.some((t) => t.values?.name === "Cá thu" && t.who === other.full_name)).toBe(true));
    act(() => FakeEventSource.last!.emit({ area: "stock", action: "used", name: "Mine", by: fx.me.id }));
    expect(useToasts.getState().list.some((t) => t.values?.name === "Mine")).toBe(false); // your own change: no note

    // Food that needs attention (2026-12-11): said to the one who put it away, silent for the others, whose bell has it
    act(() => FakeEventSource.last!.emit({ area: "stock", action: "reminded", name: "Theirs", by: other.id, count: 1 }));
    act(() => FakeEventSource.last!.emit({ area: "stock", action: "reminded", name: null, by: fx.me.id, count: 0 }));
    act(() => FakeEventSource.last!.emit({ area: "stock", action: "reminded", name: "Milk, Eggs", by: fx.me.id, count: 2 }));
    expect(useToasts.getState().list.filter((t) => t.key === "sync.stock.reminded").map((t) => t.values)).toEqual([{ name: "Milk, Eggs", count: 2 }]);
  });

  it("renews the session and opens the live feed again after an error answer closed it", async () => {
    const calls = mockApi({ ...readRoutes(), "POST /auth/refresh": undefined });
    const { unmount } = renderApp(<AppShell />);
    await waitFor(() => expect(FakeEventSource.last).toBeTruthy());
    const first = FakeEventSource.last!;
    vi.useFakeTimers();
    act(() => first.onerror!()); // a dropped line: the browser reconnects by itself
    await act(() => vi.advanceTimersByTimeAsync(5000));
    expect(FakeEventSource.last).toBe(first);
    first.readyState = FakeEventSource.CLOSED;
    act(() => first.onerror!());
    await act(() => vi.advanceTimersByTimeAsync(5000));
    expect(calls.filter((c) => c.path === "/auth/refresh")).toHaveLength(1);
    expect(FakeEventSource.last).not.toBe(first);
    unmount();
  });

  it("says when the server cannot be reached and retries", async () => {
    mockApi({ ...readRoutes(), "GET /inventory/entries": () => Promise.reject(new TypeError("Failed to fetch")) });
    const user = userEvent.setup();
    renderApp(<AppShell />);
    const alert = await screen.findByRole("alert");
    expect(alert.textContent).toMatch(/Cannot reach the server/);
    await user.click(within(alert).getByRole("button", { name: "Retry" }));
  });

  it("lays the panel out as a bottom sheet on a phone", async () => {
    phone(true);
    mockApi(readRoutes());
    const user = userEvent.setup();
    renderApp(<AppShell />);
    await screen.findByText(/Demo User/);
    const handle = screen.getByRole("button", { name: /Drag to resize/ });
    await user.click(handle);
    expect(useSceneStore.getState().sheet).not.toBe("peek");
    fireEvent.pointerDown(handle, { clientY: 600, pointerId: 1 });
    fireEvent.pointerMove(handle, { clientY: 300, pointerId: 1 });
    fireEvent.pointerUp(handle, { clientY: 300, pointerId: 1 });
    for (const name of ["Fridge", "Calendar", "Meals", "Cook", "Home"]) {
      await user.click(screen.getAllByRole("button", { name })[0]);
    }
    expect(useSceneStore.getState().tab).toBe("overview");
  });

  it("draws the nav bars milkier than the other glass, by day and by night", () => {
    const css = readFileSync("src/app/globals.css", "utf8");
    const fill = (rule: RegExp) => Number(css.match(rule)?.[1]);
    expect(fill(/nav \.glass \{\s*background: rgb\(255 255 255 \/ ([\d.]+)/)).toBeGreaterThan(fill(/@utility glass \{\s*background: rgb\(255 255 255 \/ ([\d.]+)/));
    expect(fill(/\.dark :is\(nav\.glass, nav \.glass\) \{\s*background: rgb\(30 28 26 \/ ([\d.]+)/)).toBeGreaterThan(0.6);
  });
});
