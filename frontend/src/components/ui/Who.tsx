"use client";

import { useQuery } from "@tanstack/react-query";
import { householdsReadHouseholdOptions, usersReadMeOptions } from "@/lib/api/generated/@tanstack/react-query.gen";

/** Whose things show only in a shared kitchen (two people or more, user decision 2026-11-27), and who "me" is. */
export function useShared() {
  const home = useQuery(householdsReadHouseholdOptions());
  const me = useQuery(usersReadMeOptions());
  return { shared: (home.data?.members.length ?? 1) > 1, meId: me.data?.id };
}

// Pale fills from the app's own tints, one per person (the same name always gets the same one); ink text on all of them
const FILLS = ["bg-lime", "bg-[#cfe6c6]", "bg-[#f8d8b4]", "bg-[#d9e2ec]", "bg-[#f9cfdc]", "bg-[#e9e3cf]"];
const fill = (name: string) => FILLS[[...name].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7) % FILLS.length];

export const initials = (name: string) =>
  name
    .split(/\s+/)
    .filter(Boolean)
    .slice(-2)
    .map((w) => w[0]?.toUpperCase())
    .join("");

/** A person as a small initials disc, their full name for screen readers and on hover. */
export function Who({ name, size = 20 }: { name: string; size?: number }) {
  return (
    <span
      title={name}
      className={`inline-flex shrink-0 items-center justify-center rounded-full font-semibold text-coal ring-2 ring-white ${fill(name)}`}
      style={{ width: size, height: size, fontSize: Math.round(size * 0.45) }}
    >
      <span aria-hidden>{initials(name)}</span>
      <span className="sr-only">{name}</span>
    </span>
  );
}
