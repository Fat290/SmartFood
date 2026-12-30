import { afterEach, describe, expect, it, vi } from "vitest";
import { activityLines } from "@/lib/activity";
import { errorText, isSignedIn, setSignedIn } from "@/lib/auth";
import { currentLocale, setLocale } from "@/lib/i18n";
import { PHOTO_TYPES, preparePhoto } from "@/lib/image";
import { errorNotice, quietly, successNotice } from "@/lib/notices";
import { toast, useToasts } from "@/lib/toast";
import type { ActivityRead } from "@/lib/api/generated/types.gen";

const ev = (over: Partial<ActivityRead>): ActivityRead =>
  ({ kind: "added", name: "Milk", user_id: "u1", by: "An", at: "2026-12-09T10:00:00Z", quantity: 1, unit: "pcs", ...over }) as ActivityRead;

describe("activityLines", () => {
  it("folds one person's same-kind events within ten minutes into one line, newest first", () => {
    const lines = activityLines([
      ev({ name: "Milk", at: "2026-12-09T10:20:00Z" }),
      ev({ name: "Eggs", at: "2026-12-09T10:15:00Z" }),
      ev({ name: "Milk", at: "2026-12-09T10:10:00Z" }),
      ev({ name: "Fish", at: "2026-12-09T09:00:00Z" }), // over ten minutes before the last: a new line
      ev({ name: "Kale", kind: "used", at: "2026-12-09T10:12:00Z" }),
      ev({ name: "Kale", user_id: "u2", by: "Bao", at: "2026-12-09T10:11:00Z" }),
    ]);
    expect(lines.map((l) => [l.kind, l.by, l.names, l.count])).toEqual([
      ["added", "An", ["Milk", "Eggs"], 3],
      ["added", "An", ["Fish"], 1],
      ["used", "An", ["Kale"], 1],
      ["added", "Bao", ["Kale"], 1],
    ]);
    expect(lines[0].at).toBe("2026-12-09T10:20:00Z");
  });
});

describe("auth", () => {
  it("remembers sign-in, drops the legacy token and the open chat on sign-out, and tells listeners", () => {
    localStorage.setItem("sfg.token", "old");
    localStorage.setItem("sfg.chat", "x");
    setSignedIn(true);
    expect(isSignedIn()).toBe(true);
    expect(localStorage.getItem("sfg.token")).toBeNull();
    setSignedIn(false);
    expect(isSignedIn()).toBe(false);
    expect(localStorage.getItem("sfg.chat")).toBeNull();
  });

  it("reads FastAPI errors, validation errors and plain errors", () => {
    expect(errorText({ detail: "No such food" })).toBe("No such food");
    expect(errorText({ detail: [{ msg: "field required" }] })).toBe("field required");
    expect(errorText(new Error("offline"))).toBe("offline");
    expect(errorText(42)).toBe("Something went wrong, try again");
  });

  it("treats blocked storage as signed out", () => {
    vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
      throw new Error("blocked");
    });
    expect(isSignedIn()).toBe(false);
  });
});

describe("locale", () => {
  it("uses the saved choice, else the browser language", () => {
    setLocale("vi");
    expect(currentLocale()).toBe("vi");
    localStorage.clear();
    vi.spyOn(navigator, "language", "get").mockReturnValue("vi-VN");
    expect(currentLocale()).toBe("vi");
    vi.spyOn(navigator, "language", "get").mockReturnValue("en-US");
    expect(currentLocale()).toBe("en");
  });
});

