import type { Toast } from "@/lib/toast";

type Notice = Omit<Toast, "id">;
type Data = { name?: string; dish_name?: string; dish?: string; entries?: unknown[]; ideas?: unknown[] } | null;

// Requests that say nothing on success (reads, background work, each −/+ step) or whose own screen shows the result
const QUIET = [/^\/auth\/logout$/, /^\/advisory\//, /^\/assistant\//, /^\/push\//, /^\/recipes\//, /^\/vision\/scans$/, /^\/predictions\//];
// Requests whose screen already shows the failure in place (an empty result card, the chat bubble, the scan status)
const OWN_ERROR = [/^\/meals\/analyze$/, /^\/recipes\//, /^\/assistant\//, /^\/vision\/scans$/];

/** What to tell the user after a write of the API succeeded: your own action, worded in the "toast" messages. */
export function successNotice(method: string, path: string, body: unknown, data: Data): Notice | null {
  if (QUIET.some((r) => r.test(path))) return null;
  const name = data?.name ?? data?.dish_name ?? data?.dish ?? "";
  const ok = (key: string, values: Record<string, string | number> = { name }): Notice => ({ tone: "ok", key: `toast.${key}`, values });
  const is = (m: string, re: RegExp) => method === m && re.test(path);
  if (method === "POST" && /^\/auth\/(login|register|google)$/.test(path)) return ok("signedIn");
  if (is("POST", /^\/inventory\/entries$/)) return ok("stockAdded");
  if (is("PATCH", /^\/inventory\/entries\/[^/]+$/)) return ok("stockUpdated");
  if (is("DELETE", /^\/inventory\/entries\/[^/]+$/)) return ok("stockRemoved");
  if (is("POST", /\/consume$/)) return ok("used");
  if (is("POST", /\/discard$/)) return ok("discarded");
  if (is("POST", /^\/vision\/scans\/[^/]+\/confirm$/)) return ok("scanSaved", { count: data?.entries?.length ?? 0 });
  if (is("POST", /^\/shopping\/items$/) || is("POST", /^\/shopping\/ideas\/[^/]+\/add$/)) return ok("cartAdded");
  if (is("PATCH", /^\/shopping\/items\/[^/]+$/)) {
    const done = (body as { is_done?: boolean } | null)?.is_done;
    return done === undefined ? null : ok(done ? "bought" : "unbought"); // an amount step is not worth a note
  }
  if (is("DELETE", /^\/shopping\/items\/[^/]+$/)) return ok("cartRemoved");
  if (is("POST", /^\/shopping\/ideas$/)) return { tone: "info", key: "toast.ideasReady", values: { count: data?.ideas?.length ?? 0 } };
  if (is("POST", /^\/meals\/analyze$/)) return { tone: "info", key: "toast.mealRead", values: { name } };
  if (is("POST", /^\/meals$/)) return ok("mealSaved");
  if (is("POST", /^\/households\/join$/)) return ok("joined");
  if (is("POST", /^\/households\/me\/leave$/)) return ok("left");
  if (is("DELETE", /^\/households\/me\/members\//)) return ok("memberRemoved");
  if (is("POST", /^\/households\/me\/invite-code$/)) return ok("newCode");
  if (["PATCH", "PUT"].includes(method) && /^\/(users\/me|households\/me)/.test(path)) return ok("saved");
  return null;
}

/** Whether a failed write should show as a red note (most do; some screens show their own failure in place). */
export const errorNotice = (path: string) => !OWN_ERROR.some((r) => r.test(path));
