"use client";

import { RowsSkeleton } from "@/components/ui/Skeleton";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Apple,
  ArrowUp,
  BookOpen,
  Check,
  ChefHat,
  ChevronDown,
  History,
  MessagesSquare,
  Refrigerator,
  ShoppingCart,
  SquarePen,
  Trash2,
  TriangleAlert,
  UserRound,
  X,
  type LucideIcon,
} from "lucide-react";
import { useFormatter, useNow, useTranslations } from "next-intl";
import {
  assistantCreateConversationMutation,
  assistantDeleteConversationMutation,
  assistantGetConversationOptions,
  assistantGetConversationQueryKey,
  assistantListConversationsOptions,
  assistantListConversationsQueryKey,
  shoppingAddItemMutation,
  usersReadKitchenProfileOptions,
  usersUpdateKitchenProfileMutation,
} from "@/lib/api/generated/@tanstack/react-query.gen";
import { assistantSendMessage } from "@/lib/api/generated/sdk.gen";
import type { ActionRead, ChatEvent, MessageRead, SourceRead } from "@/lib/api/generated/types.gen";
import { errorText } from "@/lib/auth";
import { useLabels } from "@/lib/i18n";
import { gsap, motionDuration, POP, useGSAP } from "@/lib/motion";
import { useIsMobile } from "@/lib/useIsMobile";
import { byUrgency, useFoodStore } from "@/store/useFoodStore";

// The open conversation of this browser; setToken(null) in lib/auth.ts clears it, the history itself is on the server
const MIN_QUESTION = 3; // the API refuses shorter messages (MessageCreate)
const ACTIVE_KEY = "sfg.chat";
const BUBBLE = "max-w-[88%] rounded-3xl px-4 py-2.5 text-[14px] leading-5";
const ICON_BTN = "flex size-10 cursor-pointer items-center justify-center rounded-full hover:bg-white";
const KIND: Record<SourceRead["kind"], LucideIcon> = {
  foodkeeper: BookOpen,
  nutrition: Apple,
  kitchen: Refrigerator,
  shopping: ShoppingCart,
  recipes: ChefHat,
};

/** A reply still being written, or the reason it failed. */
type Pending = { question: string; text: string; tool?: string; error?: string };

function readActive(): string | null {
  try {
    return localStorage.getItem(ACTIVE_KEY);
  } catch {
    return null;
  }
}

function writeActive(id: string | null) {
  try {
    if (id) localStorage.setItem(ACTIVE_KEY, id);
    else localStorage.removeItem(ACTIVE_KEY);
  } catch {
    // storage blocked: the open conversation lasts until reload
  }
}

/** Text with its [n] citations as chips that open source n; numbers without a source stay plain text. */
function Cited({ text, known, onCite }: { text: string; known: Set<number>; onCite?: (n: number) => void }) {
  const t = useTranslations("chat");
  return (
    <>
      {text.split(/(\[\d+\])/).map((part, i) => {
        const n = Number(part.slice(1, -1));
        return /^\[\d+\]$/.test(part) && known.has(n) && onCite ? (
          <button
            key={i}
            type="button"
            onClick={() => onCite(n)}
            aria-label={t("showSource", { n })}
            className="mx-0.5 inline-flex h-5 min-w-5 cursor-pointer items-center justify-center rounded-full bg-lime px-1.5 align-[1px] text-[11px] font-medium tabular-nums transition-transform active:scale-[0.94]"
          >
            {n}
          </button>
        ) : (
          part
        );
      })}
    </>
  );
}

