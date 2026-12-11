"use client";

import { Canvas, useFrame, useThree, type ThreeEvent } from "@react-three/fiber";
import { Environment, Lightformer, PerspectiveCamera, useGLTF, useTexture } from "@react-three/drei";
import { Bloom, BrightnessContrast, EffectComposer, HueSaturation, Outline, ToneMapping, Vignette } from "@react-three/postprocessing";
import { Effect, ToneMappingMode } from "postprocessing";
import { useEffect, useMemo, useRef, useState } from "react";
import {
  AdditiveBlending,
  BufferAttribute,
  CanvasTexture,
  Color,
  LatheGeometry,
  MathUtils,
  Raycaster,
  SRGBColorSpace,
  ShaderChunk,
  TextureLoader,
  Vector2,
  Vector3,
  type Group,
  type Mesh,
  type Object3D,
  type MeshStandardMaterial,
  type PerspectiveCamera as PerspectiveCameraImpl,
  type PointLight,
  type Sprite,
  type Texture,
} from "three";
import { glassMoving } from "@/lib/LiquidGlass";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";
import { useDark } from "@/lib/theme";
import { useIsMobile, useIsShort, useIsSmall } from "@/lib/useIsMobile";
import { prepare, reactorOf } from "./reactions";
import {
  ANGLES,
  panelWidth,
  useSceneStore,
  viewOf,
  type FridgePart,
  type Hotspot,
  type View,
} from "@/store/useSceneStore";

type Vec3 = [number, number, number];

// The walk-through kitchen: modelled by the user in Blender (d:\3d\scenes\kitchen_walkthrough_sfg.blend, recoloured
// sage, pantry and pin board added; v6 2026-12-05 "cosy toy": every block rounded, brighter mint and cream, painted
// oak, a bigger island with three stools, toy pot, pan, kettle, toaster, clock and pictures; collection Props_v6;
// v7 2026-12-07: the room 0.5 m wider and deeper and 0.3 m higher, crisp 1 cm bevels, a stocked fridge, leafy plants,
// a plant shelf, the pin board on the left wall, every prop tagged with what a tap does, see reactions.ts),
// exported to glTF (meshopt compressed) with a Cycles light map baked from its own lights over the whole room. Blender
// is Z up, the GLB Y up: a Blender point (x, y, z) is (x, z, -y) here. v6 (kitchen_scene_v6.glb) is kept as the backup
const MODEL_URL = "/models/kitchen_scene_v7.glb"; // textures WebP, 1024 px at most: 4.5 MB, the same file on phones
const LIGHTMAP_URL = "/models/kitchen_lightmap_v7.jpg"; // 4096 px
const LIGHTMAP_PHONE = "/models/kitchen_lightmap_v7_2k.jpg"; // the same at 2048: a quarter of the GPU memory
// The bake (a sun through the window, dimmer fills) stores lighting / 3 and three divides a light map by PI. Since
// 2026-12-07 it is composed to look like the .blend's own viewport (user: "deep like in Blender"): the direct light
// (a quarter of the ambient occlusion on it, for contact shadows) plus (the world's ambient 0.11 + 12 % of the bounced
// light) x ambient occlusion; measured against an EEVEE render from the same camera. d:/3d/renders/lm_v7b_*.npy hold
// the raw direct / indirect / AO passes, so the mix can change without baking again
const LIGHTMAP_INTENSITY = 3 * Math.PI; // undoes the / 3 and three's / PI: the light of the .blend, one to one
// Dark mode (2026-12-09): the same room at night, baked with the same UVs from the .blend's collection Lighting_Night
// (two warm spots over the island, LED strips over the counters, the day lights turned to a faint blue moon) and
// composed as direct + (a faint blue ambient + half the bounce) x the day's AO, raws in d:/3d/renders/lm_v7n_*.npy.
// Loaded only once the app turns dark, then crossfaded over about a second (at once with reduced motion)
const NIGHT_URL = "/models/kitchen_lightmap_v7_night.jpg";
const NIGHT_PHONE = "/models/kitchen_lightmap_v7_night_2k.jpg";
// Shared by every material's shader: one tween fades the whole room
const NIGHT = { nightMap: { value: null as Texture | null }, nightMix: { value: 0 } };
const NIGHT_PANE = new Color(0.1, 0.16, 0.36); // the window and skylight glow a dark night blue
const PANES = ["Mat_Window_Daylight", "Mat_Skylight_Daylight"];
// The environment is for reflections only. Its diffuse part laid a flat, shadowless light over the bake, which is what
// made colours pale next to Blender, so the materials drop it and keep the mirror part: metal mirrors the light
// panels, glossy paint and glaze (the fridge, tiles, the sink) get their highlights, matt surfaces next to nothing
const REFLECTIONS_ONLY = ShaderChunk.lights_fragment_maps
  .replace("iblIrradiance += getIBLIrradiance( geometryNormal );", "")
  .replace("texture2D( lightMap, vLightMapUv )", "mix( texture2D( lightMap, vLightMapUv ), texture2D( nightMap, vLightMapUv ), nightMix )");
