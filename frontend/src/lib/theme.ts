import { useSyncExternalStore } from "react";
import { THEME_KEY as KEY } from "@/lib/themeScript";

/** Light or dark (user decision 2026-12-09): follows the device until the user picks one in Settings or on the HUD
 * button; the pick is kept per browser. `.dark` on <html> switches the colour tokens (globals.css) and the room's
 * night light map (KitchenScene). */
export type Theme = "system" | "light" | "dark";
export const THEMES: Theme[] = ["system", "light", "dark"];
// The browser bar's colour: the canvas token of each mode
const BAR = { light: "#f3f3f1", dark: "#171615" };

const listeners = new Set<() => void>();
const deviceDark = () => window.matchMedia("(prefers-color-scheme: dark)").matches;

export function currentTheme(): Theme {
  try {
    const saved = localStorage.getItem(KEY);
    if (saved === "light" || saved === "dark") return saved;
  } catch {
    // storage blocked: follow the device
  }
  return "system";
}

export const isDark = (theme = currentTheme()) => theme === "dark" || (theme === "system" && deviceDark());

/** Puts the mode on the page: the class the tokens hang on, the native controls' scheme, the browser bar. */
export function applyTheme() {
  const dark = isDark();
  const root = document.documentElement;
  root.classList.toggle("dark", dark);
  root.style.colorScheme = dark ? "dark" : "light";
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", BAR[dark ? "dark" : "light"]);
}

export function setTheme(theme: Theme) {
  try {
    if (theme === "system") localStorage.removeItem(KEY);
    else localStorage.setItem(KEY, theme);
  } catch {
    // the choice lasts until reload
  }
  applyTheme();
  listeners.forEach((l) => l());
}

const subscribe = (cb: () => void) => {
  listeners.add(cb);
  const media = window.matchMedia("(prefers-color-scheme: dark)");
  const follow = () => {
    applyTheme();
    cb();
  };
  media.addEventListener("change", follow); // the device switched (sunset on a phone set to automatic)
  return () => {
    listeners.delete(cb);
    media.removeEventListener("change", follow);
  };
};

export const useTheme = () => useSyncExternalStore<Theme>(subscribe, currentTheme, () => "system");
/** Whether the page is dark now; false during the server render. */
export const useDark = () => useSyncExternalStore(subscribe, () => isDark(), () => false);

