import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { SettingsSheet } from "@/components/ui/SettingsSheet";
import { Who } from "@/components/ui/Who";
import * as image from "@/lib/image";
import { allRoutes, fx } from "@/test/fixtures";
import { mockApi, renderApp, status } from "@/test/render";

const body = { height_cm: null, weight_kg: null, birth_year: null, sex: null, activity: null, kcal: null };
const full = { height_cm: 170, weight_kg: 65.5, birth_year: 1990, sex: "female", activity: "light", kcal: { lose: 1600, keep: 1900, gain: 2200 } };
const day = "2026-12-13T08:00:00Z";
const googleOnly = {
  ...fx.me,
  has_password: false,
  google_linked: true,
  methods: [{ provider: "google", email: "me@gmail.com", email_verified: true, created_at: day }],
};
const devices = [
  { id: "d1", browser: "Chrome", system: "Windows", last_used_at: day, created_at: day, current: true, auth_method: "password", idp: null },
  { id: "d2", browser: "Safari", system: "iPhone", last_used_at: day, created_at: day, current: false, auth_method: "sso", idp: "google" },
  { id: "d3", browser: null, system: null, last_used_at: day, created_at: day, current: false, auth_method: "password", idp: null },
];

function open(routes: Record<string, unknown> = {}, locale: "en" | "vi" = "en", onClose = () => {}) {
  const calls = mockApi({ ...allRoutes(), "GET /auth/options": { password_reset: true }, "GET /auth/sessions": devices, ...routes });
  renderApp(<SettingsSheet open onClose={onClose} />, { locale });
  return { calls, user: userEvent.setup(), sent: (method: string, path: string) => calls.filter((c) => c.method === method && c.path === path) };
}
const input = (label: string | RegExp) => screen.getByLabelText<HTMLInputElement>(label);
const error = (el: HTMLInputElement) => document.getElementById(`${el.name}-error`)!.textContent;

describe("Profile card", () => {
  beforeEach(() => vi.restoreAllMocks());

  it("shows who you are and how much of your food was used up", async () => {
    open({ "GET /users/me/stats": { used_up: 31, thrown_away: 7 } });
    expect((await screen.findByLabelText<HTMLInputElement>("Name")).value).toBe(fx.me.full_name);
    screen.getByText(fx.me.email);
    await screen.findByText("82%");
    screen.getByText("31 of the 38 foods you finished");
  });

  it("says nothing about food while none is finished", async () => {
    open({ "GET /users/me/stats": { used_up: 0, thrown_away: 0 } });
    await screen.findByLabelText("Name");
    expect(screen.queryByText(/Used up, not thrown away/)).toBeNull();
  });

  it("renames on leaving the field, and puts a name that is too short back", async () => {
    const { user, sent } = open();
    const name = await screen.findByLabelText<HTMLInputElement>("Name");
    await user.clear(name);
    await user.type(name, "A{Enter}");
    expect(name.value).toBe(fx.me.full_name);
    await user.clear(name);
    await user.type(name, "An Nguyen{Enter}");
    await waitFor(() => expect(sent("PATCH", "/users/me")[0]?.body).toEqual({ full_name: "An Nguyen" }));
  });

  it("sets and removes the picture, and refuses a file that is not a photo", async () => {
    const { user, sent } = open({ "GET /users/me": { ...fx.me, avatar_url: "http://x/a.jpg" } });
    const file = await screen.findByLabelText("Change your profile picture");
    vi.spyOn(image, "preparePhoto").mockResolvedValueOnce("type").mockImplementation(async (f) => f);
    const photo = new File(["x"], "me.jpg", { type: "image/jpeg" });
    await user.upload(file, photo);
    await screen.findByText("Pick a JPEG, PNG or WebP photo");
    expect(sent("POST", "/users/me/avatar")).toHaveLength(0);
    await user.upload(file, photo);
    await waitFor(() => expect(sent("POST", "/users/me/avatar")).toHaveLength(1));
    await user.click(await screen.findByRole("button", { name: "Remove picture" }));
    await waitFor(() => expect(sent("DELETE", "/users/me/avatar")).toHaveLength(1));
  });
});

describe("A member's picture", () => {
  const [first, second] = fx.household.members;
  const show = (members: object[], name = second.full_name) => {
    mockApi({ ...allRoutes(), "GET /households/me": { ...fx.household, members } });
    return renderApp(<Who name={name} />).container;
  };

  it("is found by name among the kitchen's members", async () => {
    const box = show([first, { ...second, avatar_url: "http://x/b.jpg" }]);
    await waitFor(() => expect(box.querySelector("img")?.getAttribute("src")).toBe("http://x/b.jpg"));
  });

  it("stays away when two people share the name", async () => {
    const box = show([{ ...first, full_name: second.full_name, avatar_url: "http://x/a.jpg" }, { ...second, avatar_url: "http://x/b.jpg" }]);
    await new Promise((done) => setTimeout(done, 50));
    expect(box.querySelector("img")).toBeNull();
  });
});