/** A proposed change: nothing is written until the user taps it (2026-11-21). */
function Action({ action }: { action: ActionRead }) {
  const t = useTranslations("chat");
  const queryClient = useQueryClient();
  const addItem = useMutation(shoppingAddItemMutation());
  const updateProfile = useMutation(usersUpdateKitchenProfileMutation());
  const [state, setState] = useState<"idle" | "busy" | "done" | "failed">("idle");
  const changes = action.changes;
  const what =
    action.type === "shopping"
      ? t("action.shopping", { items: (action.items ?? []).join(", ") })
      : t("action.profile", { items: [...(changes?.allergies ?? []), ...(changes?.diet ?? []), ...(changes?.goals ?? [])].join(", ") });

  async function run() {
    setState("busy");
    try {
      if (action.type === "shopping") {
        for (const name of action.items ?? []) await addItem.mutateAsync({ body: { name } });
      } else if (changes) {
        // Merge into the stored lists: the proposal only ever adds
        const profile = await queryClient.fetchQuery(usersReadKitchenProfileOptions());
        const merge = (a: string[] | undefined, b: string[]) => [...(a ?? []), ...b.filter((x) => !(a ?? []).some((y) => y.toLowerCase() === x.toLowerCase()))];
        await updateProfile.mutateAsync({
          body: { allergies: merge(profile.allergies, changes.allergies ?? []), diet: merge(profile.diet, changes.diet ?? []), goals: merge(profile.goals, changes.goals ?? []) },
        });
      }
      await queryClient.invalidateQueries();
      setState("done");
    } catch {
      setState("failed");
    }
  }

  const Icon = action.type === "shopping" ? ShoppingCart : UserRound;
  return (
    <button
      type="button"
      onClick={run}
      disabled={state === "busy" || state === "done"}
      className="flex min-h-10 w-full cursor-pointer items-center gap-2 rounded-2xl bg-white px-3 py-2 text-left text-[13px] font-medium leading-4 shadow-pin transition-[transform,background-color] hover:bg-pill active:scale-[0.98] disabled:cursor-default disabled:active:scale-100"
    >
      {state === "done" ? <Check size={16} strokeWidth={1.5} aria-hidden className="shrink-0 text-fresh-ink" /> : <Icon size={16} strokeWidth={1.5} aria-hidden className="shrink-0" />}
      <span className="min-w-0 flex-1">{state === "done" ? t("action.done") : state === "failed" ? t("action.failed") : what}</span>
    </button>
  );
}

