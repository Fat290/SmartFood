import type { CreateClientConfig } from "./generated/client.gen";

/** NEXT_PUBLIC_API_URL, else the backend on port 8000 of the machine the page came from: localhost on the PC, the PC's
 * Wi-Fi address on a phone (http://192.168.x.x:3000 -> :8000; the browser's own localhost would be the phone). */
export const API_URL =
  process.env.NEXT_PUBLIC_API_URL || (typeof window === "undefined" ? "http://localhost:8000" : `${location.protocol}//${location.hostname}:8000`);

let renewing: Promise<Response> | null = null;
let renewedAt = 0;

/** Swap the refresh cookie for a new pair (the access token lives 15 minutes). One request at a time: each refresh
 * token works once. 401 = the session is over; it rejects when the server cannot be reached. */
export function renewSession(): Promise<Response> {
  renewing ??= fetch(`${API_URL}/api/v1/auth/refresh`, { method: "POST", credentials: "include" })
    .then((r) => {
      if (r.ok) renewedAt = Date.now();
      return r;
    })
    .finally(() => (renewing = null));
  return renewing;
}

/** fetch that renews an expired session and sends the request again, so the app never sees a 401 that a renewal cures.
 * A renewal that fails for another reason (server restarting) is passed on as that failure: it must not sign anyone out. */
export const fetchSignedIn: typeof fetch = async (input, init) => {
  const request = new Request(input, init);
  // Signing in has no session to renew. Every other /auth route is a signed-in user's (devices, confirm codes, linking
  // Google, adding a password...): a 401 there renews too, or a Settings sheet left open 15 minutes signs the user out
  if (/^\/api\/v1\/auth\/(login|register|verify-email|google|forgot-password|reset-password|refresh|options)$/.test(new URL(request.url).pathname)) {
    return fetch(request);
  }
  const again = request.clone(); // a body can be sent once
  const sentAt = Date.now();
  const response = await fetch(request);
  if (response.status !== 401) return response;
  if (renewedAt <= sentAt) {
    const renewed = await renewSession();
    if (!renewed.ok) return renewed.status === 401 ? response : renewed.clone();
  }
  return fetch(again);
};

/** The generated client's base URL: API_URL. Paths already carry /api/v1.
 * Every request carries the httpOnly session cookie (`credentials: "include"`); the backend's CORS allows it for
 * CORS_ORIGINS only, and SameSite=Lax keeps other sites' forms from writing with it. */
export const createClientConfig: CreateClientConfig = (config) => ({
  ...config,
  baseUrl: API_URL,
  credentials: "include",
  fetch: fetchSignedIn,
});