// With MSAA an edge pixel is shaded at its centre, which can lie outside the triangle: its texture coordinate is then
// extrapolated into the neighbouring island of the atlas, and the light map (or the plants' texture) showed white
// specks along silhouettes (user 2026-12-08). `centroid` keeps the sample inside the triangle
const centroid = (chunk: string) =>
  chunk.replace("varying vec2 vLightMapUv", "centroid varying vec2 vLightMapUv").replace("varying vec2 vMapUv", "centroid varying vec2 vMapUv");
const UV_VERTEX = centroid(ShaderChunk.uv_pars_vertex), UV_FRAGMENT = centroid(ShaderChunk.uv_pars_fragment);
type Shader = { vertexShader: string; fragmentShader: string; uniforms: Record<string, { value: unknown }> };
const patch = (shader: Shader, lights: string) => {
  Object.assign(shader.uniforms, NIGHT);
  shader.vertexShader = shader.vertexShader.replace("#include <uv_pars_vertex>", UV_VERTEX);
  shader.fragmentShader = shader.fragmentShader
    .replace("#include <uv_pars_fragment>", `${UV_FRAGMENT}
uniform sampler2D nightMap;
uniform float nightMix;`)
    .replace("#include <lights_fragment_maps>", lights);
};
const reflectionsOnly = (shader: Shader) => patch(shader, REFLECTIONS_ONLY);
const METAL_ENV = 0.55, GLOSS_ENV = 0.35, MATT_ENV = 0.15; // how bright each kind mirrors the panels of <Environment>
// The fridge's enamel also gets the soft highlights it has in Blender (user 2026-12-08). The bake holds matt light only
// and the room has no real-time lights, so its shader adds the mirror part of the .blend's three area lights
// (skylight, window, front fill: position here, strength). They slide with the camera like the real thing; they are
// not shadowed, which the fridge front does not need
const SHEEN = `${REFLECTIONS_ONLY}
	vec4 lamps[ 3 ] = vec4[ 3 ]( vec4( 0.0, 3.25, - 0.2, 11.0 ), vec4( 2.92, 1.75, - 0.15, 7.5 ), vec4( 0.0, 2.15, 2.7, 3.0 ) );
	for ( int i = 0; i < 3; i ++ ) {
		vec3 toLamp = ( viewMatrix * vec4( lamps[ i ].xyz, 1.0 ) ).xyz - geometryPosition;
		vec3 lampDir = normalize( toLamp );
		reflectedLight.directSpecular += saturate( dot( geometryNormal, lampDir ) ) * lamps[ i ].w * mix( 1.0, 0.2, nightMix ) / dot( toLamp, toLamp ) * BRDF_GGX( lampDir, geometryViewDir, geometryNormal, material );
	}
`;
const enamelSheen = (shader: Shader) => patch(shader, SHEEN);

// Camera stations: the Cam_Pos_* / Cam_Target_* empties of the .blend, and three Home angles picked in it
const VIEWS: Record<View, { pos: Vec3; target: Vec3 }> = {
  // Home (2026-12-05): from the front-right corner over the whole room; straight on, the bigger island filled the view
  front: { pos: [2.25, 2.75, 2.55], target: [-0.3, 0.55, -0.9] }, // v7: further back and higher in the bigger room
  iso: { pos: [-1.55, 1.75, 1.95], target: [0.55, 1.0, -1.2] },
  top: { pos: [0.1, 2.75, 2.1], target: [0.15, 0.45, -1.1] },
  fridge: { pos: [0.95, 1.5, 0.7], target: [1.9, 1.3, -1.55] },
  pantry: { pos: [1.05, 1.7, 0.35], target: [1.94, 2.15, -1.7] },
  cooking: { pos: [-0.28, 1.45, -0.45], target: [0, 1.06, -1.88] },
  calendar: { pos: [-0.95, 1.6, 1.55], target: [-2.45, 1.92, 1.815] }, // v7: the pin board hangs on the left wall
  meals: { pos: [-0.75, 1.45, 1.55], target: [0.15, 0.92, 0.35] }, // the island
};
const isAngle = (view: View) => view in ANGLES;