/** One reply: its text with citation chips, the fixed spoiled-food notices, the proposed actions and the sources. */
function Reply({ message, removed }: { message: MessageRead; removed?: number }) {
  const t = useTranslations("chat");
  const L = useLabels();
  const [shown, setShown] = useState(false);
  const [open, setOpen] = useState<number | null>(null);
  const known = new Set(message.sources.map((s) => s.index));
  const cite = (n: number) => {
    setShown(true);
    setOpen(n);
  };
  return (
    <div className="flex flex-col gap-2">
      {/* pre-line: lists come back one line per item */}
      <p className={`${BUBBLE} self-start whitespace-pre-line bg-white shadow-pin`}>
        <Cited text={message.content} known={known} onCite={cite} />
      </p>
      {/* Rule 1: the app's own words for spoiled food, never the model's */}
      {message.notices.map((n) => (
        <p key={n.food} role="alert" className="flex items-center gap-2 self-start rounded-2xl bg-rotten/10 px-3 py-2 text-[13px] font-medium leading-4 text-rotten-ink">
          <TriangleAlert size={16} strokeWidth={1.5} aria-hidden className="shrink-0" />
          {n.food}: {L.advice("Rotten")}
        </p>
      ))}
      {message.actions.length ? (
        <div className="flex flex-col gap-1 self-stretch">
          {message.actions.map((a, i) => (
            <Action key={i} action={a} />
          ))}
        </div>
      ) : null}
      {message.sources.length ? (
        <div className="self-stretch">
          <button type="button" onClick={() => setShown((s) => !s)} aria-expanded={shown} className="flex cursor-pointer items-center gap-1 px-1 text-[12px] font-medium leading-4 text-body">
            {t("sourceCount", { count: message.sources.length })}
            <ChevronDown size={14} strokeWidth={1.5} aria-hidden className={`transition-transform ${shown ? "rotate-180" : ""}`} />
          </button>
          {shown ? (
            <ul className="mt-1 flex min-w-0 flex-col gap-1" aria-label={t("sources")}>
              {message.sources.map((s) => {
                const Icon = KIND[s.kind];
                return (
                  <li key={s.ref} className="rounded-2xl bg-tile">
                    <button
                      type="button"
                      onClick={() => setOpen((o) => (o === s.index ? null : s.index))}
                      aria-expanded={open === s.index}
                      className="flex w-full cursor-pointer items-center gap-2 px-3 py-2 text-left text-[12px] font-medium leading-4"
                    >
                      <span className="flex size-5 shrink-0 items-center justify-center rounded-full bg-lime text-[11px] tabular-nums">{s.index}</span>
                      <span className="min-w-0 flex-1 truncate">{s.kind === "kitchen" || s.kind === "shopping" || s.kind === "recipes" ? t(`kind.${s.kind}`) : s.title}</span>
                      <span className="flex shrink-0 items-center gap-1 text-body">
                        <Icon size={14} strokeWidth={1.5} aria-hidden />
                        {s.kind === "foodkeeper" || s.kind === "nutrition" ? t(`kind.${s.kind}`) : null}
                      </span>
                    </button>
                    {open === s.index ? <p className="whitespace-pre-line border-t border-ink/6 px-3 py-2 text-[12px] leading-4 text-body">{s.content}</p> : null}
                  </li>
                );
              })}
            </ul>
          ) : null}
        </div>
      ) : null}
      {removed ? <p className="px-1 text-[11px] leading-4 text-body">{t("removed", { count: removed })}</p> : null}
      <p className="px-1 text-[11px] leading-4 text-body">{t("disclaimer")}</p>
    </div>
  );
}

/** The kitchen assistant (rebuilt 2026-11-21): a chat on every tab that knows the user's kitchen and profile and
 * answers storage, nutrition, cooking and shopping questions. Figures come only from cited USDA FoodKeeper / USDA
 * FoodData Central sources (the backend removes uncited ones). Conversations live on the server, per user.
 * Phone: full screen and modal. Desktop: a panel in the corner that leaves the app usable (DESIGN.md glass card). */
/** The kitchen assistant panel. Opened from the rail (desktop) or the header (phone) in AppShell, so no floating
 * button covers the lists at the foot of the screen (2026-11-22). */
