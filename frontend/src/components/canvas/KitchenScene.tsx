"use client";

import { Canvas, useFrame, useThree, type ThreeEvent } from "@react-three/fiber";
import { PerspectiveCamera, useGLTF, useTexture } from "@react-three/drei";
import { Bloom, BrightnessContrast, EffectComposer, HueSaturation, Outline, ToneMapping, Vignette } from "@react-three/postprocessing";
import { Effect, ToneMappingMode } from "postprocessing";
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import {
  Color,
  EquirectangularReflectionMapping,
  MathUtils,
  PCFShadowMap,
  Raycaster,
  ShaderChunk,
  SRGBColorSpace,
  TextureLoader,
  Vector3,
  type Light,
  type Mesh,
  type MeshStandardMaterial,
  type Object3D,
  type PerspectiveCamera as PerspectiveCameraImpl,
  type PointLight,
  type Texture,
} from "three";
import { glassMoving } from "@/lib/LiquidGlass";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";
import { useDark } from "@/lib/theme";
import { useIsMobile, useIsShort, useIsSmall } from "@/lib/useIsMobile";
import { ANGLES, panelWidth, useSceneStore, viewOf, type Hotspot, type View } from "@/store/useSceneStore";
import { DRACO, FridgeFoods } from "./FridgeFoods";
import { kitchenParts, partOf } from "./parts";

type Vec3 = [number, number, number];

// The closed kitchen (2026-12-11): built by d:\3d\scripts\build_kitchen_enclosed.py, exported to glTF (Draco) with 35
// clips; parts.ts plays them. Blender is Z up, the GLB Y up: a Blender point (x, y, z) is (x, z, -y) here
const MODEL_URL = "/models/kitchen_walkthrough.glb";
// Its light is baked in Cycles (bake_kitchen_light.py), one map by day and one by night: live lamps alone left the room
// flat and glaring (user 2026-12-11). Stored / 3 as JPG; phones take the 2048 px version, a quarter of the GPU memory.
// The panorama is what metal, enamel and glaze mirror: the same room, rendered from its middle, stored / 4
const lightFiles = (night: boolean, phone: boolean) => {
  const n = night ? "_night" : "";
  return [`/models/kitchen_light${n}${phone ? "_2k" : ""}.jpg`, `/models/kitchen_env${n}.jpg`];
};
const LIGHTMAP_INTENSITY = 3 * Math.PI; // undoes the / 3 and three's / PI
const ENV_INTENSITY = 4; // undoes the / 4
const GLOSS_ENV = 0.45, MATT_ENV = 0.3, GLASS_ENV = 0.2; // how much of the panorama each kind mirrors; metal all of it
const FOOD_ENV = 0.75; // the food is not baked: the panorama lights it, and the lamp of the open fridge
const FRIDGE_LAMP = 2; // times its strength in the model
// What glows by itself, [day, night] of its strength in the model
const GLOW: Record<string, readonly [number, number]> = { M_Glow: [0.5, 1], M_Milk_Glass: [0.08, 1], M_Garden: [1, 1] };
const GARDEN_NIGHT = new Color("#0b1430");

// A baked material takes its matt light from the map alone (no lamp's fill, no environment on top: that is what washes
// colours out) and mixes the day's map with the night's
const NIGHT = { nightMap: { value: null as Texture | null }, nightMix: { value: 0 } };
const BAKED_LIGHT = ShaderChunk.lights_fragment_maps
  .replace("iblIrradiance += getIBLIrradiance( geometryNormal );", "")
  .replace("texture2D( lightMap, vLightMapUv )", "mix( texture2D( lightMap, vLightMapUv ), texture2D( nightMap, vLightMapUv ), nightMix )")
  .replace("irradiance += lightMapIrradiance", "irradiance = lightMapIrradiance");
// With MSAA an edge pixel is shaded at its centre, which can lie outside the triangle: its texture coordinate is then
// extrapolated into the neighbouring island of the atlas, and silhouettes showed white specks (user 2026-12-08).
// `centroid` keeps the sample inside the triangle
const centroid = (chunk: string) =>
  chunk.replace("varying vec2 vLightMapUv", "centroid varying vec2 vLightMapUv").replace("varying vec2 vMapUv", "centroid varying vec2 vMapUv");
const UV_VERTEX = centroid(ShaderChunk.uv_pars_vertex), UV_FRAGMENT = centroid(ShaderChunk.uv_pars_fragment);
const baked = (shader: { vertexShader: string; fragmentShader: string; uniforms: Record<string, { value: unknown }> }) => {
  Object.assign(shader.uniforms, NIGHT);
  shader.vertexShader = shader.vertexShader.replace("#include <uv_pars_vertex>", UV_VERTEX);
  shader.fragmentShader = shader.fragmentShader
    .replace("#include <uv_pars_fragment>", `${UV_FRAGMENT}
uniform sampler2D nightMap;
uniform float nightMix;`)
    .replace("#include <lights_fragment_maps>", BAKED_LIGHT);
};

