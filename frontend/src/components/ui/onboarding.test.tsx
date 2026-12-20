import { act, fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Onboarding } from "@/components/ui/Onboarding";
import { SettingsSheet } from "@/components/ui/SettingsSheet";
import { Tour } from "@/components/ui/Tour";
import { allRoutes, fx } from "@/test/fixtures";
import { mockApi, renderApp, status } from "@/test/render";
import { useSceneStore } from "@/store/useSceneStore";

const empty = { equipment: [], diet: [], tastes: [], household_size: 2, allergies: [], goals: [], daily_kcal_target: null };
const noBody = { height_cm: null, weight_kg: null, birth_year: null, sex: null, activity: null, kcal: null };

function open(routes: Record<string, unknown> = {}) {
  const calls = mockApi({
    ...allRoutes(),
    "GET /users/me": { ...fx.me, onboarded: false },
    "GET /users/me/kitchen-profile": empty,
    "PUT /users/me/body": noBody,
    ...routes,
  });
  renderApp(<Onboarding />);
  return { user: userEvent.setup(), sent: (method: string, path: string) => calls.filter((c) => c.method === method && c.path === path) };
}
const next = () => screen.getByRole("button", { name: "Next" });

afterEach(() => useSceneStore.setState({ onboarding: false, tour: null }));

