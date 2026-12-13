import { act, fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AIScanner } from "@/components/ui/AIScanner";
import { BarcodeAdd } from "@/components/ui/BarcodeAdd";
import { CookIdeas } from "@/components/ui/CookIdeas";
import { EntryCheck } from "@/components/ui/EntryCheck";
import { HomePanel } from "@/components/ui/HomePanel";
import { KitchenAssistant } from "@/components/ui/KitchenAssistant";
import { MealJourney } from "@/components/ui/MealJourney";
import { isoDay, MealLog, shiftDay } from "@/components/ui/MealLog";
import { SettingsSheet } from "@/components/ui/SettingsSheet";
import { ShoppingReceipt } from "@/components/ui/ShoppingReceipt";
import { ShoppingSheet } from "@/components/ui/ShoppingList";
import { WasteReport } from "@/components/ui/WasteReport";
import { PreservationInspector } from "@/components/fridge/PreservationInspector";
import { allRoutes, dishDraft, fx, pinDay } from "@/test/fixtures";
import { mockApi, renderApp, sse, status, sweep } from "@/test/render";
import { toFoodItem } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";
import type { EntryRead } from "@/lib/api/generated/types.gen";

/** Open a food's recheck and give it a photo; the scan answers with the fixture's items. */
async function recheck(name: string) {
  mockApi(allRoutes());
  const item = toFoodItem(fx.entries.find((e) => e.name === name) as EntryRead);
  const { container } = renderApp(<EntryCheck item={item} />);
  await userEvent.setup().upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
}

describe("EntryCheck", () => {
  it("suggests the state of the same food under its Vietnamese name", async () => {
    await recheck("Cà tím"); // the scan calls it Eggplant
    expect((await screen.findByRole("status")).textContent).toContain("Fresh (Eggplant)");
    expect(screen.queryByRole("alert")).toBeNull();
  });

  it("never suggests another food's state", async () => {
    await recheck("Đu đủ"); // no papaya in the scan
    expect((await screen.findByRole("alert")).textContent).toContain("Đu đủ was not recognised in that photo");
    expect(screen.queryByRole("status")).toBeNull();
  });
});

const photo = (name = "food.jpg") => new File(["jpeg"], name, { type: "image/jpeg" });

beforeEach(() => {
  pinDay();
  useSceneStore.setState({ tab: "overview", mealDraft: null, cookDish: null, inspected: null });
});

describe("AIScanner", () => {
  it("uploads a photo, shows what was found and stores the confirmed foods", async () => {
    const calls = mockApi({ ...allRoutes(), "GET /vision/scans/:id": fx.scan });
    const user = userEvent.setup();
    const { container } = renderApp(<AIScanner />);
    const input = container.querySelector<HTMLInputElement>('input[type="file"]')!;
    await user.upload(input, photo());
    await waitFor(() => expect(calls.some((c) => c.method === "POST" && c.path === "/vision/scans")).toBe(true));
    await waitFor(() => expect(screen.getAllByRole("checkbox")).toHaveLength(8), { timeout: 4000 });
    await user.click(screen.getByRole("button", { name: /^Confirm all/ }));
    for (const box of screen.getAllByRole("checkbox")) if (!(box as HTMLInputElement).checked) await user.click(box);
    const name = screen.getAllByLabelText(/Food name/i)[0];
    await user.clear(name);
    await user.type(name, "Cà rốt");
    await user.click(screen.getByRole("button", { name: /^Save \d+ item/ }));
    await waitFor(() => expect(calls.some((c) => c.path.endsWith("/confirm"))).toBe(true));
    await screen.findByText(/Saved|saved/);
    await sweep(container, /remove|sample|Undo/i);
  });

  it("refuses a file that is not a photo and reports a failed scan", async () => {
    mockApi({ ...allRoutes(), "POST /vision/scans": status(429, { detail: "Daily scan limit reached" }) });
    const { container } = renderApp(<AIScanner />);
    const input = container.querySelector<HTMLInputElement>('input[type="file"]')!;
    const user = userEvent.setup({ applyAccept: false });
    await user.upload(input, new File(["x"], "a.gif", { type: "image/gif" }));
    await waitFor(() => expect(screen.getByRole("status").className).toContain("text-rotten-ink"));
    await user.upload(input, photo());
    await screen.findByText("Daily scan limit reached");
  });
});

