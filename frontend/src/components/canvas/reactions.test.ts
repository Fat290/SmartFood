import { BoxGeometry, Group, Mesh, MeshBasicMaterial, PointLight, type Object3D } from "three";
import { afterEach, describe, expect, it, vi } from "vitest";
import { gsap } from "@/lib/motion";
import { prepare, reactorOf } from "@/components/canvas/reactions";

// Finish every running tween at once, firing its onUpdate / onComplete
const finish = () => gsap.globalTimeline.getChildren(true, true, true).forEach((t) => t.totalProgress(1));

const box = (name: string, y = 0) => {
  const m = new Mesh(new BoxGeometry(0.2, 0.2, 0.2), new MeshBasicMaterial());
  m.name = name;
  m.position.y = y;
  return m;
};

/** A small room with one prop per reaction kind, tagged like the .blend does. */
function room() {
  const scene = new Group();
  const tag = (o: Object3D, react: string, extra: Record<string, unknown> = {}) => (Object.assign(o.userData, { react, ...extra }), scene.add(o), o);
  const props = {
    oven: tag(box("Oven_Door"), "oven"),
    hood: tag(box("Hood"), "hood"),
    tap: tag(new Group().add(box("Tap_Nozzle", 1), box("Tap_Handle", 1)), "tap"),
    toaster: tag(new Group().add(box("Toaster_Lever"), Object.assign(box("Toast", 0.1), { userData: { drop: 0.05 } })), "toaster"),
    plant: tag(box("Plant"), "sway"),
    frame: tag(box("Frame"), "swing", { axis: "z", amp: 4 }),
    picture: tag(box("Picture"), "swing"),
    fan: tag(box("Fan"), "spin"),
    knob: tag(box("Knob"), "twist"),
    drawer: tag(box("Drawer"), "nudge", { out: [1, 0, 0] }),
    shelf: tag(box("Shelf"), "nudge"),
    clock: tag(new Group().add(box("Clock_Hour"), box("Clock_Minute")), "clock"),
    kettle: tag(box("Kettle"), "kettle"),
    mug: tag(box("Mug"), "bounce"),
  };
  props.clock.name = "Grp_Clock";
  scene.add(box("Sink_Basin", 0.8));
  return { scene, props };
}

describe("reactions", () => {
  afterEach(() => gsap.globalTimeline.clear());

  it("finds the tagged node above a tapped mesh", () => {
    const { props } = room();
    expect(reactorOf(props.tap.children[0])).toBe(props.tap);
    expect(reactorOf(new Group())).toBeNull();
    expect(reactorOf(null)).toBeNull();
  });

  it("plays every kind of reaction and returns each prop to rest", () => {
    vi.useFakeTimers({ toFake: ["setInterval", "clearInterval", "Date"] });
    vi.setSystemTime(new Date(2026, 11, 9, 3, 15));
    const { scene, props } = room();
    const draw = vi.fn();
    const r = prepare(scene, draw);
    const toast = props.toaster.children[1];
    expect(toast.position.y).toBeCloseTo(0.05); // lowered into the toaster at start-up
    const minute = props.clock.children[1];
    expect(minute.rotation.z).toBeCloseTo((-15 / 60) * Math.PI * 2); // the clock shows the time

    r.play(props.oven);
    finish();
    expect(props.oven.rotation.x).toBeCloseTo(1.2);
    r.play(props.oven);
    finish();
    expect(props.oven.rotation.x).toBeCloseTo(0);

    r.play(props.hood);
    finish();
    const lamp = scene.children.find((c) => c instanceof Group && c.children.some((x) => x instanceof PointLight))!.children.find((x) => x instanceof PointLight) as PointLight;
    expect(lamp.intensity).toBeCloseTo(0.9);

    r.play(props.tap); // on: the stream runs and the sink floods
    finish();
    finish();
    expect(props.tap.userData.on).toBe(true);
    r.play(props.tap); // off: it drains
    finish();
    expect(props.tap.userData.on).toBe(false);

    r.play(props.toaster); // down: the lever, then it pops up
    finish();
    expect(toast.userData.down).toBe(false);
    r.play(props.toaster);
    finish();
    expect(toast.userData.down).toBe(true);

    for (const p of [props.plant, props.frame, props.picture, props.fan, props.knob, props.drawer, props.shelf, props.clock, props.kettle, props.mug]) {
      r.play(p);
      finish();
    }
    expect(props.mug.scale.x).toBeCloseTo(1);
    expect(props.drawer.position.x).toBeCloseTo(0);
    expect(draw).toHaveBeenCalled();

    vi.advanceTimersByTime(30_000); // the clock ticks on
    r.dispose();
    expect(scene.children.some((c) => c.children.some((x) => x instanceof PointLight))).toBe(false);
  });

  it("skips one-shot reactions under reduced motion but keeps switches", () => {
    vi.spyOn(window, "matchMedia").mockReturnValue({ matches: true } as MediaQueryList);
    const { scene, props } = room();
    scene.remove(scene.getObjectByName("Sink_Basin")!);
    const r = prepare(scene, () => {});
    r.play(props.mug);
    expect(gsap.isTweening(props.mug.scale)).toBe(false);
    r.play(props.oven);
    finish();
    expect(props.oven.userData.on).toBe(true);
    r.play(props.tap); // no basin: the stream falls its own length
    finish();
    r.dispose();
  });
});
