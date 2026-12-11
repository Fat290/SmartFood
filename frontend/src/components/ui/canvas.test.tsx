// Canvas-drawn pieces (the receipt, the scan particles, the glass refraction maps, the liquid backdrop) run against
// the recording stand-in contexts of fakeCanvas(); what they look like is checked in a real browser, not here
import { act, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import LiquidBackdrop, { paletteAt } from "@/components/canvas/LiquidBackdrop";
import { ScanParticles } from "@/components/ui/ScanParticles";
import { ShoppingReceipt } from "@/components/ui/ShoppingReceipt";
import { glassMoving, LiquidGlass } from "@/lib/LiquidGlass";
import { gsap } from "@/lib/motion";
import { fx } from "@/test/fixtures";
import { fakeCanvas, renderApp } from "@/test/render";

const finishTweens = () => gsap.globalTimeline.getChildren(true, true, true).forEach((t) => t.totalProgress(1));

describe("ShoppingReceipt", () => {
  it("draws the picked foods with the note, then saves or shares the picture", async () => {
    const drawn = fakeCanvas();
    const share = vi.fn(async () => {});
    Object.assign(navigator, { canShare: () => true, share });
    URL.createObjectURL = vi.fn(() => "blob:receipt");
    URL.revokeObjectURL = vi.fn();
    const download = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {}); // jsdom cannot navigate
    const user = userEvent.setup();
    renderApp(<ShoppingReceipt items={fx.shoppingItems as never} showWho />);
    await waitFor(() => expect(drawn).toContain("fillText"));
    await user.type(screen.getByLabelText("Note for whoever shops"), "Buy the ripe ones, not the green ones at the front of the shelf");
    await user.click(screen.getAllByRole("checkbox")[0]);
    expect(screen.getByRole("img").getAttribute("aria-label")).toContain(String(fx.shoppingItems.length - 1));
    await user.click(screen.getByRole("button", { name: "Save picture" }));
    expect(download).toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Share" }));
    expect(share).toHaveBeenCalled();
    share.mockRejectedValueOnce(new DOMException("no", "NotAllowedError"));
    await user.click(screen.getByRole("button", { name: "Share" }));
    await screen.findByRole("alert");
    for (const box of screen.getAllByRole("checkbox")) if ((box as HTMLInputElement).checked) await user.click(box);
    expect(screen.getByText("Pick at least one food")).toBeTruthy();
    delete (navigator as { canShare?: unknown }).canShare;
  });
});

describe("ScanParticles", () => {
  const photoRect = () =>
    vi.spyOn(HTMLCanvasElement.prototype, "getBoundingClientRect").mockReturnValue({ width: 80, height: 60 } as DOMRect);

  it("gathers grains on the found boxes and on the edges of the whole frame, then hands over", async () => {
    fakeCanvas();
    photoRect();
    HTMLImageElement.prototype.decode = async () => {};
    const onDone = vi.fn();
    const boxes = [{ x: 10, y: 10, w: 40, h: 40 }];
    const { rerender } = render(<ScanParticles src="/a.jpg" boxes={boxes} minDuration={0.1} onDone={onDone} />);
    await act(async () => {});
    gsap.ticker.tick();
    finishTweens();
    expect(onDone).toHaveBeenCalled();
    const before = onDone.mock.calls.length;
    rerender(<ScanParticles src="/b.jpg" boxes={[]} minDuration={0.1} onDone={onDone} />);
    await act(async () => {});
    finishTweens();
    expect(onDone.mock.calls.length).toBeGreaterThan(before);
  });

  it("hands over at once when the photo cannot be decoded or there is no canvas", async () => {
    const onDone = vi.fn();
    render(<ScanParticles src="/a.jpg" boxes={[]} onDone={onDone} />);
    expect(onDone).toHaveBeenCalledTimes(1); // no 2D context
    fakeCanvas();
    HTMLImageElement.prototype.decode = async () => Promise.reject(new Error("broken"));
    render(<ScanParticles src="/broken.jpg" boxes={[]} onDone={onDone} />);
    await waitFor(() => expect(onDone).toHaveBeenCalledTimes(2));
  });
});

describe("LiquidGlass", () => {
  it("gives each glass pane a refraction filter at its size, and only blurs the big ones while the room moves", async () => {
    fakeCanvas();
    vi.spyOn(navigator, "userAgent", "get").mockReturnValue("Mozilla/5.0 Chrome/140.0");
    vi.spyOn(HTMLElement.prototype, "offsetWidth", "get").mockReturnValue(200);
    vi.spyOn(HTMLElement.prototype, "offsetHeight", "get").mockReturnValue(80);
    let observed: ResizeObserverCallback = () => {};
    vi.stubGlobal(
      "ResizeObserver",
      class {
        constructor(cb: ResizeObserverCallback) {
          observed = cb;
        }
        observe(target: Element) {
          observed([{ target } as ResizeObserverEntry], this as never);
        }
        disconnect() {}
      },
    );
    const { container } = render(
      <>
        <div className="glass" data-testid="bar" />
        <div className="panel" data-testid="pane" />
        <LiquidGlass />
      </>,
    );
    await waitFor(() => expect(container.querySelectorAll("filter")).toHaveLength(2), { timeout: 2000 });
    const pane = screen.getByTestId("pane");
    expect(pane.style.backdropFilter).toContain("url(#glass-big-200x80");
    vi.useFakeTimers();
    glassMoving();
    glassMoving();
    glassMoving();
    expect(pane.style.backdropFilter).not.toContain("url(");
    vi.advanceTimersByTime(250);
    expect(pane.style.backdropFilter).toContain("url(");
    glassMoving(500);
    expect(pane.style.backdropFilter).not.toContain("url(");
    vi.advanceTimersByTime(600);
    vi.useRealTimers();
  });
});

describe("LiquidBackdrop", () => {
  it("mixes the band colours of a score", () => {
    expect(paletteAt(100)).toHaveLength(12);
    expect(paletteAt(-5)).toEqual(paletteAt(0));
    expect(paletteAt(50)).not.toEqual(paletteAt(90));
  });

  it("draws the shader, follows the score and hides without WebGL", () => {
    const { container, unmount } = render(<LiquidBackdrop score={0} />);
    expect(container.querySelector("canvas")!.style.display).toBe("none");
    unmount();
    const drawn = fakeCanvas();
    const raf = vi.spyOn(window, "requestAnimationFrame").mockReturnValue(1);
    const view = render(<LiquidBackdrop score={20} />);
    expect(drawn).toContain("drawArrays");
    view.rerender(<LiquidBackdrop score={90} />);
    expect(raf).toHaveBeenCalled();
    view.unmount();
    fireEvent(window, new Event("resize"));
  });
});
