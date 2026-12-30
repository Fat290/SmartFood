import { beforeEach, describe, expect, it, vi } from "vitest";
import { mockApi, status } from "@/test/render";

// The access token lives 15 minutes; the fetch under the generated client renews it and the app never notices
describe("fetchSignedIn", () => {
  const URL_ = "http://localhost:8000/api/v1";
  let api: typeof import("./client-config");
  beforeEach(async () => {
    vi.resetModules(); // the time of the last renewal is kept in the module
    api = await import("./client-config");
  });
  /** A server whose access token has run out until /auth/refresh is called. */
  const expired = (refresh: unknown = undefined) => {
    let good = false;
    return mockApi({
      "POST /auth/refresh": async () => {
        await new Promise((r) => setTimeout(r, 20));
        good = refresh === undefined;
        return refresh;
      },
      "POST /auth/login": status(401, { detail: "Wrong email or password" }),
      "POST /shopping/items": () => (good ? { id: 1 } : status(401)),
      "GET /users/me": () => (good ? { id: 1 } : status(401)),
    });
  };

  it("renews once for many requests and sends each again, body included", async () => {
    const calls = expired();
    const answers = await Promise.all([
      api.fetchSignedIn(`${URL_}/users/me`),
      api.fetchSignedIn(`${URL_}/shopping/items`, { method: "POST", body: JSON.stringify({ name: "Milk" }) }),
      api.fetchSignedIn(`${URL_}/users/me`),
    ]);
    expect(answers.map((r) => r.status)).toEqual([200, 200, 200]);
    expect(calls.filter((c) => c.path === "/auth/refresh")).toHaveLength(1);
    expect(calls.filter((c) => c.path === "/shopping/items").map((c) => c.body)).toEqual([{ name: "Milk" }, { name: "Milk" }]);
  });

  it("does not renew again for a 401 to a request sent before the last renewal", async () => {
    let asked = 0;
    const calls = mockApi({
      "POST /auth/refresh": undefined,
      "GET /users/me": async () => {
        if (++asked > 1) return { id: 1 };
        await new Promise((r) => setTimeout(r, 5));
        await api.renewSession(); // another request's renewal ends while this one is still under way
        return status(401);
      },
    });
    expect((await api.fetchSignedIn(`${URL_}/users/me`)).status).toBe(200);
    expect(calls.filter((c) => c.path === "/auth/refresh")).toHaveLength(1);
  });

  it("renews for the signed-in routes under /auth too, not for signing in", async () => {
    let good = false;
    const calls = mockApi({
      "POST /auth/refresh": () => void (good = true),
      "GET /auth/sessions": () => (good ? [] : status(401)),
      "POST /auth/login": status(401),
      "POST /auth/google": status(401),
    });
    expect((await api.fetchSignedIn(`${URL_}/auth/login`, { method: "POST" })).status).toBe(401);
    expect((await api.fetchSignedIn(`${URL_}/auth/google`, { method: "POST" })).status).toBe(401);
    expect(calls).toHaveLength(2);
    expect((await api.fetchSignedIn(`${URL_}/auth/sessions`)).status).toBe(200);
  });

  it("renews for the Settings changes that take a mailed code (a sheet left open past 15 minutes)", async () => {
    for (const path of ["/auth/confirm-code", "/auth/google/link", "/auth/password", "/auth/password/confirm", "/auth/methods/google/remove"]) {
      vi.resetModules();
      api = await import("./client-config");
      let good = false;
      const calls = mockApi({
        "POST /auth/refresh": () => void (good = true),
        [`POST ${path}`]: () => (good ? {} : status(401)),
      });
      expect((await api.fetchSignedIn(`${URL_}${path}`, { method: "POST", body: "{}" })).status, path).toBe(200);
      expect(calls.filter((c) => c.path === "/auth/refresh"), path).toHaveLength(1);
    }
  });

  it("passes the 401 on when the session is over, and only then", async () => {
    expired(status(401));
    expect((await api.fetchSignedIn(`${URL_}/users/me`)).status).toBe(401);
    expired(status(502)); // the server is restarting: not a reason to sign anyone out
    expect((await api.fetchSignedIn(`${URL_}/users/me`)).status).toBe(502);
  });

  it("leaves sign-in requests alone", async () => {
    const calls = expired();
    expect((await api.fetchSignedIn(`${URL_}/auth/login`, { method: "POST" })).status).toBe(401);
    expect(calls).toHaveLength(1);
  });
});
