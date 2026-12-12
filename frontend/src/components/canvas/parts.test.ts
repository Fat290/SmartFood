import { existsSync, readFileSync } from "node:fs";
import { AnimationClip, BoxGeometry, Group, Mesh, NumberKeyframeTrack, Object3D, Ray, Vector3 } from "three";
import { describe, expect, it, vi } from "vitest";
import { kitchenParts, partOf } from "@/components/canvas/parts";

/** A fridge with a drawer behind its door, a tap that runs and a leaf in the wind, tagged like the model. */
function room(still = false) {
  const scene = new Group();
  const clips: AnimationClip[] = [];
  const clip = (name: string, node: string, from: number, to: number, seconds = 1) => clips.push(new AnimationClip(name, seconds, [new NumberKeyframeTrack(`${node}.position[x]`, [0, seconds], [from, to])]));
  const node = (name: string, extras: Record<string, string> = {}) => {
    const o = new Object3D();
    o.name = name;
    o.userData = extras;
    scene.add(o);
    return o;
  };
  const opens = (part: string, verbs = ["Open", "Close"], extras = {}) => ({ open_clip: `${part}_${verbs[0]}`, close_clip: `${part}_${verbs[1]}`, ...extras });
  const door = node("Fridge_Door_Top", opens("Fridge_Top"));
  door.position.x = 1; // saved open
  const drawer = node("Crisper_L", opens("Crisper_L", undefined, { needs_open: "Fridge_Top" }));
  const lever = node("Tap_Lever", opens("Tap", ["On", "Off"], { loop_clip: "Tap_Run" }));
  const leaf = node("Leaf");
  node("Floor", { loop_clips: "Room_Idle" });
  for (const [part, name, on, off] of [["Fridge_Top", "Fridge_Door_Top", "Open", "Close"], ["Crisper_L", "Crisper_L", "Open", "Close"], ["Tap", "Tap_Lever", "On", "Off"]]) {
    clip(`${part}_${on}`, name, 0, 1);
    clip(`${part}_${off}`, name, 1, 0);
  }
  clip("Tap_Run", "Tap_Lever", 1, 2);
  clip("Room_Idle", "Leaf", 0, 8, 8);
  const onMove = vi.fn();
  const parts = kitchenParts(scene, clips, () => still, onMove);
  /** Frames of 50 ms for a while; what moved last. */
  const run = (seconds: number) => {
    let moving: ReturnType<typeof parts.update> = null;
    for (let t = 0; t < seconds; t += 0.05) moving = parts.update(0.05);
    return moving;
  };
  return { scene, parts, run, onMove, door, drawer, lever, leaf };
}