// Camera stations
const VIEWS: Record<View, { pos: Vec3; target: Vec3 }> = {
  front: { pos: [-1.9, 1.9, 2.15], target: [0.35, 0.95, -1.2] },
  iso: { pos: [2.3, 1.9, 2.1], target: [-0.4, 0.95, -1.2] },
  top: { pos: [0.1, 2.7, 2.0], target: [0.1, 0.6, -0.6] },
  fridge: { pos: [1.5, 1.5, -0.35], target: [1.72, 1.2, -2] },
  freezer: { pos: [1.5, 1.75, -0.75], target: [1.66, 0.55, -1.75] }, // from above, into the basket
  pantry: { pos: [0.95, 1.5, -0.2], target: [0.9, 1.3, -2] },
  cooking: { pos: [-0.15, 1.5, -0.75], target: [-0.15, 1.0, -2.1] },
  calendar: { pos: [1.5, 1.6, -0.75], target: [2.69, 1.55, -1.1] }, // on the right wall, beside the window
  meals: { pos: [-0.9, 1.5, 1.45], target: [0.35, 0.9, 0] }, // the island
};
const isAngle = (view: View) => view in ANGLES;

// Where the camera starts before the intro flight: higher and swung to the right of the Home view
const INTRO_POS: Vec3 = [-1.0, 2.4, 2.2];

// Lens: the .blend camera's 18 mm on a 36 mm sensor, 90° across a landscape screen; a portrait phone keeps the
// 16 mm of its renders over the height
const HFOV = 90;
const PHONE_VFOV = MathUtils.radToDeg(2 * Math.atan(18 / 16));

const OPENS: [RegExp, Hotspot | "meals"][] = [
  [/^(Fridge|Crisper|Freezer)_/, "fridge"],
  [/^Pantry_/, "pantry"],
  [/^(Decor_)?Calendar_/, "calendar"],
  [/^(Hob|Hood|Oven|Kettle)_/, "cooking"],
  [/^(Island|Stool)_/, "meals"],
];
/** The tab a tap on `object` opens, walking up from the tapped mesh. */
function tabOf(object: Object3D | null) {
  for (let o = object; o; o = o.parent) for (const [name, opens] of OPENS) if (name.test(o.name)) return opens;
  return null;
}
function foodOf(object: Object3D | null) {
  for (let o = object; o; o = o.parent) if (o.userData.food) return o.userData.food as string;
  return null;
}

type Action = { kind: "open"; opens: Hotspot | "meals" } | { kind: "part"; name: string } | { kind: "food"; id: string };

/** What a tap on `object` does now (user decision 2026-12-07): the fridge, stove, island, calendar and pantry open their
 * tab; once there, or walking around in explore mode, their doors and drawers (`name`) move and a food shows its details. */
function actionOf(object: Object3D | null, name: string | null): Action | null {
  const state = useSceneStore.getState();
  const opens = tabOf(object);
  const here = !opens || state.explore || (opens === "meals" ? state.tab === "meals" : viewOf(state).replace("freezer", "fridge") === opens);
  const id = foodOf(object);
  if (id && here && !state.explore) return { kind: "food", id };
  if (name && here) return { kind: "part", name };
  if (opens && (!here || state.explore)) return { kind: "open", opens };
  return null;
}

const aim = new Vector3(); // where the camera looks; reused, tweened with the camera

// The HUD covers part of the screen, so the room is framed in what is left (a lens shift, like the renders): left of
// the desktop panel (half its width plus margins), above the phone sheet. In px; x moves the room left, y up
// Exploring, the HUD is gone: no shift
const shiftX = (mobile: boolean, short: boolean, width: number) => {
  const s = useSceneStore.getState();
  return mobile || s.explore ? 0 : (panelWidth(s.tab, short, width, s.cookView) + (short ? 24 : 48)) / 2;
};
const shiftY = (mobile: boolean, height: number) => {
  const s = useSceneStore.getState();
  // By tab, not by the sheet's snap (user 2026-12-08): the room stands still while the sheet is pulled, so a phone
  // draws no 3D frame under a moving sheet. Home leaves the room in view; the other tabs open their sheet halfway
  return !mobile || s.explore ? 0 : s.tab === "overview" ? 100 : height * 0.26;
};

