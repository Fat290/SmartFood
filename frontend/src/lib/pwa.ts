import { useSyncExternalStore } from "react";
import { create } from "zustand";
import { toast } from "@/lib/toast";

/** The app as an installed app (user decisions 2026-12-11): an Install button, shortcuts on the icon, a note when a new
 * version is out. Offline shows only an error page (public/sw.js + public/offline.html): no data is kept on the device. */

type InstallPrompt = Event & { prompt: () => Promise<unknown>; userChoice: Promise<{ outcome: "accepted" | "dismissed" }> };
const useInstall = create<{ prompt: InstallPrompt | null }>(() => ({ prompt: null }));

// Chrome fires this once, often before React has drawn anything: caught here, as the module loads, and kept for the button
if (typeof window !== "undefined") {
  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault(); // our own button instead of the browser's bar
    useInstall.setState({ prompt: e as InstallPrompt });
  });
  window.addEventListener("appinstalled", () => useInstall.setState({ prompt: null }));
}

/** iPhone and iPad (an iPad calls itself a Mac, but a Mac has no touch screen). */
export const isIos = () => typeof navigator !== "undefined" && (/iPhone|iPad|iPod/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1));
/** Opened from its icon, not in a browser tab. */
export const standalone = () => typeof window !== "undefined" && window.matchMedia("(display-mode: standalone)").matches;

const never = () => () => {};
/** How this browser installs the app: a prompt we can open, iOS's Share menu (no API there), or null: installed
 * already, or a browser that cannot. */
export function useInstallWay(): "prompt" | "ios" | null {
  const prompt = useInstall((s) => s.prompt);
  const ios = useSyncExternalStore(never, () => isIos() && !standalone(), () => false);
  return prompt ? "prompt" : ios ? "ios" : null;
}

/** Opens the browser's install dialog. A prompt works once; Chrome sends a new event if the user says no. */
export async function installApp() {
  const { prompt } = useInstall.getState();
  if (!prompt) return;
  useInstall.setState({ prompt: null });
  await prompt.prompt();
}

/** Where a shortcut on the app's icon wants to go (app/manifest.ts): `/?open=freshness`, `expiring`, `week`, a tab id or `cart`. */
export const openedAt = () => new URLSearchParams(window.location.search).get("open");

const VERSION = process.env.NEXT_PUBLIC_VERSION; // the commit the image was built from; unset in development
const HALF_HOUR = 30 * 60_000;

/** Says once that a newer version is live: asked when the app comes back on screen and every half hour. The user
 * reloads when it suits them, so nothing half-typed is lost. Returns the clean-up. */
export function watchVersion(current = VERSION) {
  if (!current) return;
  let told = false;
  const check = async () => {
    if (told || document.hidden) return;
    const live = await fetch("/version", { cache: "no-store" })
      .then((r) => (r.ok ? (r.json() as Promise<{ version: string }>) : null))
      .catch(() => null); // offline, or the server is restarting: ask again next time
    if (told || !live?.version || live.version === current) return;
    told = true;
    toast({ tone: "info", key: "toast.newVersion", stay: true, action: { key: "reload", run: () => window.location.reload() } });
  };
  document.addEventListener("visibilitychange", check);
  const timer = setInterval(check, HALF_HOUR);
  return () => {
    document.removeEventListener("visibilitychange", check);
    clearInterval(timer);
  };
}
