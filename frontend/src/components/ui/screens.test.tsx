import { act, fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { AIScanner } from "@/components/ui/AIScanner";
import { CookIdeas } from "@/components/ui/CookIdeas";
import { EntryCheck } from "@/components/ui/EntryCheck";
import { FreshnessCheck, foodKeyOf } from "@/components/ui/FreshnessCheck";
import { HomePanel } from "@/components/ui/HomePanel";
import { KitchenAssistant, ReplyText } from "@/components/ui/KitchenAssistant";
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

/** Open a food's recheck and give it a photo; the freshness classifier answers with `check`. */
async function recheck(name: string, check: unknown = fx.freshnessCheck) {
  const calls = mockApi({ ...allRoutes(), "POST /vision/freshness": check });
  const item = toFoodItem(fx.entries.find((e) => e.name === name) as EntryRead);
  const { container } = renderApp(<EntryCheck item={item} />);
  await screen.findByRole("button", { name: "New photo" });
  await userEvent.setup().upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
  return calls;
}

describe("EntryCheck", () => {
  it("suggests the model's state when it names this food, and saves the state the user taps", async () => {
    const calls = await recheck("Đu đủ"); // a Vietnamese name, the model's papaya
    expect((await screen.findByRole("status")).textContent).toContain("Spoiled (82 %)");
    expect(String(calls.find((c) => c.path === "/vision/freshness")?.body)).not.toContain('name="food"');
    await userEvent.setup().click(screen.getByRole("button", { name: "Spoiled" }));
    await waitFor(() => expect(calls.some((c) => c.method === "PATCH")).toBe(true));
  });

  it("gives no state when the model is unsure", async () => {
    await recheck("Đu đủ", { ...fx.freshnessCheck, freshness: null, confidence: 0.54, advice: null });
    expect((await screen.findByRole("status")).textContent).toContain("isn't sure (54 %)");
  });

  it("suggests nothing when the photo shows another food", async () => {
    await recheck("Cà chua"); // the model sees a papaya
    expect((await screen.findByRole("status")).textContent).toBe("The photo looks more like Papaya, so no suggestion.");
    expect(screen.getByRole("button", { name: "Spoiled" }).className).not.toContain("border-ink ");
  });

  it("suggests nothing for a food the model does not know", async () => {
    await recheck("Cà chua", { ...fx.freshnessCheck, food: null, freshness: null });
    expect((await screen.findByRole("status")).textContent).toContain("doesn't know this food");
  });

  it("offers no photo for a food the model does not know", async () => {
    mockApi(allRoutes());
    const { container } = renderApp(<EntryCheck item={toFoodItem(fx.entries.find((e) => e.name === "Đậu hũ") as EntryRead)} />);
    await screen.findByText(/No model checks Đậu hũ/);
    expect(container.querySelector('input[type="file"]')).toBeNull();
  });
});

describe("FreshnessCheck", () => {
  it("finds the model's food in a kitchen item's name", () => {
    const key = (name: string, category = "Vegetables") => foodKeyOf({ name, category });
    expect([key("Cam", "Fruit"), key("Dưa leo"), key("Bitter melon"), key("Táo tàu", "Fruit"), key("Red apples", "Fruit"), key("Ớt chuông đỏ")]).toEqual([
      "orange",
      "cucumber",
      "bitter gourd",
      "jujube",
      "apple",
      "bell pepper",
    ]);
    expect([key("Thịt gà", "Meat"), key("Cá hồi", "Seafood"), key("Camembert", "Dairy & Eggs"), key("Cà tím")]).toEqual([null, null, null, null]);
  });

  it("names the food and judges a photo, and moves the frame", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    const { container } = renderApp(<FreshnessCheck />);
    expect(await screen.findByText("Put one piece in the frame")).toBeTruthy();
    expect(screen.getByText(/knows 21 foods: Apple, Banana, Bell pepper/)).toBeTruthy();
    await user.upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
    const result = await screen.findByRole("status");
    expect(result.textContent).toContain("Papaya99 % sure");
    expect(result.textContent).toContain("Spoiled82 %");
    expect(screen.getByText(/Don't eat or cook it/)).toBeTruthy();
    expect(calls.some((c) => c.method !== "GET" && c.path !== "/vision/freshness")).toBe(false); // nothing stored
    // Arrow keys move the frame, Enter judges that square again
    const frame = screen.getByRole("button", { name: /^Move the frame/ });
    frame.focus();
    await user.keyboard("{ArrowRight}{Enter}");
    await waitFor(() => expect(calls.filter((c) => c.path === "/vision/freshness")).toHaveLength(2));
    expect(String(calls.at(-1)?.body)).toMatch(/name="x"\s+0\.6/);
    // + and - change its size (0.7 at first), within 0.3 to 1
    await user.keyboard("{-}{-}{-}{-}{-}{Enter}");
    await waitFor(() => expect(calls.filter((c) => c.path === "/vision/freshness")).toHaveLength(3));
    expect(String(calls.at(-1)?.body)).toMatch(/name="width"\s+0\.3\b[\s\S]*name="height"\s+0\.3\b/);
  });

  it("resizes the frame by a corner (both sides) or an edge (one side) and judges it on letting go", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    const { container } = renderApp(<FreshnessCheck />);
    await screen.findByText("Put one piece in the frame");
    await user.upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
    await screen.findByRole("status");
    vi.spyOn(Element.prototype, "getBoundingClientRect").mockReturnValue({ left: 0, top: 0, width: 200, height: 200 } as DOMRect);
    const on = (handle: HTMLElement) => (type: string, x: number, y: number) =>
      act(() => void handle.dispatchEvent(new MouseEvent(type, { bubbles: true, clientX: x, clientY: y })));
    const corner = on(container.querySelector<HTMLElement>(".cursor-nwse-resize")!);
    corner("pointerdown", 30, 30);
    corner("pointermove", 10, 20); // 90 and 80 px from the centre of a 200 px photo
    corner("pointerup", 10, 20);
    await waitFor(() => expect(calls.filter((c) => c.path === "/vision/freshness")).toHaveLength(2));
    expect(String(calls.at(-1)?.body)).toMatch(/name="width"\s+0\.9\b[\s\S]*name="height"\s+0\.8\b/);
    const top = on(container.querySelector<HTMLElement>(".cursor-ns-resize")!);
    top("pointerdown", 100, 20);
    top("pointermove", 100, 50); // the top edge: only the height
    top("pointerup", 100, 50);
    await waitFor(() => expect(calls.filter((c) => c.path === "/vision/freshness")).toHaveLength(3));
    expect(String(calls.at(-1)?.body)).toMatch(/name="width"\s+0\.9\b[\s\S]*name="height"\s+0\.5\b/);
    top("pointerdown", 100, 50);
    top("pointerup", 100, 50); // a tap on a handle changes nothing and asks nothing
    expect(calls.filter((c) => c.path === "/vision/freshness")).toHaveLength(3);
  });

  it("says unclear under the threshold, and Other for a food it does not know", async () => {
    let check: unknown = { ...fx.freshnessCheck, freshness: null, confidence: 0.54, advice: null };
    mockApi({ ...allRoutes(), "POST /vision/freshness": () => check });
    const user = userEvent.setup();
    const { container } = renderApp(<FreshnessCheck />);
    await screen.findByText("Put one piece in the frame");
    await user.upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
    expect((await screen.findByRole("status")).textContent).toContain("Unclear");
    check = { ...fx.freshnessCheck, food: null, food_confidence: 0.4, freshness: null, advice: null };
    await user.upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
    await screen.findByText("The model doesn't know this food, so it isn't judged.");
    expect(screen.queryByText("Model scores")).toBeNull();
  });

  it("judges meat with the meat model, and a fish is Other there", async () => {
    let check: unknown = { ...fx.freshnessCheck, food: "meat", food_confidence: 0.99 };
    const calls = mockApi({
      ...allRoutes(),
      "GET /vision/freshness/foods": (c: { query: URLSearchParams }) =>
        c.query.get("group") === "meat" ? { guide: 0.7, smallest: 0.3, states: ["Fresh", "Rotten"], foods: ["meat"] } : fx.freshnessFoods,
      "POST /vision/freshness": () => check,
    });
    const user = userEvent.setup();
    const { container } = renderApp(<FreshnessCheck />);
    await screen.findByText("Put one piece in the frame");
    await user.upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
    await screen.findByRole("status");
    await user.click(screen.getByRole("button", { name: "Meat" }));
    expect(await screen.findByText("Put one piece of meat in the frame")).toBeTruthy(); // the produce photo and verdict went
    expect(screen.queryByRole("status")).toBeNull();
    expect(screen.getByText(/learned from raw beef, chicken and mutton\. Fish/)).toBeTruthy();
    await user.upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
    const result = await screen.findByRole("status");
    expect(result.textContent).toContain("Meat99 % sure");
    expect(result.textContent).toContain("it hasn't seen pork");
    expect(String(calls.at(-1)?.body)).toMatch(/name="group"\s+meat/);
    check = { ...fx.freshnessCheck, food: null, food_confidence: 0.99, freshness: null, advice: null };
    await user.upload(container.querySelector<HTMLInputElement>('input[type="file"]')!, photo());
    await screen.findByText("The model doesn't know this food, so it isn't judged.");
  });

  it("shows no Meat tab while the server has no meat model", async () => {
    mockApi({
      ...allRoutes(),
      "GET /vision/freshness/foods": (c: { query: URLSearchParams }) => (c.query.get("group") === "meat" ? { guide: 0.7, smallest: 0.3, states: [], foods: [] } : fx.freshnessFoods),
    });
    renderApp(<FreshnessCheck />);
    await screen.findByText("Put one piece in the frame");
    expect(screen.queryByRole("button", { name: "Meat" })).toBeNull();
    expect(screen.queryByRole("group", { name: "Food group" })).toBeNull();
  });

  it("reports a server without freshness models and a refused photo", async () => {
    mockApi({ ...allRoutes(), "GET /vision/freshness/foods": { guide: 0.7, states: [], foods: [] } });
    renderApp(<FreshnessCheck />);
    await screen.findByText("No freshness model on this server yet.");
    mockApi({ ...allRoutes(), "POST /vision/freshness": status(429, { detail: "Daily scan limit reached" }) });
    const user = userEvent.setup({ applyAccept: false });
    const { container } = renderApp(<FreshnessCheck />);
    await screen.findByText("Put one piece in the frame");
    const input = container.querySelector<HTMLInputElement>('input[type="file"]')!;
    await user.upload(input, new File(["x"], "a.gif", { type: "image/gif" }));
    await screen.findByRole("alert");
    await user.upload(input, photo());
    await screen.findByText("Daily scan limit reached");
  });
});

const photo = (name = "food.jpg") => new File(["jpeg"], name, { type: "image/jpeg" });

beforeEach(() => {
  pinDay();
  useSceneStore.setState({ tab: "overview", mealDraft: null, cookDish: null, inspected: null, fridgeFilter: "all" });
});

describe("AIScanner", () => {
  it("uploads a photo, shows what was found and stores the confirmed foods", async () => {
    const calls = mockApi({ ...allRoutes(), "GET /vision/scans/:id": fx.scan });
    const user = userEvent.setup();
    const { container } = renderApp(<AIScanner />);
    const input = container.querySelector<HTMLInputElement>('input[type="file"]')!;
    await user.upload(input, photo());
    await waitFor(() => expect(calls.some((c) => c.method === "POST" && c.path === "/vision/scans")).toBe(true));
    await waitFor(() => expect(screen.getAllByRole("checkbox")).toHaveLength(7), { timeout: 4000 });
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

  it("types items in without a photo: a suggested name brings FoodKeeper's zone and date, then all are stored", async () => {
    const beef = {
      name: "Thịt bò", food_item_id: null, category: null, default_unit: null, suggested_zone: "Freezer",
      storage: [
        { zone: "Fridge", window: "3-5 days", tip: null, use_by: "2026-12-23", remaining_days: 4 },
        { zone: "Freezer", window: "6-12 months", tip: null, use_by: "2027-06-19", remaining_days: 182 },
      ],
    }; // prettier-ignore
    const calls = mockApi({ ...allRoutes(), "GET /vision/foods": (c: { query: URLSearchParams }) => (c.query.get("q")?.startsWith("thịt") ? [beef] : []) });
    const user = userEvent.setup();
    renderApp(<AIScanner />);
    await user.click(screen.getByRole("button", { name: "Type it in, no photo" }));
    expect(screen.queryByRole("checkbox")).toBeNull(); // typed items are not AI detections: nothing to tick
    await user.type(screen.getByLabelText(/Food name/i), "thịt");
    await user.click(await screen.findByRole("button", { name: "Thịt bò" }, { timeout: 2000 }));
    expect((screen.getByLabelText(/Food name/i) as HTMLInputElement).value).toBe("Thịt bò");
    expect((screen.getByLabelText(/^Where to keep/i) as HTMLSelectElement).value).toBe("Freezer"); // FoodKeeper's latest date
    expect(screen.queryByRole("list", { name: "Food name suggestions" })).toBeNull();

    await user.click(screen.getByRole("button", { name: "Add an item" }));
    await user.type(screen.getAllByLabelText(/Food name/i)[1], "Gạo");
    await user.click(screen.getByRole("button", { name: /^Save 2 items/ }));
    await waitFor(() => expect(calls.some((c) => c.method === "POST" && c.path === "/vision/by-hand")).toBe(true));
    const sent = calls.find((c) => c.path === "/vision/by-hand")!.body as { items: Record<string, unknown>[] };
    expect(sent.items).toMatchObject([
      { name: "Thịt bò", assessment_id: null, expiry_date: "2027-06-19", freshness: null },
      { name: "Gạo", expiry_date: null, freshness: null }, // no date picked: the backend asks FoodKeeper
    ]);
    expect(calls.some((c) => c.path.startsWith("/vision/scans"))).toBe(false);
    await screen.findByText(/Saved|saved/);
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

  it("lays a plain-text reply out as paragraphs, headings, bullets and numbered steps, without source markers", () => {
    const text = "Món này hợp với bạn [1].\n\nĐồ có sẵn:\n- Cà tím [1][2]\n- Sữa chua,\nCách làm:\n1. Phết dầu\n2. Áp chảo Source [3]\n\nThêm vào danh sách?";
    const { container } = renderApp(<ReplyText text={text} />);
    expect(container.textContent).not.toMatch(/\[|Source/);
    expect([...container.querySelectorAll("ul > li")].map((li) => li.textContent)).toEqual(["Cà tím", "Sữa chua"]);
    expect([...container.querySelectorAll("ol > li")].map((li) => li.textContent)).toEqual(["Phết dầu", "Áp chảo"]);
    expect([...container.querySelectorAll("p.font-medium")].map((p) => p.textContent)).toEqual(["Đồ có sẵn:", "Cách làm:"]);
    expect(container.querySelector("ol")?.getAttribute("start")).toBe("1");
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

  it("shows the kitchen's meals of the day and logs the portion this person ate", async () => {
    const today = isoDay(new Date());
    const [first, second, third] = fx.cookPlan.meals;
    const meals = [
      { ...first, day: today, slot: "breakfast", name: "Cháo", cooked: true, eaten: true },
      { ...third, day: today, slot: "lunch", cooked: true, cooked_by: "Binh", allergies: [{ user_id: "u", name: "Binh", allergy: "shrimp" }] },
      { ...second, day: today, slot: "dinner", cooked: false },
    ];
    let fail = true;
    const calls = mockApi({
      ...allRoutes(),
      "GET /cook/plan": { ...fx.cookPlan, meals },
      "POST /cook/plan/:id/ate": () => (fail ? ((fail = false), status(409, { detail: "Already logged" })) : fx.cookPlan),
    });
    const user = userEvent.setup();
    renderApp(<MealLog day={today} onDay={vi.fn()} />);
    const kitchen = within((await screen.findByRole("heading", { name: "From the shared menu" })).closest("section")!);
    const [eaten, cooked, planned] = kitchen.getAllByRole("listitem");
    expect(within(eaten).getByText("Logged")).toBeTruthy();
    expect(within(eaten).queryByRole("button", { name: "I ate this" })).toBeNull();
    expect(within(cooked).getByText("Cooked by Binh")).toBeTruthy();
    expect(within(cooked).getByText("Allergy: Binh (shrimp)")).toBeTruthy();
    expect(within(planned).getByText("Planned")).toBeTruthy();
    expect(within(planned).queryByRole("button", { name: "I ate this" })).toBeNull(); // not cooked yet
    await user.click(within(cooked).getByRole("button", { name: "½" }));
    await user.click(within(cooked).getByRole("button", { name: "I ate this" }));
    await within(cooked).findByText("Couldn't log it. Try again");
    await user.click(within(cooked).getByRole("button", { name: "I ate this" }));
    await waitFor(() => expect(calls.filter((c) => c.path === `/cook/plan/${third.id}/ate`).map((c) => c.body)).toEqual([{ portions: 0.5 }, { portions: 0.5 }]));
  });

  it("shows no kitchen meals on a day without any", async () => {
    mockApi(allRoutes());
    renderApp(<MealLog day={isoDay(new Date())} onDay={vi.fn()} />);
    await screen.findAllByText(/kcal/i);
    expect(screen.queryByRole("heading", { name: "From the shared menu" })).toBeNull();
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
  it("lists the recipe library: search, Vietnamese only, more, and opening one shows its figures and source", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    const card = fx.cookLibrary.items[0];
    renderApp(<CookIdeas />);
    await screen.findByText(card.name);
    expect(screen.getByText("182 kcal", { exact: false })).toBeTruthy();
    expect(calls.some((c) => c.path === "/cook/library" && c.query.get("limit") === "15")).toBe(true);
    const photos = () => document.querySelectorAll(`img[src="${card.image_url}"]`);
    expect(photos()).toHaveLength(1);
    fireEvent.error(photos()[0]); // the source site no longer serves it: the dish's icon instead
    expect(photos()).toHaveLength(0);
    await user.type(screen.getByRole("searchbox"), "canh");
    await waitFor(() => expect(calls.some((c) => c.path === "/cook/library" && c.query.get("q") === "canh")).toBe(true));
    await user.click(screen.getByRole("button", { name: "Vietnamese" }));
    await waitFor(() => expect(calls.some((c) => c.path === "/cook/library" && c.query.get("vietnamese") === "true")).toBe(true));
    await user.click(await screen.findByRole("button", { name: "Show more" }));
    await waitFor(() => expect(calls.some((c) => c.path === "/cook/library" && c.query.get("limit") === "30")).toBe(true));

    await user.click(screen.getByRole("button", { name: new RegExp(card.name) }));
    await screen.findByText("One serving");
    expect(calls.some((c) => c.method === "POST" && c.path === `/cook/library/${card.recipe_id}`)).toBe(true);
    expect(screen.getByText("182 kcal")).toBeTruthy();
    expect(screen.getByText("Estimated from USDA FoodData Central.")).toBeTruthy();
    expect(screen.getByText("Recipe source").closest("a")?.getAttribute("href")).toBe(fx.libraryDish.source_url); // still fading in: not a role yet
  });

  it("asks the AI with a wish: its picks with a reason first, then the library; a note and a retry without it", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    renderApp(<CookIdeas />);
    await user.click(await screen.findByRole("button", { name: "Change choices" }));
    await user.click(await screen.findByRole("button", { name: "Next: taste" }));
    await user.click(await screen.findByRole("button", { name: "Soup or broth" }));
    await user.type(screen.getByRole("textbox", { name: "What do you feel like?" }), "canh chua");
    await user.click(screen.getByRole("button", { name: "See dishes" }));
    expect(await screen.findByText("Chua nhẹ, đúng món bạn muốn")).toBeTruthy();
    const post = calls.find((c) => c.method === "POST" && c.path === "/cook/picks");
    expect(post?.body).toMatchObject({ styles: ["soup"], wish: "canh chua" });
    await screen.findByText("Moussaka");
    const names = [...document.querySelectorAll(".dish-card")].map((c) => c.textContent ?? "");
    expect(names[0]).toContain("Canh chua cá lóc"); // the pick first, the library after it
    expect(names.slice(1).some((n) => n.includes("Moussaka"))).toBe(true);
    await waitFor(() => expect(calls.some((c) => c.path === "/cook/library" && c.query.get("limit") === "16" && c.query.getAll("styles").includes("soup"))).toBe(true));
  });

  it("says why the dishes are in the kitchen's order, and asks again with the same choices", async () => {
    const calls = mockApi({ ...allRoutes(), "GET /cook/picks": { ...fx.picked, note: "limit" }, "POST /cook/picks": { ...fx.picked, stale: true } });
    const user = userEvent.setup();
    renderApp(<CookIdeas />);
    expect(await screen.findByText("No AI picks left today, so dishes are sorted by your kitchen")).toBeTruthy();
    await user.click(screen.getByRole("button", { name: "Try again" }));
    await waitFor(() => expect(calls.find((c) => c.method === "POST" && c.path === "/cook/picks")?.body).toMatchObject(fx.picked.ask));
    expect(await screen.findByText("Your kitchen changed since these picks")).toBeTruthy();
    expect(screen.getByRole("button", { name: "Pick again" })).toBeTruthy();
  });

  it("shows the saved dishes, opens one and hearts it", async () => {
    const dish = { ...fx.cookIdeas.dishes[0], saved: true };
    const calls = mockApi({ ...allRoutes(), "GET /cook/ideas": { ...fx.cookIdeas, dishes: [dish] } });
    const user = userEvent.setup();
    const { container } = renderApp(<CookIdeas />);
    await user.click(await screen.findByRole("button", { name: /Saved/ }));
    const named = await screen.findAllByRole("button", { name: new RegExp(dish.name) }); // once it has faded in
    await user.click(named.find((b) => !b.hasAttribute("aria-pressed"))!);
    await screen.findByText(dish.steps[0]);
    expect(screen.queryByText("One serving")).toBeNull(); // an AI dish has no figures of its own
    const heart = await waitFor(() => {
      const found = screen.getAllByRole("button", { name: new RegExp(dish.name) }).find((b) => b.hasAttribute("aria-pressed"));
      expect(found).toBeTruthy(); // still fading in until then
      return found!;
    });
    await user.click(heart);
    await waitFor(() => expect(calls.some((c) => c.method === "PATCH" && c.path === `/cook/ideas/${dish.id}`)).toBe(true));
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
    // Each bar grows to its own share (data-size), never to a half-grown width left by an earlier run
    const fruit = [...(await within(dialog).findByText("Fruit")).parentElement!.querySelectorAll<HTMLElement>(".bar-x")];
    const most = Math.max(...fx.report.by_category.map((c) => c.used + c.discarded));
    expect(fruit.map((b) => b.dataset.size)).toEqual([`${(2 / most) * 100}%`, `${(3 / most) * 100}%`]);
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
