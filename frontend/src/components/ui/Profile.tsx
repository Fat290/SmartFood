"use client";

import { useId, useRef, useState, type FormEvent, type ReactNode, type RefObject } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Camera, ChevronDown, Pencil } from "lucide-react";
import { useFormatter, useNow, useTranslations } from "next-intl";
import { Field, NEW_PASSWORD, useFieldErrors } from "@/components/ui/Field";
import { CodeStep, mainEmail, useSendCode } from "@/components/ui/MailedCode";
import { PillMark } from "@/components/ui/PillMark";
import { GOOGLE_CLIENT_ID, GoogleButton } from "@/components/ui/SignIn";
import { Who } from "@/components/ui/Who";
import {
  authAddPasswordMutation,
  authChangePasswordMutation,
  authConfirmPasswordMutation,
  authEndSessionMutation,
  authLinkGoogleMutation,
  authListSessionsOptions,
  authOptionsOptions,
  authRemoveMethodMutation,
  usersDeleteAvatarMutation,
  usersReadBodyOptions,
  usersReadKitchenProfileOptions,
  usersReadStatsOptions,
  usersSaveBodyMutation,
  usersUpdateKitchenProfileMutation,
  usersUpdateMeMutation,
  usersUploadAvatarMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import type { BodyProfileIn, BodyProfileRead, DeviceRead, UserRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { PHOTO_TYPES, preparePhoto } from "@/lib/image";

const CARD = "flex flex-col gap-3 rounded-3xl bg-white/70 p-4";
const PILL =
  "flex h-11 shrink-0 cursor-pointer items-center justify-center rounded-full px-4 text-[13px] font-medium transition-[transform,background-color,opacity] active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-50";
const SOFT = `${PILL} bg-pill hover:bg-ink/10`;
const DARK = `${PILL} bg-ink text-white hover:bg-ink/85`;
const DANGER = `${PILL} bg-rotten-strong text-paper hover:bg-rotten-strong/90`;

/** Who you are, on top of Settings › Profile: picture, name (saved when left), email, role and the used-up rate. */
export function ProfileCard({ me }: { me: UserRead }) {
  const t = useTranslations("settings");
  const queryClient = useQueryClient();
  const onSuccess = () => queryClient.invalidateQueries(); // the kitchen's member list carries both
  const rename = useMutation({ ...usersUpdateMeMutation(), onSuccess });
  const upload = useMutation({ ...usersUploadAvatarMutation(), onSuccess });
  const removePhoto = useMutation({ ...usersDeleteAvatarMutation(), onSuccess });
  const [pickError, setPickError] = useState<string | null>(null);
  const busy = upload.isPending || removePhoto.isPending;

  const pick = async (file: File) => {
    const ready = await preparePhoto(file);
    setPickError(typeof ready === "string" ? t(ready === "type" ? "photoType" : "photoSize") : null);
    if (typeof ready !== "string") upload.mutate({ body: { file: ready } });
  };
  const saveName = (el: HTMLInputElement) => {
    const name = el.value.trim();
    if (name.length >= 2 && name !== me.full_name) rename.mutate({ body: { full_name: name } });
    else el.value = me.full_name; // shorter than the API allows: put the saved name back
  };
  return (
    <section aria-label={t("group.account")} className={`${CARD} gap-4`}>
      <div className="flex items-center gap-4">
        <label className={`relative shrink-0 cursor-pointer rounded-full has-focus-visible:outline-2 has-focus-visible:outline-offset-4 has-focus-visible:outline-ink ${busy ? "opacity-60" : ""}`}>
          <span aria-hidden className="flex">
            <Who name={me.full_name} photo={me.avatar_url} size={72} />
          </span>
          <span aria-hidden className="absolute -bottom-1 -right-1 flex size-8 items-center justify-center rounded-full bg-ink text-white ring-2 ring-white">
            <Camera size={16} strokeWidth={1.5} />
          </span>
          <input
            type="file"
            aria-label={t(me.avatar_url ? "photoChange" : "photoAdd")}
            accept={PHOTO_TYPES.join(",")}
            disabled={busy}
            className="sr-only"
            onChange={(e) => {
              const file = e.target.files?.[0];
              e.target.value = ""; // the same file can be picked again
              if (file) void pick(file);
            }}
          />
        </label>
        <div className="min-w-0 flex-1">
          <label className="flex items-center gap-1">
            <input
              key={me.full_name} // a saved or refetched name resets the uncontrolled input
              aria-label={t("name")}
              defaultValue={me.full_name}
              maxLength={60}
              autoComplete="name"
              onBlur={(e) => saveName(e.currentTarget)}
              onKeyDown={(e) => e.key === "Enter" && !e.nativeEvent.isComposing && e.currentTarget.blur()}
              className="min-w-0 flex-1 truncate rounded-lg bg-transparent text-[20px] font-medium leading-8"
            />
            <span aria-hidden className="flex size-9 shrink-0 cursor-pointer items-center justify-center rounded-full text-body hover:bg-white">
              <Pencil size={16} strokeWidth={1.5} />
            </span>
          </label>
          <p className="truncate text-[13px] leading-5 text-body">{me.email}</p>
          <div className="mt-1 flex min-h-6 flex-wrap items-center gap-x-3">
            <span className={`rounded-full px-2 py-0.5 text-[12px] font-medium leading-4 ${me.household_role === "owner" ? "bg-lime text-coal" : "bg-pill text-body"}`}>{t(me.household_role)}</span>
            {me.avatar_url ? (
              <button type="button" disabled={busy} onClick={() => removePhoto.mutate({})} className="-my-2 cursor-pointer py-2 text-[12px] font-medium leading-4 text-body underline-offset-4 hover:text-ink hover:underline">
                {t("photoRemove")}
              </button>
            ) : null}
          </div>
        </div>
      </div>
      <p role="alert" className="text-[13px] leading-5 text-rotten-ink empty:hidden">
        {pickError}
      </p>
      <UsedUp />
    </section>
  );
}

/** Of the foods this person finished, how many were used up rather than thrown away. Nothing finished yet: nothing to say. */
function UsedUp() {
  const t = useTranslations("settings");
  const stats = useQuery(usersReadStatsOptions()).data;
  const total = stats ? stats.used_up + stats.thrown_away : 0;
  if (!stats || !total) return null;
  const share = Math.round((stats.used_up / total) * 100);
  return (
    <div className="flex items-center gap-3 rounded-2xl bg-tile px-4 py-3">
      <span className="text-[28px] font-light leading-8 tabular-nums">{share}%</span>
      <span className="min-w-0 flex-1">
        <span className="block text-[13px] font-medium leading-5">{t("usedUp")}</span>
        <span className="block text-[12px] leading-4 tabular-nums text-body">{t("usedUpOf", { used: stats.used_up, total })}</span>
      </span>
    </div>
  );
}

const DIALOG =
  "m-auto max-h-[calc(100dvh-2rem)] w-[min(26rem,calc(100vw-2rem))] overflow-y-auto rounded-3xl bg-white p-0 text-ink ring-1 ring-ink/10 scrollbar-none backdrop:bg-coal/40 dark:backdrop:bg-coal/60";

/** A button that opens a dialog whose form starts afresh every time; the form closes it itself. */
function Opens({ label, className, id, children }: { label: string; className: string; id: string; children: ReactNode }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [open, setOpen] = useState(false);
  return (
    <>
      <button
        type="button"
        onClick={() => {
          setOpen(true);
          dialog.current?.showModal();
        }}
        className={className}
      >
        {label}
      </button>
      <dialog ref={dialog} aria-labelledby={id} onClose={() => setOpen(false)} onClick={(e) => e.target === e.currentTarget && dialog.current?.close()} className={DIALOG}>
        {open ? children : null}
      </dialog>
    </>
  );
}

/** Messages of a change behind the mailed code: a wrong code under its input, the rest under the form. */
function useCodeForm(form: RefObject<HTMLFormElement | null>) {
  const t = useTranslations("settings");
  const s = useTranslations("signIn");
  const queryClient = useQueryClient();
  const fields = useFieldErrors(form, (i) =>
    i.name === "password" && i.value !== i.value.trim() ? s("error.space") : s(`error.${i.name === "code" || i.name === "email" ? i.name : "password"}`),
  );
  const onError = (e: unknown) => {
    const { code } = (e ?? {}) as { code?: string };
    if (code === "rate_limited") fields.show("form", s("error.tooMany"));
    else if (e instanceof Error) fields.show("form", s("error.offline"));
    else if (code === "invalid_input") fields.show("code", s("error.wrongCode"));
    else if (code === "conflict") fields.show("form", t("googleTaken"));
    else fields.show("form", errorText(e));
  };
  const close = () => form.current?.closest("dialog")?.close();
  const done = () => {
    void queryClient.invalidateQueries();
    close();
  };
  return { onError, done, close, send: useSendCode(), ...fields };
}

/** The end of those forms: what went wrong, Cancel, and the action once the code is on its way. */
function Actions({ error, close, action, busy, danger }: { error?: string; close: () => void; action?: string; busy?: boolean; danger?: boolean }) {
  const t = useTranslations("settings");
  return (
    <>
      <p role="alert" className="text-[13px] leading-5 text-rotten-ink not-empty:py-2">
        {error}
      </p>
      <div className="flex flex-wrap justify-end gap-2">
        <button type="button" onClick={close} className={`${SOFT} px-5 text-[14px]`}>
          {t("cancel")}
        </button>
        {action ? (
          <button type="submit" disabled={busy} aria-busy={busy} className={`${danger ? DANGER : DARK} px-5 text-[14px]`}>
            {action}
          </button>
        ) : null}
      </div>
    </>
  );
}

/** Unlink Google with the code mailed to the main email (user decisions 2026-12-21: an open device alone is not
 * enough; a password is never removed, only changed). The devices that came in with Google are signed out. */
function Unlink({ me }: { me: UserRead }) {
  const t = useTranslations("settings");
  const form = useRef<HTMLFormElement>(null);
  const f = useCodeForm(form);
  const remove = useMutation({ ...authRemoveMethodMutation(), onSuccess: f.done, onError: f.onError });
  const email = mainEmail(me);
  return (
    <form
      ref={form}
      noValidate
      onSubmit={(e) => {
        e.preventDefault();
        if (f.valid()) remove.mutate({ path: { provider: "google" }, body: { code: String(new FormData(e.currentTarget).get("code")) } });
      }}
      className="flex flex-col gap-1 p-6"
    >
      <h3 id="unlink-title" className="text-[20px] font-medium leading-7">
        {t("unlinkTitle")}
      </h3>
      <p className="mb-4 text-[14px] leading-5 text-body [overflow-wrap:anywhere]">{t("unlinkWhat", { email })}</p>
      <CodeStep email={email} send={f.send} error={f.errors.code} check={f.check} />
      <Actions error={f.errors.form} close={f.close} action={f.send.isSuccess ? t("unlink") : undefined} busy={remove.isPending} danger />
    </form>
  );
}

/** Link a Google account that has never signed in to the app, with the code mailed to the main email first. */
function Link({ me }: { me: UserRead }) {
  const t = useTranslations("settings");
  const form = useRef<HTMLFormElement>(null);
  const f = useCodeForm(form);
  const link = useMutation({ ...authLinkGoogleMutation(), onSuccess: f.done, onError: f.onError });
  return (
    <form ref={form} noValidate onSubmit={(e) => e.preventDefault()} className="flex flex-col gap-1 p-6">
      <h3 id="link-title" className="text-[20px] font-medium leading-7">
        {t("googleLinkTitle")}
      </h3>
      <p className="mb-4 text-[14px] leading-5 text-body">{t("googleLinkLead")}</p>
      <CodeStep email={mainEmail(me)} send={f.send} error={f.errors.code} check={f.check} />
      {f.send.isSuccess ? (
        <GoogleButton
          onToken={(id_token) => {
            if (f.valid()) link.mutate({ body: { id_token, code: String(new FormData(form.current!).get("code")) } });
          }}
        />
      ) : null}
      <Actions error={f.errors.form} close={f.close} />
    </form>
  );
}

/** A new password with the code mailed to the main email, the old one not needed (user decision 2026-12-21); every
 * other device is signed out. */
function ChangePassword({ me }: { me: UserRead }) {
  const t = useTranslations("settings");
  const s = useTranslations("signIn");
  const form = useRef<HTMLFormElement>(null);
  const f = useCodeForm(form);
  const change = useMutation({ ...authChangePasswordMutation(), onSuccess: f.done, onError: f.onError });
  const email = mainEmail(me);
  return (
    <form
      ref={form}
      noValidate
      onSubmit={(e) => {
        e.preventDefault();
        const data = new FormData(e.currentTarget);
        if (f.valid()) change.mutate({ body: { code: String(data.get("code")), new_password: String(data.get("password")) } });
      }}
      className="flex flex-col gap-1 p-6"
    >
      <h3 id="password-title" className="text-[20px] font-medium leading-7">
        {t("passwordChangeTitle")}
      </h3>
      <p className="mb-4 text-[14px] leading-5 text-body">{t("passwordLead")}</p>
      <input name="email" type="email" value={email} readOnly hidden autoComplete="username" /> {/* for password managers */}
      <CodeStep email={email} send={f.send} error={f.errors.code} check={f.check} />
      {f.send.isSuccess ? <Field label={s("newPassword")} name="password" type="password" hint={s("passwordHint")} error={f.errors.password} {...f.check} required {...NEW_PASSWORD} /> : null}
      <Actions error={f.errors.form} close={f.close} action={f.send.isSuccess ? t("passwordSave") : undefined} busy={change.isPending} />
    </form>
  );
}

/** A Google account creates its main account: email and password, any email not in use, proved by a code sent to it
 * (user decisions 2026-12-21). */
function AddPassword({ me }: { me: UserRead }) {
  const t = useTranslations("settings");
  const s = useTranslations("signIn");
  const form = useRef<HTMLFormElement>(null);
  const f = useCodeForm(form);
  const [step, setStep] = useState<"add" | "confirm">("add");
  const [email, setEmail] = useState(me.email); // Google's to start with
  const onError = (e: unknown) => ((e as { code?: string })?.code === "conflict" ? f.show("email", t("emailTaken")) : f.onError(e));
  const add = useMutation({ ...authAddPasswordMutation(), onSuccess: () => setStep("confirm"), onError });
  const confirm = useMutation({ ...authConfirmPasswordMutation(), onSuccess: f.done, onError });
  return (
    <form
      ref={form}
      noValidate
      onSubmit={(e) => {
        e.preventDefault();
        if (!f.valid()) return;
        const data = new FormData(e.currentTarget);
        if (step === "add") add.mutate({ body: { email, password: String(data.get("password")) } });
        else confirm.mutate({ body: { email, code: String(data.get("code")) } });
      }}
      className="flex flex-col gap-1 p-6"
    >
      <h3 id="password-title" className="text-[20px] font-medium leading-7">
        {t("passwordAdd")}
      </h3>
      <p className="mb-4 text-[14px] leading-5 text-body [overflow-wrap:anywhere]">{step === "add" ? t("passwordAddLead") : t("passwordSent", { email })}</p>
      {step === "add" ? (
        <>
          <Field label={s("email")} name="email" type="email" error={f.errors.email} {...f.check} value={email} onChange={(e) => setEmail(e.target.value)} required autoFocus maxLength={120} autoComplete="username" spellCheck={false} />
          <Field label={s("newPassword")} name="password" type="password" hint={s("passwordHint")} error={f.errors.password} {...f.check} required {...NEW_PASSWORD} />
        </>
      ) : (
        <Field label={s("code")} name="code" error={f.errors.code} {...f.check} required autoFocus inputMode="numeric" pattern="[0-9]{6}" maxLength={6} autoComplete="one-time-code" className="tabular-nums tracking-[0.3em]" />
      )}
      <Actions error={f.errors.form} close={f.close} action={step === "add" ? s("sendCode") : t("passwordSave")} busy={add.isPending || confirm.isPending} />
    </form>
  );
}

/** The password row of Settings › Profile: the main account. Changing it, or making one, needs a server that mails. */
export function Password({ me }: { me: UserRead }) {
  const t = useTranslations("settings");
  const canMail = useQuery({ ...authOptionsOptions(), staleTime: Infinity }).data?.password_reset;
  const password = me.methods.find((m) => m.provider === "password");
  return (
    <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-1 text-[13px] leading-5">
      <span className="min-w-0 flex-1">
        <span className="block font-medium">{t("password")}</span>
        <span className="block truncate text-[12px] leading-4 text-body">{password ? t("passwordWith", { email: password.email }) : t("passwordNone")}</span>
      </span>
      {canMail && !me.demo ? (
        <Opens label={t(me.has_password ? "passwordChange" : "passwordAdd")} className={SOFT} id="password-title">
          {me.has_password ? <ChangePassword me={me} /> : <AddPassword me={me} />}
        </Opens>
      ) : null}
    </div>
  );
}

/** Google as a way in (user decisions 2026-12-16, 2026-12-21): linked and unlinked here with the mailed code, also a
 * Google account with another email, never one that signs in to the app already. */
export function GoogleLink({ me }: { me: UserRead }) {
  const t = useTranslations("settings");
  const canMail = useQuery({ ...authOptionsOptions(), staleTime: Infinity }).data?.password_reset;
  const linked = me.methods.find((m) => m.provider === "google");
  if (me.demo || (!linked && !GOOGLE_CLIENT_ID)) return null; // the server refuses the shared demo account anyway
  return (
    <div className="flex flex-col gap-2 text-[13px] leading-5">
      <div className="flex flex-wrap items-center justify-between gap-x-3 gap-y-2">
        <span className="min-w-0 flex-1">
          <span className="block font-medium">Google</span>
          <span className="block truncate text-[12px] leading-4 text-body">{linked ? t("googleLinked", { email: linked.email }) : t("googleNone")}</span>
        </span>
        {!canMail ? null : !linked ? (
          <Opens label={t("googleLink")} className={SOFT} id="link-title">
            <Link me={me} />
          </Opens>
        ) : me.has_password ? (
          <Opens label={t("unlink")} className={`${PILL} text-rotten-ink hover:bg-rotten/10`} id="unlink-title">
            <Unlink me={me} />
          </Opens>
        ) : null}
      </div>
      {linked && me.has_password ? <p className="text-[12px] leading-4 text-body">{t("removeLead")}</p> : null}
    </div>
  );
}

/** Where this account is signed in; each other device can be signed out. Closed at rest: the count says most of it. */
export function Devices() {
  const t = useTranslations("settings");
  const format = useFormatter();
  const now = useNow({ updateInterval: 60_000 }); // "5 minutes ago" needs a now of its own (next-intl)
  const queryClient = useQueryClient();
  const list = useId();
  const [open, setOpen] = useState(false);
  const { data: devices = [] } = useQuery(authListSessionsOptions());
  const end = useMutation({ ...authEndSessionMutation(), onSettled: () => queryClient.invalidateQueries({ queryKey: authListSessionsOptions().queryKey }) });
  if (!devices.length) return null;
  const name = ({ browser, system }: DeviceRead) => (browser && system ? t("deviceOn", { browser, system }) : (browser ?? system ?? t("deviceUnknown")));
  return (
    <div className="flex flex-col gap-2 text-[13px] leading-5">
      <button type="button" aria-expanded={open} aria-controls={list} onClick={() => setOpen(!open)} className="flex min-h-11 cursor-pointer items-center justify-between gap-3 text-left">
        <span>
          <span className="block font-medium">{t("devices")}</span>
          <span className="block text-[12px] leading-4 tabular-nums text-body">{t("devicesCount", { count: devices.length })}</span>
        </span>
        <span aria-hidden className={`mr-1 flex size-9 items-center justify-center rounded-full bg-pill transition-transform ${open ? "rotate-180" : ""}`}>
          <ChevronDown size={18} strokeWidth={1.5} />
        </span>
      </button>
      <div id={list} hidden={!open}>
        <ul className="flex flex-col gap-1.5">
          {devices.map((d) => (
            <li key={d.id} className="flex min-h-14 items-center justify-between gap-3 rounded-2xl bg-tile py-1.5 pl-4 pr-1.5">
              <span className="min-w-0">
                <span className="block truncate font-medium">{name(d)}</span>
                <span className="block text-[12px] leading-4 text-body">
                  {t("deviceVia", {
                    when: d.current ? t("deviceCurrent") : t("deviceUsed", { when: format.relativeTime(new Date(d.last_used_at), now) }),
                    method: d.auth_method === "sso" ? t("viaGoogle") : t("viaPassword"),
                  })}
                </span>
              </span>
              {d.current ? null : (
                <button type="button" disabled={end.isPending} aria-label={t("deviceOut", { device: name(d) })} onClick={() => end.mutate({ path: { session_id: d.id } })} className={`${PILL} text-rotten-ink hover:bg-rotten/10`}>
                  {t("signOut")}
                </button>
              )}
            </li>
          ))}
        </ul>
        {devices.length > 1 ? <p className="mt-2 text-[12px] leading-4 text-body">{t("devicesLead")}</p> : null}
        {end.error ? (
          <p role="alert" className="mt-2 text-[12px] leading-4 text-rotten-ink">
            {errorText(end.error)}
          </p>
        ) : null}
      </div>
    </div>
  );
}

const ACTIVITIES = ["sedentary", "light", "moderate", "active", "very_active"] as const;
const SEXES = ["female", "male"] as const;
const GOALS = ["lose", "keep", "gain"] as const;

/** Body data, all optional, and the kcal/day worked out from it by the API (user decisions 2026-12-13). Only its owner
 * sees it and the assistant never gets it; the target itself is taken over with a tap. */
export function Body() {
  const t = useTranslations("settings");
  const body = useQuery(usersReadBodyOptions()).data;
  const [editing, setEditing] = useState(false);
  if (!body) return null;
  const empty = body.height_cm == null && body.weight_kg == null && body.birth_year == null && !body.sex && !body.activity;
  return (
    <section aria-labelledby="body-title" className={CARD}>
      <div>
        <h3 id="body-title" className="text-[15px] font-medium leading-5">
          {t("body")}
        </h3>
        <p className="mt-0.5 text-[12px] leading-4 text-body">{t("bodyLead")}</p>
      </div>
      {editing ? (
        <BodyForm body={body} empty={empty} close={() => setEditing(false)} />
      ) : empty ? (
        <button type="button" onClick={() => setEditing(true)} className={`${SOFT} w-fit`}>
          {t("bodyAdd")}
        </button>
      ) : (
        <>
          <div className="flex items-center justify-between gap-3">
            <BodyLine body={body} />
            <button type="button" onClick={() => setEditing(true)} className={SOFT}>
              {t("bodyEdit")}
            </button>
          </div>
          <Suggestion body={body} />
        </>
      )}
    </section>
  );
}

function BodyLine({ body }: { body: BodyProfileRead }) {
  const t = useTranslations("settings");
  const format = useFormatter();
  const parts = [
    body.height_cm != null && `${body.height_cm} cm`,
    body.weight_kg != null && `${format.number(body.weight_kg)} kg`,
    body.birth_year != null && String(body.birth_year),
    body.sex && t(`sex.${body.sex}`),
    body.activity && t(`activity.${body.activity}`),
  ].filter(Boolean);
  return <p className="min-w-0 text-[13px] leading-5 tabular-nums">{parts.join(" · ")}</p>;
}

function BodyForm({ body, empty, close }: { body: BodyProfileRead; empty: boolean; close: () => void }) {
  const t = useTranslations("settings");
  const queryClient = useQueryClient();
  const form = useRef<HTMLFormElement>(null);
  const year = new Date().getFullYear();
  const { errors, valid, check } = useFieldErrors(form, (i) => t("range", { min: i.min, max: i.max }));
  const save = useMutation({
    ...usersSaveBodyMutation(),
    onSuccess: (saved) => {
      queryClient.setQueryData(usersReadBodyOptions().queryKey, saved);
      close();
    },
  });
  const submit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!valid()) return;
    const f = new FormData(e.currentTarget);
    const figure = (name: string) => (f.get(name) ? Number(f.get(name)) : null);
    save.mutate({
      body: {
        height_cm: figure("height_cm"),
        weight_kg: figure("weight_kg"),
        birth_year: figure("birth_year"),
        sex: (f.get("sex") || null) as BodyProfileIn["sex"],
        activity: (f.get("activity") || null) as BodyProfileIn["activity"],
      },
    });
  };
  return (
    <form ref={form} onSubmit={submit} noValidate aria-labelledby="body-title" className="flex flex-col">
      <div className="grid grid-cols-2 gap-x-3">
        <Field label={t("height")} name="height_cm" type="number" inputMode="numeric" min={100} max={250} step={1} defaultValue={body.height_cm ?? ""} error={errors.height_cm} {...check} className="tabular-nums" />
        <Field label={t("weight")} name="weight_kg" type="number" inputMode="decimal" min={30} max={300} step={0.1} defaultValue={body.weight_kg ?? ""} error={errors.weight_kg} {...check} className="tabular-nums" />
        <Field label={t("birthYear")} name="birth_year" type="number" inputMode="numeric" min={1900} max={year} step={1} autoComplete="bday-year" defaultValue={body.birth_year ?? ""} error={errors.birth_year} {...check} className="tabular-nums" />
        <fieldset className="flex min-w-0 flex-col">
          <legend className="pb-1.5 text-[13px] font-medium leading-5">{t("sexLabel")}</legend>
          <div className="flex h-12 gap-2">
            {SEXES.map((v) => (
              <label key={v} className="flex flex-1 cursor-pointer items-center justify-center rounded-full border border-ink/20 bg-tile text-[14px] transition-colors has-checked:border-transparent has-checked:bg-ink has-checked:font-medium has-checked:text-white has-focus-visible:outline-2 has-focus-visible:outline-offset-2 has-focus-visible:outline-ink">
                <input type="radio" name="sex" value={v} defaultChecked={body.sex === v} className="sr-only" />
                {t(`sex.${v}`)}
              </label>
            ))}
          </div>
        </fieldset>
      </div>
      <label className="flex flex-col gap-1.5 pb-4 text-[13px] font-medium leading-5">
        {t("activityLabel")}
        <select name="activity" defaultValue={body.activity ?? ""} className="field h-12 border border-ink/20 text-[14px]">
          <option value="">{t("activityNone")}</option>
          {ACTIVITIES.map((v) => (
            <option key={v} value={v}>
              {t(`activityLong.${v}`)}
            </option>
          ))}
        </select>
      </label>
      <div className="flex flex-wrap justify-end gap-2">
        {empty ? null : (
          <button type="button" disabled={save.isPending} onClick={() => save.mutate({ body: {} })} className={`${PILL} mr-auto text-rotten-ink hover:bg-rotten/10`}>
            {t("bodyClear")}
          </button>
        )}
        <button type="button" onClick={close} className={SOFT}>
          {t("cancel")}
        </button>
        <button type="submit" disabled={save.isPending} aria-busy={save.isPending} className={DARK}>
          {t("bodySave")}
        </button>
      </div>
    </form>
  );
}