// Where the camera starts before the intro flight: higher and swung to the right of the front view
const INTRO_POS: Vec3 = [0.9, 2.3, 2.2];

// Both fridge doors hang on the right, the wall side (x 2.38; 2026-12-05, they had opened across the view from the
// left), and swing towards the room around Y (their origins are on the hinge)
const FRIDGE_MOTION: Record<FridgePart, number> = { Fridge_Door_Top: 1.6, Fridge_Door_Bottom: 1.6 };
// The pantry is one flap hinged at the top: it lifts towards the room while the camera is there
const PANTRY_OPEN = -1.22;

// Lens: the .blend camera's 18 mm on a 36 mm sensor, 90° across a landscape screen; a portrait phone keeps the
// 16 mm of its renders over the height
const HFOV = 90;
const PHONE_VFOV = MathUtils.radToDeg(2 * Math.atan(18 / 16));

/** The named object a hit belongs to and what it opens, walking up from the clicked mesh. */
function hitOf(object: Object3D | null): { name: string; opens: Hotspot | "meals" } | null {
  // A door first: a multi-material door loads as a group of meshes (Fridge_Door_Top_Panel_1 ...) under the door node,
  // and the first Fridge_ name on the way up was that child, so a tap never opened the door (2026-12-05)
  for (let o = object; o; o = o.parent) if (o.name in FRIDGE_MOTION) return { name: o.name, opens: "fridge" };
  for (let o = object; o; o = o.parent) {
    if (o.name.startsWith("Fridge_")) return { name: o.name, opens: "fridge" };
    if (o.name.startsWith("Pantry_")) return { name: o.name, opens: "pantry" };
    if (o.name.startsWith("Calendar_")) return { name: o.name, opens: "calendar" };
    if (o.name.startsWith("Stove_") || o.name.startsWith("RangeHood_") || o.name.startsWith("Toy_Pot_") || o.name.startsWith("Toy_Pan_"))
      return { name: o.name, opens: "cooking" };
    if (o.name.startsWith("Island_") || o.name.startsWith("Fruit_") || o.name.startsWith("Toy_Stool_")) return { name: o.name, opens: "meals" };
  }
  return null;
}

type Action = { kind: "open"; opens: Hotspot | "meals" } | { kind: "door"; name: FridgePart } | { kind: "react"; node: Object3D };

/** What a tap on `object` does now (user decision 2026-12-07): the fridge, stove, island, pin board and pantry still
 * open their tab; once there, or walking around in explore mode, their parts are played with like any other prop. */
function actionOf(object: Object3D | null): Action | null {
  const state = useSceneStore.getState();
  const hit = hitOf(object);
  const node = reactorOf(object);
  const here = !hit || state.explore || (hit.opens === "meals" ? state.tab === "meals" : viewOf(state) === hit.opens);
  if (hit && here && hit.name in FRIDGE_MOTION) return { kind: "door", name: hit.name as FridgePart };
  if (node && here) return { kind: "react", node };
  if (hit && (!here || state.explore)) return { kind: "open", opens: hit.opens };
  return null;
}

const aim = new Vector3(); // where the camera looks; reused, tweened with the camera

// The HUD covers part of the screen, so the room is framed in what is left (a lens shift, like the renders): left of
// the desktop panel (half its width plus margins), above the phone sheet. In px; x moves the room left, y up
// Exploring, the HUD is gone: no shift
const shiftX = (mobile: boolean, short: boolean, width: number) => {
  const s = useSceneStore.getState();
  return mobile || s.explore ? 0 : (panelWidth(s.tab, short, width) + (short ? 24 : 48)) / 2;
};
const shiftY = (mobile: boolean, height: number) => {
  const s = useSceneStore.getState();
  // By tab, not by the sheet's snap (user 2026-12-08): the room stands still while the sheet is pulled, so a phone
  // draws no 3D frame under a moving sheet. Home leaves the room in view; the other tabs open their sheet halfway
  return !mobile || s.explore ? 0 : s.tab === "overview" ? 100 : height * 0.26;
};

