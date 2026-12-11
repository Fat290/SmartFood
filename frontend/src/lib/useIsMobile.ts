import { useSyncExternalStore } from "react";

// Three layouts (DESIGN.md, Responsive; user decisions 2026-12-11): a bottom sheet on phones and upright tablets, a side
// panel with an icon bar on a phone held sideways, the desktop HUD from 1024 px. `short:` in globals.css is the same
// query as SHORT. Its 560 px floor keeps an upright phone with the keyboard open out of it
const SHORT = "(min-width: 560px) and (max-width: 1023px) and (max-height: 500px)";
const SHEET = "(max-width: 559.98px), (max-width: 1023px) and (min-height: 500.02px)";
const SMALL = "(max-width: 1023px)";

const matching = (query: string) => {
  const subscribe = (onChange: () => void) => {
    const media = window.matchMedia(query);
    media.addEventListener("change", onChange);
    return () => media.removeEventListener("change", onChange);
  };
  return () => useSyncExternalStore(subscribe, () => window.matchMedia(query).matches, () => false); // false on the server
};

/** The content sits in the bottom sheet. */
export const useIsMobile = matching(SHEET);
/** A phone held sideways: too low for a sheet. */
export const useIsShort = matching(SHORT);
/** Any phone or tablet below 1024 px: lighter 3D, full-screen chat. */
export const useIsSmall = matching(SMALL);