describe("preparePhoto", () => {
  afterEach(() => vi.unstubAllGlobals());
  const file = (type: string, size: number, name = "a.png") => {
    const f = new File(["x"], name, { type });
    Object.defineProperty(f, "size", { value: size });
    return f;
  };

  it("refuses other types and keeps small photos as they are", async () => {
    expect(PHOTO_TYPES).toContain("image/webp");
    expect(await preparePhoto(file("image/gif", 10))).toBe("type");
    const small = file("image/png", 1000);
    expect(await preparePhoto(small)).toBe(small);
  });

  it("redraws a big photo as JPEG, or refuses it when unreadable or still too big", async () => {
    const close = vi.fn();
    vi.stubGlobal("createImageBitmap", vi.fn(async () => ({ width: 4000, height: 2000, close })));
    vi.spyOn(HTMLCanvasElement.prototype, "getContext").mockReturnValue({ drawImage: vi.fn() } as never);
    const blob = (size: number) => vi.spyOn(HTMLCanvasElement.prototype, "toBlob").mockImplementation(function (this: HTMLCanvasElement, done) {
      expect([this.width, this.height]).toEqual([1920, 960]);
      const b = new Blob(["y"], { type: "image/jpeg" });
      Object.defineProperty(b, "size", { value: size });
      done(b);
    });
    blob(500_000);
    const out = await preparePhoto(file("image/png", 5_000_000, "big.png"));
    expect(out).toBeInstanceOf(File);
    expect((out as File).name).toBe("big.jpg");
    expect(close).toHaveBeenCalled();

    blob(11 * 1024 * 1024);
    expect(await preparePhoto(file("image/png", 5_000_000))).toBe("size");

    vi.spyOn(HTMLCanvasElement.prototype, "toBlob").mockImplementation((done) => done(null));
    const keep = file("image/png", 5_000_000);
    expect(await preparePhoto(keep)).toBe(keep);
    expect(await preparePhoto(file("image/png", 12 * 1024 * 1024))).toBe("size");

    vi.stubGlobal("createImageBitmap", vi.fn(async () => Promise.reject(new Error("bad"))));
    expect(await preparePhoto(file("image/jpeg", 5_000_000))).toBe("type");
  });
});