describe("Password", () => {
  const start = async (button: string, routes: Record<string, unknown> = {}) => {
    const app = open(routes);
    await app.user.click(await screen.findByRole("button", { name: button }));
    return { ...app, save: () => app.user.click(screen.getByRole("button", { name: "Save password" })) };
  };

  it("changes with the old one, and says under the input when that is wrong", async () => {
    let right = false;
    const { user, save, sent } = await start("Change", { "POST /auth/change-password": () => (right ? undefined : status(422, { code: "invalid_input", detail: "Wrong" })) });
    await save();
    expect(error(input("Current password"))).toBe("Fill in this field");
    expect(sent("POST", "/auth/change-password")).toHaveLength(0);
    await user.type(input("Current password"), "old-secret");
    await user.type(input("New password"), "new-secret-1");
    await save();
    await waitFor(() => expect(error(input("Current password"))).toBe("This is not your current password"));
    right = true;
    await save();
    await waitFor(() => expect(screen.queryByLabelText("Current password")).toBeNull()); // closed
    expect(sent("POST", "/auth/change-password").at(-1)?.body).toEqual({ current_password: "old-secret", new_password: "new-secret-1" });
  });

  it("leaves Settings open when the dialog closes, and so does the one that deletes the account", async () => {
    const closed = vi.fn();
    const { user } = open({}, "en", closed);
    await user.click(await screen.findByRole("button", { name: "Change" }));
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    await waitFor(() => expect(screen.queryByLabelText("Current password")).toBeNull());
    await user.click(screen.getByRole("button", { name: "Delete account…" }));
    await user.click(screen.getByRole("button", { name: "Keep my account" }));
    await waitFor(() => expect(screen.queryByRole("button", { name: "Keep my account" })).toBeNull());
    expect(closed).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Close settings" }));
    expect(closed).toHaveBeenCalled();
  });

  it("falls back on a mailed code when the old one is forgotten", async () => {
    let wrong = true;
    const { user, save, sent } = await start("Change", {
      "POST /auth/forgot-password": status(204),
      "POST /auth/reset-password": () => (wrong ? status(422, { code: "invalid_input", detail: "Wrong" }) : { access_token: "t", user: fx.me }),
    });
    await user.click(screen.getByRole("button", { name: "Forgot password?" }));
    await user.click(screen.getByRole("button", { name: "Send code" }));
    await user.type(await screen.findByLabelText("6-digit code"), "123456");
    expect(sent("POST", "/auth/forgot-password")[0].body).toEqual({ email: fx.me.email });
    await user.type(input("New password"), "new-secret-1");
    await save();
    await waitFor(() => expect(error(input("6-digit code"))).toMatch(/wrong/i));
    wrong = false;
    await save();
    await waitFor(() => expect(screen.queryByLabelText("6-digit code")).toBeNull());
  });

  it("a Google account sets its first one by mail, where the server can send mail", async () => {
    const google = { "GET /users/me": googleOnly };
    const { sent, user } = await start("Set a password", { ...google, "POST /auth/forgot-password": status(429, { code: "rate_limited", detail: "Wait" }) });
    await user.click(screen.getByRole("button", { name: "Send code" }));
    await screen.findByText(/tried too many times|too many/i);
    expect(sent("POST", "/auth/forgot-password")).toHaveLength(1);
  });

  it("offers nothing to a Google account on a server that cannot send mail", async () => {
    open({ "GET /users/me": googleOnly, "GET /auth/options": { password_reset: false } });
    await screen.findByText("No password yet");
    screen.getByText("Linked to me@gmail.com");
    expect(screen.queryByRole("button", { name: "Set a password" })).toBeNull();
    expect(screen.queryByRole("button", { name: /^Remove/ })).toBeNull(); // the only way in stays
  });
});

describe("Ways to sign in", () => {
  const both = { ...fx.me, google_linked: true, methods: [...fx.me.methods, googleOnly.methods[0]] };

  it("removes either one while both are there, and says why it could not", async () => {
    const { user, sent } = open({
      "GET /users/me": both,
      "DELETE /auth/methods/:provider": (c: { path: string }) => (c.path.endsWith("password") ? status(422, { detail: "Keep at least one way to sign in" }) : both),
    });
    await screen.findByText("Linked to me@gmail.com");
    screen.getByText(/Removing a way to sign in signs out/);
    await user.click(screen.getByRole("button", { name: "Remove Google" }));
    await waitFor(() => expect(sent("DELETE", "/auth/methods/google")).toHaveLength(1));
    await user.click(screen.getByRole("button", { name: "Remove Password" }));
    await screen.findByText("Keep at least one way to sign in");
  });

  it("shows Google as not linked only where this server offers it", async () => {
    open();
    await screen.findByText("Signs in with email and password");
    expect(screen.queryByText("Not linked")).toBeNull(); // no Google client id in tests
  });
});

