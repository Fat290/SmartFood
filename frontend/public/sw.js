// Service worker: shows the reminders the backend pushes (UC4) and opens the app when one is tapped; without a
// connection, opening the app shows offline.html instead of the browser's error (user decision 2026-12-11: an error page
// only, no food data or photos are kept on the device). Change the number below whenever offline.html changes.
const CACHE = "sfg-offline-1";
const OFFLINE = "/offline.html";

self.addEventListener("install", (event) => {
  self.skipWaiting();
  event.waitUntil(caches.open(CACHE).then((c) => c.add(new Request(OFFLINE, { cache: "reload" }))));
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches
      .keys()
      .then((keys) => Promise.all(keys.filter((k) => k !== CACHE && k !== PREFS).map((k) => caches.delete(k))))
      .then(() => self.clients.claim()),
  );
});

self.addEventListener("fetch", (event) => {
  if (event.request.mode !== "navigate") return; // opening a page only; the API, images and scripts go straight out
  event.respondWith(fetch(event.request).catch(() => caches.match(OFFLINE)));
});

// The app's language: lib/i18n.tsx leaves it here, since a worker cannot read localStorage; before that, the browser's
const PREFS = "sfg-prefs";
const language = () =>
  caches
    .match("/app-language")
    .then((kept) => (kept ? kept.text() : self.navigator.language.toLowerCase().startsWith("vi") ? "vi" : "en"));

self.addEventListener("push", (event) => {
  const data = event.data ? event.data.json() : {};
  event.waitUntil(
    language().then((lang) => self.registration.showNotification(data.title || "Smart Food Guardian", {
      body: (data.texts && data.texts[lang]) || data.body || "",
      icon: "/icons/icon-192.png",
      badge: "/icons/badge-96.png",
      tag: data.body, // the same reminder twice replaces itself instead of stacking
      data: { url: data.url || "/" },
    })),
  );
});

self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const url = event.notification.data?.url || "/";
  event.waitUntil(
    self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((wins) => {
      const open = wins.find((w) => "focus" in w);
      return open ? open.focus() : self.clients.openWindow(url);
    }),
  );
});
