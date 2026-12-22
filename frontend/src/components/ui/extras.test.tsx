import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { Providers } from "@/app/providers";
import { DeleteAccount } from "@/components/ui/DeleteAccount";
import { NotFound } from "@/components/ui/NotFound";
import { PillMark } from "@/components/ui/PillMark";
import { Privacy } from "@/components/ui/Privacy";
import { PushToggle } from "@/components/ui/PushToggle";
import { AuthGate } from "@/components/ui/SignIn";
import { Toaster } from "@/components/ui/Toaster";
import { shoppingAddItem, shoppingListItems } from "@/lib/api/generated/sdk.gen";
import { isSignedIn, setSignedIn } from "@/lib/auth";
import { useWindowText } from "@/lib/i18n";
import { toast, useToasts } from "@/lib/toast";
import { allRoutes, fx } from "@/test/fixtures";
import { mockApi, renderApp, status } from "@/test/render";

describe("Toaster", () => {
  it("shows notes, runs a note's action, closes on × and when its bar runs out", async () => {
    const run = vi.fn();
    const onGone = vi.fn();
    renderApp(<Toaster />);
    act(() => {
      toast({ tone: "ok", text: "Saved milk" });
      toast({ tone: "error", text: "Server down" });
      toast({ tone: "info", key: "toast.scanReady", values: { count: 3 }, action: { key: "undo", run }, onGone });
    });
    const note = screen.getAllByText("Saved milk").map((e) => e.closest("li")).find(Boolean)!;
    expect(screen.getByRole("alert", { hidden: true }).textContent).toContain("Server down");
    const user = userEvent.setup();
    await user.click(screen.getByText("Undo"));
    expect(run).toHaveBeenCalled();
    expect(onGone).not.toHaveBeenCalled(); // pressed: the held-back write is not sent
    fireEvent.pointerEnter(note);
    expect(note.querySelector<HTMLElement>(".toast-bar")!.style.animationPlayState).toBe("paused");
    fireEvent.pointerLeave(note);
    fireEvent.animationEnd(note.querySelector(".toast-bar")!);
    expect(note.isConnected).toBe(false);
    await user.click(screen.getAllByLabelText("Close notification")[0]);
    expect(useToasts.getState().list).toHaveLength(0);
  });

  it("moves the notes into the modal dialog on top, so × works and a tap does not close the dialog", async () => {
    const matches = Element.prototype.matches;
    const spy = vi.spyOn(Element.prototype, "matches").mockImplementation(function (this: Element, s: string) {
      return s === ":modal" ? true : matches.call(this, s);
    });
    const dialog = document.createElement("dialog");
    document.body.append(dialog);
    renderApp(<Toaster />);
    const region = () => screen.getByRole("region", { hidden: true });
    await waitFor(() => expect(region().parentElement).toBe(document.body));
    dialog.setAttribute("open", "");
    await waitFor(() => expect(dialog.contains(region())).toBe(true));
    dialog.removeAttribute("open");
    await waitFor(() => expect(region().parentElement).toBe(document.body));
    // A dialog taken off the page while still open (the sign-in sheet unmounts on sign-in): the notes come back too
    dialog.setAttribute("open", "");
    await waitFor(() => expect(dialog.contains(region())).toBe(true));
    dialog.remove();
    await waitFor(() => expect(region().parentElement).toBe(document.body));
    spy.mockRestore();
  });
});

describe("Providers", () => {
  it("notes a write, reports a failed one and signs out on 401", async () => {
    mockApi({
      "POST /shopping/items": fx.shoppingItems[0],
      "GET /shopping/items": status(401, { detail: "Not signed in" }),
    });
    render(
      <Providers>
        <p>app</p>
      </Providers>,
    );
    expect(screen.getByText("app")).toBeTruthy();
    await shoppingAddItem({ body: { name: "Milk", quantity: 1, unit: "pcs" } as never });
    await waitFor(() => expect(useToasts.getState().list.some((t) => t.tone === "ok")).toBe(true));
    mockApi({ "POST /shopping/items": status(500, { detail: "Database down" }) });
    await shoppingAddItem({ body: { name: "Milk", quantity: 1, unit: "pcs" } as never });
    await waitFor(() => expect(useToasts.getState().list.some((t) => t.text === "Database down")).toBe(true));
    setSignedIn(true);
    mockApi({ "GET /shopping/items": status(401, { detail: "Not signed in" }), "POST /auth/refresh": status(401) });
    await shoppingListItems();
    expect(isSignedIn()).toBe(false);
  });
});

