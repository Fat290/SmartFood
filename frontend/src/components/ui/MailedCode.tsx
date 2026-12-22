"use client";

import { useMutation } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { Field, type useFieldErrors } from "@/components/ui/Field";
import { authConfirmCodeMutation } from "@/lib/api/generated/@tanstack/react-query.gen";
import type { UserRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";

/** Where the codes for changes in Settings go (user decision 2026-12-21): the main account's email (email and
 * password), else the account's own, Google's. */
export const mainEmail = (me: UserRead) => me.methods.find((m) => m.provider === "password")?.email ?? me.email;

/** Mails the code that a new password, linking or unlinking Google and deleting the account need. */
export const useSendCode = () => useMutation({ ...authConfirmCodeMutation() });

/** The first part of each of those forms: where the code goes and a button to send it, then the input for it. */
export function CodeStep({ email, send, error, check }: { email: string; send: ReturnType<typeof useSendCode>; error?: string; check: ReturnType<typeof useFieldErrors>["check"] }) {
  const t = useTranslations("settings");
  const s = useTranslations("signIn");
  const { code } = (send.error ?? {}) as { code?: string };
  const failed = send.error ? (code === "rate_limited" ? s("error.tooMany") : send.error instanceof Error ? s("error.offline") : errorText(send.error)) : null;
  if (!send.isSuccess)
    return (
      <div className="flex flex-col items-start gap-3">
        <p className="text-[14px] leading-5 text-body [overflow-wrap:anywhere]">{t("codeTo", { email })}</p>
        <button
          type="button"
          disabled={send.isPending}
          aria-busy={send.isPending}
          onClick={() => send.mutate({})}
          className="flex h-11 cursor-pointer items-center rounded-full bg-ink px-5 text-[14px] font-medium text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.97] disabled:cursor-wait disabled:opacity-60"
        >
          {s("sendCode")}
        </button>
        {failed ? (
          <p role="alert" className="text-[13px] leading-5 text-rotten-ink">
            {failed}
          </p>
        ) : null}
      </div>
    );
  return (
    <div className="flex flex-col">
      <p className="mb-3 text-[14px] leading-5 text-body [overflow-wrap:anywhere]">{t("passwordSent", { email })}</p>
      <Field label={s("code")} name="code" error={error} {...check} required autoFocus inputMode="numeric" pattern="[0-9]{6}" maxLength={6} autoComplete="one-time-code" className="tabular-nums tracking-[0.3em]" />
      <button type="button" disabled={send.isPending} onClick={() => send.mutate({})} className="-mt-1 mb-1 cursor-pointer self-start py-2 text-[13px] font-medium leading-5 text-body underline-offset-4 hover:text-ink hover:underline">
        {s("resend")}
      </button>
    </div>
  );
}
