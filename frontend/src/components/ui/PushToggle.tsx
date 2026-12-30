"use client";

import { useEffect, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import {
  notificationsPushStatusOptions,
  notificationsSubscribeMutation,
  notificationsUnsubscribeMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { notificationsUnsubscribe } from "@/lib/api/generated/sdk.gen";
import { errorText } from "@/lib/auth";
import { isIos, standalone } from "@/lib/pwa";

/** VAPID keys travel as base64url; pushManager.subscribe wants the raw bytes. */
function keyBytes(base64url: string) {
  const b64 = (base64url + "=".repeat((4 - (base64url.length % 4)) % 4)).replace(/-/g, "+").replace(/_/g, "/");
  return Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
}

/** A subscription for this browser, made with the server's key. */
async function pushSubscribe(key: string) {
  const reg = await navigator.serviceWorker.ready;
  return reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(key) });
}

const bodyOf = (s: PushSubscription) => {
  const json = s.toJSON();
  return { endpoint: s.endpoint, keys: { p256dh: json.keys!.p256dh, auth: json.keys!.auth } };
};

const sameKey = (a: ArrayBuffer | null, b: Uint8Array) => !!a && a.byteLength === b.length && new Uint8Array(a).every((x, i) => x === b[i]);

const supported = () => typeof window !== "undefined" && "serviceWorker" in navigator && "PushManager" in window && "Notification" in window;

/** Signing out: this browser stops getting the account's reminders, which name its food (on a shared computer the next
 * person would see them). Call it while still signed in; any failure is left behind, signing out goes on. */
export async function dropPush() {
  if (!supported()) return;
  const sub = await (await navigator.serviceWorker.getRegistration())?.pushManager.getSubscription();
  if (!sub) return;
  await notificationsUnsubscribe({ body: { endpoint: sub.endpoint } }).catch(() => undefined);
  await sub.unsubscribe();
}

/** UC4 Web Push for this browser: reminders arrive as phone notifications even with the app closed. */
export function PushToggle() {
  const t = useTranslations("push");
  const queryClient = useQueryClient();
  const status = useQuery(notificationsPushStatusOptions());
  const subscribe = useMutation(notificationsSubscribeMutation());
  const unsubscribe = useMutation(notificationsUnsubscribeMutation());
  const [sub, setSub] = useState<PushSubscription | null | undefined>(undefined); // undefined: not read yet
  const [problem, setProblem] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!supported()) return;
    navigator.serviceWorker.ready.then((r) => r.pushManager.getSubscription()).then(setSub, () => setSub(null));
  }, []);

  const key = status.data?.public_key;
  const save = subscribe.mutateAsync;
  const drop = unsubscribe.mutateAsync;
  // A subscription made with an older server key is refused by the push service (403; the keys were replaced
  // 2026-12-01): renew it with the current key. Permission is already granted, so no prompt
  useEffect(() => {
    if (!sub || !key || sameKey(sub.options.applicationServerKey, keyBytes(key))) return;
    void (async () => {
      try {
        await drop({ body: { endpoint: sub.endpoint } }).catch(() => undefined); // the server may have dropped it on its 403
        await sub.unsubscribe();
        const fresh = await pushSubscribe(key);
        await save({ body: bodyOf(fresh) });
        setSub(fresh);
      } catch {
        setSub(null); // shows the switch off: the user can turn it on again
      }
    })();
  }, [sub, key, save, drop]);

  const toggle = async (on: boolean) => {
    setProblem(null);
    setBusy(true);
    try {
      if (on) {
        if ((await Notification.requestPermission()) !== "granted") {
          setProblem(t("blocked"));
          return;
        }
        const s = await pushSubscribe(key!);
        await subscribe.mutateAsync({ body: bodyOf(s) });
        setSub(s);
      } else if (sub) {
        await unsubscribe.mutateAsync({ body: { endpoint: sub.endpoint } });
        await sub.unsubscribe();
        setSub(null);
      }
      await queryClient.invalidateQueries({ queryKey: notificationsPushStatusOptions().queryKey });
    } catch (e) {
      setProblem(errorText(e));
    } finally {
      setBusy(false);
    }
  };

  const hint = !supported()
    ? isIos() && !standalone()
      ? t("ios")
      : t("unsupported")
    : status.data && !key
      ? t("serverOff")
      : null;

  return (
    <div className="flex flex-col gap-2">
      <label className={`flex items-start gap-3 text-[13px] leading-5 ${hint ? "opacity-60" : "cursor-pointer"}`}>
        <input
          type="checkbox"
          checked={!!sub}
          disabled={!!hint || busy || sub === undefined || !key}
          onChange={(e) => void toggle(e.target.checked)}
          className="mt-0.5 size-5 shrink-0 cursor-pointer accent-ink disabled:cursor-not-allowed"
        />
        <span>
          <span className="block font-medium">{t("title")}</span>
          <span className="block text-body">
            {t("body")}
            {status.data && status.data.devices > (sub ? 1 : 0) ? ` ${t("others", { count: status.data.devices - (sub ? 1 : 0) })}` : ""}
          </span>
        </span>
      </label>
      {hint ? <p className="text-[12px] leading-4 text-body">{hint}</p> : null}
      {problem ? (
        <p role="alert" className="text-[12px] leading-4 text-rotten-ink">
          {problem}
        </p>
      ) : null}
    </div>
  );
}