describe("NotFound", () => {
  it("leads back home", () => {
    renderApp(<NotFound />);
    expect(screen.getByRole("link", { hidden: true }).getAttribute("href")).toBe("/");
  });
});

describe("PillMark", () => {
  it("shows once its track appears, when it was mounted inside a closed dialog", () => {
    let grew = () => {};
    vi.stubGlobal("ResizeObserver", class { constructor(cb: () => void) { grew = cb; } observe() {} disconnect() {} });
    const hidden = vi.spyOn(HTMLElement.prototype, "offsetParent", "get").mockReturnValue(null); // not laid out yet
    const { container } = render(<div><PillMark active="a" /><button aria-pressed="true">A</button></div>);
    const mark = container.querySelector<HTMLElement>(".pill-mark")!;
    expect(mark.style.visibility).not.toBe("visible");
    hidden.mockRestore();
    grew(); // the dialog opens: the track gets its size
    expect(mark.style.visibility).toBe("visible");
  });

  it("watches the nav's list, not the box-less item it sits in, so a new language moves it", () => {
    const watched: Element[] = [];
    vi.stubGlobal("ResizeObserver", class { observe(el: Element) { watched.push(el); } disconnect() {} });
    const { container } = render(<ul><li className="contents"><PillMark active="a" /></li><li><button aria-current="page">A</button></li></ul>);
    expect(watched).toContain(container.querySelector("ul"));
  });
});

describe("DeleteAccount", () => {
  const open = async (routes = {}) => {
    const calls = mockApi({ ...allRoutes(), "POST /users/me/delete": undefined, ...routes });
    setSignedIn(true);
    renderApp(<DeleteAccount />);
    await userEvent.click(await screen.findByRole("button", { name: "Delete account…" }));
    return calls;
  };
  const sure = () => screen.getByRole<HTMLButtonElement>("button", { name: "Delete for good" });

  it("says what stays, wants the code mailed to the main email, then signs out", async () => {
    const calls = await open({ "POST /auth/confirm-code": status(202) });
    expect(screen.getByText(/stays with the other members/)).toBeTruthy();
    expect(screen.getByText(/takes over/)).toBeTruthy();
    expect(sure().disabled).toBe(true); // nothing to delete with before the code is sent
    await userEvent.click(screen.getByRole("button", { name: "Send code" }));
    await userEvent.type(await screen.findByLabelText("6-digit code"), "123456");
    await userEvent.click(sure());
    await waitFor(() => expect(isSignedIn()).toBe(false));
    expect(calls.find((c) => c.path === "/users/me/delete")?.body).toEqual({ code: "123456" });
  });

  it("alone in the kitchen: the kitchen goes too; a wrong code or a refusal keeps the session", async () => {
    let demo = false;
    await open({
      "GET /households/me": { ...fx.household, members: fx.household.members.filter((m) => m.id === fx.me.id) },
      "POST /auth/confirm-code": status(202),
      "POST /users/me/delete": () => (demo ? status(403, { detail: "The demo account cannot be deleted" }) : status(422, { code: "invalid_input", detail: "Wrong" })),
    });
    expect(screen.getByText(/alone in your kitchen/)).toBeTruthy();
    await userEvent.click(screen.getByRole("button", { name: "Send code" }));
    await userEvent.type(await screen.findByLabelText("6-digit code"), "123456");
    await userEvent.click(sure());
    await waitFor(() => expect(document.getElementById("code-error")?.textContent).toBe("Wrong or expired code"));
    demo = true;
    await userEvent.click(sure());
    await waitFor(() => expect(screen.getAllByRole("alert").some((a) => /cannot be deleted/.test(a.textContent!))).toBe(true));
    expect(isSignedIn()).toBe(true);
  });
});

