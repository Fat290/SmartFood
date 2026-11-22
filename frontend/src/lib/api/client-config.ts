import type { CreateClientConfig } from "./generated/client.gen";
import { getToken } from "@/lib/auth";

/** The generated client's base URL: NEXT_PUBLIC_API_URL, else the local backend. Paths already carry /api/v1.
 * `auth` fills `Authorization: Bearer` on every operation the OpenAPI schema marks as secured. */
export const createClientConfig: CreateClientConfig = (config) => ({
  ...config,
  baseUrl: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
  auth: () => getToken() ?? undefined,
});