describe("Devices", () => {
  it("lists them and signs another one out", async () => {
    const { user, sent } = open({ "DELETE /auth/sessions/:id": status(204) });
    await user.click(await screen.findByRole("button", { name: /Devices/ }));
    const rows = screen.getAllByRole("listitem").filter((li) => /Chrome|Safari|Unknown/.test(li.textContent!));
    expect(rows.map((r) => r.querySelector("span span")!.textContent)).toEqual(["Chrome on Windows", "Safari on iPhone", "Unknown device"]);
    within(rows[0]).getByText("This device · via password");
    within(rows[1]).getByText(/· via Google$/);
    expect(within(rows[0]).queryByRole("button")).toBeNull();
    await user.click(screen.getByRole("button", { name: "Sign out Safari on iPhone" }));
    await waitFor(() => expect(sent("DELETE", "/auth/sessions/d2")).toHaveLength(1));
  });

  it("says why when it could not", async () => {
    const { user } = open({ "DELETE /auth/sessions/:id": status(403, { detail: "The demo account is shared" }) });
    await user.click(await screen.findByRole("button", { name: /Devices/ }));
    await user.click(screen.getByRole("button", { name: "Sign out Unknown device" }));
    await screen.findByText("The demo account is shared");
  });
});

describe("Body data", () => {
  it("is filled in as far as you like, within its limits", async () => {
    const { user, sent } = open({ "GET /users/me/body": body, "PUT /users/me/body": { ...body, height_cm: 170, sex: "female" } });
    await user.click(await screen.findByRole("button", { name: "Add body data" }));
    await user.type(input("Height (cm)"), "17");
    await user.click(screen.getByRole("button", { name: "Save" }));
    expect(error(input("Height (cm)"))).toBe("From 100 to 250");
    expect(sent("PUT", "/users/me/body")).toHaveLength(0);
    await user.type(input("Height (cm)"), "0");
    await user.click(input("Female"));
    await user.click(screen.getByRole("button", { name: "Save" }));
    await screen.findByText("170 cm · Female");
    expect(sent("PUT", "/users/me/body")[0].body).toEqual({ height_cm: 170, weight_kg: null, birth_year: null, sex: "female", activity: null });
    screen.getByText(/Fill in all five/);
  });

  it("suggests three kcal levels and takes one over as the target", async () => {
    const { user, sent } = open({ "GET /users/me/body": full });
    await screen.findByText("170 cm · 65.5 kg · 1990 · Female · lightly active");
    screen.getByText("1,900");
    await user.click(screen.getByRole("button", { name: "Lose a little" }));
    screen.getByText("1,600");
    await user.click(screen.getByRole("button", { name: "Use as my target" }));
    await waitFor(() => expect(sent("PATCH", "/users/me/kitchen-profile")[0]?.body).toEqual({ daily_kcal_target: 1600 }));
  });

  it("names the level that is the target already, in Vietnamese too", async () => {
    open({ "GET /users/me/body": full, "GET /users/me/kitchen-profile": { ...fx.kitchenProfile, daily_kcal_target: 1900 } }, "vi");
    await screen.findByText("Đang là mục tiêu của bạn");
    screen.getByText("170 cm · 65,5 kg · 1990 · Nữ · vận động nhẹ");
    screen.getByText("1.900");
  });

  it("suggests no loss to someone underweight and nothing at all under 18", async () => {
    open({ "GET /users/me/body": { ...full, weight_kg: 45, kcal: { ...full.kcal, lose: null } } });
    await screen.findByText(/already low for your height/);
    expect(screen.queryByRole("button", { name: "Lose a little" })).toBeNull();
  });

  it("nothing at all under 18", async () => {
    open({ "GET /users/me/body": { ...full, birth_year: 2012, kcal: null } });
    await screen.findByText(/No kcal is suggested under 18/);
  });

  it("can be deleted", async () => {
    const { user, sent } = open({ "GET /users/me/body": full, "PUT /users/me/body": body });
    await user.click(await screen.findByRole("button", { name: "Edit" }));
    await user.click(screen.getByRole("button", { name: "Delete all" }));
    await screen.findByRole("button", { name: "Add body data" });
    expect(sent("PUT", "/users/me/body")[0].body).toEqual({});
  });
});