describe("kitchenParts", () => {
  it("starts with everything shut and nothing to draw", () => {
    const { parts, door } = room();
    expect(door.position.x).toBe(0);
    expect([parts.isOpen("Fridge_Top"), parts.update(0.05)]).toEqual([false, null]);
  });

  it("opens the door before its drawer and shuts the drawer before the door", () => {
    const { parts, run, door, drawer, onMove } = room();
    parts.want("Crisper_L", true);
    expect(run(0.5)).toBe("parts");
    expect([door.position.x > 0.3, drawer.position.x]).toEqual([true, 0]);
    run(2);
    expect([parts.isOpen("Fridge_Top"), parts.isOpen("Crisper_L"), drawer.position.x]).toEqual([true, true, 1]);
    parts.want("Fridge_Top", false);
    run(0.5);
    expect([door.position.x, drawer.position.x < 0.7]).toEqual([1, true]);
    run(2);
    expect([door.position.x, drawer.position.x, parts.update(0.05)]).toEqual([0, 0, null]);
    expect(onMove).toHaveBeenCalled();
  });

  it("turns round on the way when tapped again, without a jump, and still ends where it should", () => {
    const { parts, run, door } = room();
    parts.tap(door); // opens
    run(0.5);
    const half = door.position.x;
    parts.tap(door);
    run(0.1);
    expect([door.position.x < half, door.position.x > half - 0.3]).toEqual([true, true]);
    parts.tap(door); // and once more
    const back = door.position.x;
    run(0.1);
    expect([door.position.x > back, door.position.x < back + 0.3]).toEqual([true, true]);
    run(2);
    expect([door.position.x, parts.isOpen("Fridge_Top")]).toEqual([1, true]);
    parts.tap(door); // shuts
    run(0.5);
    parts.tap(door);
    run(2);
    expect([door.position.x, parts.isOpen("Fridge_Top")]).toEqual([1, true]);
    parts.tap(door);
    run(0.3);
    parts.tap(door);
    run(0.1);
    parts.tap(door);
    run(2);
    expect([door.position.x, parts.isOpen("Fridge_Top"), parts.update(0.05)]).toEqual([0, false, null]);
  });

  it("calls a closing door back for the drawer that is tapped, and never shuts it on an open one", () => {
    const { parts, run, door, drawer } = room();
    parts.want("Crisper_L", true);
    run(3);
    parts.tap(door); // the drawer goes in first
    run(0.5);
    parts.tap(drawer);
    expect(door.position.x).toBe(1);
    run(2);
    expect([door.position.x, drawer.position.x]).toEqual([1, 1]);
    parts.tap(door);
    run(1.5); // the door is on its way
    expect(door.position.x).toBeLessThan(1);
    parts.tap(drawer);
    run(0.1);
    expect([door.position.x < 1, drawer.position.x]).toEqual([true, 0]);
    run(3);
    expect([door.position.x, drawer.position.x]).toEqual([1, 1]);
  });

  it("shuts a cupboard on a tap where its door was, not on one beside it, and never the fridge at rest", () => {
    const behind = Object.assign(new Object3D(), { name: "Cabinets_White" });
    for (const [part, shuts] of [["Cupboard", true], ["Fridge_Top", false]] as const) {
      const cupboard = new Group();
      const leaf = new Mesh(new BoxGeometry(0.5, 1, 0.02));
      leaf.name = "Leaf_Door";
      leaf.userData = { open_clip: `${part}_Open`, close_clip: `${part}_Close` };
      cupboard.add(leaf);
      const clip = (name: string, from: number, to: number) => new AnimationClip(`${part}_${name}`, 1, [new NumberKeyframeTrack("Leaf_Door.position[x]", [0, 1], [from, to])]);
      const parts = kitchenParts(cupboard, [clip("Open", 0, 3), clip("Close", 3, 0)], () => false);
      const ray = (x: number) => new Ray(new Vector3(x, 0, 2), new Vector3(0, 0, -1));
      const run = () => Array.from({ length: 30 }, () => parts.update(0.05));
      expect(parts.at(behind, ray(0), 3)).toBeNull(); // shut: the pointer meets the door itself
      parts.tap(leaf);
      parts.update(0.3);
      expect([parts.at(behind, ray(0), 3), parts.at(behind, ray(1), 3), parts.at(behind, ray(0), 1)]).toEqual([part, null, null]);
      run();
      parts.tap(behind, ray(0), 3);
      run();
      expect(parts.isOpen(part), part).toBe(!shuts);
      parts.want(part, true);
      run();
      parts.want(part, false);
      parts.update(0.05);
      parts.tap(behind, ray(0), 3); // on the way both turn round
      run();
      expect(parts.isOpen(part), part).toBe(true);
    }
  });

  it("knows nothing of a part that is not in the model", () => {
    const { parts } = room();
    parts.want("Nothing", true); // not in the model
    expect(parts.update(0.05)).toBeNull();
  });

  it("lets the tap run until it is shut", () => {
    const { parts, run, lever } = room();
    parts.tap(lever);
    expect(run(1.5)).toBe("air");
    expect(lever.position.x).toBeGreaterThan(1);
    parts.tap(lever);
    expect(run(2)).toBeNull();
    expect(lever.position.x).toBe(0);
  });

  it("does not shut the fridge on a tap beside the food, only on its door", () => {
    const { parts, run, door } = room();
    const shelf = new Object3D();
    shelf.name = "Fridge_Liner";
    parts.tap(shelf);
    run(1.5);
    parts.tap(shelf);
    run(1.5);
    expect(parts.isOpen("Fridge_Top")).toBe(true);
    parts.tap(door);
    run(1.5);
    expect(parts.isOpen("Fridge_Top")).toBe(false);
    parts.tap(new Object3D());
    expect(parts.update(0.05)).toBeNull();
  });

  it("breathes for one gust, at most two, and comes to rest where it began", () => {
    const { parts, run, leaf } = room();
    parts.breathe();
    expect(run(4)).toBe("air");
    expect(leaf.position.x).toBeGreaterThan(3);
    parts.breathe();
    parts.breathe();
    expect(run(11.5)).toBe("air");
    expect(run(1)).toBeNull();
    expect(leaf.position.x).toBe(0);
  });

  it("jumps to the end and stays still under reduced motion", () => {
    const { parts, lever, leaf } = room(true);
    parts.breathe();
    parts.want("Tap", true);
    parts.update(0.016);
    expect([lever.position.x, leaf.position.x, parts.update(0.016)]).toEqual([1, 0, null]);
  });
});

