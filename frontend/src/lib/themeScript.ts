// Apart from lib/theme.ts so the root layout (a Server Component) can import it without React's client hooks
export const THEME_KEY = "sfg.theme";

/** Runs in <head> before the first paint, so a dark page never flashes white (same rules as applyTheme). */
export const THEME_SCRIPT = `try{var t=localStorage.getItem("${THEME_KEY}"),d=t==="dark"||(t!=="light"&&matchMedia("(prefers-color-scheme: dark)").matches);if(d){document.documentElement.classList.add("dark");document.documentElement.style.colorScheme="dark"}}catch(e){}`;