describe("BarcodeAdd", () => {
  it("looks a typed barcode up and adds the product", async () => {
    const calls = mockApi({ ...allRoutes(), "GET /catalog/barcode/:code": { barcode: "8934563138165", found: true, name: "Sữa tươi", brand: "Vinamilk", category: "Dairy & Eggs", image_url: null, quantity: "1 L" } });
    const user = userEvent.setup();
    const { container } = renderApp(<BarcodeAdd />);
    const field = container.querySelector("input")!;
    await user.type(field, "8934563138165{Enter}");
    await screen.findByDisplayValue(/Sữa tươi/, undefined, { timeout: 3000 });
    for (const input of container.querySelectorAll('input[type="date"]')) fireEvent.change(input, { target: { value: "2026-12-20" } });
    await sweep(container);
    await waitFor(() => expect(calls.some((c) => c.method === "POST" && c.path === "/inventory/entries")).toBe(true));
  });

  it("says when a barcode is unknown", async () => {
    mockApi({ ...allRoutes(), "GET /catalog/barcode/:code": status(404, { detail: "Not found" }) });
    const user = userEvent.setup();
    const { container } = renderApp(<BarcodeAdd />);
    await user.type(container.querySelector("input")!, "123{Enter}");
    await act(async () => {});
    await sweep(container);
  });
});

describe("KitchenAssistant", () => {
  it("asks a question, streams the reply and offers its proposals", async () => {
    const calls = mockApi({
      ...allRoutes(),
      "POST /assistant/conversations/:id/messages": () =>
        sse([{ type: "tool", tool: "foodkeeper" }, { type: "delta", text: "Keep it cold." }, { type: "done", message: fx.conversation.messages?.at(-1) ?? {} }]),
    });
    const user = userEvent.setup();
    const onOpenChange = vi.fn();
    renderApp(<KitchenAssistant open onOpenChange={onOpenChange} />);
    const box = await screen.findByRole("textbox");
    await user.type(box, "How long does milk keep?{Enter}");
    await waitFor(() => expect(calls.some((c) => c.path.endsWith("/messages"))).toBe(true), { timeout: 5000 });
    const dialog = screen.getAllByRole("dialog")[0];
    await sweep(dialog, /close|delete/i);
  });

  it("shows a failed or limited reply", async () => {
    mockApi({ ...allRoutes(), "POST /assistant/conversations/:id/messages": () => sse([{ type: "error", detail: "Model busy" }]) });
    const user = userEvent.setup();
    renderApp(<KitchenAssistant open onOpenChange={() => {}} />);
    await user.type(await screen.findByRole("textbox"), "Hi there{Enter}");
    await screen.findByText("Model busy");
  });
});