// Explore mode (2026-12-05): walking stays inside the room (v7 walls: x -2.5..3, Blender y -2.75..2.25), at eye height after a
// floor click, and stops short of anything in the way (the island, the counters)
const ROOM = { x: [-1.9, 2.4], z: [-1.65, 2.15] } as const; // the CLEARANCE inside the walls
const EYE = 1.55;
const CLEARANCE = 0.6; // m kept from a wall or an object (0.35 ended with the worktop filling the screen)
const isFloor = (object: Object3D | null) => {
  for (let o = object; o; o = o.parent) if (o.name.startsWith("Floor_")) return true;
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
  const { scene } = useGLTF(MODEL_URL);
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
      v.set(MathUtils.clamp(v.x, ROOM.x[0], ROOM.x[1]), MathUtils.clamp(v.y, 1.0, 2.7), MathUtils.clamp(v.z, ROOM.z[0], ROOM.z[1]));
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
// in (inside the walls at x ±2.5, z ±2.25, under the ceiling)
const ORBIT = { pitch: [0.12, 0.85], x: [-2.25, 2.25], y: [0.9, 2.6], z: [-1.95, 2.12] } as const;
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

// Anisotropic filtering: without it the floor, the worktops and the light map smear at the camera's slant
const ANISOTROPY = 16;

function setupLightMap(texture: Texture) {
  texture.flipY = false; // glTF UV convention
  texture.channel = 1; // the GLB's second UV set ("Lightmap" in the .blend)
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = ANISOTROPY;
  texture.needsUpdate = true;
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
    if ((node as Mesh).isMesh && hitOf(node)?.opens === opens) found.push(node);
  });
  return found;
}

// The stove's fire (user decisions 2026-12-05 and 2026-12-08 "real blue gas"): off in the room, lit while the camera
// is at the stove (Cook tab): the front-left knob turns, a ring of small blue flames comes out under the pot
// (Toy_Pot_Body on Stove_Burner_0, Blender (-0.24, 1.78), burner top 0.916, grate top 0.93, pot 0.11 m round) and thin
// wisps of steam rise from the lid
const BURNER: Vec3 = [-0.24, 0.918, -1.78];
const FLAMES = Array.from({ length: 20 }, (_, i) => (i / 20) * Math.PI * 2);
const FLAME_SIZE = 0.07; // m, the length of one flame
const WISPS = [0, 1, 2, 3, 4, 5, 6];
const STEAM_FROM = 0.16; // m above the burner: the pot lid

// One flame, 1 m long from its base: a teardrop, widest a quarter of the way up. It is drawn additively, so a dark
// colour is also a clear one: pale cyan at the port, a blue body, a faint orange tip that fades out
const FLAME = new LatheGeometry(
  Array.from({ length: 13 }, (_, i) => new Vector2(Math.sin(Math.PI * (i / 12) ** 0.55) * 0.17, i / 12)),
  10,
);
{
  const PORT = [0.3, 0.7, 1], BODY = [0.06, 0.26, 1], TIP = [0.9, 0.4, 0.08];
  const position = FLAME.getAttribute("position");
  const colors = new Float32Array(position.count * 3);
  for (let i = 0; i < position.count; i++) {
    const t = position.getY(i);
    const [from, to, k] = t < 0.3 ? [PORT, BODY, t / 0.3] : [BODY, TIP, MathUtils.smoothstep(t, 0.55, 1)];
    for (let c = 0; c < 3; c++) colors[i * 3 + c] = MathUtils.lerp(from[c], to[c], k) * (1 - t ** 4);
  }
  FLAME.setAttribute("color", new BufferAttribute(colors, 3));
}

/** A soft white dot: the steam is sprites of it, stretched into wisps. */
function softDot() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 64;
  const pen = canvas.getContext("2d")!;
  const fade = pen.createRadialGradient(32, 32, 0, 32, 32, 32);
  fade.addColorStop(0, "rgba(255,255,255,1)");
  fade.addColorStop(1, "rgba(255,255,255,0)");
  pen.fillStyle = fade;
  pen.fillRect(0, 0, 64, 64);
  return new CanvasTexture(canvas);
}

