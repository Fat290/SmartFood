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
    // Press and hold the icon (user decision 2026-12-11); AppShell reads `open` (lib/pwa.ts openedAt)
    shortcuts: [
      { name: "Scan food", short_name: "Scan", url: "/?open=scanner", icons },
      { name: "My fridge", short_name: "Fridge", url: "/?open=inventory", icons },
      { name: "Shopping list", short_name: "Shopping", url: "/?open=cart", icons },
    ],
  };
}
