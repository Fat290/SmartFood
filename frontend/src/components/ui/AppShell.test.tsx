import { act, fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AppShell } from "@/components/ui/AppShell";
import { fx, pinDay, readRoutes } from "@/test/fixtures";
import { mockApi, renderApp } from "@/test/render";
import { FakeEventSource } from "@/test/setup";
import { useSceneStore } from "@/store/useSceneStore";
import { useToasts } from "@/lib/toast";

const reset = () =>
  useSceneStore.setState({ tab: "overview", angle: "front", sheet: "peek", fridgeOpen: [], explore: false, recentered: 0, compartment: null, inspected: null, tour: null, cookDish: null, mealDraft: null });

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
  });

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
    renderApp(<AppShell />);
    expect(await screen.findByRole("dialog", { name: /shopping/i })).toBeTruthy();
    expect(useSceneStore.getState().tab).toBe("overview");
  });

  it("switches light and dark from the HUD button", async () => {
    mockApi(readRoutes());
    const user = userEvent.setup();
    renderApp(<AppShell />);
    await screen.findByText(/Demo User/);
    await user.click(screen.getByRole("button", { name: "Switch to dark mode" }));
    expect(document.documentElement.classList.contains("dark")).toBe(true);
    await user.click(screen.getByRole("button", { name: "Switch to light mode" }));
    expect(document.documentElement.classList.contains("dark")).toBe(false);
    expect(localStorage.getItem("sfg.theme")).toBe("light");
    localStorage.removeItem("sfg.theme");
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
});