describe("partOf", () => {
  it("finds the part above a tapped mesh, or what it stands for", () => {
    const { door } = room();
    const handle = new Object3D();
    door.add(handle);
    const named = (name: string) => Object.assign(new Object3D(), { name });
    expect([partOf(handle), partOf(named("Hob_Oven_Glass")), partOf(named("Sink_Porcelain")), partOf(named("Fridge_Glass")), partOf(named("Walls")), partOf(null)]).toEqual([
      "Fridge_Top", "Hob", "Tap", "Fridge_Top", null, null,
    ]);
  });

  it("matches the model: every part the scene asks for, and every clip it names", () => {
    const file = readFileSync("public/models/kitchen_walkthrough.glb");
    const { nodes, animations } = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString()) as { nodes: { name: string; extras?: Record<string, string> }[]; animations: { name: string }[] };
    const clips = animations.map((a) => a.name);
    const parts = new Set<string>();
    for (const { extras: u } of nodes) {
      if (!u?.open_clip) continue;
      parts.add(u.open_clip.replace(/_(Open|On)$/, ""));
      expect(clips).toEqual(expect.arrayContaining([u.open_clip, u.close_clip, ...(u.loop_clip ? [u.loop_clip] : [])]));
    }
    expect([...parts]).toEqual(expect.arrayContaining(["Fridge_Top", "Fridge_Bottom", "Freezer_Basket_Top", "Hob", "Pantry", "Tap", "Oven"]));
    // what food stands on must move with it, and the stand-in food of the .blend must not be there
    const names = nodes.map((n) => n.name);
    expect(names).toEqual(expect.arrayContaining(["Crisper_L", "Crisper_R", "Fridge_Door_Top", "Freezer_Basket_Top", "Freezer_Basket_Bottom", "Fridge_Light", "Garden_View", "Floor"]));
    expect(names.filter((n) => n.endsWith("_Food"))).toEqual([]);
  });

  it("brings its baked light: a material is lit by the map on all its meshes or on none", () => {
    const file = readFileSync("public/models/kitchen_walkthrough.glb");
    const { meshes, materials } = JSON.parse(file.subarray(20, 20 + file.readUInt32LE(12)).toString()) as { meshes: { primitives: { material: number; attributes: Record<string, number> }[] }[]; materials: { name: string }[] };
    const uses = new Map<number, Set<boolean>>();
    for (const p of meshes.flatMap((m) => m.primitives)) uses.set(p.material, (uses.get(p.material) ?? new Set()).add("TEXCOORD_1" in p.attributes));
    for (const [material, baked] of uses) expect([...baked], materials[material].name).toHaveLength(1);
    const litNames = [...uses].filter(([, baked]) => baked.has(true)).map(([m]) => materials[m].name);
    expect(litNames).toEqual(expect.arrayContaining(["M_Wall", "M_Floor", "M_Cabinet_White", "M_Oak", "M_Props", "M_Leaves", "M_Fridge_Sage"]));
    for (const name of ["light", "light_2k", "light_night", "light_night_2k", "env", "env_night"]) expect(existsSync(`public/models/kitchen_${name}.jpg`), name).toBe(true);
  });
});