export function KitchenAssistant({ open, onOpenChange: setOpen }: { open: boolean; onOpenChange: (open: boolean) => void }) {
  const t = useTranslations("chat");
  const L = useLabels();
  const format = useFormatter();
  const now = useNow({ updateInterval: 60_000 }); // "2 hours ago" needs a now of its own (next-intl)
  const mobile = useIsMobile();
  const queryClient = useQueryClient();
  const dialog = useRef<HTMLDialogElement>(null);
  const end = useRef<HTMLDivElement>(null);
  const abort = useRef<AbortController | null>(null);
  const [view, setView] = useState<"chat" | "list">("chat");
  const [active, setActive] = useState<string | null>(readActive);
  const [question, setQuestion] = useState("");
  const [pending, setPending] = useState<Pending | null>(null);
  const [removed, setRemoved] = useState<{ id: string; count: number } | null>(null);
  const items = useFoodStore((s) => s.items);

  const conversations = useQuery({ ...assistantListConversationsOptions(), enabled: open });
  const convo = useQuery({ ...assistantGetConversationOptions({ path: { conversation_id: active ?? "" } }), enabled: open && active !== null, retry: false });
  const create = useMutation(assistantCreateConversationMutation());
  const remove = useMutation({
    ...assistantDeleteConversationMutation(),
    onSuccess: (_, v) => {
      if (v.path.conversation_id === active) select(null);
      queryClient.invalidateQueries({ queryKey: assistantListConversationsQueryKey() });
    },
  });
  const messages = active ? (convo.data?.messages ?? []) : [];

  function select(id: string | null) {
    abort.current?.abort();
    setActive(id);
    writeActive(id);
    setPending(null);
    setRemoved(null);
    setView("chat");
  }

  // A remembered conversation that is gone (deleted elsewhere, another account): start fresh
  useEffect(() => {
    if (convo.isError) select(null);
  }, [convo.isError]); // select only touches state setters

  useEffect(() => {
    const d = dialog.current;
    if (!d) return;
    if (open && !d.open) {
      if (mobile) d.showModal();
      else d.show(); // non-modal: the rest of the app keeps working beside the panel
      d.querySelector("input")?.focus(); // React's autoFocus is no attribute: the dialog would focus its first button
    }
    if (!open && d.open) d.close();
  }, [open, mobile]);

  // Follow the conversation: the newest message (or the reply being written) stays in view
  useEffect(() => {
    if (open && view === "chat") end.current?.scrollIntoView({ block: "end", behavior: motionDuration(1) ? "smooth" : "auto" });
  }, [open, view, messages.length, pending?.text, pending?.error]);

  useGSAP(
    () => {
      if (open) gsap.from(".chat-body", { y: 16, scale: 0.98, autoAlpha: 0, transformOrigin: "100% 100%", duration: motionDuration(0.45), ease: POP, clearProps: "transform" });
    },
    { dependencies: [open], scope: dialog },
  );

  async function send(text: string) {
    const q = text.trim();
    if (q.length < MIN_QUESTION || (pending && !pending.error)) return;
    setPending({ question: q, text: "" });
    setQuestion("");
    setRemoved(null);
    let failure: unknown;
    try {
      let id = active;
      if (!id) {
        id = (await create.mutateAsync({})).id;
        setActive(id);
        writeActive(id);
      }
      const controller = new AbortController();
      abort.current = controller;
      // One attempt only: a retry would POST the question again
      const { stream } = await assistantSendMessage({
        path: { conversation_id: id },
        body: { text: q },
        signal: controller.signal,
        sseMaxRetryAttempts: 1,
        onSseError: (e) => (failure = e),
      });
      for await (const raw of stream) {
        const e = raw as ChatEvent;
        if (e.type === "delta") setPending((p) => p && { ...p, text: p.text + (e.text ?? ""), tool: undefined });
        else if (e.type === "tool") setPending((p) => p && { ...p, tool: e.tool ?? undefined });
        else if (e.type === "error") setPending((p) => p && { ...p, error: e.detail ?? t("failed") });
        else if (e.type === "done" && e.message) {
          if (e.removed) setRemoved({ id: e.message.id, count: e.removed });
          // The stored turn replaces the streamed one once it is in the cache, so nothing flickers
          await queryClient.invalidateQueries({ queryKey: assistantGetConversationQueryKey({ path: { conversation_id: id } }) });
          queryClient.invalidateQueries({ queryKey: assistantListConversationsQueryKey() });
          setPending(null);
          return;
        }
      }
      if (controller.signal.aborted) return;
      const status = Number(/SSE failed: (\d+)/.exec(String(failure))?.[1]);
      setPending((p) => p && { ...p, error: p.error ?? (status === 429 ? t("limit") : status === 404 ? t("gone") : t("failed")) });
    } catch (e) {
      setPending((p) => p && { ...p, error: e && typeof e === "object" && "detail" in e ? errorText(e) : t("failed") });
    }
  }

  // Questions from what is at home, most urgent first, then ones for any kitchen
  const urgent = [...items].sort(byUrgency)[0];
  const suggestions = [
    ...(items.length ? [t("suggest.kitchen"), t("suggest.cook")] : []),
    t("suggest.protein"),
    ...(urgent ? [t("suggest.keep", { name: urgent.name, zone: L.zone(urgent.location).toLowerCase() })] : []),
  ];

  return (
    <>
      <dialog
        ref={dialog}
        aria-labelledby="chat-title"
        onClose={() => setOpen(false)}
        // Non-modal dialogs get no Esc handling from the browser; the modal (phone) one does
        onKeyDown={(e) => e.key === "Escape" && !mobile && setOpen(false)}
        // :modal + backdrop overscroll: a swipe inside the phone's full-screen chat never scrolls the page behind it
        className="z-40 m-0 bg-transparent p-0 backdrop:overflow-hidden backdrop:overscroll-contain backdrop:bg-ink/25 [&:modal]:overscroll-contain max-lg:h-dvh max-lg:max-h-dvh max-lg:w-full max-lg:max-w-none lg:fixed lg:inset-auto lg:right-6 lg:bottom-6 lg:h-[min(44rem,calc(100dvh-3rem))] lg:w-110"
      >
        {open ? (
          <div className="chat-body card flex h-full flex-col max-lg:rounded-none max-lg:pt-[env(safe-area-inset-top)] max-lg:pb-[env(safe-area-inset-bottom)]">
            <header className="flex items-center gap-1 border-b border-ink/6 p-3 pl-4">
              <span aria-hidden className="mesh-scan mr-2 flex size-10 shrink-0 items-center justify-center rounded-full text-ink">
                <MessagesSquare size={18} strokeWidth={1.5} />
              </span>
              <div className="min-w-0 flex-1">
                <h2 id="chat-title" className="truncate text-[15px] font-medium leading-5">
                  {view === "list" ? t("conversations") : convo.data?.title || t("title")}
                </h2>
                <p className="truncate text-[12px] font-medium leading-4 text-body">{t("lead")}</p>
              </div>
              <button type="button" onClick={() => setView((v) => (v === "list" ? "chat" : "list"))} aria-pressed={view === "list"} aria-label={t("conversations")} className={`${ICON_BTN} aria-pressed:bg-white`}>
                <History size={18} strokeWidth={1.5} aria-hidden />
              </button>
              <button type="button" onClick={() => select(null)} aria-label={t("newChat")} className={ICON_BTN}>
                <SquarePen size={18} strokeWidth={1.5} aria-hidden />
              </button>
              <button type="button" onClick={() => setOpen(false)} aria-label={t("close")} className={ICON_BTN}>
                <X size={20} strokeWidth={1.5} aria-hidden />
              </button>
            </header>

            {view === "list" ? (
              <ul aria-label={t("conversations")} className="flex min-h-0 flex-1 flex-col gap-1 overflow-y-auto overscroll-contain p-3 masked-edges">
                {conversations.data?.length ? (
                  conversations.data.map((c) => (
                    <li key={c.id} className={`flex items-center gap-1 rounded-2xl pr-1 ${c.id === active ? "bg-white shadow-pin" : "bg-tile"}`}>
                      <button type="button" onClick={() => select(c.id)} className="min-w-0 flex-1 cursor-pointer px-3 py-2.5 text-left">
                        <span className="block truncate text-[14px] font-medium leading-5">{c.title || t("untitled")}</span>
                        <span className="block text-[12px] leading-4 text-body">{format.relativeTime(new Date(c.updated_at), now)}</span>
                      </button>
                      <button type="button" onClick={() => remove.mutate({ path: { conversation_id: c.id } })} aria-label={t("delete", { title: c.title || t("untitled") })} className={`${ICON_BTN} text-body`}>
                        <Trash2 size={16} strokeWidth={1.5} aria-hidden />
                      </button>
                    </li>
                  ))
                ) : (
                  conversations.isPending ? (
                  <li>
                    <RowsSkeleton rows={3} />
                  </li>
                ) : (
                  <li className="px-3 py-2 text-[13px] text-body">{t("noConversations")}</li>
                )
                )}
              </ul>
            ) : (
              <div role="log" aria-label={t("conversation")} className="flex min-h-0 flex-1 flex-col gap-4 overflow-y-auto overscroll-contain px-4 masked-edges">
                {messages.length === 0 && !pending ? <p className={`${BUBBLE} self-start bg-white shadow-pin`}>{t("hello")}</p> : null}
                {messages.map((m) =>
                  m.role === "user" ? (
                    <p key={m.id} className={`${BUBBLE} self-end whitespace-pre-line bg-ink text-white`}>
                      {m.content}
                    </p>
                  ) : (
                    <Reply key={m.id} message={m} removed={removed?.id === m.id ? removed.count : undefined} />
                  ),
                )}
                {pending ? (
                  <div className="flex flex-col gap-2">
                    <p className={`${BUBBLE} self-end whitespace-pre-line bg-ink text-white`}>{pending.question}</p>
                    {pending.text ? <p className={`${BUBBLE} self-start whitespace-pre-line bg-white shadow-pin`}>{pending.text}</p> : null}
                    {pending.error ? (
                      <div role="alert" className={`${BUBBLE} flex flex-col items-start gap-2 self-start bg-white text-rotten-ink shadow-pin`}>
                        {pending.error}
                        <button type="button" onClick={() => send(pending.question)} className="cursor-pointer rounded-full bg-pill px-3 py-1 text-[13px] font-medium text-ink hover:bg-ink/10">
                          {t("retry")}
                        </button>
                      </div>
                    ) : !pending.text || pending.tool ? (
                      <p className={`${BUBBLE} flex items-center gap-2 self-start bg-white text-[13px] text-body shadow-pin`}>
                        <span aria-hidden className="flex gap-1">
                          {[0, 1, 2].map((i) => (
                            <span key={i} className="size-1.5 animate-pulse rounded-full bg-body motion-reduce:animate-none" style={{ animationDelay: `${i * 150}ms` }} />
                          ))}
                        </span>
                        {t.has(`tool.${pending.tool}`) ? t(`tool.${pending.tool}`) : t("thinking")}
                      </p>
                    ) : null}
                  </div>
                ) : null}
                <div ref={end} />
              </div>
            )}

            <div className="flex flex-col gap-2 p-3 pt-1">
              {view === "chat" && messages.length === 0 && !pending ? (
                <ul aria-label={t("suggestions")} className="flex flex-wrap gap-1.5">
                  {suggestions.map((s) => (
                    <li key={s}>
                      <button type="button" onClick={() => send(s)} className="min-h-9 cursor-pointer rounded-full bg-tile px-3 py-1.5 text-left text-[13px] font-medium leading-4 transition-[transform,background-color] hover:bg-pill active:scale-[0.97]">
                        {s}
                      </button>
                    </li>
                  ))}
                </ul>
              ) : null}
              <form className="flex gap-2" onSubmit={(e: FormEvent) => (e.preventDefault(), send(question))}>
                <input
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  onFocus={() => setView("chat")}
                  placeholder={t("placeholder")}
                  aria-label={t("question")}
                  maxLength={500} // MessageCreate: 3-500 characters
                  enterKeyHint="send"
                  className="field min-w-0 flex-1 rounded-full! px-4"
                />
                <button
                  type="submit"
                  disabled={(pending !== null && !pending.error) || question.trim().length < MIN_QUESTION}
                  aria-label={t("send")}
                  className="flex size-11 shrink-0 cursor-pointer items-center justify-center rounded-full bg-ink text-white transition-[transform,background-color,opacity] hover:bg-ink/85 active:scale-[0.94] disabled:cursor-not-allowed disabled:opacity-40"
                >
                  <ArrowUp size={20} strokeWidth={1.5} aria-hidden />
                </button>
              </form>
            </div>
          </div>
        ) : null}
      </dialog>
    </>
  );
}