function Suggestion({ body }: { body: BodyProfileRead }) {
  const t = useTranslations("settings");
  const format = useFormatter();
  const queryClient = useQueryClient();
  const [goal, setGoal] = useState<(typeof GOALS)[number]>("keep");
  const target = useQuery(usersReadKitchenProfileOptions()).data?.daily_kcal_target;
  const use = useMutation({ ...usersUpdateKitchenProfileMutation(), onSuccess: () => queryClient.invalidateQueries() });
  const note = "text-[12px] leading-4 text-body";
  if (!body.kcal) {
    // Every figure is there and the API still suggests nothing: too young. Otherwise something is missing
    const full = body.height_cm != null && body.weight_kg != null && body.birth_year != null && body.sex && body.activity;
    return <p className={note}>{t(full ? "kcalMinor" : "kcalMissing")}</p>;
  }
  const { kcal } = body;
  const chosen = kcal[goal] ?? kcal.keep;
  return (
    <div className="flex flex-col gap-3 rounded-2xl bg-tile p-4">
      <div role="group" aria-label={t("kcalGoal")} className="relative flex gap-0.5 rounded-full bg-ink/6 well p-1">
        <PillMark active={goal} />
        {GOALS.filter((g) => kcal[g] !== null).map((g) => (
          <button key={g} type="button" aria-pressed={goal === g} onClick={() => setGoal(g)} className="relative h-10 flex-1 cursor-pointer rounded-full text-[13px] font-medium transition-[transform,background-color] hover:bg-white/60 active:scale-[0.97] aria-pressed:hover:bg-transparent">
            {t(`goal.${g}`)}
          </button>
        ))}
      </div>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <p aria-live="polite" className="text-[13px] leading-5 text-body">
          <span className="text-[28px] font-light leading-8 tabular-nums text-ink">{format.number(chosen)}</span> {t("kcalPerDay")}
        </p>
        {target === chosen ? (
          <p className="text-[13px] font-medium leading-5">{t("kcalIsTarget")}</p>
        ) : (
          <button type="button" disabled={use.isPending} onClick={() => use.mutate({ body: { daily_kcal_target: chosen } })} className={DARK}>
            {t("kcalUse")}
          </button>
        )}
      </div>
      <p className={note}>{t(kcal.lose === null ? "kcalNoteLight" : "kcalNote")}</p>
    </div>
  );
}
