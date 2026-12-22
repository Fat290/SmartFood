"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useEffect, useState, type ReactNode } from "react";
import { client } from "@/lib/api/generated/client.gen";
import { errorText, isSignedIn, setSignedIn } from "@/lib/auth";
import { I18nProvider, currentLocale } from "@/lib/i18n";
import { errorNotice, successNotice } from "@/lib/notices";
import { watchVersion } from "@/lib/pwa";
import { toast } from "@/lib/toast";
import { Toaster } from "@/components/ui/Toaster";
import { LiquidGlass } from "@/lib/LiquidGlass";

// Registered once per page: a hot reload runs this module again, and a second copy of the response interceptor
// showed every note twice. The ids survive the reload on globalThis, so the old copies are taken off first
const registered = globalThis as { __sfgInterceptors?: [number, number] };
if (registered.__sfgInterceptors) {
  client.interceptors.request.eject(registered.__sfgInterceptors[0]);
  client.interceptors.response.eject(registered.__sfgInterceptors[1]);
}

// The API words its validation errors (422) in the app's language
const requestId = client.interceptors.request.use((request) => {
  request.headers.set("Accept-Language", currentLocale());
  return request;
});

// An expired or revoked session cookie: sign out, and the AuthGate shows the sign-in screen. Every write also says how
// it went in a note at the top right (2026-11-27): one place for the whole app instead of a message per screen
const responseId = client.interceptors.response.use(async (response, request, opts) => {
  if (response.status === 401 && isSignedIn()) setSignedIn(false);
  if (request.method === "GET") return response;
  const path = new URL(request.url).pathname.replace(/^\/api\/v1/, "");
  const data = await response.clone().json().catch(() => null);
  if (response.ok) {
    const note = successNotice(request.method, path, opts.body, data);
    if (note) toast(note);
  } else if ((response.status !== 401 || path.startsWith("/auth/")) && errorNotice(path, data)) {
    toast({ tone: "error", text: errorText(data) }); // a 401 elsewhere is the sign-out above, not an error to read
  }
  return response;
});
registered.__sfgInterceptors = [requestId, responseId];

/** One QueryClient per browser tab (useState, so a re-render never makes a second one). */
export function Providers({ children }: { children: ReactNode }) {
  const [queryClient] = useState(() => new QueryClient({ defaultOptions: { queries: { staleTime: 30_000, retry: 1 } } }));
  // PWA: the service worker shows pushed reminders and the offline page (public/sw.js)
  useEffect(() => {
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js", { scope: "/", updateViaCache: "none" }).catch(() => {});
  }, []);
  useEffect(() => watchVersion(), []);
  return (
    <QueryClientProvider client={queryClient}>
      <I18nProvider>
        {children}
        <Toaster />
        <LiquidGlass />
      </I18nProvider>
    </QueryClientProvider>
  );
}
