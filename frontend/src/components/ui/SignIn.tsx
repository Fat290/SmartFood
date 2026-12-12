"use client";

import { PillMark } from "@/components/ui/PillMark";
import { ShellSkeleton } from "@/components/ui/Skeleton";
import { useEffect, useRef, useState, type FormEvent, type ReactNode } from "react";
import Link from "next/link";
import Script from "next/script";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Leaf } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import { authGoogleLoginMutation, authLoginMutation, authRegisterMutation } from "@/lib/api/generated/@tanstack/react-query.gen";
import { setSignedIn, useSignedIn } from "@/lib/auth";
import { useDark } from "@/lib/theme";

const GOOGLE_CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID;
// The seeded dev account (backend/scripts/seed_data.py); the button only exists in `pnpm dev`
const DEMO = process.env.NODE_ENV === "development" ? { email: "demo@example.com", password: "demo1234" } : null;

const PRIMARY =
  "flex h-12 w-full cursor-pointer items-center justify-center rounded-full bg-ink text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.98] disabled:cursor-wait disabled:opacity-60";
const SEGMENT =
  "relative h-9 flex-1 cursor-pointer rounded-full text-[13px] font-medium transition-[transform,background-color] hover:bg-white/60 active:scale-[0.97] aria-pressed:hover:bg-transparent";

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

function GoogleButton({ onToken }: { onToken: (idToken: string) => void }) {
  const box = useRef<HTMLDivElement>(null);
  const [ready, setReady] = useState(() => typeof window !== "undefined" && "google" in window);
  const dark = useDark();
  const locale = useLocale();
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
      <Script src="https://accounts.google.com/gsi/client" strategy="afterInteractive" onReady={() => setReady(true)} />
      {/* Google's frame is a light page: inside a dark one the browser puts white behind it, unless its scheme matches */}
      <div ref={box} className="flex h-11 w-full justify-center scheme-light" />
    </>
  );
}

function SignInScreen() {
  const t = useTranslations("signIn");
  const queryClient = useQueryClient();
  const [mode, setMode] = useState<"signin" | "register">("signin");
  // The backend has set the session cookie with this response; the token in the body is for API clients, not kept
  const done = () => {
    queryClient.clear(); // nothing cached from another account survives
    setSignedIn(true);
  };
  const login = useMutation({ ...authLoginMutation(), onSuccess: done });
  const register = useMutation({ ...authRegisterMutation(), onSuccess: done });
  const google = useMutation({ ...authGoogleLoginMutation(), onSuccess: done });
  const busy = login.isPending || register.isPending || google.isPending;

  const submit = (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const f = new FormData(e.currentTarget);
    const email = String(f.get("email")), password = String(f.get("password"));
    if (mode === "signin") login.mutate({ body: { email, password } });
    else register.mutate({ body: { full_name: String(f.get("name")).trim(), email, password } });
  };

  return (
    <main className="flex min-h-dvh items-center justify-center p-4">
      <div className="card flex w-full max-w-sm flex-col gap-5 p-6">
        <div className="flex items-center gap-3">
          <span aria-hidden className="flex size-10 items-center justify-center rounded-full bg-ink text-white">
            <Leaf size={20} strokeWidth={1.5} />
          </span>
          <div>
            <h1 className="text-[17px] font-medium leading-6">Smart Food Guardian</h1>
            <p className="text-[13px] leading-5 text-body">{t("tagline")}</p>
          </div>
        </div>

        <div role="group" aria-label={t("account")} className="relative flex gap-0.5 rounded-full bg-ink/6 well p-1">
          <PillMark active={mode} />
          <button type="button" aria-pressed={mode === "signin"} onClick={() => setMode("signin")} className={SEGMENT}>
            {t("signIn")}
          </button>
          <button type="button" aria-pressed={mode === "register"} onClick={() => setMode("register")} className={SEGMENT}>
            {t("register")}
          </button>
        </div>

        <form onSubmit={submit} className="flex flex-col gap-3">
          {mode === "register" ? (
            <Field label={t("name")}>
              {/* Same rules as the API (RegisterRequest): 2-60 characters once trimmed */}
              <input name="name" required maxLength={60} pattern="\s*\S.*\S\s*" title={t("nameHint")} autoComplete="name" className="field" />
            </Field>
          ) : null}
          <Field label={t("email")}>
            <input name="email" type="email" required maxLength={120} autoComplete="email" inputMode="email" className="field" />
          </Field>
          <Field label={t("password")} hint={mode === "register" ? t("passwordHint") : undefined}>
            <input
              name="password"
              type="password"
              required
              // Sign-up: 8-64 characters, no space at either end (RegisterRequest); sign-in only caps the length
              minLength={mode === "register" ? 8 : undefined}
              maxLength={mode === "register" ? 64 : 128}
              pattern={mode === "register" ? String.raw`\S(.*\S)?` : undefined}
              title={mode === "register" ? t("passwordHint") : undefined}
              autoComplete={mode === "register" ? "new-password" : "current-password"}
              className="field"
            />
          </Field>
          <button type="submit" disabled={busy} aria-busy={busy} className={PRIMARY}>
            {busy ? t("working") : mode === "signin" ? t("signIn") : t("register")}
          </button>
        </form>

        {GOOGLE_CLIENT_ID || DEMO ? (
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

        <Link href="/privacy" className="mx-auto text-[12px] font-medium leading-4 text-body underline underline-offset-4 hover:text-ink">
          {t("privacy")}
        </Link>
      </div>
    </main>
  );
}

function Field({ label, hint, children }: { label: string; hint?: string; children: ReactNode }) {
  return (
    <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5">
      {label}
      {children}
      {hint ? <span className="text-[12px] font-normal leading-4 text-body">{hint}</span> : null}
    </label>
  );
}

/** Shows the app once signed in; otherwise the sign-in screen. Blank during the server render (not known yet). */
export function AuthGate({ children }: { children: ReactNode }) {
  const signedIn = useSignedIn();
  if (signedIn === undefined) return <ShellSkeleton />;
  return signedIn ? children : <SignInScreen />;
}
