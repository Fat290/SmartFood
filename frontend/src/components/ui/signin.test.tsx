import { act, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it } from "vitest";
import { AuthGate } from "@/components/ui/SignIn";
import { setSignedIn } from "@/lib/auth";
import { useToasts } from "@/lib/toast";
import { allRoutes } from "@/test/fixtures";
import { mockApi, renderApp, status } from "@/test/render";

const input = (label: string | RegExp) => screen.getByLabelText<HTMLInputElement>(label);
const submit = () => document.querySelector<HTMLButtonElement>("button[type=submit]")!;
/** The message under an input, once the input says it has one. */
const errorOf = (el: HTMLInputElement) =>
  el.getAttribute("aria-invalid") === "true" ? document.getElementById(el.getAttribute("aria-describedby")!.split(" ").at(-1)!)!.textContent : null;

function open(routes: Record<string, unknown> = {}) {
  const calls = mockApi({ ...allRoutes(), "GET /auth/options": { password_reset: true }, ...routes });
  renderApp(
    <AuthGate>
      <p>the app</p>
    </AuthGate>,
  );
  return { calls, user: userEvent.setup() };
}

describe("Sign-in screen", () => {
  beforeEach(() => act(() => setSignedIn(false)));

  it("says what is wrong under the input, once it is left, and stops as soon as it is put right", async () => {
    const { calls, user } = open();
    await user.click(submit());
    expect(errorOf(input("Email"))).toBe("Fill in this field");
    expect(document.activeElement).toBe(input("Email"));
    await user.type(input("Email"), "abc");
    expect(errorOf(input("Email"))).toBeNull(); // not while typing
    await user.tab();
    expect(errorOf(input("Email"))).toMatch(/Check the email/);
    await user.type(input("Email"), "@example.com");
    expect(errorOf(input("Email"))).toBeNull();

    await user.click(screen.getByRole("button", { name: "Create account" }));
    expect(input("Email").value).toBe("abc@example.com"); // kept
    await user.type(input("Your name"), "A");
    await user.type(input("Password"), " 12345678");
    await user.click(submit());
    expect(errorOf(input("Your name"))).toBe("Use 2 to 60 characters");
    expect(errorOf(input("Password"))).toMatch(/Remove the space/);
    await user.clear(input("Password"));
    await user.type(input("Password"), "short");
    await user.tab();
    expect(errorOf(input("Password"))).toBe("Use 8 to 64 characters");
    expect(calls.some((c) => c.method === "POST")).toBe(false);
  });

  it("shows and hides the password", async () => {
    const { user } = open();
    const eye = screen.getByRole("button", { name: "Show password" });
    expect(input("Password").type).toBe("password");
    await user.click(eye);
    expect(input("Password").type).toBe("text");
    expect(eye.getAttribute("aria-pressed")).toBe("true");
    await user.click(eye);
    expect(input("Password").type).toBe("password");
  });

  it("puts the API's refusals where they belong", async () => {
    const answers: unknown[] = [
      status(401, { detail: "Wrong email or password", code: "unauthorized" }),
      status(429, { detail: "Too many", code: "rate_limited" }),
      status(503, { detail: "Database asleep", code: "unavailable" }),
      status(422, { detail: [{ loc: ["body", "email"], msg: "Not a valid email address", type: "value_error" }] }),
    ];
    const { user } = open({
      "POST /auth/login": () => answers.shift() ?? Promise.reject(new TypeError("Failed to fetch")),
    });
    await user.type(input("Email"), "a@example.com");
    await user.type(input("Password"), "whatever1");
    await user.click(submit());
    await waitFor(() => expect(errorOf(input("Password"))).toBe("Wrong email or password"));
    expect(document.activeElement).toBe(input("Password"));
    const alert = screen.getByRole("alert");
    for (const text of [/Too many tries/, /Database asleep/]) {
      await user.click(submit());
      await waitFor(() => expect(alert.textContent).toMatch(text));
    }
    await user.click(submit());
    await waitFor(() => expect(errorOf(input("Email"))).toBe("Not a valid email address"));
    await user.click(submit());
    await waitFor(() => expect(alert.textContent).toMatch(/Cannot reach the server/));
  });

  it("creates an account once the mailed code comes back", async () => {
    let right = false;
    const { calls, user } = open({
      "POST /auth/verify-email": () => (right ? { access_token: "t" } : status(422, { detail: "Wrong or expired code", code: "invalid_input" })),
    });
    await user.click(screen.getByRole("button", { name: "Create account" }));
    await user.type(input("Your name"), " Demo ");
    await user.type(input("Email"), "a@example.com");
    await user.type(input("Password"), "whatever1");
    await user.click(submit());
    await screen.findByText(/Enter the 6-digit code just sent to a@example.com/);
    await user.type(input("6-digit code"), "123456");
    await user.click(screen.getByRole("button", { name: "Confirm and sign in" }));
    await waitFor(() => expect(errorOf(input("6-digit code"))).toBe("Wrong or expired code"));
    await user.click(screen.getByRole("button", { name: "Send a new code" }));
    await waitFor(() => expect(calls.filter((c) => c.path === "/auth/register")).toHaveLength(2));
    expect(calls.find((c) => c.path === "/auth/register")?.body).toEqual({ full_name: "Demo", email: "a@example.com", password: "whatever1" });
    right = true;
    await user.click(submit());
    await screen.findByText("the app");
    expect(calls.find((c) => c.path === "/auth/verify-email")?.body).toEqual({ email: "a@example.com", code: "123456" });
  });

  it("asks for a code when a password's email was never confirmed", async () => {
    const { calls, user } = open({ "POST /auth/login": status(403, { detail: "Confirm this email first", code: "email_unverified" }) });
    await user.type(input("Email"), "old@example.com");
    await user.type(input("Password"), "whatever1");
    await user.click(submit());
    await screen.findByText("Confirm your email");
    await user.click(screen.getByRole("button", { name: "Send a new code" }));
    await waitFor(() => expect(calls.filter((c) => c.path === "/auth/login")).toHaveLength(2));
    await user.click(screen.getByRole("button", { name: "Back" }));
    expect(input("Password")).toBeTruthy();
  });

  it("resets a forgotten password with the mailed code and signs in", async () => {
    let right = false;
    const { calls, user } = open({
      "POST /auth/forgot-password": undefined,
      "POST /auth/reset-password": () => (right ? { access_token: "t" } : status(422, { detail: "Wrong or expired code", code: "invalid_input" })),
    });
    await user.type(input("Email"), "a@example.com");
    await user.click(await screen.findByRole("button", { name: "Forgot password?" }));
    expect(input("Email").value).toBe("a@example.com");
    await user.click(submit());
    await screen.findByText(/If a@example.com has an account/);
    await user.type(input("6-digit code"), "12a");
    await user.type(input("New password"), "new-secret-1");
    expect(errorOf(input("6-digit code"))).toBe("The code has exactly 6 digits");
    await user.clear(input("6-digit code"));
    await user.type(input("6-digit code"), "123456");
    await user.click(submit());
    await waitFor(() => expect(errorOf(input("6-digit code"))).toBe("Wrong or expired code"));

    await user.click(screen.getByRole("button", { name: "Send a new code" }));
    await waitFor(() => expect(useToasts.getState().list.some((t) => t.key === "toast.codeResent")).toBe(true));
    expect(calls.filter((c) => c.path === "/auth/forgot-password")).toHaveLength(2);
    right = true;
    await user.click(submit());
    await screen.findByText("the app");
    expect(calls.at(-1)?.body ?? calls.find((c) => c.path === "/auth/reset-password")?.body).toEqual({ email: "a@example.com", code: "123456", password: "new-secret-1" });
  });

  it("goes back, and offers no reset on a server that cannot send mail", async () => {
    const { calls, user } = open();
    await user.click(await screen.findByRole("button", { name: "Forgot password?" }));
    await user.click(screen.getByRole("button", { name: "Back" }));
    expect(input("Password")).toBeTruthy();
    calls.length = 0;
    document.body.replaceChildren();
    open({ "GET /auth/options": { password_reset: false } });
    await waitFor(() => expect(screen.queryByRole("button", { name: "Forgot password?" })).toBeNull());
  });
});
