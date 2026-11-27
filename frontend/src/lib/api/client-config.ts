import type { CreateClientConfig } from "./generated/client.gen";

/** NEXT_PUBLIC_API_URL, else the backend on port 8000 of the machine the page came from: localhost on the PC, the PC's
 * Wi-Fi address on a phone (http://192.168.x.x:3000 -> :8000; the browser's own localhost would be the phone). */
export const API_URL =
  process.env.NEXT_PUBLIC_API_URL || (typeof window === "undefined" ? "http://localhost:8000" : `${location.protocol}//${location.hostname}:8000`);

/** The generated client's base URL: API_URL. Paths already carry /api/v1.
 * Every request carries the httpOnly session cookie (`credentials: "include"`); the backend's CORS allows it for
 * CORS_ORIGINS only, and SameSite=Lax keeps other sites' forms from writing with it. */
export const createClientConfig: CreateClientConfig = (config) => ({
  ...config,
  baseUrl: API_URL,
  credentials: "include",
});
