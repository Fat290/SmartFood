import { useSyncExternalStore } from "react";

const QUERY = "(max-width: 1023px)";
const subscribe = (onChange: () => void) => {
  const media = window.matchMedia(QUERY);
  media.addEventListener("change", onChange);
  return () => media.removeEventListener("change", onChange);
};

/** Below lg (1024 px): the phone and tablet layout (DESIGN.md, Mobile). False on the server. */
export const useIsMobile = () => useSyncExternalStore(subscribe, () => window.matchMedia(QUERY).matches, () => false);
