import { AnimationMixer, Box3, LoopOnce, LoopRepeat, Vector3, type AnimationAction, type AnimationClip, type Object3D, type Ray } from "three";

// Everything that opens in the kitchen (2026-12-11). The rules are in the model itself: a moving node names its clips in
// its glTF extras (`open_clip`, `close_clip`, `loop_clip` while open, `needs_open` the part that must be open first), so
// a new door needs no code. A part is named after its clip: "Fridge_Top_Open" -> "Fridge_Top".

type Part = { openClip: string; closeClip: string; loopClip?: string; needs?: string; goal: boolean; open: boolean; moving: AnimationAction | null; loop: AnimationAction | null; doorway: Box3 };

const GUST = 8; // s: the loops of the room are 8 s long, or a half of that
const partName = (clip: string) => clip.replace(/_(Open|On)$/, "");
// What is tapped is not always what moves: the fridge's shelves, the ceramic hob, the sink under the tap
const STANDS_FOR: [RegExp, string][] = [
  [/^Fridge_/, "Fridge_Top"],
  [/^Hob_/, "Hob"],
  [/^Sink_/, "Tap"],
];

/** The part `object` is a piece of: the door itself, a handle, what lies in a drawer. */
function pieceOf(object: Object3D | null) {
  for (let o = object; o; o = o.parent) if (o.userData.open_clip) return partName(o.userData.open_clip as string);
  return null;
}

/** The part a tap on `object` moves, walking up from the tapped mesh, or none. */
export function partOf(object: Object3D | null): string | null {
  const own = pieceOf(object);
  if (own) return own;
  for (let o = object; o; o = o.parent) for (const [name, part] of STANDS_FOR) if (name.test(o.name)) return part;
  return null;
}

/** `still` (reduced motion): parts jump to their end and nothing loops. `onMove` is told a part starts or stops. */
export function kitchenParts(scene: Object3D, clips: AnimationClip[], still: () => boolean, onMove: () => void = () => {}) {
  const mixer = new AnimationMixer(scene);
  const parts: Record<string, Part> = {};
  const loops: string[] = []; // the room's own breath: leaves, lamps, steam
  scene.traverse(({ userData: u }) => {
    if (u.loop_clips) loops.push(...(u.loop_clips as string).split(","));
    if (!u.open_clip) return;
    parts[partName(u.open_clip)] ??= { openClip: u.open_clip, closeClip: u.close_clip, loopClip: u.loop_clip, needs: u.needs_open, goal: false, open: false, moving: null, loop: null, doorway: new Box3() };
  });
  const last: Record<string, AnimationAction> = {}; // the clip that holds each part where it stands
  const start = (key: string, clip: string, loop = false) => {
    const action = mixer.clipAction(clips.find((c) => c.name === clip)!);
    last[key]?.stop();
    last[key] = action;
    action.timeScale = 1; // it may have been turned round
    action.reset().setLoop(loop ? LoopRepeat : LoopOnce, Infinity);
    action.clampWhenFinished = true;
    return action.play();
  };

  /** Where the clip now playing leaves the part: the opening clip run backwards shuts it. */
  const opening = (p: Part, action: AnimationAction) => (action.getClip().name === p.openClip) === action.timeScale > 0;

  /** Start whatever may move now: a drawer waits for its door, a door for its drawers. A part that changes its mind on
   * the way turns round where it is (user 2026-12-12: having to wait for the end of every move was a nuisance). */
  const step = () => {
    for (const [name, p] of Object.entries(parts)) {
      if (p.moving) {
        if (opening(p, p.moving) !== p.goal) p.moving.timeScale = p.moving.timeScale > 0 ? -1.5 : 1; // back a little faster
        continue;
      }
      if (p.open === p.goal) continue;
      if (p.goal && p.needs && !(parts[p.needs].open && !parts[p.needs].moving)) continue;
      if (!p.goal && Object.values(parts).some((d) => d.needs === name && (d.open || d.moving))) continue;
      p.loop = null;
      p.moving = start(name, p.goal ? p.openClip : p.closeClip);
      onMove();
    }
  };
  mixer.addEventListener("finished", ({ action }) => {
    for (const [name, p] of Object.entries(parts)) {
      if (p.moving !== action) continue;
      p.moving = null;
      p.open = opening(p, action);
      if (p.open && p.loopClip && !still()) p.loop = start(name, p.loopClip, true);
      onMove();
    }
    step();
  });

  let breath = 0; // seconds of it left
  const want = (name: string, on: boolean) => {
    const p = parts[name];
    if (!p) return;
    p.goal = on;
    if (on && p.needs) want(p.needs, true);
    if (!on) for (const [k, d] of Object.entries(parts)) if (d.needs === name && d.goal) want(k, false);
    step();
  };
  // The file is saved with both fridge doors open, and the app may come back to a room it left open: shut everything
  for (const [name, p] of Object.entries(parts)) start(name, p.closeClip);
  mixer.update(60);
  scene.updateMatrixWorld(true);
  scene.traverse((o) => void (o.userData.open_clip && parts[partName(o.userData.open_clip)].doorway.expandByObject(o)));
  const hit = new Vector3();

  /** The part a tap moves. A door that swung away leaves its cupboard open to the pointer: a tap through the place it
   * shuts (`ray`, up to the thing hit at `far`) means the door (user 2026-12-12: the second tap did nothing). */
  const at = (object: Object3D, ray?: Ray, far = Infinity) => {
    const own = pieceOf(object);
    if (own || !ray) return own ?? partOf(object);
    const through = Object.entries(parts).find(([, p]) => (p.open || p.moving) && ray.intersectBox(p.doorway, hit) && hit.distanceTo(ray.origin) < far);
    return through?.[0] ?? partOf(object);
  };

  return {
    want,
    at,
    /** Open what is shut and shut what is open, also on the way; a tap that misses a food inside the open fridge does
     * not shut its door. */
    tap: (object: Object3D, ray?: Ray, far?: number) => {
      const name = at(object, ray, far);
      if (name) want(name, !parts[name]?.goal || (name.startsWith("Fridge_") && !pieceOf(object) && !parts[name].moving));
    },
    /** Open and at rest. */
    isOpen: (name: string) => !!parts[name]?.open && !parts[name].moving,
    /** Let the room breathe for one more gust, then come to rest where it began. */
    breathe: () => {
      if (still() || breath > GUST) return;
      if (breath <= 0) for (const c of loops) start(c, c, true);
      breath += GUST;
    },
    /** Advance by `delta` seconds. What is still moving: a part, only the room's breath or running water, or nothing. */
    update: (delta: number): "parts" | "air" | null => {
      const moving = Object.values(parts).some((p) => p.moving);
      if (!moving && !Object.values(parts).some((p) => p.loop) && breath <= 0) return null;
      const dt = still() ? 60 : Math.min(delta, 1 / 15); // "demand": the first frame carries the whole pause
      mixer.update(dt);
      if (breath > 0 && (breath -= dt) <= 0) for (const c of loops) last[c].stop();
      return moving ? "parts" : "air";
    },
  };
}
export type KitchenParts = ReturnType<typeof kitchenParts>;