describe("notices", () => {
  it("words each write the app reports, and stays quiet for the rest", () => {
    const n = (m: string, p: string, body: unknown = null, data: unknown = { name: "Milk" }) => successNotice(m, p, body, data as never);
    expect(n("POST", "/auth/login")?.key).toBe("toast.signedIn");
    expect(n("POST", "/auth/verify-email")?.key).toBe("toast.signedIn");
    expect(n("POST", "/auth/register")).toBeNull(); // not in before the code
    expect(n("POST", "/auth/google/link")?.key).toBe("toast.saved");
    expect(n("POST", "/auth/methods/google/remove")?.key).toBe("toast.saved");
    expect(n("POST", "/auth/password/confirm")?.key).toBe("toast.saved");
    expect(n("POST", "/auth/reset-password")?.key).toBe("toast.passwordReset");
    expect(n("POST", "/auth/change-password")?.key).toBe("toast.passwordReset");
    expect(n("DELETE", "/auth/sessions/1")?.key).toBe("toast.deviceOut");
    expect(n("DELETE", "/users/me/avatar")?.key).toBe("toast.saved");
    expect(n("POST", "/inventory/entries")?.key).toBe("toast.stockAdded");
    expect(n("PATCH", "/inventory/entries/1")?.key).toBe("toast.stockUpdated");
    expect(n("DELETE", "/inventory/entries/1")?.key).toBe("toast.stockRemoved");
    expect(n("POST", "/vision/scans/1/confirm", null, { entries: [1, 2] })?.values).toEqual({ count: 2 });
    expect(n("POST", "/shopping/items")?.key).toBe("toast.cartAdded");
    expect(n("POST", "/shopping/ideas/1/add")?.key).toBe("toast.cartAdded");
    expect(n("PATCH", "/shopping/items/1", { is_done: true })?.key).toBe("toast.bought");
    expect(n("PATCH", "/shopping/items/1", { is_done: false })?.key).toBe("toast.unbought");
    expect(n("PATCH", "/shopping/items/1", { quantity: 2 })).toBeNull();
    expect(n("DELETE", "/shopping/items/1")?.key).toBe("toast.cartRemoved");
    expect(n("POST", "/shopping/ideas", null, { ideas: [1] })).toMatchObject({ tone: "info", values: { count: 1 } });
    expect(n("POST", "/meals/analyze", null, { dish_name: "Pho" })?.values).toEqual({ name: "Pho" });
    expect(n("POST", "/meals")?.key).toBe("toast.mealSaved");
    expect(n("PUT", "/cook/plan/2026-12-09/dinner")?.key).toBe("toast.planned");
    expect(n("POST", "/cook/plan/2026-12-09/dinner/pick")?.key).toBe("toast.planned");
    expect(n("PATCH", "/cook/plan/1")?.key).toBe("toast.planMoved");
    expect(n("DELETE", "/cook/plan/1")?.key).toBe("toast.planRemoved");
    expect(n("POST", "/cook/plan/1/cooked")?.key).toBe("toast.cooked");
    expect(n("POST", "/cook/plan/arrange", null, { filled: 3 })?.values).toEqual({ count: 3 });
    expect(n("POST", "/cook/plan/arrange", null, { filled: 0 })).toBeNull();
    expect(n("POST", "/households/join")?.key).toBe("toast.joined");
    expect(n("POST", "/households/me/leave")?.key).toBe("toast.left");
    expect(n("DELETE", "/households/me/members/2")?.key).toBe("toast.memberRemoved");
    expect(n("POST", "/households/me/invite-code")?.key).toBe("toast.newCode");
    expect(n("PATCH", "/users/me")?.key).toBe("toast.saved");
    expect(n("POST", "/assistant/chat")).toBeNull();
    expect(n("GET", "/elsewhere")).toBeNull();
  });

  it("offers to buy again only when nothing is left", async () => {
    const fetchSpy = vi.fn(async () => Response.json({}));
    vi.stubGlobal("fetch", fetchSpy);
    const gone = successNotice("POST", "/inventory/entries/1/consume", null, { name: "Milk", status: "consumed" } as never);
    expect(gone?.key).toBe("toast.used");
    gone?.action?.run();
    await vi.waitFor(() => expect(fetchSpy).toHaveBeenCalled());
    expect(successNotice("POST", "/inventory/entries/1/discard", null, { name: "Milk", status: "active" } as never)?.action).toBeUndefined();
  });

  it("hushes notes inside quietly() and knows which screens show their own errors", async () => {
    expect(await quietly(async () => successNotice("POST", "/meals", null, null))).toBeNull();
    expect(errorNotice("/meals/analyze")).toBe(false);
    expect(errorNotice("/inventory/entries")).toBe(true);
    expect(errorNotice("/cook/plan/2026-12-09/dinner", { code: "allergic" })).toBe(false); // the menu asks instead
  });
});

describe("toast", () => {
  it("shows newest first, drops a repeat, keeps four and sends held-back writes", () => {
    useToasts.setState({ list: [] });
    const gone = vi.fn();
    toast({ tone: "ok", key: "a", onGone: gone });
    toast({ tone: "ok", key: "b" });
    toast({ tone: "ok", key: "b" }); // the same note within 2 s
    expect(useToasts.getState().list.map((t) => t.key)).toEqual(["b", "a"]);
    for (const k of ["c", "d", "e"]) toast({ tone: "info", key: k });
    expect(useToasts.getState().list).toHaveLength(4);
    expect(gone).toHaveBeenCalledTimes(1); // "a" was pushed out
    const id = useToasts.getState().list[0].id;
    useToasts.getState().dismiss(id, true);
    expect(useToasts.getState().list.find((t) => t.id === id)).toBeUndefined();
    const held = vi.fn();
    toast({ tone: "ok", key: "f", onGone: held });
    window.dispatchEvent(new Event("pagehide"));
    expect(held).toHaveBeenCalled();
    expect(useToasts.getState().list).toEqual([]);
  });
});
