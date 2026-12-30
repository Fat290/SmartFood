"use client";

import { useEffect, useRef, useState, useSyncExternalStore } from "react";
import { createPortal } from "react-dom";
import { CircleAlert, CircleCheck, Info, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { popIn, useGSAP } from "@/lib/motion";
import { useToasts, type Toast } from "@/lib/toast";
import { Who } from "@/components/ui/Who";

const TONE = {
  ok: { Icon: CircleCheck, ink: "text-fresh-ink", bar: "bg-fresh" },
  info: { Icon: Info, ink: "text-ink", bar: "bg-ink/40" },
  error: { Icon: CircleAlert, ink: "text-rotten-ink", bar: "bg-rotten" },
} as const;

// Whether the page is on screen: a note's time only runs while you can see it. Checking from another window (the
// other member's browser), the 5 s ran out behind it and the note flashed by when you came back (2026-11-27)
const onVisibility = (cb: () => void) => {
  document.addEventListener("visibilitychange", cb);
  return () => document.removeEventListener("visibilitychange", cb);
};
const useHidden = () => useSyncExternalStore(onVisibility, () => document.hidden, () => false);

/** One note: 5 s from the moment it appears (stacked or not), shown by the bar at its foot running out; the bar is the
 * clock, so it pauses with it while the pointer or focus is on the note and goes on from where it was. × closes it. */
function Note({ toast, text, onShow }: { toast: Toast; text: string; onShow: (text: string) => void }) {
  const t = useTranslations("toast");
  const [held, setHeld] = useState(false); // pointer or focus on it
  const hidden = useHidden(); // the page is not on screen
  const paused = held || hidden;
  const { Icon, ink, bar } = TONE[toast.tone];
  const id = toast.id;
  const onGone = () => useToasts.getState().dismiss(id);
  useEffect(() => onShow(text), []); // eslint-disable-line react-hooks/exhaustive-deps -- announce once, when it appears
  return (
    <li
      onPointerEnter={() => setHeld(true)}
      onPointerLeave={() => setHeld(false)}
      onFocus={() => setHeld(true)}
      onBlur={() => setHeld(false)}
      role={toast.tone === "error" ? "alert" : undefined}
      className="toast-in relative flex items-start gap-2.5 overflow-hidden rounded-2xl bg-white p-3 pr-2 shadow-[0_16px_40px_-12px_rgb(16_16_20/0.3)] ring-1 ring-ink/6"
    >
      {toast.who ? <Who name={toast.who} size={24} /> : <Icon size={20} strokeWidth={1.5} aria-hidden className={`mt-0.5 shrink-0 ${ink}`} />}
      <p className={`min-w-0 flex-1 text-[13px] font-medium leading-5 ${toast.tone === "error" ? "text-rotten-ink" : "text-ink"}`}>{text}</p>
      {toast.action ? (
        <button
          type="button"
          onClick={() => {
            toast.action?.run();
            useToasts.getState().dismiss(id, true);
          }}
          className="-my-1 h-8 shrink-0 cursor-pointer rounded-full bg-pill px-3 text-[13px] font-medium transition-colors hover:bg-ink/10"
        >
          {t(toast.action.key)}
        </button>
      ) : null}
      <button type="button" onClick={onGone} aria-label={t("close")} className="-my-1 flex size-8 shrink-0 cursor-pointer items-center justify-center rounded-full text-body hover:bg-pill hover:text-ink">
        <X size={16} strokeWidth={1.5} aria-hidden />
      </button>
      {toast.stay ? null : (
        <span
          aria-hidden
          onAnimationEnd={onGone}
          style={{ animationPlayState: paused ? "paused" : "running" }}
          className={`toast-bar absolute inset-x-0 bottom-0 h-[3px] origin-left ${bar}`}
        />
      )}
    </li>
  );
}

/** The topmost open modal dialog, or null. Everything outside it is inert: a note there could not be closed, and a tap
 * on its × fell through to the dialog's backdrop and closed the dialog (2026-12-16). Nested dialogs come later in the
 * document, so the last one is on top. */
function topModal(): HTMLElement | null {
  const modal = (d: Element) => {
    try {
      return d.matches(":modal");
    } catch {
      return false; // a browser (or jsdom) without :modal
    }
  };
  return [...document.querySelectorAll<HTMLElement>("dialog[open]")].filter(modal).at(-1) ?? null;
}

/** The notes' one place on the page (top right, stacked newest first), in a manual popover so it sits on the top layer
 * and nothing light-dismisses it (modern-web-guidance: persistent-toast-notifications). */
export function Toaster() {
  const t = useTranslations();
  const list = useToasts((s) => s.list);
  const box = useRef<HTMLDivElement>(null);
  const [said, setSaid] = useState(""); // the live-region fallback where ariaNotify() is missing
  // Where the notes live: inside the modal dialog on top (still the top layer), else the body; undefined before mount
  const [host, setHost] = useState<HTMLElement | null>();
  useEffect(() => {
    const look = () => setHost(topModal());
    look();
    // showModal() and close() set and remove `open`; a dialog can also be taken off the page while open (signing in
    // unmounts the sign-in sheet), which leaves the notes in a detached node unless that is watched too
    const watch = new MutationObserver(look);
    watch.observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ["open"] });
    return () => watch.disconnect();
  }, []);

  // Shown again for each new note: the top layer stacks in the order things open, so a sheet opened after the notes
  // would cover them; reopening puts them back on top
  const newest = list[0]?.id;
  useEffect(() => {
    const p = box.current;
    if (!p?.showPopover || !p.isConnected) return; // still in a removed dialog: the new host reruns this
    if (p.matches(":popover-open")) p.hidePopover();
    if (newest !== undefined) p.showPopover();
  }, [newest, host]);
  // Not before the region is portalled in (host unknown on the first render): a selector with no scope makes GSAP warn
  useGSAP(() => void (box.current && popIn(".toast-in:first-child", {}, { x: 24, y: 0 })), { dependencies: [list[0]?.id, host], scope: box });

  const announce = (text: string) => {
    const doc = document as Document & { ariaNotify?: (text: string) => void };
    if (doc.ariaNotify) doc.ariaNotify(text);
    else setSaid(text);
  };

  const region = (
    <div
      ref={box}
      data-toaster
      popover="manual"
      role="region"
      aria-label={t("toast.region")}
      className="m-0 overflow-visible border-0 bg-transparent p-0 [inset:max(1rem,env(safe-area-inset-top))_1rem_auto_auto] w-[min(22.5rem,calc(100vw-2rem))]"
    >
      <ul className="flex flex-col gap-2">
        {list.map((n) => (
          <Note key={n.id} toast={n} text={n.text ?? (n.key && t.has(n.key) ? t(n.key, { ...n.values, who: n.values?.who || t("sync.someone") }) : "")} onShow={announce} />
        ))}
      </ul>
    </div>
  );

  return (
    <>
      {host === undefined ? null : createPortal(region, host ?? document.body)}
      <p aria-live="polite" className="sr-only">
        {said}
      </p>
    </>
  );
}