describe("First-run profile questions", () => {
  it("can be put off, which marks the account done", async () => {
    const { user, sent } = open();
    await screen.findByRole("heading", { name: "Welcome to your kitchen" });
    await user.click(screen.getByRole("button", { name: "Later" }));
    await waitFor(() => expect(sent("PATCH", "/users/me")[0]?.body).toEqual({ onboarded: true }));
  });

  it("saves each step on Next, nothing on Skip, and sums it up at the end", async () => {
    const { user, sent } = open();
    await user.click(await screen.findByRole("button", { name: "Start" }));

    await user.click(screen.getByRole("button", { name: "Shellfish" }));
    await user.type(screen.getByLabelText("Something else: Any food allergies?"), "Sesame{Enter}");
    screen.getByRole("button", { name: "Remove Sesame" });
    await user.click(next());
    await waitFor(() => expect(sent("PATCH", "/users/me/kitchen-profile")[0]?.body).toEqual({ allergies: ["Shellfish", "Sesame"] }));

    await screen.findByRole("heading", { name: "About you" });
    await user.click(screen.getByRole("button", { name: "Skip" }));
    expect(sent("PUT", "/users/me/body")).toHaveLength(0);

    await screen.findByRole("heading", { name: "How do you eat?" });
    await user.click(screen.getByRole("button", { name: "Vegetarian" }));
    await user.click(screen.getByRole("button", { name: "Spicy" }));
    await user.click(screen.getByRole("button", { name: "Spicy" })); // off again
    await user.click(screen.getByRole("button", { name: "More vegetables" }));
    await user.click(next());
    await waitFor(() => expect(sent("PATCH", "/users/me/kitchen-profile")[1]?.body).toEqual({ diet: ["Vegetarian"], tastes: [], goals: ["More vegetables"] }));

    await screen.findByRole("heading", { name: "Your kitchen" });
    await user.click(screen.getByRole("button", { name: "More" }));
    await user.click(screen.getByRole("button", { name: "Microwave" }));
    await user.click(screen.getByRole("button", { name: "Back" }));
    await screen.findByRole("heading", { name: "How do you eat?" });
    await user.click(next());
    await screen.findByRole("heading", { name: "Your kitchen" });
    await user.click(screen.getByRole("button", { name: "Done" }));
    await waitFor(() => expect(sent("PATCH", "/users/me/kitchen-profile").at(-1)?.body).toEqual({ equipment: ["microwave"], household_size: 3 }));

    await screen.findByRole("heading", { name: "All set!" });
    screen.getByText("Shellfish, Sesame");
    screen.getByText("Skipped");
    screen.getByText("3 people, Microwave");
    await user.click(screen.getByRole("button", { name: "Add Body" }));
    await screen.findByRole("heading", { name: "About you" });
    await user.click(screen.getByRole("button", { name: "Skip all" }));
    await user.click(await screen.findByRole("button", { name: "See my kitchen" }));
    await waitFor(() => expect(sent("PATCH", "/users/me")[0]?.body).toEqual({ onboarded: true }));
  });

  it("shows the kcal suggestion while typing and saves it as the target when taken", async () => {
    const { user, sent } = open({ "POST /users/me/body/kcal": { lose: 1600, keep: 1900, gain: 2200 } });
    await user.click(await screen.findByRole("button", { name: "Start" }));
    await user.click(screen.getByRole("button", { name: "Skip" }));
    await screen.findByText("Fill in all five to see how many kcal a day suit you.");
    const height = screen.getByRole("textbox", { name: "Height (cm)" });
    await user.type(height, "50");
    screen.getByText("From 100 to 250"); // out of range: not taken
    await user.clear(height);
    await user.type(height, "172");
    expect(screen.getByRole<HTMLInputElement>("slider", { name: "Height (cm)" }).value).toBe("172");
    fireEvent.change(screen.getByRole("slider", { name: "Height (cm)" }), { target: { value: "170" } });
    expect((height as HTMLInputElement).value).toBe("170"); // the ruler writes the field
    await user.type(screen.getByRole("textbox", { name: "Weight (kg)" }), "65,5");
    await user.type(screen.getByRole("textbox", { name: "Birth year" }), "1991");
    await user.click(screen.getByRole("button", { name: "Male" }));
    await user.click(screen.getByRole("button", { name: "Medium" }));
    screen.getByText("Exercise 3 to 5 days a week");
    await screen.findByText("1,900", {}, { timeout: 2000 });
    expect(sent("POST", "/users/me/body/kcal").at(-1)?.body).toEqual({ height_cm: 170, weight_kg: 65.5, birth_year: 1991, sex: "male", activity: "moderate" });
    await user.click(screen.getByRole("button", { name: "Use as my target" }));
    await user.click(next());
    await waitFor(() => expect(sent("PATCH", "/users/me/kitchen-profile").at(-1)?.body).toEqual({ daily_kcal_target: 1900 }));
    expect(sent("PUT", "/users/me/body")[0]?.body).toEqual({ height_cm: 170, weight_kg: 65.5, birth_year: 1991, sex: "male", activity: "moderate" });
  });

  it("suggests no kcal for someone who may be under 18", async () => {
    const { user } = open({ "POST /users/me/body/kcal": null });
    await user.click(await screen.findByRole("button", { name: "Start" }));
    await user.click(screen.getByRole("button", { name: "Skip" }));
    const [height, weight] = await screen.findAllByRole("slider");
    fireEvent.change(height, { target: { value: "160" } });
    fireEvent.change(weight, { target: { value: "50" } });
    expect(screen.getByRole<HTMLInputElement>("textbox", { name: "Weight (kg)" }).value).toBe("50");
    await user.type(screen.getByRole("textbox", { name: "Birth year" }), "2012");
    await user.click(screen.getByRole("button", { name: "Female" }));
    await user.click(screen.getByRole("button", { name: "Little" }));
    await screen.findByText("No kcal is suggested under 18. Ask a doctor or a dietitian.", {}, { timeout: 2000 });
  });

  it("shows a failed save and stays on the step", async () => {
    const { user } = open({ "PATCH /users/me/kitchen-profile": status(422, { detail: "Too many" }) });
    await user.click(await screen.findByRole("button", { name: "Start" }));
    await user.click(next());
    await screen.findByRole("alert");
    screen.getByRole("heading", { name: "Any food allergies?" });
  });

  it("opens again from Settings with what is stored, and does not mark anything on closing", async () => {
    const calls = mockApi({ ...allRoutes() });
    renderApp(
      <>
        <SettingsSheet open onClose={() => {}} />
        <Onboarding />
      </>,
    );
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: /Cooking/ }));
    await user.click(await screen.findByRole("button", { name: "Set up my profile again" }));
    await screen.findByRole("heading", { name: "Any food allergies?" });
    const flow = screen.getByRole("dialog", { name: "Any food allergies?" });
    within(flow).getByRole("button", { name: "Remove đậu phộng" }); // typed earlier, not one of the tiles
    act(() => {
      flow.dispatchEvent(new Event("cancel", { cancelable: true }));
    });
    await waitFor(() => expect(useSceneStore.getState().onboarding).toBe(false));
    expect(calls.filter((c) => c.method === "PATCH" && c.path === "/users/me")).toHaveLength(0);
  });
});

describe("The tour", () => {
  it("waits for the profile questions of a new account", async () => {
    vi.useFakeTimers({ shouldAdvanceTime: true });
    try {
      localStorage.removeItem("sfg.tourDone");
      mockApi({ ...allRoutes(), "GET /users/me": { ...fx.me, onboarded: false } });
      renderApp(<Tour />);
      await act(() => vi.advanceTimersByTimeAsync(3000));
      expect(useSceneStore.getState().tour).toBeNull();
    } finally {
      vi.useRealTimers();
    }
  });
});
