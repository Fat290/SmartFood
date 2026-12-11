import { act, renderHook } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { currentTheme, isDark, setTheme, useDark, useTheme } from "@/lib/theme";
import { THEME_KEY, THEME_SCRIPT } from "@/lib/themeScript";

/** A device that prefers `dark`, whose "change" listeners the test can fire. */
function device(dark: boolean) {
  const listeners = new Set<() => void>();
  const state = { dark };
  vi.spyOn(window, "matchMedia").mockImplementation(
    (q: string) =>
      ({
        matches: q.includes("dark") && state.dark,
        media: q,
        addEventListener: (_: string, l: () => void) => listeners.add(l),
        removeEventListener: (_: string, l: () => void) => listeners.delete(l),
      }) as never,
  );
  return {
    flip(to: boolean) {
      state.dark = to;
      listeners.forEach((l) => l());
    },
  };
}

const root = document.documentElement;

afterEach(() => {
  localStorage.clear();
  root.classList.remove("dark");
  root.style.colorScheme = "";
  document.head.querySelector('meta[name="theme-color"]')?.remove();
});

describe("theme", () => {
  it("follows the device until a pick, keeps the pick and paints the page", () => {
    const meta = document.createElement("meta");
    meta.name = "theme-color";
    document.head.append(meta);
    device(true);
    expect(currentTheme()).toBe("system");
    expect(isDark()).toBe(true);

    setTheme("light");
    expect(localStorage.getItem(THEME_KEY)).toBe("light");
    expect(root.classList.contains("dark")).toBe(false);
    expect(root.style.colorScheme).toBe("light");
    expect(meta.content).toBe("#f3f3f1");

    setTheme("dark");
    expect(currentTheme()).toBe("dark");
    expect(root.classList.contains("dark")).toBe(true);
    expect(meta.content).toBe("#171615");

    setTheme("system");
    expect(localStorage.getItem(THEME_KEY)).toBeNull();
    expect(root.classList.contains("dark")).toBe(true); // the device is dark
  });

  it("reads a broken value as the device's choice", () => {
    localStorage.setItem(THEME_KEY, "sepia");
    expect(currentTheme()).toBe("system");
  });

  it("re-renders on a pick and when the device switches", () => {
    const media = device(false);
    const { result } = renderHook(() => [useTheme(), useDark()] as const);
    expect(result.current).toEqual(["system", false]);
    act(() => media.flip(true));
    expect(result.current).toEqual(["system", true]);
    expect(root.classList.contains("dark")).toBe(true);
    act(() => setTheme("light"));
    expect(result.current).toEqual(["light", false]);
  });

  it("the head script sets dark before the first paint", () => {
    device(false);
    localStorage.setItem(THEME_KEY, "dark");
    new Function(THEME_SCRIPT)();
    expect(root.classList.contains("dark")).toBe(true);
    root.classList.remove("dark");
    localStorage.setItem(THEME_KEY, "light");
    device(true);
    new Function(THEME_SCRIPT)();
    expect(root.classList.contains("dark")).toBe(false);
  });
});