// Explore mode (2026-12-05): walking stays inside the room (walls: x -2.7..2.7, z -2.4..2.4), at eye height after a
// floor click, and stops short of anything in the way (the island, the counters)
const ROOM = { x: [-2.1, 2.1], z: [-1.8, 1.8] } as const; // the CLEARANCE inside the walls
const EYE = 1.55;
const CLEARANCE = 0.6; // m kept from a wall or an object (0.35 ended with the worktop filling the screen)
const isFloor = (object: Object3D | null) => {
  for (let o = object; o; o = o.parent) if (o.name === "Floor") return true;
  return false;
};
const heading = new Vector3(); // reused by the explore handlers
const goal = new Vector3(); // where a walk is heading
const probe = new Raycaster();
const from = new Vector3();
const flat = new Vector3();
/** Set by CameraRig: a floor click in explore mode walks the camera there. */
const walker: { to: (point: Vector3) => void } = { to: () => {} };

function CameraRig() {
  const camera = useThree((s) => s.camera);
  const invalidate = useThree((s) => s.invalidate);
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const mobile = useIsMobile();
  const short = useIsShort();
  const shift = useRef({ x: 0, y: 0 });

  useFrame(() => glassMoving()); // a drawn frame changes what the big glass pane bends: it only blurs meanwhile

  // Field of view and lens shift follow the screen and the HUD; damped per frame so a panel that widens slides the
  // room along with it. frameloop "demand": asks for the next frame until it has settled
  useFrame((state, delta) => {
    const lens = state.camera as PerspectiveCameraImpl;
    const { width, height } = state.size;
    const aspect = width / height;
    const fov = aspect >= 1 ? MathUtils.radToDeg(2 * Math.atan(Math.tan(MathUtils.degToRad(HFOV / 2)) / aspect)) : PHONE_VFOV;
    const x = shiftX(mobile, short, width);
    const y = shiftY(mobile, height);
    const s = shift.current;
    const settled = Math.abs(s.x - x) < 0.5 && Math.abs(s.y - y) < 0.5 && Math.abs(lens.fov - fov) < 1e-3 && lens.view?.fullWidth === width && lens.view?.fullHeight === height;
    if (settled) return;
    // "demand": the first frame after a rest carries the whole pause as its delta, so the room jumped to its new
    // framing in one frame while the sheet was still sliding (user 2026-12-08). One frame moves at most 1/30 s
    const step = Math.min(delta, 1 / 30);
    s.x = MathUtils.damp(s.x, x, 6, step);
    s.y = MathUtils.damp(s.y, y, 6, step);
    lens.fov = fov;
    lens.setViewOffset(width, height, s.x, s.y, width, height); // also updates the projection matrix
    state.invalidate();
  });

  useGSAP(
    (_, contextSafe) => {
      // View changes arrive after this function has returned, so their tweens join the context through contextSafe
      const flyTo = contextSafe!((view: View, duration = motionDuration(1.0), ease = "power2.inOut") => {
        const [x, y, z] = VIEWS[view].pos;
        const [tx, ty, tz] = VIEWS[view].target;
        const tween = { duration, ease, overwrite: "auto" } as const;
        gsap.to(camera.position, { x, y, z, ...tween });
        gsap.to(aim, {
          x: tx,
          y: ty,
          z: tz,
          ...tween,
          onUpdate: () => {
            camera.lookAt(aim);
            invalidate(); // frameloop="demand": a frame per step of the flight (both tweens share its timing)
          },
        });
      });

      // Intro: start high and to the side, then settle into the Home angle while the HUD builds up
      let at = viewOf(useSceneStore.getState());
      let alive = true;
      camera.position.set(...INTRO_POS);
      aim.set(...VIEWS[at].target);
      camera.lookAt(aim);
      invalidate();
      // Compile every shader before the flight: started cold, its first frames stalled on shader compilation
      // (~1 s worst frame measured 2026-11-21) and the camera seemed to jump
      gl.compileAsync(scene, camera)
        .catch(() => undefined)
        .then(() => alive && flyTo(at, motionDuration(2.2), "power3.out"));
      const off = useSceneStore.subscribe((next, prev) => {
        if (next.sheet !== prev.sheet && next.tab === prev.tab && next.explore === prev.explore) return; // only the phone sheet moved: nothing in the room follows it
        invalidate(); // a new tab may move the lens shift (useFrame above)
        if (next.tab === "scanner") return; // Scan is a button: the camera stays where it is
        const to = viewOf(next);
        // Leaving explore mode, or "Reset view" in it, flies back to the station even when the view is the same
        const back = (prev.explore && !next.explore) || next.recentered !== prev.recentered;
        if (to === at && !back) return;
        flyTo(to, motionDuration(isAngle(to) && isAngle(at) ? 0.9 : 1.1));
        at = to;
      });
      return () => {
        alive = false;
        off();
      };
    },
    // revertOnUpdate: the camera is swapped once (makeDefault below); drop the subscription bound to the old one
    { dependencies: [camera, invalidate, gl, scene], revertOnUpdate: true },
  );

  return <PerspectiveCamera makeDefault fov={60} near={0.05} far={30} position={INTRO_POS} />;
}

