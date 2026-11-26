"use client";

import { useSyncExternalStore } from "react";

// The session itself is an httpOnly cookie the backend sets at sign-in (sec-5.3, 2026-11-26): no script on the page
// can read it, so an XSS cannot carry it off. Kept here is only whether this browser signed in, to choose between the
// app and the sign-in screen; it is not a secret, and a 401 from the API turns it off.
const KEY = "sfg.signedIn";
const LEGACY_TOKEN = "sfg.token"; // the JWT used to live here before the cookie; removed on the next sign-in or out
const listeners = new Set<() => void>();

export function isSignedIn(): boolean {
  try {
    return localStorage.getItem(KEY) === "1";
  } catch {
    return false; // server render, private mode or blocked storage
  }
}

export function setSignedIn(on: boolean) {
  try {
    localStorage.removeItem(LEGACY_TOKEN);
    if (on) localStorage.setItem(KEY, "1");
    else {
      localStorage.removeItem(KEY);
      localStorage.removeItem("sfg.chat"); // the open assistant conversation (KitchenAssistant): the next account starts fresh
    }
  } catch {
    // storage blocked: the gate follows the API's 401s instead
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

/** Signed in or not; `undefined` while it cannot be known yet (server render). */
export const useSignedIn = () => useSyncExternalStore<boolean | undefined>(subscribe, isSignedIn, () => undefined);

/** A readable message from a failed API call ({detail} from FastAPI, or a network error). */
export function errorText(e: unknown): string {
  if (e && typeof e === "object" && "detail" in e) {
    const d = (e as { detail: unknown }).detail;
    if (typeof d === "string") return d;
    if (Array.isArray(d) && d[0] && typeof d[0] === "object" && "msg" in d[0]) return String(d[0].msg); // 422 validation
  }
  return e instanceof Error ? e.message : "Something went wrong, try again";
}