/** Gas flames, their glow and the steam of the pot, while the Cook tab is open. Reduced motion: still flames, no steam. */
function StoveFire({ scene }: { scene: Object3D }) {
  const on = useSceneStore((s) => viewOf(s) === "cooking" && !s.explore);
  const invalidate = useThree((s) => s.invalidate);
  const flames = useRef<Group>(null);
  const steam = useRef<Group>(null);
  const glow = useRef<PointLight>(null);
  const level = useRef({ v: 0 }); // 0 off, 1 full
  const [dot] = useState(softDot);
  useEffect(() => () => dot.dispose(), [dot]);

  useGSAP(
    () => {
      // Once the camera is nearly there: the knob turns, then the gas catches with a small overshoot
      const knob = scene.getObjectByName("Stove_Knob_0");
      // Its spin axis (Blender local Z) is the node's local Y in the Y-up GLB
      if (knob) gsap.to(knob.rotation, { y: on ? -Math.PI / 2 : 0, duration: motionDuration(0.4), delay: on ? motionDuration(0.7) : 0, overwrite: "auto", onUpdate: invalidate });
      gsap.to(level.current, {
        v: on ? 1 : 0,
        duration: motionDuration(on ? 0.5 : 0.3),
        delay: on ? motionDuration(1) : 0,
        ease: on ? "back.out(2.5)" : "power2.in",
        overwrite: "auto",
        onUpdate: invalidate,
      });
    },
    { dependencies: [on, scene, invalidate] },
  );

  useFrame((state) => {
    const v = level.current.v;
    if (!flames.current || !steam.current || !glow.current) return;
    flames.current.visible = steam.current.visible = v > 0.01;
    if (v <= 0.01) return void (glow.current.intensity = 0);
    const still = motionDuration(1) === 0;
    const t = still ? 0 : state.clock.elapsedTime;
    glow.current.intensity = v * (0.3 + 0.03 * Math.sin(t * 13));
    flames.current.children.forEach((spoke, i) => {
      // Gas burns steadily: each flame only licks a little, out of step with its neighbours
      const lick = 0.9 + 0.07 * Math.sin(t * 11 + i * 1.7) + 0.04 * Math.sin(t * 23 + i * 2.9);
      spoke.children[0].scale.set(FLAME_SIZE, FLAME_SIZE * v * lick, FLAME_SIZE);
    });
    steam.current.visible = !still;
    steam.current.children.forEach((child, i) => {
      const wisp = child as Sprite;
      const phase = (t * 0.2 + i / WISPS.length) % 1; // 0 at the lid, 1 gone
      wisp.position.set(Math.sin(i * 2.4) * 0.05 + Math.sin(t * 0.9 + i * 2) * 0.03 * phase, STEAM_FROM + phase * 0.4, Math.cos(i * 1.7) * 0.04);
      wisp.scale.set(0.03 + phase * 0.05, 0.1 + phase * 0.12, 1);
      wisp.material.rotation = Math.sin(t * 0.7 + i) * 0.35 * phase;
      wisp.material.opacity = v * 0.4 * Math.min(1, phase * 5) * (1 - phase);
    });
    if (!still) state.invalidate(); // frameloop="demand": keep drawing while the fire burns
  });

  return (
    <group position={BURNER}>
      <group ref={flames} visible={false}>
        {FLAMES.map((a) => (
          <group key={a} rotation-y={-a}>
            {/* From the burner's edge the flame leans out under the pot and its tip licks up past the pot's rim */}
            <group position-x={0.085} rotation-z={-1}>
              <mesh geometry={FLAME}>
                <meshBasicMaterial vertexColors transparent blending={AdditiveBlending} depthWrite={false} toneMapped={false} />
              </mesh>
              {/* The hot core: the same teardrop, smaller and nearly white */}
              <mesh geometry={FLAME} scale={[0.5, 0.45, 0.5]}>
                <meshBasicMaterial vertexColors color={[2, 2.2, 1.6]} transparent blending={AdditiveBlending} depthWrite={false} toneMapped={false} />
              </mesh>
            </group>
          </group>
        ))}
      </group>
      <group ref={steam} visible={false}>
        {WISPS.map((i) => (
          <sprite key={i}>
            <spriteMaterial map={dot} transparent opacity={0} depthWrite={false} toneMapped={false} />
          </sprite>
        ))}
      </group>
      <pointLight ref={glow} position-y={0.01} intensity={0} distance={0.6} color="#7fb4ff" />
    </group>
  );
}

