"use client";

import { useEffect, useRef } from "react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { API_URL } from "@/lib/api/client-config";
import { householdsReadHouseholdOptions, usersReadMeOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { toast } from "@/lib/toast";

// One line of GET /households/me/events (server-sent, so no OpenAPI schema for the body): what changed and who did it
type Change = { area: "stock" | "shopping" | "household" | "plan"; action: string; name: string | null; count: number | null; by: string };

/** Keeps every member's app live (2026-11-27): a change anyone in the kitchen makes reloads the data at once, and a
 * change by someone else shows as a note at the top right. The browser's EventSource
 * reconnects on its own; each reconnect reloads everything, so nothing missed while offline stays stale. */
export function KitchenSync() {
  const queryClient = useQueryClient();
  const home = useQuery(householdsReadHouseholdOptions());
  const me = useQuery(usersReadMeOptions());
  const homeId = home.data?.id;
  // The handler reads the latest members and "me" without reopening the stream
  const people = useRef({ me: "", names: new Map<string, string>() });
  useEffect(() => {
    people.current = { me: me.data?.id ?? "", names: new Map((home.data?.members ?? []).map((m) => [m.id, m.full_name])) };
  }, [me.data?.id, home.data?.members]);

  // One stream per kitchen: joining or leaving one opens the new kitchen's stream
  useEffect(() => {
    if (!homeId) return;
    const source = new EventSource(`${API_URL}/api/v1/households/me/events`, { withCredentials: true });
    let opened = false;
    source.onopen = () => {
      if (opened) void queryClient.invalidateQueries(); // back after a drop: catch up
      opened = true;
    };
    source.onmessage = (m) => {
      void queryClient.invalidateQueries();
      const c = JSON.parse(m.data) as Change;
      const own = c.by === people.current.me;
      // Food you just put away or changed that needs attention (2026-12-11); the others find it in their bell
      if (c.action === "reminded") {
        if (own && c.count) toast({ tone: "info", key: "sync.stock.reminded", values: { name: c.name ?? "", count: c.count } });
        return;
      }
      if (own) return; // your own change already said how it went
      const who = people.current.names.get(c.by);
      toast({ tone: "info", key: `sync.${c.area}.${c.action}`, values: { who: who ?? "", name: c.name ?? "", count: c.count ?? 0 }, who });
    };
    return () => source.close();
  }, [homeId, queryClient]);

  return null;
}
