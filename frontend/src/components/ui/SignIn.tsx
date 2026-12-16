"use client";

import { Field, NEW_PASSWORD, useFieldErrors } from "@/components/ui/Field";
import { PillMark } from "@/components/ui/PillMark";
import { ShellSkeleton } from "@/components/ui/Skeleton";
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import Link from "next/link";
import Script from "next/script";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import Image from "next/image";
import { useLocale, useTranslations } from "next-intl";
import {
  authForgotPasswordMutation,
  authGoogleLoginMutation,
  authLoginMutation,
  authOptionsOptions,
  authRegisterMutation,
  authResetPasswordMutation,
  authVerifyEmailMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { errorText, setSignedIn, useSignedIn } from "@/lib/auth";
import { useDark } from "@/lib/theme";
import { toast } from "@/lib/toast";

export const GOOGLE_CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;
// The seeded dev account (backend/scripts/seed_data.py); the button only exists in `pnpm dev`
const DEMO = process.env.NODE_ENV === "development" ? { email: "demo@example.com", password: "demo1234" } : null;

const PRIMARY =
  "flex h-12 w-full cursor-pointer items-center justify-center rounded-full bg-ink text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.98] disabled:cursor-wait disabled:opacity-60";
const LINK = "-my-2 cursor-pointer py-2 text-[13px] font-medium leading-5 text-body underline-offset-4 hover:text-ink hover:underline disabled:cursor-wait disabled:opacity-60";
const SEGMENT =
  "relative h-10 flex-1 cursor-pointer rounded-full text-[13px] font-medium transition-[transform,background-color] hover:bg-white/60 active:scale-[0.97] aria-pressed:hover:bg-transparent";

// Google Identity Services, only the calls used here (a browser library, not a backend response type)
type Gsi = {
  accounts: {
    id: {
      initialize(o: { client_id: string; callback: (r: { credential: string }) => void }): void;
      renderButton(el: HTMLElement, o: Record<string, string | number>): void;
    };
  };
};

// Google Identity Services keeps one configuration per page: initialize once (a second call logs "initialize() is
// called multiple times"), then hand each credential to whichever button is on screen
let gsiInitialized = false;
let onCredential: ((idToken: string) => void) | null = null;

export function GoogleButton({ onToken }: { onToken: (idToken: string) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const [ready, setReady] = useState(() => typeof window !== "undefined" && "google" in window);
  const dark = useDark();
  const locale = useLocale();
  // The button's words follow `hl` of the script; the `locale` option alone left it in the browser's language. The
  // script loads once: after a language change in the app it keeps the first one until the next page load
  const [src] = useState(`https://accounts.google.com/gsi/client?hl=${locale}`);
  const latest = useRef(onToken);
  useEffect(() => {
    latest.current = onToken;
  });
  useEffect(() => {
    const forward = (idToken: string) => latest.current(idToken);
    onCredential = forward;
    return () => {
      if (onCredential === forward) onCredential = null;
    };
  }, []);
  useEffect(() => {
    const google = (window as unknown as { google?: Gsi }).google;
    if (!ready || !google || !box.current || !GOOGLE_CLIENT_ID) return;
    if (!gsiInitialized) {
      google.accounts.id.initialize({ client_id: GOOGLE_CLIENT_ID, callback: (r) => onCredential?.(r.credential) });
      gsiInitialized = true;
    }
    box.current.replaceChildren(); // drawn again when the mode or the language changes
    google.accounts.id.renderButton(box.current, { theme: dark ? "filled_black" : "outline", locale, shape: "pill", size: "large", text: "continue_with", width: box.current.offsetWidth });
  }, [ready, dark, locale]);
  return (
    <>
      <Script src={src} strategy="afterInteractive" onReady={() => setReady(true)} />
      {/* Google's frame is a light page: inside a dark one the browser puts white behind it, unless its scheme matches */}
      <div ref={box} className="flex h-11 w-full justify-center scheme-light" />
    </>
  );
}

// verify: the code mailed to a new sign-up, or to a password whose email was never proved
type Mode = "signin" | "register" | "forgot" | "reset" | "verify";

function SignInScreen() {
  const t = useTranslations("signIn");
  const queryClient = useQueryClient();
  const form = useRef<HTMLFormElement>(null);
  const [mode, setMode] = useState<Mode>("signin");
  const [email, setEmail] = useState(""); // typed once, kept from step to step
  const again = useRef<() => void>(null); // mails the code again: repeats the sign-up or the sign-in that asked for it
  const { errors, setErrors, show, valid, check } = useFieldErrors(form, ({ name, value }) =>
    name === "password" && value !== value.trim() ? t("error.space") : t(`error.${name as "email" | "full_name" | "password" | "code"}`),
  );
  const canReset = useQuery({ ...authOptionsOptions(), staleTime: Infinity }).data?.password_reset;

  // The backend has set the session cookies with this response; the token in the body is for API clients, not kept
  const onSuccess = () => {
    queryClient.clear(); // nothing cached from another account survives
    setSignedIn(true);
  };
  /** Put a refusal of the API under the input it is about, and the cursor in that input. */
  const onError = (e: unknown) => {
    const { code, detail } = (e ?? {}) as { code?: string; detail?: unknown };
    if (code === "rate_limited") show("form", t("error.tooMany"));
    else if (e instanceof Error) show("form", t("error.offline"));
    else if (code === "unauthorized" && mode === "signin") show("password", t("error.wrong"));
    else if (code === "email_unverified") go("verify");
    else if (code === "invalid_input" && (mode === "reset" || mode === "verify")) show("code", t("error.wrongCode"));
    else if (Array.isArray(detail)) show(detail[0]?.loc?.at(-1) ?? "form", errorText(e)); // 422, worded by the API
    else show("form", errorText(e));
  };
  const login = useMutation({ ...authLoginMutation(), onSuccess, onError });
  const register = useMutation({ ...authRegisterMutation(), onSuccess: () => go("verify"), onError });
  const verify = useMutation({ ...authVerifyEmailMutation(), onSuccess, onError });
  const google = useMutation({ ...authGoogleLoginMutation(), onSuccess, onError });
  const forgot = useMutation({ ...authForgotPasswordMutation(), onSuccess: () => setMode("reset"), onError });
  const reset = useMutation({ ...authResetPasswordMutation(), onSuccess, onError });
  const busy = [login, register, verify, google, forgot, reset].some((m) => m.isPending);

  const go = (to: Mode) => {
    setMode(to);
    setErrors({});
  };

  const submit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    if (!valid()) return;
    const f = new FormData(e.currentTarget);
    const password = String(f.get("password"));
    if (mode === "signin") {
      again.current = () => login.mutate({ body: { email, password } });
      again.current();
    } else if (mode === "register") {
      const body = { full_name: String(f.get("full_name")).trim(), email, password };
      again.current = () => register.mutate({ body });
      again.current();
    } else if (mode === "verify") verify.mutate({ body: { email, code: String(f.get("code")) } });
    else if (mode === "forgot") forgot.mutate({ body: { email } });
    else reset.mutate({ body: { email, code: String(f.get("code")), password } });
  };
  const entering = mode === "signin" || mode === "register";

  return (
    <main className="flex h-dvh overflow-y-auto scrollbar-none bg-[radial-gradient(60%_50%_at_15%_0%,#b5c9a680_0%,transparent_100%),radial-gradient(55%_45%_at_90%_100%,#f1dda680_0%,transparent_100%)] p-4 dark:bg-[radial-gradient(60%_50%_at_15%_0%,#b5c9a61f_0%,transparent_100%),radial-gradient(55%_45%_at_90%_100%,#f1c27624_0%,transparent_100%)]">
      {/* No backdrop blur here: the HUD glass saturates what is behind it, which turns this soft sage neon */}
      <div className="card m-auto flex w-full max-w-[420px] flex-col gap-6 bg-white/80! backdrop-filter-none! px-5 py-7 sm:p-8">
        <header className="flex flex-col items-center gap-1 text-center">
          <Image src="/icons/mark-128.png" alt="" unoptimized width={56} height={56} priority className="mb-2 size-14 rounded-2xl" />
          <h1 className="text-[22px] font-medium leading-7 tracking-[-0.01em]">{entering ? "Smart Food Guardian" : t(mode === "verify" ? "verifyTitle" : "resetTitle")}</h1>
          <p className="text-[14px] leading-5 text-balance text-body [overflow-wrap:anywhere]">
            {entering ? t("tagline") : mode === "forgot" ? t("forgotLead") : t(mode === "verify" ? "verifyLead" : "resetLead", { email })}
          </p>
        </header>

        {entering ? (
          <div role="group" aria-label={t("account")} className="relative flex gap-0.5 rounded-full bg-ink/6 well p-1">
            <PillMark active={mode} />
            <button type="button" aria-pressed={mode === "signin"} onClick={() => go("signin")} className={SEGMENT}>
              {t("signIn")}
            </button>
            <button type="button" aria-pressed={mode === "register"} onClick={() => go("register")} className={SEGMENT}>
              {t("register")}
            </button>
          </div>
        ) : null}

        <form ref={form} onSubmit={submit} noValidate className="flex flex-col gap-1">
          {mode === "register" ? (
            <Field label={t("name")} name="full_name" error={errors.full_name} {...check} required maxLength={60} pattern="\s*\S.*\S\s*" autoComplete="name" />
          ) : null}
          {mode === "reset" || mode === "verify" ? (
            <>
              <input name="email" type="email" value={email} readOnly hidden autoComplete="username" /> {/* for password managers */}
              <Field label={t("code")} name="code" error={errors.code} {...check} required autoFocus inputMode="numeric" pattern="[0-9]{6}" maxLength={6} autoComplete="one-time-code" className="tabular-nums tracking-[0.3em]" />
            </>
          ) : (
            <Field key={mode === "forgot" ? "forgot" : "email"} autoFocus={mode === "forgot"} label={t("email")} name="email" type="email" error={errors.email} {...check} value={email} onChange={(e) => setEmail(e.target.value)} required maxLength={120} autoComplete="username" spellCheck={false} />
          )}
          {mode === "signin" ? (
            <Field key="password" label={t("password")} name="password" type="password" error={errors.password} {...check} required maxLength={128} autoComplete="current-password" />
          ) : mode === "register" || mode === "reset" ? (
            <Field key="new" label={mode === "reset" ? t("newPassword") : t("password")} name="password" type="password" error={errors.password} {...check} required hint={t("passwordHint")} {...NEW_PASSWORD} />
          ) : null}
          {mode === "signin" && canReset ? (
            <button type="button" onClick={() => go("forgot")} className={`${LINK} mb-3 self-end`}>
              {t("forgot")}
            </button>
          ) : null}
          <button type="submit" disabled={busy} aria-busy={busy} className={PRIMARY}>
            {busy ? t("working") : t(({ signin: "signIn", register: "register", forgot: "sendCode", reset: "resetAndSignIn", verify: "verifyAndSignIn" } as const)[mode])}
          </button>
          <p role="alert" className="text-center text-[13px] leading-5 text-rotten-ink not-empty:pt-2">
            {errors.form}
          </p>
        </form>

        {entering && (GOOGLE_CLIENT_ID || DEMO) ? (
          <div className="flex flex-col gap-3">
            <p className="flex items-center gap-3 text-[12px] font-medium text-muted before:h-px before:flex-1 before:bg-ink/10 after:h-px after:flex-1 after:bg-ink/10">
              {t("or")}
            </p>
            {GOOGLE_CLIENT_ID ? <GoogleButton onToken={(id_token) => google.mutate({ body: { id_token } })} /> : null}
            {DEMO ? (
              <button
                type="button"
                disabled={busy}
                onClick={() => login.mutate({ body: DEMO })}
                className="h-11 cursor-pointer rounded-full bg-pill text-[13px] font-medium transition-[transform,background-color] hover:bg-ink/10 active:scale-[0.98]"
              >
                {t("demo")}
              </button>
            ) : null}
          </div>
        ) : null}

        {entering ? null : (
          <div className="flex justify-center gap-6">
            {mode === "reset" ? (
              <button type="button" disabled={busy} onClick={() => forgot.mutate({ body: { email } }, { onSuccess: () => toast({ tone: "ok", key: "toast.codeResent" }) })} className={LINK}>
                {t("resend")}
              </button>
            ) : null}
            {mode === "verify" ? (
              <button
                type="button"
                disabled={busy}
                onClick={() => {
                  again.current?.();
                  toast({ tone: "ok", key: "toast.codeResent" });
                }}
                className={LINK}
              >
                {t("resend")}
              </button>
            ) : null}
            <button type="button" onClick={() => go("signin")} className={LINK}>
              {t("back")}
            </button>
          </div>
        )}

        <Link href="/privacy" className="mx-auto text-[12px] font-medium leading-4 text-body underline underline-offset-4 hover:text-ink">
          {t("privacy")}
        </Link>
      </div>
    </main>
  );
}

/** Shows the app once signed in; otherwise the sign-in screen. Blank during the server render (not known yet). */
export function AuthGate({ children }: { children: ReactNode }) {
  const signedIn = useSignedIn();
  if (signedIn === undefined) return <ShellSkeleton />;
  return signedIn ? children : <SignInScreen />;
}