/** The room, its doors and the light that comes on inside an open fridge. onHover: the meshes under the pointer that
 * a click opens (outlined), or none. */
function KitchenModel({ onHover }: { onHover: (meshes: Object3D[]) => void }) {
  const { scene } = useGLTF(MODEL_URL);
  const phone = useIsSmall();
  const lightMap = useTexture(phone ? LIGHTMAP_PHONE : LIGHTMAP_URL, setupLightMap);
  const dark = useDark();
  const [nightMap, setNightMap] = useState<Texture | null>(null);
  const panes = useRef<MeshStandardMaterial[]>([]);
  const fridgeLight = useRef<PointLight>(null);
  const opened = useSceneStore((s) => s.fridgeOpen);
  const pantryOpen = useSceneStore((s) => viewOf(s) === "pantry");
  const invalidate = useThree((s) => s.invalidate);
  const room = useThree((s) => s.scene);
  const hover = useRef<string | null>(null);
  const reactions = useRef<ReturnType<typeof prepare> | null>(null);
  const marker = useRef<Mesh>(null); // the ring on the floor where a click in explore mode would walk to
  const showMarker = (at: Vector3 | null) => {
    const ring = marker.current;
    if (!ring || (!at && !ring.visible)) return;
    ring.visible = !!at;
    if (at) ring.position.set(at.x, at.y + 0.005, at.z);
    invalidate();
  };

  useEffect(() => {
    const sharpen = (texture: Texture | null) => {
      if (!texture || texture.anisotropy === ANISOTROPY) return;
      texture.anisotropy = ANISOTROPY;
      texture.needsUpdate = true;
    };
    scene.traverse((node) => {
      const mesh = node as Mesh;
      if (!mesh.isMesh) return;
      const material = mesh.material as MeshStandardMaterial;
      if (!material.isMeshStandardMaterial) return; // the steam and the tap's stream of reactions.ts
      sharpen(material.map);
      material.lightMap = lightMap;
      material.lightMapIntensity = LIGHTMAP_INTENSITY;
      // Each material takes the environment as its own map: three ignores a material's envMapIntensity while the map
      // comes from scene.environment (r163), which left every metal at the scene's 0.2 and nearly black
      material.envMap = room.environment;
      material.envMapIntensity = material.metalness > 0.5 ? METAL_ENV : material.roughness < 0.4 ? GLOSS_ENV : MATT_ENV;
      material.onBeforeCompile = material.name === "Mat_Fridge_Sage" ? enamelSheen : reflectionsOnly;
      material.needsUpdate = true;
      if (PANES.includes(material.name) && !material.userData.day) {
        material.userData.day = { color: material.emissive.clone(), intensity: material.emissiveIntensity };
        panes.current.push(material);
      }
    });
    NIGHT.nightMap.value ??= lightMap; // a valid texture until the night one is there
    invalidate(); // plain material edits are invisible to R3F: draw them once
  }, [scene, lightMap, room, invalidate]);

  useEffect(() => {
    if (!dark || nightMap) return;
    let live = true;
    new TextureLoader().load(phone ? NIGHT_PHONE : NIGHT_URL, (texture) => {
      setupLightMap(texture);
      if (live) setNightMap(texture);
    });
    return () => {
      live = false;
    };
  }, [dark, nightMap, phone]);

  useGSAP(
    () => {
      if (nightMap) NIGHT.nightMap.value = nightMap;
      gsap.to(NIGHT.nightMix, {
        value: dark && nightMap ? 1 : 0,
        duration: motionDuration(1),
        ease: "power1.inOut",
        overwrite: "auto",
        onUpdate: () => {
          const mix = NIGHT.nightMix.value;
          for (const pane of panes.current) {
            const day = pane.userData.day as { color: Color; intensity: number };
            pane.emissive.copy(day.color).lerp(NIGHT_PANE, mix);
            pane.emissiveIntensity = MathUtils.lerp(day.intensity, 0.5, mix);
          }
          invalidate();
        },
      });
    },
    { dependencies: [dark, nightMap, invalidate] },
  );

  // After the light map: steam, the tap's stream and the hood lamp are added to the scene and must not get one
  useEffect(() => {
    const made = prepare(scene, invalidate);
    reactions.current = made;
    return () => {
      made.dispose();
      reactions.current = null;
    };
  }, [scene, invalidate]);

  useGSAP(
    () => {
      // frameloop="demand": the light and the doors ask for a frame per step while they move
      gsap.to(fridgeLight.current, { intensity: opened.length > 0 ? 0.4 : 0, duration: motionDuration(0.4), overwrite: "auto", onUpdate: invalidate });
      for (const [name, open] of Object.entries(FRIDGE_MOTION)) {
        const door = scene.getObjectByName(name);
        if (!door) continue;
        gsap.to(door.rotation, {
          y: opened.includes(name as FridgePart) ? open : 0,
          duration: motionDuration(0.6),
          ease: "power3.inOut",
          overwrite: "auto",
          onUpdate: invalidate,
        });
      }
      const flap = scene.getObjectByName("Pantry_Door");
      if (flap) {
        gsap.to(flap.rotation, {
          x: pantryOpen ? PANTRY_OPEN : 0,
          duration: motionDuration(0.6),
          delay: pantryOpen ? motionDuration(0.6) : 0, // once the camera is nearly there
          ease: "power3.inOut",
          overwrite: "auto",
          onUpdate: invalidate,
        });
      }
    },
    { dependencies: [opened, pantryOpen, scene, invalidate] },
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
          const action = actionOf(e.object);
          const next = action ? (action.kind === "open" ? action.opens : action.kind === "door" ? action.name : action.node.uuid) : walkable ? "floor" : null;
          if (next === hover.current) return;
          hover.current = next;
          document.body.style.cursor = next ? "pointer" : "";
          // Outlined: the whole thing a click opens, or just the prop it plays with
          onHover(!action ? [] : action.kind === "open" ? meshesOpening(scene, action.opens) : meshesUnder(action.kind === "door" ? scene.getObjectByName(action.name) : action.node));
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
          const action = actionOf(e.object);
          // Walls, floor: back to Home from any other tab (user decision 2026-12-05), nothing on Home
          if (!action) return hitOf(e.object) || state.explore || state.tab === "overview" ? undefined : state.setTab("overview");
          // At the fridge each door opens on its own click; a prop plays its reaction; elsewhere an object opens its tab
          if (action.kind === "door") state.toggleFridge(action.name);
          else if (action.kind === "react") reactions.current?.play(action.node);
          else if (action.opens === "meals") state.setTab("meals");
          else state.select(action.opens);
        }}
      />
      {/* The bake was done with the doors casting no shadow; this adds the fridge's own lamp once a door opens */}
      <pointLight ref={fridgeLight} position={[1.94, 1.0, -1.9]} intensity={0} distance={1.6} color="#ffb46b" />
      <StoveFire scene={scene} />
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
      <BrightnessContrast brightness={-0.04} contrast={0.08} />
      <primitive object={noNegative} />
      <HueSaturation saturation={0.14} />
      <Vignette offset={0.32} darkness={0.42} />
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
  // "demand": the lighting is baked and the room stands still, so a frame is drawn only when something changes
  // (camera flight, lens shift, doors). Every tween that moves the scene calls invalidate()
  return (
    <Canvas dpr={mobile ? 1 : [1, 1.5]} frameloop="demand" gl={{ alpha: true }} style={{ position: "absolute", inset: 0 }}>
      <PauseWhenCovered />
      <CameraRig />
      <ExploreControls />
      <HomeOrbit />

      {/* Light is baked (the light map), so there are no scene lights. The environment is here for reflections only
          (chrome and steel), hence the low intensity. Built from a few light panels instead of a preset HDR: that
          one downloaded 1.5 MB from a CDN and decoded it on the main thread at start-up (2026-11-21) */}
      <Environment resolution={64} environmentIntensity={0.2}>
        <color attach="background" args={["#c9ccd2"]} />
        <Lightformer form="rect" intensity={3} position={[0, 4, 6]} scale={[12, 4, 1]} />
        <Lightformer form="rect" intensity={1.5} position={[-6, 2, 0]} rotation-y={Math.PI / 2} scale={[8, 3, 1]} />
        <Lightformer form="rect" intensity={1.5} position={[6, 2, 0]} rotation-y={-Math.PI / 2} scale={[8, 3, 1]} />
        <Lightformer form="circle" intensity={4} position={[0, 7, 0]} rotation-x={Math.PI / 2} scale={5} />
      </Environment>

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
