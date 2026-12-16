// Browser APIs jsdom lacks, set once for every test file (vitest.config.ts setupFiles)
import { cleanup, configure } from "@testing-library/react";
import { afterEach, vi } from "vitest";

// findBy / waitFor wait 5 s, not 1: in the full run with coverage the heavy screens (Settings > Profile) sometimes
// took longer than 1 s to answer, and a different test failed each time (2026-12-16)
configure({ asyncUtilTimeout: 5000 });

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.unstubAllGlobals();
  vi.useRealTimers();
  FakeEventSource.last = null;
});

// Every query answers "no match" (desktop, motion allowed) unless a test overrides window.matchMedia
Object.defineProperty(window, "matchMedia", {
  writable: true,
  value: (query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addEventListener: () => {},
    removeEventListener: () => {},
    addListener: () => {},
    removeListener: () => {},
    dispatchEvent: () => false,
  }),
});

class NoopObserver {
  observe() {}
  unobserve() {}
  disconnect() {}
  takeRecords() {
    return [];
  }
}
globalThis.ResizeObserver ??= NoopObserver as unknown as typeof ResizeObserver;
globalThis.IntersectionObserver ??= NoopObserver as unknown as typeof IntersectionObserver;
// jsdom lays nothing out, so offsetParent is always null; GSAP takes such an element for hidden and moves it to <html>
// for a moment to measure it, which drops the focus of an input inside (typing stopped halfway in some runs)
Object.defineProperty(HTMLElement.prototype, "offsetParent", {
  configurable: true,
  get(this: HTMLElement) {
    return this.parentElement;
  },
});
Element.prototype.scrollIntoView ??= () => {};
Element.prototype.scrollTo ??= () => {};
HTMLElement.prototype.setPointerCapture ??= () => {};
HTMLElement.prototype.releasePointerCapture ??= () => {};
HTMLElement.prototype.hasPointerCapture ??= () => false;
// <dialog> (sheets): jsdom has the element but not its modal methods
HTMLDialogElement.prototype.showModal ??= function (this: HTMLDialogElement) {
  this.open = true;
};
HTMLDialogElement.prototype.show ??= function (this: HTMLDialogElement) {
  this.open = true;
};
HTMLDialogElement.prototype.close ??= function (this: HTMLDialogElement) {
  if (!this.open) return;
  this.open = false;
  queueMicrotask(() => this.dispatchEvent(new Event("close"))); // like a browser: after the call, and only once
};

// The 3D room only draws WebGL (left out of coverage, checked with real-GPU screenshots): a placeholder in tests
vi.mock("@/components/canvas/KitchenCanvas", () => ({ KitchenCanvas: () => null }));

/** The live kitchen feed (KitchenSync): tests push events with FakeEventSource.last.emit(data). */
export class FakeEventSource {
  static last: FakeEventSource | null = null;
  static CLOSED = 2;
  readyState = 1;
  onmessage: ((e: MessageEvent) => void) | null = null;
  onerror: (() => void) | null = null;
  constructor(public url: string) {
    FakeEventSource.last = this;
  }
  emit(data: unknown) {
    this.onmessage?.(new MessageEvent("message", { data: JSON.stringify(data) }));
  }
  addEventListener(type: string, fn: (e: MessageEvent) => void) {
    if (type === "message") this.onmessage = fn;
  }
  removeEventListener() {}
  close() {}
}
globalThis.EventSource = FakeEventSource as unknown as typeof EventSource;

// jsdom has no canvas: getContext answers null (the app's 2D / WebGL code then draws nothing); fakeCanvas() in
// test/render.tsx swaps in recording stand-ins for one test
const noCanvas = (() => null) as never;
HTMLCanvasElement.prototype.getContext = noCanvas;
afterEach(() => void (HTMLCanvasElement.prototype.getContext = noCanvas));
HTMLCanvasElement.prototype.toDataURL = () => "data:image/png;base64,";
HTMLCanvasElement.prototype.toBlob = function (this: HTMLCanvasElement, done: BlobCallback) {
  done(new Blob([""], { type: "image/jpeg" }));
};

// The receipt waits for its web font before measuring
Object.defineProperty(document, "fonts", { value: { ready: Promise.resolve() }, configurable: true });

// The phone sheet reads its own translateY back with DOMMatrixReadOnly
globalThis.DOMMatrixReadOnly ??= class {
  m41 = 0;
  m42 = 0;
  f = 0;
  constructor(t?: string) {
    const n = t?.match(/-?[\d.]+/g)?.map(Number) ?? [];
    if (t?.startsWith("matrix(") && n.length === 6) [this.m41, this.m42] = [n[4], n[5]];
    this.f = this.m42;
  }
} as unknown as typeof DOMMatrixReadOnly;
