import { shoppingAddItem } from "@/lib/api/generated";
import type { EntryRead } from "@/lib/api/generated";
import type { Toast } from "@/lib/toast";

type Notice = Omit<Toast, "id">;
type Data = { name?: string; dish_name?: string; dish?: string; entries?: unknown[]; ideas?: unknown[]; filled?: number } | null;

let hush = 0;
/** Writes that say how they went in one note of their own (Home's "clear out" card): no note per request. */
export async function quietly<T>(run: () => Promise<T>): Promise<T> {
  hush += 1;
  try {
    return await run();
  } finally {
    hush -= 1;
  }
}

// Requests that say nothing on success (reads, background work, each −/+ step) or whose own screen shows the result
const QUIET = [/^\/auth\/logout$/, /^\/advisory\//, /^\/assistant\//, /^\/push\//, /^\/recipes\//, /^\/vision\/scans$/, /^\/predictions\//];
// Requests whose screen already shows the failure in place (an empty result card, the chat bubble, the scan status)
const OWN_ERROR = [/^\/meals\/analyze$/, /^\/recipes\//, /^\/assistant\//, /^\/vision\/scans$/, /^\/auth\/(?!logout)/];

/** What to tell the user after a write of the API succeeded: your own action, worded in the "toast" messages. */
export function successNotice(method: string, path: string, body: unknown, data: Data): Notice | null {
  if (hush || QUIET.some((r) => r.test(path))) return null;
  const name = data?.name ?? data?.dish_name ?? data?.dish ?? "";
  const ok = (key: string, values: Record<string, string | number> = { name }): Notice => ({ tone: "ok", key: `toast.${key}`, values });
  const is = (m: string, re: RegExp) => method === m && re.test(path);
  // A sign-up is in only once its mailed code comes back (/auth/verify-email)
  if (method === "POST" && /^\/auth\/(login|verify-email|google)$/.test(path)) return ok("signedIn");
  if (path === "/auth/google/link" || path === "/auth/password/confirm" || is("POST", /^\/auth\/methods\/[^/]+\/remove$/)) return ok("saved");
  if (path === "/auth/reset-password" || path === "/auth/change-password") return ok("passwordReset");
  if (is("DELETE", /^\/auth\/sessions\//)) return ok("deviceOut");
  if (path === "/users/me/avatar") return ok("saved");
  if (path === "/users/me/delete") return ok("accountDeleted");
  if (is("POST", /^\/inventory\/entries$/)) return ok("stockAdded");
  if (is("PATCH", /^\/inventory\/entries\/[^/]+$/)) return ok("stockUpdated");
  if (is("DELETE", /^\/inventory\/entries\/[^/]+$/)) return ok("stockRemoved");
  // Used up or thrown away (user decision 2026-12-08): the note offers to buy it again, as the cart does under "ran out"
  const rebuy = (source: "used_up" | "discarded"): Notice["action"] => {
    const e = data as unknown as EntryRead;
    if (e.status === "active") return undefined; // some of it is left
    return { key: "rebuy", run: () => void shoppingAddItem({ body: { name: e.name, food_item_id: e.food_item_id, unit: e.unit, zone: e.zone, source } }) };
  };
  if (is("POST", /\/consume$/)) return { ...ok("used"), action: rebuy("used_up") };
  if (is("POST", /\/discard$/)) return { ...ok("discarded"), action: rebuy("discarded") };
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
  if (is("PUT", /^\/cook\/plan\//) || is("POST", /^\/cook\/plan\/.+\/pick$/)) return ok("planned");
  if (is("PATCH", /^\/cook\/plan\//)) return ok("planMoved");
  if (is("DELETE", /^\/cook\/plan\//)) return ok("planRemoved");
  if (is("POST", /^\/cook\/plan\/arrange$/)) return data?.filled ? ok("arranged", { count: data.filled }) : null;
  if (is("POST", /^\/cook\/plan\/.+\/cooked$/)) return ok("cooked");
  if (is("POST", /^\/households\/join$/)) return ok("joined");
  if (is("POST", /^\/households\/me\/leave$/)) return ok("left");
  if (is("DELETE", /^\/households\/me\/members\//)) return ok("memberRemoved");
  if (is("POST", /^\/households\/me\/invite-code$/)) return ok("newCode");
  if (["PATCH", "PUT"].includes(method) && /^\/(users\/me|households\/me)/.test(path)) return ok("saved");
  return null;
}

/** Whether a failed write should show as a red note (most do; some screens show their own failure in place). */
// Error codes the screen turns into a question of its own (a member's allergen on the week menu: put it anyway?)
const OWN_CODE = ["allergic"];
export const errorNotice = (path: string, data?: { code?: string } | null) => !OWN_ERROR.some((r) => r.test(path)) && !OWN_CODE.includes(data?.code ?? "");