/** Explore mode: drag to look around (the room follows the pointer), scroll or pinch to walk along the view, a floor
 * click walks there (KitchenModel calls walker.to). Listens on the canvas only while exploring. */
function ExploreControls() {
  const camera = useThree((s) => s.camera);
  const gl = useThree((s) => s.gl);
  const invalidate = useThree((s) => s.invalidate);
  const { scene } = useGLTF(MODEL_URL, DRACO);
  const explore = useSceneStore((s) => s.explore);

  useEffect(() => {
    if (!explore) return;
    const el = gl.domElement;
    const pos = camera.position;
    const lookAlong = (yaw: number, pitch: number) => {
      heading.set(-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch));
      aim.copy(pos).addScaledVector(heading, 2);
      camera.lookAt(aim);
      invalidate();
    };
    const turn = (dx: number, dy: number) => {
      camera.getWorldDirection(heading);
      const yaw = Math.atan2(-heading.x, -heading.z) + dx * 0.003;
      const pitch = MathUtils.clamp(Math.asin(heading.y) + dy * 0.003, -1.2, 1.2);
      lookAlong(yaw, pitch);
    };
    // Glide to goal; the view keeps its direction (moving the camera does not turn it), aim follows for later flights
    let walk: gsap.core.Tween | null = null;
    const glide = (duration: number) =>
      (walk = gsap.to(pos, {
        x: goal.x,
        y: goal.y,
        z: goal.z,
        duration: motionDuration(duration),
        ease: "power2.out",
        overwrite: "auto",
        onUpdate: () => {
          camera.getWorldDirection(heading);
          aim.copy(pos).addScaledVector(heading, 2);
          invalidate();
        },
      }));
    const inRoom = (v: Vector3) =>
      v.set(MathUtils.clamp(v.x, ROOM.x[0], ROOM.x[1]), MathUtils.clamp(v.y, 1.0, 2.5), MathUtils.clamp(v.z, ROOM.z[0], ROOM.z[1]));
    // How far one can go from `start` along the floor direction `dir` before getting too close to something: a ray at
    // knee height (worktops, the island) and one at the eye
    const room = (start: Vector3, dir: Vector3, want: number) => {
      let free = want;
      for (const h of [0.5, Math.max(start.y, 1.0)]) {
        probe.set(from.set(start.x, h, start.z), dir);
        probe.far = want + CLEARANCE;
        const hit = probe.intersectObject(scene, true)[0];
        if (hit) free = Math.min(free, Math.max(hit.distance - CLEARANCE, 0));
      }
      return free;
    };
    const step = (metres: number) => {
      camera.getWorldDirection(heading);
      flat.set(heading.x, 0, heading.z);
      if (flat.lengthSq() < 1e-4) return; // looking straight down or up
      flat.normalize().multiplyScalar(Math.sign(metres));
      // From where the last step was going, so quick scrolls add up
      const start = walk?.isActive() ? goal : goal.copy(pos);
      inRoom(goal.copy(start).addScaledVector(flat, room(start, flat, Math.abs(metres))));
      glide(0.35);
    };
    walker.to = (point) => {
      gsap.killTweensOf(aim); // a flight still turning the view would fight the walk
      flat.set(point.x - pos.x, 0, point.z - pos.z);
      const want = flat.length();
      if (want < 1e-3) return;
      flat.normalize();
      goal.copy(pos);
      inRoom(goal.addScaledVector(flat, room(pos, flat, want)).setY(EYE));
      glide(0.9);
    };

    // Start inside the walking box: the Front angle stands 3 cm from the front wall (inside the near plane, so turning
    // round showed the void past it) and Top 5 cm under the ceiling
    if (!inRoom(goal.copy(pos)).equals(pos)) glide(0.6);

    const points = new Map<number, { x: number; y: number }>();
    let pinch = 0;
    const spread = () => {
      const [a, b] = [...points.values()];
      return Math.hypot(a.x - b.x, a.y - b.y);
    };
    const down = (e: PointerEvent) => {
      if (e.pointerType === "mouse" && e.button !== 0) return;
      points.set(e.pointerId, { x: e.clientX, y: e.clientY });
      gsap.killTweensOf(aim); // grab the view from a flight in progress
      if (points.size === 2) pinch = spread();
    };
    const move = (e: PointerEvent) => {
      const p = points.get(e.pointerId);
      if (!p) return;
      const dx = e.clientX - p.x;
      const dy = e.clientY - p.y;
      p.x = e.clientX;
      p.y = e.clientY;
      if (points.size === 1) turn(dx, dy);
      else if (points.size === 2) {
        const d = spread();
        step((d - pinch) * 0.01);
        pinch = d;
      }
    };
    const up = (e: PointerEvent) => {
      points.delete(e.pointerId);
      pinch = points.size === 2 ? spread() : 0;
    };
    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      step(MathUtils.clamp(-e.deltaY * 0.002, -0.5, 0.5));
    };
    el.style.setProperty("touch-action", "none"); // the browser would scroll or zoom the page
    el.addEventListener("pointerdown", down);
    window.addEventListener("pointermove", move); // window: a drag that leaves the canvas keeps turning
    window.addEventListener("pointerup", up);
    window.addEventListener("pointercancel", up);
    el.addEventListener("wheel", wheel, { passive: false });
    return () => {
      el.style.removeProperty("touch-action");
      el.removeEventListener("pointerdown", down);
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", up);
      window.removeEventListener("pointercancel", up);
      el.removeEventListener("wheel", wheel);
      walker.to = () => {};
      walk?.kill(); // killed, not reverted: a gsap context revert (useGSAP) would put the camera back where it started
    };
  }, [explore, camera, gl, invalidate, scene]);

  return null;
}

