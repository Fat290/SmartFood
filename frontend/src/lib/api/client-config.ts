import type { CreateClientConfig } from "./generated/client.gen";

/** The generated client's base URL: NEXT_PUBLIC_API_URL, else the local backend. Paths already carry /api/v1.
 * Every request carries the httpOnly session cookie (`credentials: "include"`); the backend's CORS allows it for
 * CORS_ORIGINS only, and SameSite=Lax keeps other sites' forms from writing with it. */
export const createClientConfig: CreateClientConfig = (config) => ({
  ...config,
  baseUrl: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  credentials: "include",
});
