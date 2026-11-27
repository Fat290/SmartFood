import { create } from "zustand";

/** A short note at the top right (2026-11-27): what you just did, what someone else in the kitchen did, an AI job
 * that finished, or an error. `key` is an i18n key under "toast"; `values` fill it in. */
export type Toast = {
  id: number;
  tone: "ok" | "info" | "error";
  key?: string;
  values?: Record<string, string | number>;
  text?: string; // a message already worded (API errors)
  who?: string; // the member it is about, for their initials disc
};

const MAX = 4;
let next = 1;
let lastSig = "";
let lastAt = 0;

export const useToasts = create<{ list: Toast[]; dismiss: (id: number) => void }>((set) => ({
  list: [],
  dismiss: (id) => set((s) => ({ list: s.list.filter((t) => t.id !== id) })),
}));

/** Show a note. It shows over an open sheet too (user decision 2026-11-27, against the guide's advice to hold it):
 * there the page outside the sheet is inert, so its × cannot be pressed and it simply runs out in 5 s. */
export function toast(t: Omit<Toast, "id">) {
  // The same note twice within 2 s is one note (React runs effects twice in development; an event can repeat a write)
  const sig = JSON.stringify([t.tone, t.key, t.values, t.text, t.who]);
  const now = Date.now();
  if (sig === lastSig && now - lastAt < 2000) return;
  lastSig = sig;
  lastAt = now;
  useToasts.setState((s) => ({ list: [{ ...t, id: next++ }, ...s.list].slice(0, MAX) }));
}