// Home orbit (user decision 2026-12-05): how far the camera may swing, in radians up from level, and the box it stays
// in (inside the walls, under the ceiling)
const ORBIT = { pitch: [0.12, 0.85], x: [-2.5, 2.5], y: [0.9, 2.7], z: [-1.7, 2.25] } as const;
const offset = new Vector3();
const swung = new Vector3();

/** Home: drag (or swipe) to orbit round the point the view is aimed at. The angle stays until another tab opens, or a
 * second tap on Home flies the camera back (CameraRig, via recentered). */
function HomeOrbit() {
  const camera = useThree((s) => s.camera);
  const gl = useThree((s) => s.gl);
  const invalidate = useThree((s) => s.invalidate);
  const home = useSceneStore((s) => s.tab === "overview" && !s.explore);

  useEffect(() => {
    if (!home) return;
    const el = gl.domElement;
    let drag: { id: number; x: number; y: number } | null = null;
    const inBox = (v: Vector3) =>
      v.x >= ORBIT.x[0] && v.x <= ORBIT.x[1] && v.y >= ORBIT.y[0] && v.y <= ORBIT.y[1] && v.z >= ORBIT.z[0] && v.z <= ORBIT.z[1];
    const place = (r: number, yaw: number, pitch: number) =>
      swung.set(aim.x + r * Math.cos(pitch) * Math.sin(yaw), aim.y + r * Math.sin(pitch), aim.z + r * Math.cos(pitch) * Math.cos(yaw));
    const down = (e: PointerEvent) => {
      if (drag || (e.pointerType === "mouse" && e.button !== 0)) return;
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY };
    };
    const move = (e: PointerEvent) => {
      if (!drag || e.pointerId !== drag.id) return;
      const dx = e.clientX - drag.x;
      const dy = e.clientY - drag.y;
      drag.x = e.clientX;
      drag.y = e.clientY;
      if (!dx && !dy) return;
      gsap.killTweensOf(camera.position); // grab the view from a flight in progress
      gsap.killTweensOf(aim);
      offset.copy(camera.position).sub(aim);
      const r = offset.length();
      const yaw = Math.atan2(offset.x, offset.z);
      const pitch = MathUtils.clamp(Math.asin(offset.y / r) + dy * 0.004, ORBIT.pitch[0], ORBIT.pitch[1]);
      // A step that would leave the room keeps the old yaw (and, failing that, the old height)
      if (inBox(place(r, yaw - dx * 0.005, pitch)) || inBox(place(r, yaw, pitch))) camera.position.copy(swung);
      camera.lookAt(aim);
      invalidate();
    };
    const up = (e: PointerEvent) => {
      if (drag?.id === e.pointerId) drag = null;
    };
    el.style.setProperty("touch-action", "none"); // a swipe turns the room instead of scrolling the page
    el.addEventListener("pointerdown", down);
    window.addEventListener("pointermove", move); // window: a drag that leaves the canvas keeps turning
    window.addEventListener("pointerup", up);
    window.addEventListener("pointercancel", up);
    return () => {
      el.style.removeProperty("touch-action");
      el.removeEventListener("pointerdown", down);
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", up);
      window.removeEventListener("pointercancel", up);
    };
  }, [home, camera, gl, invalidate]);

  return null;
}

