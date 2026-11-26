"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useEffect, useState, type ReactNode } from "react";
import { client } from "@/lib/api/generated/client.gen";
import { isSignedIn, setSignedIn } from "@/lib/auth";
import { I18nProvider, currentLocale } from "@/lib/i18n";

// The API words its validation errors (422) in the app's language
client.interceptors.request.use((request) => {
  request.headers.set("Accept-Language", currentLocale());
  return request;
});

// An expired or revoked session cookie: sign out, and the AuthGate shows the sign-in screen
client.interceptors.response.use((response) => {
  if (response.status === 401 && isSignedIn()) setSignedIn(false);
  return response;
});

/** One QueryClient per browser tab (useState, so a re-render never makes a second one). */
export function Providers({ children }: { children: ReactNode }) {
  const [queryClient] = useState(() => new QueryClient({ defaultOptions: { queries: { staleTime: 30_000, retry: 1 } } }));
  // PWA: the service worker shows pushed reminders (public/sw.js); registering it also makes the app installable
  useEffect(() => {
    if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js", { scope: "/", updateViaCache: "none" }).catch(() => {});
  }, []);
  return (
    <QueryClientProvider client={queryClient}>
      <I18nProvider>{children}</I18nProvider>
    </QueryClientProvider>
  );
}
