import type { MetadataRoute } from "next";

const icons = [{ src: "/icons/icon-192.png", sizes: "192x192", type: "image/png" }];

/** PWA manifest: installable from Settings or the browser menu (Android, desktop) or Share > Add to Home Screen (iOS
 * 16.4+, which Web Push on iPhone needs). Offline shows an error page only (public/sw.js): the app needs the API anyway.
 * English like the app's name: the manifest is one static file for both languages. */
export default function manifest(): MetadataRoute.Manifest {
  return {
    id: "/",
    name: "Smart Food Guardian",
    short_name: "Food Guardian",
    description: "See what is fresh in your fridge and what to use or throw out first",
    start_url: "/",
    display: "standalone",
    background_color: "#f3f3f1",
    theme_color: "#f3f3f1",
    icons: [
      ...icons,
      { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png" },
      { src: "/icons/icon-maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
    // Press and hold the icon; AppShell reads `open` (lib/pwa.ts openedAt). Four, as most Android launchers show no
    // more (user decision 2026-12-16; were Scan, Fridge, Shopping list, whose `open` values still work)
    shortcuts: [
      { name: "Check freshness", short_name: "Freshness", url: "/?open=freshness", icons },
      { name: "Food to use soon", short_name: "Use soon", url: "/?open=expiring", icons },
      { name: "This week's menu", short_name: "Menu", url: "/?open=week", icons },
      { name: "Today's meals", short_name: "Meals", url: "/?open=meals", icons },
    ],
  };
}