// Anisotropic filtering: without it the floor and the worktops smear at the camera's slant
const ANISOTROPY = 16;

function setupLight([light, panorama]: Texture[]) {
  light.flipY = false; // glTF UV convention
  light.channel = 1; // the GLB's second UV set ("Lightmap" in the .blend)
  light.anisotropy = ANISOTROPY;
  panorama.mapping = EquirectangularReflectionMapping;
  for (const t of [light, panorama]) {
    t.colorSpace = SRGBColorSpace;
    t.needsUpdate = true;
  }
}

const meshesUnder = (node: Object3D | undefined) => {
  const found: Object3D[] = [];
  node?.traverse((o) => void ((o as Mesh).isMesh && found.push(o)));
  return found;
};

/** The meshes a click on `object` would open (the whole fridge, the stove and hood ...), for the hover outline. */
function meshesOpening(scene: Object3D, opens: string) {
  const found: Object3D[] = [];
  scene.traverse((node) => {
    if ((node as Mesh).isMesh && tabOf(node) === opens) found.push(node);
  });
  return found;
}

/** The nodes a part moves (both doors of a cupboard, the whole fridge door). */
function meshesMoving(scene: Object3D, part: string) {
  const found: Object3D[] = [];
  scene.traverse((node) => {
    if ((node as Mesh).isMesh && partOf(node) === part) found.push(node);
  });
  return found;
}

/** The room, what opens in it, its food and its light. onHover: the meshes under the pointer that a click plays with
 * (outlined), or none. */
