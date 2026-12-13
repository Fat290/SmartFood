"use client";

import { Eye, EyeOff } from "lucide-react";
import { useTranslations } from "next-intl";
import { useState, type ComponentProps, type FocusEvent, type FormEvent, type RefObject } from "react";

export type FieldErrors = Partial<Record<string, string>>; // by input name; "form" = not about one input

/** RegisterRequest's rule for a new password (backend `NewPassword`). */
export const NEW_PASSWORD = { pattern: String.raw`\S.{6,62}\S`, maxLength: 64, autoComplete: "new-password" };

/** Messages under the inputs of one form. An input is checked when it is left, not while typing; corrected, its message
 * goes at once; sending checks them all. `wording` says what is wrong with an input that breaks its own constraints. */
export function useFieldErrors(form: RefObject<HTMLFormElement | null>, wording: (input: HTMLInputElement) => string) {
  const t = useTranslations("signIn.error");
  const [errors, setErrors] = useState<FieldErrors>({});
  const problem = (input: HTMLInputElement) => (input.validity.valid ? undefined : input.validity.valueMissing ? t("required") : wording(input));
  /** Put a message under an input and the cursor in it. */
  const show = (name: string, text: string) => {
    setErrors({ [name]: text });
    form.current?.querySelector<HTMLInputElement>(`[name="${name}"]`)?.focus();
  };
  /** Every input is fine; otherwise the messages show and the cursor goes to the first one. */
  const valid = () => {
    const inputs = [...(form.current?.querySelectorAll("input") ?? [])];
    const found = Object.fromEntries(inputs.map((i) => [i.name, problem(i)]));
    setErrors(found);
    const first = inputs.find((i) => found[i.name]);
    first?.focus();
    return !first;
  };
  const check = {
    onBlur: (e: FocusEvent<HTMLInputElement>) => {
      const { name, value } = e.target;
      const text = value ? problem(e.target) : undefined;
      if (text) setErrors((old) => ({ ...old, [name]: text }));
    },
    onInput: (e: FormEvent<HTMLInputElement>) => {
      const { name } = e.currentTarget;
      if (errors[name]) setErrors((old) => ({ ...old, [name]: undefined }));
    },
  };
  return { errors, setErrors, show, valid, check };
}

type FieldProps = ComponentProps<"input"> & { label: string; name: string; hint?: string; error?: string };

/** A labelled input with its error on the line under it. The line keeps its height when empty: a message that appears
 * as the input is left must not push the button away from under the click. A password can be shown. */
export function Field({ label, name, hint, error, type = "text", className = "", ...input }: FieldProps) {
  const t = useTranslations("signIn");
  const [shown, setShown] = useState(false);
  const secret = type === "password";
  const Icon = shown ? EyeOff : Eye;
  return (
    <div className="flex min-w-0 flex-col">
      <div className="flex items-baseline justify-between gap-3 pb-1.5 leading-5">
        <label htmlFor={name} className="text-[13px] font-medium">
          {label}
        </label>
        {hint ? (
          <span id={`${name}-hint`} className="text-[12px] text-body">
            {hint}
          </span>
        ) : null}
      </div>
      <div className="relative">
        <input
          id={name}
          name={name}
          type={secret && shown ? "text" : type}
          aria-invalid={!!error}
          aria-describedby={[hint && `${name}-hint`, error && `${name}-error`].filter(Boolean).join(" ") || undefined}
          // 16 px: below that an iPhone zooms the page into the input
          className={`field h-12 border border-ink/20 text-[16px] transition-[border-color] aria-invalid:border-rotten-ink ${secret ? "pr-12" : ""} ${className}`}
          {...input}
        />
        {secret ? (
          <button
            type="button"
            aria-pressed={shown}
            aria-label={t("show")}
            onClick={() => setShown(!shown)}
            className="absolute inset-y-0 right-0.5 flex w-11 cursor-pointer items-center justify-center rounded-full text-body hover:text-ink"
          >
            <Icon aria-hidden size={18} strokeWidth={1.5} />
          </button>
        ) : null}
      </div>
      <p id={`${name}-error`} aria-live="polite" className="min-h-6 pt-1 text-[12px] font-medium leading-4 text-rotten-ink">
        {error}
      </p>
    </div>
  );
}
