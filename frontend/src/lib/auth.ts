"use client";

import { useSyncExternalStore } from "react";

// The JWT from /auth/login, /auth/register or /auth/google, kept in localStorage so a reload stays signed in.
// shortcut: localStorage is readable by any script on the page (XSS); move to an httpOnly cookie set by the backend
// before real users sign up
const KEY = "sfg.token";
const listeners = new Set<() => void>();

export function getToken(): string | null {
  try {
    return localStorage.getItem(KEY);
  } catch {
    return null; // server render, private mode or blocked storage
  }
}

export function setToken(token: string | null) {
  try {
    if (token) localStorage.setItem(KEY, token);
    else {
      localStorage.removeItem(KEY);
      localStorage.removeItem("sfg.chat"); // the open assistant conversation (KitchenAssistant): the next account starts fresh
    }
  } catch {
    // storage blocked: the session lasts until the tab closes
  }
  listeners.forEach((l) => l());
}

function subscribe(listener: () => void) {
  listeners.add(listener);
  window.addEventListener("storage", listener); // signing out in one tab signs out the others
  return () => {
    listeners.delete(listener);
    window.removeEventListener("storage", listener);
  };
}

/** The token; `undefined` while it cannot be known yet (server render), `null` when signed out. */
export const useToken = () => useSyncExternalStore<string | null | undefined>(subscribe, getToken, () => undefined);

/** A readable message from a failed API call ({detail} from FastAPI, or a network error). */
export function errorText(e: unknown): string {
  if (e && typeof e === "object" && "detail" in e) {
    const d = (e as { detail: unknown }).detail;
    if (typeof d === "string") return d;
    if (Array.isArray(d) && d[0] && typeof d[0] === "object" && "msg" in d[0]) return String(d[0].msg); // 422 validation
  }
  return e instanceof Error ? e.message : "Something went wrong, try again";
}