function KitchenModel({ onHover }: { onHover: (meshes: Object3D[]) => void }) {
  const { scene, animations } = useGLTF(MODEL_URL, DRACO);
  const phone = useIsSmall();
  const dark = useDark();
  const get = useThree((s) => s.get);
  const invalidate = useThree((s) => s.invalidate);
  const hover = useRef<string | null>(null);
  const day = useTexture(lightFiles(false, phone), setupLight);
  const [night, setNight] = useState<Texture[] | null>(null);
  const marker = useRef<Mesh>(null); // the ring on the floor where a click in explore mode would walk to
  const showMarker = (at: Vector3 | null) => {
    const ring = marker.current;
    if (!ring || (!at && !ring.visible)) return;
    ring.visible = !!at;
    if (at) ring.position.set(at.x, at.y + 0.005, at.z);
    invalidate();
  };
  // Shadow maps are drawn again only when something moved: the room stands still most of the time
  const redraw = useCallback(() => {
    get().gl.shadowMap.needsUpdate = true;
    invalidate();
  }, [get, invalidate]);
  const [parts] = useState(() => kitchenParts(scene, animations, () => motionDuration(1) === 0, redraw));

  // A layout effect: the light below (useGSAP is one too) needs each glow's daytime colour
  useLayoutEffect(() => {
    get().gl.shadowMap.autoUpdate = false;
    scene.traverse((node) => {
      const light = node as Light;
      if (light.isLight) {
        light.visible = light.name === "Fridge_Light"; // the sun and the spots are in the light map
        if (!light.visible) return;
        // From the top of the fridge down on the food: what makes it stand on its shelf
        const bulb = light as PointLight;
        bulb.intensity = (bulb.userData.day ??= bulb.intensity) * FRIDGE_LAMP; // it shines under the floor until a door opens (the clips move it)
        bulb.shadow.mapSize.setScalar(1024);
        bulb.shadow.camera.near = 0.02;
        bulb.shadow.normalBias = 0.004;
        bulb.shadow.radius = 3;
        bulb.castShadow = !phone;
        return;
      }
      const mesh = node as Mesh;
      if (!mesh.isMesh) return;
      const material = mesh.material as MeshStandardMaterial;
      mesh.castShadow = !material.transparent && /^(Fridge|Crisper|Freezer)_/.test(mesh.name);
      mesh.receiveShadow = true;
      if (material.name === "M_Glass") material.opacity = 0.12; // the model's 22 % greyed the food in the crisper
      if (material.name in GLOW) material.userData.day ??= { color: material.emissive.clone(), intensity: material.emissiveIntensity };
      if (material.map && material.map.anisotropy !== ANISOTROPY) {
        material.map.anisotropy = ANISOTROPY;
        material.map.needsUpdate = true;
      }
      const lit = !!mesh.geometry.attributes.uv1; // the rest is metal, glass or glows by itself
      if (lit) {
        material.lightMap = day[0];
        material.lightMapIntensity = LIGHTMAP_INTENSITY;
        material.onBeforeCompile = baked;
      }
      material.envMapIntensity = ENV_INTENSITY * (lit ? (material.roughness < 0.4 ? GLOSS_ENV : MATT_ENV) : material.name === "M_Glass" ? GLASS_ENV : 1);
      material.needsUpdate = true;
    });
    NIGHT.nightMap.value ??= day[0]; // a valid texture until the night's is there
    redraw();
  }, [scene, day, phone, get, redraw]);

  // The night's light is fetched the first time it is dark
  useEffect(() => {
    if (!dark || night) return;
    let live = true;
    const loader = new TextureLoader();
    Promise.all(lightFiles(true, phone).map((url) => loader.loadAsync(url)))
      .then((textures) => {
        setupLight(textures);
        if (live) setNight(textures);
      })
      .catch(() => undefined); // the room stays in daylight
    return () => {
      live = false;
    };
  }, [dark, night, phone]);

  // The fridge opens at the compartment picked, the hob glows and the pantry opens while the camera is there
  useEffect(() => {
    const follow = () => {
      const s = useSceneStore.getState();
      const at = s.explore ? null : viewOf(s);
      parts.want("Fridge_Top", at === "fridge");
      parts.want("Fridge_Bottom", at === "freezer");
      parts.want("Freezer_Basket_Top", at === "freezer");
      parts.want("Hob", at === "cooking");
      parts.want("Pantry", at === "pantry");
      parts.breathe();
      invalidate();
    };
    follow();
    return useSceneStore.subscribe((next, prev) => {
      if (viewOf(next) !== viewOf(prev) || next.explore !== prev.explore) follow();
    });
  }, [parts, invalidate]);

  useFrame((_, delta) => {
    const moving = parts.update(delta);
    if (moving === "parts") redraw();
    else if (moving) invalidate();
  });

  useGSAP(
    () => {
      const baseOf = (m: MeshStandardMaterial) => m.userData.day as { color: Color; intensity: number };
      const all = new Set<MeshStandardMaterial>();
      scene.traverse((node) => void ((node as Mesh).isMesh && all.add((node as Mesh).material as MeshStandardMaterial)));
      const glows = [...all].filter((m) => m.name in GLOW);
      const room = get().scene;
      const light = () => {
        const mix = NIGHT.nightMix.value;
        for (const m of glows) {
          m.emissiveIntensity = baseOf(m).intensity * MathUtils.lerp(...GLOW[m.name], mix);
          if (m.name === "M_Garden") m.emissive.copy(baseOf(m).color).lerp(GARDEN_NIGHT, mix);
        }
        // Each material takes the panorama as its own map: three ignores a material's envMapIntensity while the map
        // comes from scene.environment (r163)
        const panorama = (mix > 0.5 && night ? night : day)[1];
        if (room.environment !== panorama) {
          room.environment = panorama;
          room.environmentIntensity = ENV_INTENSITY * FOOD_ENV;
          for (const m of all) m.envMap = panorama;
        }
        invalidate();
      };
      if (night) NIGHT.nightMap.value = night[0];
      light();
      gsap.to(NIGHT.nightMix, { value: dark && night ? 1 : 0, duration: motionDuration(1), ease: "power1.inOut", overwrite: "auto", onUpdate: light });
    },
    { dependencies: [dark, day, night, scene, get, invalidate] },
  );

  return (
    <>
      <primitive
        object={scene}
        // A pointer cursor over an object a click opens
        onPointerMove={(e: ThreeEvent<PointerEvent>) => {
          e.stopPropagation(); // nearest hit only
          const walkable = useSceneStore.getState().explore && isFloor(e.object);
          showMarker(walkable ? e.point : null);
          const action = actionOf(e.object, parts.at(e.object, e.ray, e.distance));
          const next = action ? (action.kind === "open" ? action.opens : action.kind === "part" ? action.name : action.id) : walkable ? "floor" : null;
          if (next === hover.current) return;
          hover.current = next;
          document.body.style.cursor = next ? "pointer" : "";
          // Outlined: the whole thing a click opens, or just what it moves
          onHover(!action ? [] : action.kind === "open" ? meshesOpening(scene, action.opens) : action.kind === "part" ? meshesMoving(scene, action.name) : meshesUnder(e.object.parent ?? e.object));
          invalidate();
        }}
        onPointerOut={() => {
          hover.current = null;
          document.body.style.cursor = "";
          showMarker(null);
          onHover([]);
        }}
        onClick={(e: ThreeEvent<MouseEvent>) => {
          e.stopPropagation(); // nearest hit only
          if (e.delta > 6) return; // the end of a drag (looking around), not a click
          const state = useSceneStore.getState();
          if (state.explore && isFloor(e.object)) return walker.to(e.point);
          const action = actionOf(e.object, parts.at(e.object, e.ray, e.distance));
          // Walls, floor: back to Home from any other tab (user decision 2026-12-05), nothing on Home
          if (!action) return tabOf(e.object) || state.explore || state.tab === "overview" ? undefined : state.setTab("overview");
          if (action.kind === "food") state.inspect(action.id);
          else if (action.kind === "part") parts.tap(e.object, e.ray, e.distance);
          else if (action.opens === "meals") state.setTab("meals");
          else state.select(action.opens);
          invalidate();
        }}
      />
      <FridgeFoods kitchen={scene} parts={parts} onMove={redraw} />
      <mesh ref={marker} visible={false} rotation-x={-Math.PI / 2} renderOrder={1}>
        <ringGeometry args={[0.15, 0.19, 48]} />
        <meshBasicMaterial color="#ffffff" transparent opacity={0.9} depthWrite={false} toneMapped={false} />
      </mesh>
    </>
  );
}

