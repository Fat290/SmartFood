"use client";

import { useRef } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { householdsReadHouseholdOptions, usersDeleteMeMutation, usersReadMeOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { useFieldErrors } from "@/components/ui/Field";
import { CodeStep, mainEmail, useSendCode } from "@/components/ui/MailedCode";
import { errorText, setSignedIn } from "@/lib/auth";

/** Deletes the account for good (user decisions 2026-12-11): says what goes and what stays, and asks for the code
 * mailed to the main email (user decision 2026-12-21). */
export function DeleteAccount() {
  const t = useTranslations("settings");
  const s = useTranslations("signIn");
  const queryClient = useQueryClient();
  const dialog = useRef<HTMLDialogElement>(null);
  const form = useRef<HTMLFormElement>(null);
  const { errors, setErrors, show, valid, check } = useFieldErrors(form, () => s("error.code"));
  const send = useSendCode();
  const me = useQuery(usersReadMeOptions());
  const kitchen = useQuery(householdsReadHouseholdOptions());
  const remove = useMutation({
    ...usersDeleteMeMutation(),
    onSuccess: () => {
      queryClient.clear();
      setSignedIn(false);
    },
    onError: (e) => {
      const { code } = (e ?? {}) as { code?: string };
      if (code === "invalid_input") show("code", s("error.wrongCode"));
      else show("form", code === "rate_limited" ? s("error.tooMany") : e instanceof Error ? s("error.offline") : errorText(e));
    },
  });
  if (!me.data || !kitchen.data) return null;
  const { id, household_role: role } = me.data;
  const others = kitchen.data.members.filter((m) => m.id !== id); // oldest first: the first one takes over from an owner
  const close = () => dialog.current?.close();
  return (
    <>
      <button
        type="button"
        onClick={() => dialog.current?.showModal()}
        className="flex h-11 w-fit cursor-pointer items-center rounded-full border border-rotten/60 px-5 text-[14px] font-medium text-rotten-ink transition-[transform,background-color] hover:bg-rotten/10 active:scale-[0.97]"
      >
        {t("deleteOpen")}
      </button>
      <dialog
        ref={dialog}
        aria-labelledby="delete-account"
        onClose={() => {
          setErrors({});
          send.reset();
          remove.reset();
        }}
        onClick={(e) => e.target === e.currentTarget && close()}
        className="m-auto max-h-[calc(100dvh-2rem)] w-[min(28rem,calc(100vw-2rem))] overflow-y-auto rounded-3xl bg-white p-0 text-ink ring-1 ring-ink/10 scrollbar-none backdrop:bg-coal/40 dark:backdrop:bg-coal/60"
      >
        <form
          ref={form}
          noValidate
          onSubmit={(e) => {
            e.preventDefault();
            if (send.isSuccess && valid()) remove.mutate({ body: { code: String(new FormData(e.currentTarget).get("code")) } });
          }}
          className="flex flex-col gap-4 p-6"
        >
          <h3 id="delete-account" className="text-[20px] font-medium leading-7">
            {t("deleteAsk")}
          </h3>
          <ul className="flex list-disc flex-col gap-2 pl-5 text-[14px] leading-5 text-body">
            <li>{t("deleteForever")}</li>
            <li>{t(others.length ? "deleteShared" : "deleteAlone")}</li>
            {others.length && role === "owner" ? <li>{t("deleteHeir", { name: others[0].full_name })}</li> : null}
          </ul>
          <CodeStep email={mainEmail(me.data)} send={send} error={errors.code} check={check} />
          <p role="alert" className="text-[13px] leading-5 text-rotten-ink empty:hidden">
            {errors.form}
          </p>
          <div className="flex flex-wrap justify-end gap-2">
            <button type="button" onClick={close} className="h-11 cursor-pointer rounded-full bg-pill px-5 text-[14px] font-medium transition-[transform,background-color] hover:bg-ink/10 active:scale-[0.97]">
              {t("deleteCancel")}
            </button>
            <button
              type="submit"
              disabled={!send.isSuccess || remove.isPending}
              aria-busy={remove.isPending}
              className="h-11 cursor-pointer rounded-full bg-rotten-strong px-5 text-[14px] font-medium text-paper transition-[transform,background-color,opacity] hover:bg-rotten-strong/85 active:scale-[0.97] disabled:cursor-not-allowed disabled:opacity-40"
            >
              {t("deleteDo")}
            </button>
          </div>
        </form>
      </dialog>
    </>
  );
}