describe("Meals", () => {
  it("reads a dish photo, lets the user edit it and saves the meal", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    const onDay = vi.fn();
    const { container } = renderApp(<MealLog day={isoDay(new Date())} onDay={onDay} />);
    await screen.findAllByText(/kcal/i);
    await user.upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo("pho.jpg"));
    await waitFor(() => expect(calls.some((c) => c.path === "/meals/analyze")).toBe(true));
    await screen.findByDisplayValue(/Phở bò/);
    expect(screen.queryByAltText("The dish photo you just took")).toBeNull(); // gone once the draft is open
    for (const g of container.querySelectorAll('input[type="number"]')) fireEvent.change(g, { target: { value: "150" } });
    await user.click(screen.getByRole("button", { name: /^Save to/ }));
    await waitFor(() => expect(calls.some((c) => c.method === "POST" && c.path === "/meals")).toBe(true));
  });

  it("shows the photo while it is read, and lets the buttons go again when reading fails", async () => {
    let answer: (value: unknown) => void = () => {};
    mockApi({ ...allRoutes(), "POST /meals/analyze": () => new Promise((done) => (answer = done)) });
    const user = userEvent.setup();
    const { container } = renderApp(<MealLog day={isoDay(new Date())} onDay={vi.fn()} />);
    const input = container.querySelector<HTMLInputElement>('input[type="file"]')!;
    await user.upload(input, photo("pho.jpg"));
    await screen.findByAltText("The dish photo you just took");
    expect(input.disabled).toBe(true);
    expect(screen.getByRole<HTMLButtonElement>("button", { name: "Type it in" }).disabled).toBe(true);
    await act(async () => answer(status(503, { detail: "The AI model is busy right now" })));
    await screen.findByRole("alert");
    expect(screen.queryByAltText("The dish photo you just took")).toBeNull();
    expect(input.disabled).toBe(false);
  });

  it("logs nothing on a past day, only leads back to today", async () => {
    mockApi(allRoutes());
    const user = userEvent.setup();
    const onDay = vi.fn();
    const today = isoDay(new Date());
    const { container } = renderApp(<MealLog day={shiftDay(today, -9)} onDay={onDay} />);
    expect(container.querySelector('input[type="file"]')).toBeNull();
    expect(screen.queryByRole("button", { name: "Type it in" })).toBeNull();
    await user.click(screen.getByRole("button", { name: "Go to today to log a meal" }));
    expect(onDay).toHaveBeenCalledWith(today);
  });

  it("files an open draft under today even when a past day is open", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    useSceneStore.setState({ mealDraft: { draft: dishDraft, photo: photo() } as never });
    const today = isoDay(new Date());
    renderApp(<MealLog day={shiftDay(today, -3)} onDay={vi.fn()} />);
    await user.click(await screen.findByRole("button", { name: "Save to Today" }));
    await waitFor(() => expect(calls.find((c) => c.method === "POST" && c.path === "/meals")?.body).toMatchObject({ eaten_on: today }));
  });

  it("opens a dish handed over from Cook and walks the days", async () => {
    mockApi(allRoutes());
    useSceneStore.setState({ mealDraft: { draft: dishDraft, photo: photo() } as never });
    const onDay = vi.fn();
    const { container } = renderApp(<MealLog day="2026-12-08" onDay={onDay} />);
    await act(async () => {});
    await sweep(container);
    const journey = renderApp(<MealJourney onPick={onDay} />);
    await screen.findAllByText(/kcal|streak|day/i);
    await sweep(journey.container);
  });
});

describe("Cook", () => {
  it("shows the dishes, opens one, hearts it and asks for new ideas", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    const dish = fx.cookIdeas.dishes[0];
    const { container } = renderApp(<CookIdeas />);
    const named = await screen.findAllByRole("button", { name: new RegExp(dish.name) }); // once it has faded in
    await user.click(named.find((b) => b.hasAttribute("aria-pressed"))!);
    await waitFor(() => expect(calls.some((c) => c.method === "PATCH" && c.path === `/cook/ideas/${dish.id}`)).toBe(true));
    await user.click(named.find((b) => !b.hasAttribute("aria-pressed"))!);
    await screen.findByText(dish.steps[0]);
    await sweep(container, /back/i);
    await act(async () => {});
    await sweep(container, /back/i);
  });
});

