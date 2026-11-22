import type { MetadataRoute } from "next";

/** PWA manifest: installable from the browser menu (Android, desktop) or Share > Add to Home Screen (iOS 16.4+, which
 * Web Push on iPhone needs). No offline cache: the app needs the API anyway. */
export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Smart Food Guardian",
    short_name: "Food Guardian",
    description: "See what is fresh in your fridge and what to use or throw out first",
    start_url: "/",
    display: "standalone",
    background_color: "#f3f3f1",
    theme_color: "#f3f3f1",
    icons: [
      { src: "/icons/icon-192.png", sizes: "192x192", type: "image/png" },
      { src: "/icons/icon-512.png", sizes: "512x512", type: "image/png" },
      { src: "/icons/icon-maskable-512.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
}
