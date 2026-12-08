import type { ActivityRead } from "@/lib/api/generated/types.gen";

export type ActivityLine = {
  kind: ActivityRead["kind"];
  userId: string | null;
  by: string | null;
  at: string; // the newest of its events
  names: string[]; // each food once, newest first
  count: number; // events in the line
  quantity: number | null; // of a line with one event
  unit: ActivityRead["unit"];
};

const TOGETHER = 10 * 60_000;

/** The kitchen's feed as lines: what one person did to several foods within ten minutes of each other reads as one
 * line (a scan stocks many foods at once; clearing out spoiled food throws away and lists to buy in turn, so the two
 * kinds interleave). `events` and the lines are newest first. */
export function activityLines(events: ActivityRead[]): ActivityLine[] {
  const lines: (ActivityLine & { oldest: number })[] = [];
  for (const e of events) {
    const at = Date.parse(e.at);
    const last = lines.findLast((l) => l.kind === e.kind && l.userId === e.user_id && l.oldest - at <= TOGETHER);
    if (last) {
      if (!last.names.includes(e.name)) last.names.push(e.name);
      last.count++;
      last.oldest = at;
    } else lines.push({ kind: e.kind, userId: e.user_id, by: e.by, at: e.at, names: [e.name], count: 1, quantity: e.quantity, unit: e.unit, oldest: at });
  }
  return lines;
}
