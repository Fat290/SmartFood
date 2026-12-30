import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { SettingsSheet } from "@/components/ui/SettingsSheet";
import { Who } from "@/components/ui/Who";
import { isSignedIn, setSignedIn } from "@/lib/auth";
import * as image from "@/lib/image";
import { allRoutes, fx } from "@/test/fixtures";
import { mockApi, renderApp, status } from "@/test/render";

// A Google client id and a button that hands back a token, so linking can be tried without Google's script
vi.mock("@/components/ui/SignIn", async (original) => ({
  ...(await original<typeof import("@/components/ui/SignIn")>()),
  GOOGLE_CLIENT_ID: "test-client",
  GoogleButton: ({ onToken }: { onToken: (t: string) => void }) => (
    <button type="button" onClick={() => onToken("google-token")}>
      Google
    </button>
  ),
}));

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
/** Settings opened on its Security group, where the ways to sign in, the devices and deleting the account are. */
async function secure(...args: Parameters<typeof open>) {
  const app = open(...args);
  await app.user.click(await screen.findByRole("button", { name: /^Security/ }));
  return app;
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
    await screen.findByText("Use a JPEG, PNG or WebP photo");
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
    const app = await secure(routes);
    await app.user.click(await screen.findByRole("button", { name: button }));
    return { ...app, save: () => app.user.click(screen.getByRole("button", { name: "Save password" })) };
  };

  it("changes with a code mailed to the main email, the old one not needed", async () => {
    let right = false;
    const { user, save, sent } = await start("Change", {
      "POST /auth/confirm-code": status(202),
      "POST /auth/change-password": () => (right ? undefined : status(422, { code: "invalid_input", detail: "Wrong" })),
    });
    within(screen.getByRole("dialog", { name: "Change password" })).getByText(`We'll send a 6-digit code to ${fx.me.email}, your main email.`);
    expect(screen.queryByRole("button", { name: "Save password" })).toBeNull(); // nothing to save before the code is sent
    await user.click(screen.getByRole("button", { name: "Send code" }));
    await user.type(await screen.findByLabelText("6-digit code"), "123456");
    expect(sent("POST", "/auth/confirm-code")).toHaveLength(1);
    await save();
    expect(error(input("New password"))).toBeTruthy();
    await user.type(input("New password"), "new-secret-1");
    await save();
    await waitFor(() => expect(error(input("6-digit code"))).toBe("Wrong or expired code"));
    right = true;
    await save();
    await waitFor(() => expect(screen.queryByLabelText("6-digit code")).toBeNull()); // closed
    expect(sent("POST", "/auth/change-password").at(-1)?.body).toEqual({ code: "123456", new_password: "new-secret-1" });
  });

  it("leaves Settings open when the dialog closes, and so does the one that deletes the account", async () => {
    const closed = vi.fn();
    const { user } = await secure({}, "en", closed);
    await user.click(await screen.findByRole("button", { name: "Change" }));
    await user.click(screen.getByRole("button", { name: "Cancel" }));
    await waitFor(() => expect(screen.queryByRole("button", { name: "Send code" })).toBeNull());
    await user.click(screen.getByRole("button", { name: "Delete account…" }));
    await user.click(screen.getByRole("button", { name: "Keep my account" }));
    await waitFor(() => expect(screen.queryByRole("button", { name: "Keep my account" })).toBeNull());
    expect(closed).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Close settings" }));
    expect(closed).toHaveBeenCalled();
  });

  it("says why when no code could be sent", async () => {
    const { user } = await start("Change", { "POST /auth/confirm-code": status(429, { code: "rate_limited", detail: "Slow down" }) });
    await user.click(screen.getByRole("button", { name: "Send code" }));
    await waitFor(() => expect(screen.getAllByRole("alert").some((a) => /many/i.test(a.textContent!))).toBe(true));
    expect(screen.queryByLabelText("6-digit code")).toBeNull();
  });

  it("a Google account adds email and password, any email, proved by a code sent to it", async () => {
    let taken = true;
    const { sent, user, save } = await start("Add email and password", {
      "GET /users/me": googleOnly,
      "POST /auth/password": () => (taken ? status(409, { code: "conflict", detail: "Taken" }) : status(202)),
      "POST /auth/password/confirm": googleOnly,
    });
    expect(input("Email").value).toBe(googleOnly.email); // Google's to start with
    await user.clear(input("Email"));
    await user.type(input("Email"), "me@yahoo.com");
    await user.type(input("New password"), "new-secret-1");
    await user.click(screen.getByRole("button", { name: "Send code" }));
    await waitFor(() => expect(error(input("Email"))).toBe("This email signs in to another account"));
    taken = false;
    await user.click(screen.getByRole("button", { name: "Send code" }));
    await user.type(await screen.findByLabelText("6-digit code"), "123456");
    screen.getByText(/me@yahoo.com/);
    await save();
    await waitFor(() => expect(screen.queryByLabelText("6-digit code")).toBeNull());
    expect(sent("POST", "/auth/password").at(-1)?.body).toEqual({ email: "me@yahoo.com", password: "new-secret-1" });
    expect(sent("POST", "/auth/password/confirm")[0].body).toEqual({ email: "me@yahoo.com", code: "123456" });
  });

  it("offers nothing to a Google account on a server that cannot send mail", async () => {
    await secure({ "GET /users/me": googleOnly, "GET /auth/options": { password_reset: false } });
    await screen.findByText("No password yet");
    screen.getByText("Linked to me@gmail.com");
    expect(screen.queryByRole("button", { name: "Add email and password" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Unlink" })).toBeNull(); // the only way in stays
  });
});

describe("Ways to sign in", () => {
  const both = { ...fx.me, google_linked: true, methods: [...fx.me.methods, googleOnly.methods[0]] };

  it("unlinks Google with a code mailed to the main email, and never removes the password", async () => {
    let right = false;
    const { user, sent } = await secure({
      "GET /users/me": both,
      "POST /auth/confirm-code": status(202),
      "POST /auth/methods/:provider/remove": () => (right ? both : status(422, { code: "invalid_input", detail: "Wrong code" })),
    });
    await screen.findByText("Linked to me@gmail.com");
    screen.getByText(/A password can be changed, not removed/);
    expect(await screen.findAllByRole("button", { name: "Unlink" })).toHaveLength(1); // Google only, once the server says it mails
    await user.click(screen.getByRole("button", { name: "Unlink" }));
    const dialog = screen.getByRole("dialog", { name: "Unlink Google?" });
    within(dialog).getByText(`From now on you sign in with ${fx.me.email} and your password only. Devices signed in with Google get signed out.`);
    expect(within(dialog).queryByRole("button", { name: "Unlink" })).toBeNull(); // nothing before the code is sent
    await user.click(within(dialog).getByRole("button", { name: "Send code" }));
    await user.type(await within(dialog).findByLabelText("6-digit code"), "654321");
    await user.click(within(dialog).getByRole("button", { name: "Unlink" }));
    await waitFor(() => expect(error(within(dialog).getByLabelText<HTMLInputElement>("6-digit code"))).toBe("Wrong or expired code"));
    right = true;
    await user.click(within(dialog).getByRole("button", { name: "Unlink" }));
    await waitFor(() => expect(within(dialog).queryByLabelText("6-digit code")).toBeNull());
    expect(sent("POST", "/auth/methods/google/remove").at(-1)?.body).toEqual({ code: "654321" });
  });

  it("links a Google account new to the app with the mailed code, and says so when it is taken", async () => {
    let taken = true;
    const { user, sent } = await secure({
      "POST /auth/confirm-code": status(202),
      "POST /auth/google/link": () => (taken ? status(409, { code: "conflict", detail: "Taken" }) : both),
    });
    await screen.findByText("Not linked");
    await user.click(await screen.findByRole("button", { name: "Link" }));
    const dialog = screen.getByRole("dialog", { name: "Link Google" });
    expect(within(dialog).queryByRole("button", { name: "Google" })).toBeNull(); // the code comes first
    await user.click(within(dialog).getByRole("button", { name: "Send code" }));
    await user.type(await within(dialog).findByLabelText("6-digit code"), "111222");
    await user.click(within(dialog).getByRole("button", { name: "Google" }));
    await within(dialog).findByText("This Google account already signs in to the app, so it can't be linked");
    taken = false;
    await user.click(within(dialog).getByRole("button", { name: "Google" }));
    await waitFor(() => expect(within(dialog).queryByLabelText("6-digit code")).toBeNull());
    expect(sent("POST", "/auth/google/link").at(-1)?.body).toEqual({ id_token: "google-token", code: "111222" });
  });

  it("hides Google and the remove buttons on the shared demo account", async () => {
    await secure({ "GET /users/me": { ...both, demo: true } });
    await screen.findByText(`${fx.me.email} and a password`);
    expect(screen.queryByText("Linked to me@gmail.com")).toBeNull();
    expect(screen.queryByRole("button", { name: "Unlink" })).toBeNull();
  });

});

describe("Signing out", () => {
  afterEach(() => {
    delete (navigator as { serviceWorker?: unknown }).serviceWorker;
    vi.unstubAllGlobals();
  });

  it("stops this browser's reminders first, while the session still allows it", async () => {
    const sub = { endpoint: "https://fcm.googleapis.com/fcm/send/1", unsubscribe: vi.fn(async () => true) };
    const registration = { pushManager: { getSubscription: vi.fn(async () => sub) } };
    Object.defineProperty(navigator, "serviceWorker", { value: { getRegistration: vi.fn(async () => registration) }, configurable: true });
    vi.stubGlobal("PushManager", class {});
    vi.stubGlobal("Notification", {});
    setSignedIn(true);
    const { user, calls } = await secure({ "POST /notifications/push/unsubscribe": status(204), "POST /auth/logout": status(204) });
    await user.click(screen.getByRole("button", { name: "Sign out" }));
    await waitFor(() => expect(isSignedIn()).toBe(false));
    const order = calls.map((c) => c.path).filter((p) => p === "/notifications/push/unsubscribe" || p === "/auth/logout");
    expect(order).toEqual(["/notifications/push/unsubscribe", "/auth/logout"]);
    expect(calls.find((c) => c.path === "/notifications/push/unsubscribe")?.body).toEqual({ endpoint: sub.endpoint });
    expect(sub.unsubscribe).toHaveBeenCalled();
  });

  it("signs out all the same in a browser without push", async () => {
    setSignedIn(true);
    const { user, calls } = await secure({ "POST /auth/logout": status(204) });
    await user.click(screen.getByRole("button", { name: "Sign out" }));
    await waitFor(() => expect(isSignedIn()).toBe(false));
    expect(calls.some((c) => c.path === "/notifications/push/unsubscribe")).toBe(false);
  });
});

describe("Devices", () => {
  it("lists them and signs another one out", async () => {
    const { user, sent } = await secure({ "DELETE /auth/sessions/:id": status(204) });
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
    const { user } = await secure({ "DELETE /auth/sessions/:id": status(403, { detail: "The demo account is shared" }) });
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
    await screen.findByText(/We don't suggest kcal under 18/);
  });

  it("can be deleted", async () => {
    const { user, sent } = open({ "GET /users/me/body": full, "PUT /users/me/body": body });
    await user.click(await screen.findByRole("button", { name: "Edit" }));
    await user.click(screen.getByRole("button", { name: "Delete all" }));
    await screen.findByRole("button", { name: "Add body data" });
    expect(sent("PUT", "/users/me/body")[0].body).toEqual({});
  });
});
