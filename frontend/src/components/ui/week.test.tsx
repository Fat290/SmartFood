import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { CookIdeas } from "@/components/ui/CookIdeas";
import { ExpiryCalendar } from "@/components/ui/ExpiryCalendar";
import { HomePanel } from "@/components/ui/HomePanel";
import { NotificationsSheet } from "@/components/ui/NotificationsSheet";
import { WeekMenu } from "@/components/ui/WeekMenu";
import { useSceneStore } from "@/store/useSceneStore";
import { allRoutes, fx, pinDay } from "@/test/fixtures";
import en from "@/i18n/en.json";
import { mockApi, renderApp, status, type Call } from "@/test/render";

const [, lateLunch, tonight, , friday] = fx.cookPlan.meals;
const phone = () =>
  vi.spyOn(window, "matchMedia").mockImplementation((q: string) => ({ matches: q.includes("max-width"), media: q, addEventListener() {}, removeEventListener() {} }) as never);

beforeEach(() => {
  pinDay();
  useSceneStore.setState({ tab: "recipes", cookView: "week", weekPane: null, weekDay: null, cookDish: null });
});

describe("WeekMenu", () => {
  const board = async (routes: Record<string, unknown> = {}) => {
    const calls = mockApi({ ...allRoutes(), ...routes });
    const view = renderApp(<WeekMenu lead={<span>switch</span>} />);
    await screen.findByText(tonight.name);
    return { calls, user: userEvent.setup(), ...view };
  };
  const sent = (calls: Awaited<ReturnType<typeof board>>["calls"], method: string) => calls.find((c) => c.method === method && c.path.startsWith("/cook/plan"));

  it("shows the week as a board, what reaches its date and what is to buy", async () => {
    const cart: object[] = [{ ...fx.shoppingItems[0], name: "Cá hồi", quantity: 0.1, unit: "kg" }];
    const { calls, user } = await board({ "GET /shopping/items": () => [...cart], "POST /shopping/items": (c: Call) => (cart.push({ ...fx.shoppingItems[0], ...(c.body as object) }), fx.shoppingItems[0]) });
    await waitFor(() => expect(screen.getAllByRole("columnheader")).toHaveLength(8));
    expect(screen.getByText("Not confirmed")).toBeTruthy(); // yesterday: still to say
    expect(screen.getByText("2 to buy")).toBeTruthy();
    await screen.findAllByText("Đu đủ"); // due today, and without a meal
    expect(screen.queryByText("Khổ qua")).toBeNull(); // spoiled: on no menu
    await user.click(await screen.findByRole("button", { name: "Add to cart" }));
    await screen.findByText("In the cart");
    expect(screen.queryByRole("button", { name: "Add to cart" })).toBeNull();
    expect(calls.filter((c) => c.method === "POST" && c.path === "/shopping/items").map((c) => c.body)).toEqual([
      { name: "Cá hồi", quantity: 200, unit: "g", source: "recipe" }, // 100 g are in the cart
      { name: "Thì là", quantity: 50, unit: "g", source: "recipe" },
    ]);
    await user.click(await screen.findByRole("button", { name: "Next week" }));
    await waitFor(() => expect(calls.some((c) => c.path === "/cook/plan" && c.query.get("end") === "2026-12-20" && c.query.get("start") === "2026-12-09")).toBe(true));
  });

  it("puts a dish on a free meal: typed in, suggested, eaten before or from the AI", async () => {
    const { calls, user } = await board();
    const add = async () => {
      calls.length = 0;
      await user.click(await screen.findByRole("button", { name: /^Add a dish: Dinner, Thursday/ }));
      return within(await screen.findByRole("dialog"));
    };
    let pane = await add();
    await user.type(await pane.findByLabelText("Name of the dish"), "Lẩu{Enter}");
    await waitFor(() => expect(sent(calls, "PUT")).toMatchObject({ path: "/cook/plan/2026-12-10/dinner", body: { name: "Lẩu" } }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    pane = await add();
    await user.click(await pane.findByRole("button", { name: "Add Canh bí đỏ" }));
    await waitFor(() => expect(sent(calls, "PUT")?.body).toMatchObject({ idea_id: fx.cookIdeas.dishes[0].id }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    pane = await add();
    await user.click(await pane.findByRole("button", { name: "Eaten before" }));
    await user.click(await pane.findByRole("button", { name: "Add Phở bò" }));
    await waitFor(() => expect(sent(calls, "PUT")?.body).toMatchObject({ meal_id: fx.eaten[0].meal_id }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    pane = await add();
    await user.click(await pane.findByRole("button", { name: "Ask AI" }));
    await user.click(await pane.findByRole("button", { name: "Make a dish" }));
    await waitFor(() => expect(sent(calls, "POST")?.path).toBe("/cook/plan/2026-12-10/dinner/ai"));
  });

  it("asks before putting a dish with a member's allergen on the menu, and marks the meal", async () => {
    let refused = false;
    const { calls, user } = await board({
      "PUT /cook/plan/:day/:slot": (c: Call) =>
        (c.body as { allow_allergens?: boolean }).allow_allergens || refused ? fx.cookPlan : ((refused = true), status(409, { code: "allergic", detail: "Binh (shrimp)" })),
      "GET /cook/plan": { ...fx.cookPlan, meals: fx.cookPlan.meals.map((m) => (m.id === tonight.id ? { ...m, allergies: [{ user_id: "u", name: "Binh", allergy: "shrimp" }] } : m)) },
    });
    expect(screen.getAllByText("Allergy: Binh (shrimp)").length).toBeGreaterThan(0);
    await user.click(await screen.findByRole("button", { name: /^Add a dish: Dinner, Thursday/ }));
    const pane = within(await screen.findByRole("dialog"));
    await user.type(await pane.findByLabelText("Name of the dish"), "Gỏi tôm{Enter}");
    await pane.findByText("Allergy alert for Binh (shrimp). Add it to the menu anyway?");
    await user.click(pane.getByRole("button", { name: "Cancel" }));
    expect(pane.queryByText(/Add it to the menu anyway/)).toBeNull();
    refused = false;
    await user.type(pane.getByLabelText("Name of the dish"), "{Enter}");
    await user.click(await pane.findByRole("button", { name: "Add anyway" }));
    await waitFor(() => expect(calls.filter((c) => c.method === "PUT").map((c) => (c.body as { allow_allergens?: boolean }).allow_allergens)).toEqual([undefined, undefined, true]));
  });

  it("says who cooked a meal", async () => {
    await board({ "GET /cook/plan": { ...fx.cookPlan, meals: fx.cookPlan.meals.map((m) => (m.cooked ? { ...m, cooked_by: "Binh" } : m)) } });
    expect((await screen.findAllByText("Cooked by Binh")).length).toBeGreaterThan(0);
  });

  it("opens a food without a meal on the meal it can still go to", async () => {
    const { user } = await board();
    const papaya = screen.getAllByText("Đu đủ").map((e) => e.closest("button")).find(Boolean)!;
    await user.click(papaya);
    const pane = within(await screen.findByRole("dialog", { name: "Add a dish" }));
    expect(pane.getByText("Uses Đu đủ")).toBeTruthy();
    expect(pane.getByText("Today's lunch")).toBeTruthy(); // use soon: today, no other day
  });

  it("arranges the free meals ticked, for as many people as set", async () => {
    const { calls, user } = await board({ "POST /cook/plan/arrange": { ...fx.cookPlan, filled: 4, empty: 2, ai: "failed" } });
    await user.click(await screen.findByRole("button", { name: "Arrange for me" }));
    const pane = within(await screen.findByRole("dialog"));
    await user.click(await pane.findByRole("checkbox", { name: /Breakfast/ }));
    await user.click(await pane.findByRole("checkbox", { name: /Dinner/ }));
    await user.click(await pane.findByRole("button", { name: "More: People" }));
    await user.click(await pane.findByRole("button", { name: "Arrange 8 meals" }));
    await pane.findByText(/2 meals are still free/); // stays open and says why
    const people = (fx.kitchenProfile.household_size ?? 2) + 1;
    expect(sent(calls, "POST")?.body).toEqual({ start: "2026-12-07", end: "2026-12-13", slots: ["lunch", "breakfast"], servings: people });
    await user.click(await pane.findByRole("button", { name: "Close" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
  });

  it("marks tonight's dish cooked: what left the fridge and the portion eaten", async () => {
    const { calls, user } = await board();
    await user.click(screen.getByText(tonight.name));
    let pane = within(await screen.findByRole("dialog", { name: tonight.name }));
    expect(pane.getByText("Also: Salt")).toBeTruthy();
    await user.click(await pane.findByRole("button", { name: "Mark as cooked" }));
    pane = within(await screen.findByRole("dialog", { name: "What did you use?" }));
    await user.click(await pane.findByRole("button", { name: "More: Thịt gà" }));
    await user.click(await pane.findByRole("button", { name: "Less: Cà tím" }));
    await user.click(await pane.findByRole("button", { name: "Less: Cà tím" }));
    await user.click(await pane.findByRole("button", { name: "More: Portions I ate" }));
    await user.click(await pane.findByRole("button", { name: "Save" }));
    await waitFor(() => expect(sent(calls, "POST")).toMatchObject({ path: `/cook/plan/${tonight.id}/cooked`, body: { uses: [{ entry_id: tonight.ingredients[0].entry_id, quantity: 450 }], portions: 1.5 } }));
  });

  it("moves a dish by its pane or by dragging, and takes it off", async () => {
    const { calls, user } = await board();
    await user.click(screen.getByText(friday.name));
    await user.click(await within(await screen.findByRole("dialog")).findByRole("button", { name: "Move" }));
    const pane = within(await screen.findByRole("dialog", { name: `Move ${friday.name}` }));
    const saturday = within(pane.getByText(/^Saturday/).closest("li")!);
    await user.click(await saturday.findByRole("button", { name: "Lunch" }));
    await waitFor(() => expect(sent(calls, "PATCH")).toMatchObject({ path: `/cook/plan/${friday.id}`, body: { day: "2026-12-12", slot: "lunch" } }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());

    calls.length = 0;
    const dataTransfer = { setData() {}, effectAllowed: "" };
    const cell = (name: RegExp) => screen.getByLabelText(name).closest("[role=cell]")!;
    fireEvent.dragStart(screen.getByText(friday.name).closest("button")!, { dataTransfer });
    fireEvent.dragOver(cell(/^Add a dish: Dinner, Sunday/), { dataTransfer });
    fireEvent.drop(cell(/^Add a dish: Dinner, Sunday/), { dataTransfer });
    await waitFor(() => expect(sent(calls, "PATCH")?.body).toEqual({ day: "2026-12-13", slot: "dinner" }));

    calls.length = 0;
    fireEvent.dragStart(screen.getByText(friday.name).closest("button")!, { dataTransfer });
    fireEvent.drop(screen.getByText("Đậu hũ sốt cà").closest("[role=cell]")!, { dataTransfer }); // a day gone by: refused
    fireEvent.dragEnd(screen.getByText(friday.name).closest("button")!);
    await user.click(screen.getByText(friday.name));
    await user.click(await within(await screen.findByRole("dialog")).findByRole("button", { name: "Take off the menu" }));
    await waitFor(() => expect(sent(calls, "DELETE")?.path).toBe(`/cook/plan/${friday.id}`));
    expect(sent(calls, "PATCH")).toBeUndefined();
  });

  it("offers two ways to start an empty week, and says when it cannot load", async () => {
    mockApi({ ...allRoutes(), "GET /cook/plan": { meals: [], unplanned: [] } });
    const { unmount } = renderApp(<WeekMenu lead={null} />);
    await screen.findByText("Nothing planned this week");
    await userEvent.click(await screen.findByRole("button", { name: "Add a dish" }));
    expect(within(await screen.findByRole("dialog")).getByText("Tonight")).toBeTruthy();
    unmount();
    mockApi({ ...allRoutes(), "GET /cook/plan": status(500) });
    renderApp(<WeekMenu lead={null} />);
    await screen.findByText(/Couldn't load the menu/, undefined, { timeout: 8000 });
  }, 12000);

  it("shows one day at a time on a phone", async () => {
    phone();
    const { user } = await board();
    expect(screen.queryByRole("table")).toBeNull();
    expect(await screen.findByRole("button", { name: "Mark as cooked" })).toBeTruthy();
    expect(screen.queryByText(friday.name)).toBeNull();
    await user.click(await screen.findByRole("button", { name: /^Friday/ }));
    await screen.findByText(friday.name);
    await user.click(await screen.findByRole("button", { name: "Swap dish" }));
    await screen.findByRole("dialog", { name: "Swap the dish" });
  });
});

describe("ExpiryCalendar", () => {
  it("names the food of each day, marks food with a meal and finds one for the rest", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    renderApp(<ExpiryCalendar />);
    const day = within(await screen.findByRole("region", { name: "Selected day" }));
    await day.findByText("Cà tím");
    expect(day.getAllByText("Tonight: Gà xào cà tím")).toHaveLength(2); // the chicken and the eggplant
    expect(screen.getByText("2 foods without a meal this week")).toBeTruthy();
    const row = (name: string) => within(day.getAllByText(name)[0].closest("li")!);
    expect(row("Khổ qua").queryByRole("button", { name: "Find a meal" })).toBeNull(); // spoiled: only thrown away
    await user.click(await row("Khổ qua").findByRole("button", { name: "Throw away" }));
    await waitFor(() => expect(calls.some((c) => c.path.endsWith("/discard"))).toBe(true));
    await waitFor(() => expect(row("Đu đủ").getByRole("button", { name: "Used" })).toHaveProperty("disabled", false));
    await user.click(await row("Đu đủ").findByRole("button", { name: "Used" }));
    await waitFor(() => expect(calls.some((c) => c.path.endsWith("/consume"))).toBe(true));
    await user.click(await row("Đu đủ").findByRole("button", { name: "Find a meal" }));
    expect(useSceneStore.getState()).toMatchObject({ tab: "recipes", cookView: "week", weekPane: { kind: "food", id: fx.entries[1].id } });
    await user.click(await day.findByRole("button", { name: "Open week menu" }));
    expect(useSceneStore.getState().weekPane).toBeNull();
    await user.click(await screen.findByRole("button", { name: "Plan meals" }));
    expect(useSceneStore.getState().weekPane).toEqual({ kind: "arrange" });
  });

  it("only looks back on a past day", async () => {
    mockApi(allRoutes());
    const user = userEvent.setup();
    renderApp(<ExpiryCalendar />);
    await user.click(await screen.findByRole("button", { name: /^Sunday, December 6, 1 used, 1 thrown away$/ }));
    const day = within(screen.getByRole("region", { name: "Selected day" }));
    expect(day.getByText("Past day, view only")).toBeTruthy();
    expect(day.getByText("Để quá hạn")).toBeTruthy();
    expect(day.queryByRole("button")).toBeNull();
    await user.click(await screen.findByRole("button", { name: "Tuesday, December 1" }));
    expect(screen.getByText("Nothing happened that day")).toBeTruthy();
    await user.click(await screen.findByRole("button", { name: "Previous month" }));
    await screen.findByText("November 2026");
  });

  it("shows dots instead of names on a phone", async () => {
    phone();
    mockApi(allRoutes());
    renderApp(<ExpiryCalendar />);
    const today = await screen.findByRole("button", { name: /^Wednesday, December 9, 5 items due/ });
    expect(today.textContent).toBe("9");
  });
});

describe("The menu elsewhere in the app", () => {
  it("Home: today's meals, and whether yesterday's was cooked", async () => {
    useSceneStore.setState({ tab: "overview" });
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    renderApp(<HomePanel />);
    const list = within(await screen.findByRole("region", { name: "Today's meals" }));
    const ask = within(list.getByText("Yesterday's lunch: did you cook this?").closest("li")!);
    await user.click(ask.getByRole("button", { name: "Mark as cooked" }));
    let pane = within(await screen.findByRole("dialog", { name: "What did you use?" }));
    expect(pane.getByText(`${lateLunch.name} · Yesterday's lunch`)).toBeTruthy();
    await user.click(pane.getByRole("button", { name: "Save" }));
    await waitFor(() => expect(calls.some((c) => c.method === "POST" && c.path === `/cook/plan/${lateLunch.id}/cooked`)).toBe(true));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    await user.click(ask.getByRole("button", { name: "Not cooked" }));
    await waitFor(() => expect(calls.some((c) => c.method === "DELETE" && c.path === `/cook/plan/${lateLunch.id}`)).toBe(true));
    await user.click(list.getByRole("button", { name: /^Gà xào cà tím/ }));
    pane = within(await screen.findByRole("dialog", { name: tonight.name }));
    await user.click(pane.getByRole("button", { name: "Close" }));
    expect(useSceneStore.getState().tab).toBe("overview"); // all of it without leaving Home
    // The eggplant has tonight's dinner: only the papaya still asks for a dish
    const todo = within(screen.getByRole("region", { name: "To do today" }));
    await todo.findByText("Đu đủ");
    expect(todo.queryByText(/Cà tím/)).toBeNull();
    await user.click(list.getByRole("button", { name: "Shared menu" }));
    expect(useSceneStore.getState()).toMatchObject({ tab: "recipes", cookView: "week" });
  });

  it("Home: says so once cooked, and shows nothing when nothing is planned", async () => {
    mockApi({ ...allRoutes(), "GET /cook/plan": { meals: [{ ...tonight, cooked: true }], unplanned: [] } });
    const { unmount } = renderApp(<HomePanel />);
    const list = within(await screen.findByRole("region", { name: "Today's meals" }));
    expect(list.getByText("Cooked").closest("button")).toBeNull();
    unmount();
    mockApi({ ...allRoutes(), "GET /cook/plan": { meals: [friday], unplanned: [] } });
    renderApp(<HomePanel />);
    await within(await screen.findByRole("region", { name: "To do today" })).findByText(/Cà tím/);
    expect(screen.queryByRole("region", { name: "Today's meals" })).toBeNull();
  });

  it("Cook: puts a dish on the menu, and cooking it marks today's meal", async () => {
    const [dish] = fx.cookIdeas.dishes;
    useSceneStore.setState({ cookView: "today", cookDish: dish.id });
    const calls = mockApi({ ...allRoutes(), "GET /cook/plan": { ...fx.cookPlan, meals: [{ ...tonight, name: ` ${dish.name.toUpperCase()}` }, friday] } });
    const user = userEvent.setup();
    renderApp(<CookIdeas />);
    await user.click(await screen.findByRole("button", { name: "Add to week menu" }));
    const pane = within(await screen.findByRole("dialog", { name: "For which meal?" }));
    const day = within((await pane.findByText(/^Friday/)).closest("li")!);
    expect(day.getByRole("img", { name: "Replaces" })).toBeTruthy(); // the soup there
    await user.click(day.getByRole("button", { name: "Lunch" }));
    await waitFor(() => expect(calls.find((c) => c.method === "PUT")).toMatchObject({ path: "/cook/plan/2026-12-11/lunch", body: { idea_id: dish.id } }));
    await screen.findByText(/^On the menu: Lunch, Friday/);
    await user.click(screen.getByRole("button", { name: "I cooked this" }));
    await user.click(await screen.findByRole("button", { name: en.cook.deduct }));
    await screen.findByText(/Also marked as cooked/);
    expect(calls.find((c) => c.method === "POST" && c.path === `/cook/plan/${tonight.id}/cooked`)?.body).toEqual({ uses: [], portions: null });
  });

  it("Reminders: a food with a meal says which, and opens it", async () => {
    useSceneStore.setState({ tab: "overview" });
    mockApi(allRoutes());
    const onClose = vi.fn();
    renderApp(<NotificationsSheet open onClose={onClose} />);
    await userEvent.click((await screen.findAllByRole("button", { name: "Tonight: Gà xào cà tím" }))[0]);
    expect(onClose).toHaveBeenCalled();
    expect(useSceneStore.getState()).toMatchObject({ tab: "recipes", weekDay: tonight.day, weekPane: { kind: "meal", id: tonight.id } });
  });
});
