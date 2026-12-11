"use client";

import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { householdsReadHouseholdOptions, usersDeleteMeMutation, usersReadMeOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { errorText, setSignedIn } from "@/lib/auth";

/** Deletes the account for good (user decisions 2026-12-11): says what goes and what stays, and asks for the account's
 * own email, which a Google account has too (it has no password). */
export function DeleteAccount() {
  const t = useTranslations("settings");
  const queryClient = useQueryClient();
  const dialog = useRef<HTMLDialogElement>(null);
  const [typed, setTyped] = useState("");
  const me = useQuery(usersReadMeOptions());
  const kitchen = useQuery(householdsReadHouseholdOptions());
  const remove = useMutation({
    ...usersDeleteMeMutation(),
    onSuccess: () => {
      queryClient.clear();
      setSignedIn(false);
    },
  });
  if (!me.data || !kitchen.data) return null;
  const { email, id, household_role: role } = me.data;
  const others = kitchen.data.members.filter((m) => m.id !== id); // oldest first: the first one takes over from an owner
  const right = typed.trim().toLowerCase() === email;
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
          setTyped("");
          remove.reset();
        }}
        onClick={(e) => e.target === e.currentTarget && close()}
        className="m-auto max-h-[calc(100dvh-2rem)] w-[min(28rem,calc(100vw-2rem))] overflow-y-auto rounded-3xl bg-white p-0 text-ink ring-1 ring-ink/10 scrollbar-none backdrop:bg-coal/40 dark:backdrop:bg-coal/60"
      >
        <form
          onSubmit={(e) => {
            e.preventDefault();
            if (right) remove.mutate({ body: { email: typed.trim() } });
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
          <label className="flex flex-col gap-1.5 text-[13px] font-medium leading-5 [overflow-wrap:anywhere]">
            {t("deleteType", { email })}
            <input value={typed} onChange={(e) => setTyped(e.target.value)} type="email" autoComplete="off" autoCapitalize="none" spellCheck={false} maxLength={320} className="field" />
          </label>
          {remove.error ? (
            <p role="alert" className="text-[13px] leading-5 text-rotten-ink">
              {errorText(remove.error)}
            </p>
          ) : null}
          <div className="flex flex-wrap justify-end gap-2">
            <button type="button" onClick={close} className="h-11 cursor-pointer rounded-full bg-pill px-5 text-[14px] font-medium transition-[transform,background-color] hover:bg-ink/10 active:scale-[0.97]">
              {t("deleteCancel")}
            </button>
            <button
              type="submit"
              disabled={!right || remove.isPending}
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