// BrightnessContrast works in sRGB and takes the darkest pixels below zero; the conversion back to linear for the next
// effect raises them to a power: not a number, which a real GPU draws white (specks in every deep shadow: inside the
// plant pots, under leaves, user 2026-12-08) and software rendering (headless screenshots) draws black. So the clamp
// sits right after it, in sRGB as well, before anything is converted
class NoNegative extends Effect {
  constructor() {
    super("NoNegative", "void mainImage(const in vec4 inputColor, const in vec2 uv, out vec4 outputColor) { outputColor = vec4(max(inputColor.rgb, 0.0), inputColor.a); }");
    this.inputColorSpace = SRGBColorSpace;
  }
}

/** After tone mapping: contrast and colour back up (AgX flattens the pastels), a slight vignette to hold the eye. */
function Grade() {
  const noNegative = useMemo(() => new NoNegative(), []);
  return (
    <>
      <BrightnessContrast brightness={0} contrast={0.08} />
      <primitive object={noNegative} />
      <HueSaturation saturation={0.14} />
      <Vignette offset={0.32} darkness={0.34} />
    </>
  );
}

/** A phone sheet pulled all the way up covers the room: stop drawing it. Inside the canvas, so reaching that snap
 * renders this alone and not the whole scene (a stall as the sheet was let go). */
function PauseWhenCovered() {
  const sheet = useIsMobile(); // turned sideways there is no sheet: the room must draw again
  const covered = useSceneStore((s) => s.sheet === "full") && sheet;
  const setFrameloop = useThree((s) => s.setFrameloop);
  useEffect(() => setFrameloop(covered ? "never" : "demand"), [covered, setFrameloop]);
  return null;
}

/** The kitchen behind the whole app: fills the screen under the HUD. */
export default function KitchenScene() {
  const mobile = useIsSmall();
  // Desktop: what a click would open is outlined while the pointer is on it (v6: the numbered pins are gone)
  const [hovered, setHovered] = useState<Object3D[]>([]);
  // "demand": the room stands still, so a frame is drawn only when something changes (camera flight, lens shift, doors,
  // the few seconds the room breathes). Whatever moves the scene calls invalidate()
  return (
    <Canvas dpr={mobile ? 1 : [1, 1.5]} frameloop="demand" shadows={{ type: PCFShadowMap }} gl={{ alpha: true }} style={{ position: "absolute", inset: 0 }}>
      <PauseWhenCovered />
      <CameraRig />
      <ExploreControls />
      <HomeOrbit />

      <KitchenModel onHover={mobile ? () => {} : setHovered} />

      {/* EffectComposer turns off the renderer's own tone mapping, so it is applied here. AgX like the .blend, then
          a grade for a deeper, calmer look (user 2026-12-05: "lóa sáng", not premium yet): more contrast and colour,
          a soft vignette. Desktop adds the hover outline and a faint Bloom on the window only; phones skip it, the costliest pass. No N8AO
          ambient occlusion: its render target crashes with this three (setupRenderTarget, 2026-12-05) */}
      {mobile ? (
        <EffectComposer autoClear={false}>
          <ToneMapping mode={ToneMappingMode.AGX} />
          <Grade />
        </EffectComposer>
      ) : (
        <EffectComposer autoClear={false}>
          <Outline selection={hovered} visibleEdgeColor={0xffffff} hiddenEdgeColor={0xffffff} edgeStrength={6} blur xRay={false} />
          <Bloom mipmapBlur luminanceThreshold={2.2} intensity={0.18} />
          <ToneMapping mode={ToneMappingMode.AGX} />
          <Grade />
        </EffectComposer>
      )}
    </Canvas>
  );
}