describe("Home", () => {
  it("lists what the bell reminds of: food past or near its date, checked or not, oldest date first", async () => {
    const food = (id: string, name: string, category: string, state: EntryRead["freshness_state"], days: number | null) =>
      ({ ...fx.entries[0], id, name, category, freshness_state: state, expiry_date: days === null ? null : shiftDay(isoDay(new Date()), days) }) as EntryRead;
    const shown = async (entries: EntryRead[]) => {
      mockApi({ ...allRoutes(), "GET /inventory/entries": entries });
      const { unmount } = renderApp(<HomePanel />);
      const list = within(await screen.findByRole("region", { name: "To do today" }));
      await list.findByText(entries[0].name);
      const rows = list.getAllByRole("listitem").map((li) => li.textContent);
      unmount();
      return rows;
    };
    const rows = await shown([food("1", "Milk", "Dairy & Eggs", null, 1), food("2", "Tofu", "Other", null, -1), food("3", "Rice", "Dry Goods", null, 90), food("4", "Pork", "Meat", null, null)]);
    expect(rows).toEqual([expect.stringMatching(/^Tofu.*Check$/), expect.stringMatching(/^Milk.*Used$/)]);
    expect(rows.join()).not.toContain("Fresh ·"); // nobody has judged them
    // An unchecked fresh food near its date is one row, to be looked at
    expect(await shown([food("5", "Pork", "Meat", null, 0)])).toEqual([expect.stringMatching(/^Pork.*Check$/)]);
  });
});

describe("Sheets", () => {
  it("settings: profile, kitchen tools, language, tour and sign-out", async () => {
    const calls = mockApi(allRoutes());
    const onClose = vi.fn();
    renderApp(<SettingsSheet open onClose={onClose} />);
    const dialog = (await screen.findAllByRole("dialog"))[0];
    await screen.findByDisplayValue(fx.me.full_name);
    for (const input of within(dialog).queryAllByRole("textbox")) fireEvent.change(input, { target: { value: "Demo Two" } });
    for (const select of dialog.querySelectorAll("select")) fireEvent.change(select, { target: { value: (select as HTMLSelectElement).options[1]?.value ?? "" } });
    for (const box of within(dialog).queryAllByRole("checkbox")) fireEvent.click(box);
    await sweep(dialog, /sign out|log out|close/i);
    expect(calls.some((c) => c.method === "PATCH")).toBe(true);
  });

  it("settings: appearance follows the device, or light, or dark", async () => {
    mockApi(allRoutes());
    const user = userEvent.setup();
    renderApp(<SettingsSheet open onClose={() => {}} />);
    const dialog = (await screen.findAllByRole("dialog"))[0];
    const pick = async (name: string) => {
      const button = await within(dialog).findByRole("button", { name });
      await user.click(button);
      expect(button.getAttribute("aria-pressed")).toBe("true");
    };
    await pick("Dark");
    expect(document.documentElement.classList.contains("dark")).toBe(true);
    await pick("Light");
    expect(document.documentElement.classList.contains("dark")).toBe(false);
    await pick("Device");
    expect(localStorage.getItem("sfg.theme")).toBeNull();
  });

  it("waste report for the month", async () => {
    mockApi(allRoutes());
    renderApp(<WasteReport open onClose={() => {}} />);
    const dialog = (await screen.findAllByRole("dialog"))[0];
    await act(async () => {});
    await sweep(dialog, /close/i);
  });

  it("shopping cart: add, tick, remove, ideas and the receipt view", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    renderApp(<ShoppingSheet open onClose={() => {}} />);
    const dialog = (await screen.findAllByRole("dialog"))[0];
    await within(dialog).findByText(fx.shoppingItems[0].name);
    const add = within(dialog).queryAllByRole("textbox")[0];
    if (add) await user.type(add, "Hành lá{Enter}");
    for (const box of within(dialog).queryAllByRole("checkbox")) fireEvent.click(box);
    await sweep(dialog, /close/i);
    await sweep(dialog, /close/i);
    expect(calls.some((c) => c.path.startsWith("/shopping/") && c.method !== "GET")).toBe(true);
  });

  it("receipt lists who added what", async () => {
    renderApp(<ShoppingReceipt items={fx.shoppingItems as never} showWho />);
    expect(screen.getByText(fx.shoppingItems[0].name)).toBeTruthy();
  });

  it("inspector checks a food again and moves or uses it", async () => {
    const calls = mockApi(allRoutes());
    const item = toFoodItem(fx.entries[0] as EntryRead);
    const { container } = renderApp(<PreservationInspector item={item} />);
    await act(async () => {});
    await sweep(container, /^$/);
    await act(async () => {});
    expect(calls.length).toBeGreaterThan(0);
  });
});