describe("storage times", () => {
  it("translates the words of a USDA time and never its figures", () => {
    const Show = () => {
      const text = useWindowText();
      return <p>{["6-18 Months", "1 Week", "Not Recommended", "5-7 days after date on bag", "Frozen solid"].map(text).join(" | ")}</p>;
    };
    renderApp(<Show />, { locale: "vi" });
    expect(screen.getByText("6-18 tháng | 1 tuần | Không nên để ở đây | 5-7 ngày after date on bag | Frozen solid")).toBeTruthy();
  });
});

describe("Privacy", () => {
  it("reads in both languages and gives a way to ask for deletion", async () => {
    renderApp(<Privacy />);
    expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Privacy policy");
    const sections = screen.getAllByRole("heading", { level: 2 }).length;
    expect(screen.getByText(/Google Gemini gets/)).toBeTruthy();
    expect(screen.getByRole("link", { name: /^Email us/ }).getAttribute("href")).toMatch(/^mailto:.+@/);
    await userEvent.click(screen.getByRole("button", { name: "Tiếng Việt" }));
    expect(screen.getByRole("heading", { level: 1 }).textContent).toBe("Chính sách quyền riêng tư");
    expect(screen.getAllByRole("heading", { level: 2 })).toHaveLength(sections);
  });

  it("is linked from the sign-in screen", async () => {
    setSignedIn(false);
    renderApp(<AuthGate>app</AuthGate>);
    expect((await screen.findByRole("link", { name: "Privacy policy" })).getAttribute("href")).toBe("/privacy");
  });
});

describe("AuthGate", () => {
  it("signs in, registers, and shows the app once signed in", async () => {
    const calls = mockApi(allRoutes());
    const user = userEvent.setup();
    renderApp(
      <AuthGate>
        <p>the app</p>
      </AuthGate>,
    );
    await user.type(screen.getByLabelText("Email"), "demo@example.com");
    await user.type(screen.getByLabelText("Password"), "demo1234");
    await user.click(screen.getAllByRole("button", { name: "Sign in" }).at(-1)!);
    await screen.findByText("the app");
    expect(calls.some((c) => c.path === "/auth/login")).toBe(true);

    act(() => setSignedIn(false));
    await user.click(screen.getByRole("button", { name: "Create account" }));
    await user.type(screen.getByLabelText("Your name"), "Demo Two");
    await user.type(screen.getByLabelText("Email"), "two@example.com");
    await user.type(screen.getByLabelText(/^Password/), "demo12345");
    await user.click(screen.getAllByRole("button", { name: "Create account" }).at(-1)!);
    await user.type(await screen.findByLabelText("6-digit code"), "123456");
    await user.click(screen.getByRole("button", { name: "Confirm and sign in" }));
    await screen.findByText("the app");
    expect(calls.map((c) => c.path)).toEqual(expect.arrayContaining(["/auth/register", "/auth/verify-email"]));
  });
});

