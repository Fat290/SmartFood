import { fireEvent, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { useSwipe } from "@/lib/useSwipe";

const turn = vi.fn();
const tap = vi.fn();
let canNext = true;

function Pager() {
  const swipe = useSwipe((dir) => dir < 0 || canNext, turn);
  return (
    <div ref={swipe} data-testid="pager">
      <button type="button" onClick={tap}>
        day
      </button>
    </div>
  );
}

const pager = () => {
  render(<Pager />);
  const el = screen.getByTestId("pager");
  Object.defineProperty(el, "offsetWidth", { value: 320 });
  return el;
};
// jsdom's pointer events drop pointerId, pointerType and isPrimary, so they are put on a mouse event by hand
const point = (el: HTMLElement, type: string, x: number, y: number, timeStamp: number, pointerType = "touch", pointerId = 1) => {
  const e = new MouseEvent(type, { bubbles: true, clientX: x, clientY: y });
  for (const [k, value] of Object.entries({ pointerId, pointerType, isPrimary: true, timeStamp })) Object.defineProperty(e, k, { value });
  el.dispatchEvent(e);
};
// A finger (or the mouse) from x 200 to x + dx, y + dy, in `ms`
const drag = (el: HTMLElement, dx: number, dy = 0, pointerType = "touch", ms = 400) => {
  point(el, "pointerdown", 200, 100, 1000, pointerType);
  point(el, "pointermove", 200 + dx / 2, 100 + dy / 2, 1000 + ms / 2, pointerType);
  point(el, "pointermove", 200 + dx, 100 + dy, 1000 + ms, pointerType);
  point(el, "pointerup", 200 + dx, 100 + dy, 1000 + ms, pointerType);
};

afterEach(() => {
  turn.mockReset();
  tap.mockReset();
  canNext = true;
  vi.useRealTimers();
});

describe("useSwipe", () => {
  it("turns a page past a quarter of the width, and the tap that ends the swipe opens nothing", () => {
    const el = pager();
    expect(el.style.touchAction).toBe("pan-y pinch-zoom");
    drag(el, -120);
    expect(turn).toHaveBeenCalledWith(1);
    fireEvent.click(screen.getByText("day"));
    expect(tap).not.toHaveBeenCalled();
    drag(el, 120);
    expect(turn).toHaveBeenLastCalledWith(-1);
  });

  it("springs back when short, upright, by mouse or where the arrow is off; a flick is enough", () => {
    const el = pager();
    drag(el, -50); // short and slow
    drag(el, -20, -150); // the page's scroll
    drag(el, -200, 0, "mouse"); // the mouse keeps the arrows
    canNext = false;
    drag(el, -200); // no next page
    expect(turn).not.toHaveBeenCalled();
    canNext = true;
    drag(el, -50, 0, "touch", 60); // short but fast
    expect(turn).toHaveBeenCalledWith(1);
    point(el, "pointerdown", 0, 0, 0, "pen", 2);
    point(el, "pointermove", 100, 0, 9, "pen", 2);
    point(el, "pointercancel", 100, 0, 9, "pen", 2);
    expect(turn).toHaveBeenCalledTimes(1);
  });

  it("turns on a two-finger sideways trackpad scroll, once per gesture", () => {
    vi.useFakeTimers();
    const el = pager();
    const wheel = (deltaX: number, deltaY = 0) => fireEvent.wheel(el, { deltaX, deltaY, cancelable: true });
    expect(wheel(0, 40)).toBe(true); // upright: the page scrolls as usual
    expect(wheel(30)).toBe(false); // sideways: taken
    vi.advanceTimersByTime(200); // stopped short: springs back
    expect(turn).not.toHaveBeenCalled();
    for (let i = 0; i < 6; i++) wheel(30);
    expect(turn).toHaveBeenCalledWith(1);
    for (let i = 0; i < 6; i++) wheel(30); // its momentum
    expect(turn).toHaveBeenCalledTimes(1);
    vi.advanceTimersByTime(300);
    for (let i = 0; i < 6; i++) wheel(-30);
    expect(turn).toHaveBeenLastCalledWith(-1);
  });
});