describe("Sign in with Google", () => {
  afterEach(() => {
    delete (window as { google?: unknown }).google;
    localStorage.removeItem("sfg.theme");
    document.documentElement.classList.remove("dark");
    vi.unstubAllEnvs();
    vi.resetModules();
  });

  it("draws Google's button for the mode and language on screen, on a light scheme, and signs in with its token", async () => {
    vi.stubEnv("NEXT_PUBLIC_GOOGLE_CLIENT_ID", "client-1");
    vi.resetModules(); // the client id is read when the module loads
    const [{ AuthGate: Gate }, { setTheme }] = await Promise.all([import("@/components/ui/SignIn"), import("@/lib/theme")]);
    let give: (r: { credential: string }) => void = () => {};
    const renderButton = vi.fn((el: HTMLElement) => void el.append(document.createElement("iframe")));
    (window as { google?: unknown }).google = { accounts: { id: { initialize: (o: { callback: typeof give }) => (give = o.callback), renderButton } } };
    const calls = mockApi(allRoutes());
    localStorage.removeItem("sfg.signedIn");
    const { container } = renderApp(<Gate>app</Gate>);
    await waitFor(() => expect(renderButton).toHaveBeenLastCalledWith(expect.anything(), expect.objectContaining({ theme: "outline", locale: "en" })));
    act(() => setTheme("dark"));
    await waitFor(() => expect(renderButton).toHaveBeenLastCalledWith(expect.anything(), expect.objectContaining({ theme: "filled_black" })));
    const frames = container.querySelectorAll("iframe");
    expect(frames).toHaveLength(1); // drawn again, not beside the old one
    expect(frames[0].parentElement!.className).toContain("scheme-light"); // else the browser paints white behind it
    act(() => give({ credential: "token-1" }));
    await waitFor(() => expect(calls.some((c) => c.path === "/auth/google")).toBe(true));
  });
});

describe("PushToggle", () => {
  afterEach(() => void delete (navigator as { serviceWorker?: unknown }).serviceWorker);
  const supportPush = (existing: PushSubscription | null, permission = "granted") => {
    const made = {
      endpoint: "https://push.example/1",
      options: { applicationServerKey: null },
      toJSON: () => ({ keys: { p256dh: "p", auth: "a" } }),
      unsubscribe: vi.fn(async () => true),
    };
    const pushManager = { getSubscription: vi.fn(async () => existing), subscribe: vi.fn(async () => made) };
    Object.defineProperty(navigator, "serviceWorker", { value: { ready: Promise.resolve({ pushManager }) }, configurable: true });
    vi.stubGlobal("PushManager", class {});
    vi.stubGlobal("Notification", { requestPermission: vi.fn(async () => permission) });
    return { pushManager, made };
  };

  it("turns reminders on and off for this browser", async () => {
    const calls = mockApi(allRoutes());
    const { pushManager, made } = supportPush(null);
    renderApp(<PushToggle />);
    const box = screen.getByRole("checkbox");
    await waitFor(() => expect((box as HTMLInputElement).disabled).toBe(false));
    fireEvent.click(box);
    await waitFor(() => expect((box as HTMLInputElement).checked).toBe(true));
    expect(pushManager.subscribe).toHaveBeenCalled();
    expect(calls.some((c) => c.path === "/notifications/push/subscriptions")).toBe(true);
    fireEvent.click(box);
    await waitFor(() => expect((box as HTMLInputElement).checked).toBe(false));
    expect(made.unsubscribe).toHaveBeenCalled();
  });

  it("says when notifications are blocked", async () => {
    mockApi(allRoutes());
    supportPush(null, "denied");
    renderApp(<PushToggle />);
    const box = screen.getByRole("checkbox");
    await waitFor(() => expect((box as HTMLInputElement).disabled).toBe(false));
    fireEvent.click(box);
    await screen.findByRole("alert");
  });

  it("renews a subscription made with an old server key", async () => {
    const calls = mockApi(allRoutes());
    const old = {
      endpoint: "https://push.example/old",
      options: { applicationServerKey: new Uint8Array([1, 2]).buffer },
      unsubscribe: vi.fn(async () => true),
    } as unknown as PushSubscription;
    const { pushManager } = supportPush(old);
    renderApp(<PushToggle />);
    await waitFor(() => expect(pushManager.subscribe).toHaveBeenCalled());
    expect(old.unsubscribe).toHaveBeenCalled();
    await waitFor(() => expect(calls.some((c) => c.path === "/notifications/push/subscriptions")).toBe(true));
  });

  it("explains a browser without push", () => {
    mockApi(allRoutes());
    renderApp(<PushToggle />);
    expect((screen.getByRole("checkbox") as HTMLInputElement).disabled).toBe(true);
  });
});
