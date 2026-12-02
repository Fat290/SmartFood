"use client";

import { Canvas, useFrame, useThree, type ThreeEvent } from "@react-three/fiber";
import {
  ContactShadows,
  Environment,
  Lightformer,
  OrbitControls,
  PerspectiveCamera,
  useGLTF,
  useTexture,
} from "@react-three/drei";
import { Bloom, BrightnessContrast, EffectComposer, HueSaturation, Outline, TiltShift2, ToneMapping } from "@react-three/postprocessing";
import { KernelSize, ToneMappingMode } from "postprocessing";
import { useEffect, useRef, useState, type ComponentRef } from "react";
import {
  Color,
  MathUtils,
  SRGBColorSpace,
  Vector3,
  type Mesh,
  type Object3D,
  type MeshStandardMaterial,
  type PerspectiveCamera as PerspectiveCameraImpl,
  type PointLight,
  type Texture,
} from "three";
import { useLabels } from "@/lib/i18n";
import { gsap, motionDuration, useGSAP } from "@/lib/motion";
import { useIsMobile } from "@/lib/useIsMobile";
import { daysUntil, freshnessScore, useFoodStore } from "@/store/useFoodStore";
import {
  ANGLES,
  HOTSPOTS,
  HOTSPOT_IDS,
  useSceneStore,
  viewOf,
  type FridgePart,
  type Hotspot,
  type View,
} from "@/store/useSceneStore";

type Vec3 = [number, number, number];

// Built and exported by scripts/build_kitchen_scene_v3.py (run in Blender). That script and the numbers below
// share one coordinate system: metres, Y up, room x -2..2, z -2..2 (open towards +x and +z), walls 3 high.
// v3 is the toy-box kitchen (2026-11-28). v2 (kitchen_scene_v2.glb) and v1 (kitchen_scene.glb) are kept, but their
// rooms are larger: going back means their script's numbers for VIEWS, PINS and the freezer as well
const MODEL_URL = "/models/kitchen_scene_v3.glb";
const LIGHTMAP_URL = "/models/kitchen_lightmap_v3.jpg"; // 4096 px
const LIGHTMAP_PHONE = "/models/kitchen_lightmap_v3_2k.jpg"; // the same at 2048: a quarter of the GPU memory
// The bake stores lighting / 3 (LIGHTMAP_RANGE in the build script) and three divides a light map by PI
const LIGHTMAP_INTENSITY = 3 * Math.PI;

// The three overview angles, then one close-up per object (DESIGN.md, Tabs)
const VIEWS: Record<View, { pos: Vec3; target: Vec3 }> = {
  iso: { pos: [5.4, 5.0, 6.2], target: [0, 1.0, 0] },
  front: { pos: [0.1, 3.0, 9.0], target: [0, 1.1, -0.2] },
  top: { pos: [0.2, 10.5, 1.6], target: [0, 0, 0] },
  fridge: { pos: [1.45, 2.5, 2.6], target: [1.45, 0.95, -1.4] }, // a little from above, to see onto the shelves
  pantry: { pos: [1.6, 2.2, 0.55], target: [1.45, 2.33, -1.6] }, // level with the cabinet over the fridge, doors open
  cooking: { pos: [0.5, 2.1, 0.9], target: [-1.62, 1.05, -0.32] }, // the range under its hood
  scanner: { pos: [1.7, 1.75, 2.4], target: [0.4, 0.85, 0.5] }, // the tablet on the table
  calendar: { pos: [0.58, 1.6, -0.55], target: [0.6, 1.58, -2.0] }, // the pin board right of the window
};
const isAngle = (view: View) => view in ANGLES;
const STUDIO_ZOOM = 1.5; // Inventory tab, on top of the fridge close-up

// Where the camera starts before the intro flight: higher, further out and swung towards the window side
const INTRO_POS: Vec3 = [2.2, 8, 10.5];

// Where each pin's anchor dot sits: on top of the object it belongs to. lift: leader length in px
const PINS: Record<Hotspot, { at: Vec3; lift: string }> = {
  fridge: { at: [1.45, 1.4, -1.36], lift: "h-7" },
  cooking: { at: [-1.62, 1.1, -0.32], lift: "h-7" },
  pantry: { at: [1.45, 2.88, -1.4], lift: "h-7" },
  scanner: { at: [0.5, 0.97, 0.75], lift: "h-10" },
  calendar: { at: [0.6, 1.88, -1.96], lift: "h-7" },
};

// How each fridge part opens: both doors of the retro fridge swing around Y on their right-hand hinge (the origin)
const FRIDGE_MOTION: Record<
  FridgePart,
  { on: "rotation" | "position"; axis: "y" | "z"; open: number; closed: number }
> = {
  Fridge_Freezer: { on: "rotation", axis: "y", open: 1.75, closed: 0 },
  Fridge_Door: { on: "rotation", axis: "y", open: 1.75, closed: 0 },
};

// The pantry doors swing open (around Y, origins on their hinges) while the camera is at the pantry
const PANTRY_MOTION = { Pantry_Door_L: -1.75, Pantry_Door_R: 1.75 };

/** The named object a hit belongs to and the pin it opens, walking up from the clicked mesh. */
function hitOf(object: Object3D | null): { name: string; hotspot: Hotspot } | null {
  for (let o = object; o; o = o.parent) {
    if (o.name.startsWith("Fridge_")) return { name: o.name, hotspot: "fridge" };
    if (o.name.startsWith("Pantry_")) return { name: o.name, hotspot: "pantry" };
    if (o.name === "Board") return { name: o.name, hotspot: "calendar" };
  }
  return null;
}

function CameraRig() {
  const camera = useThree((s) => s.camera);
  const invalidate = useThree((s) => s.invalidate);
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  const controls = useRef<ComponentRef<typeof OrbitControls>>(null);

  // The studio card changes shape between tabs: a narrow card widens the frame instead of moving the camera
  // back, and a close-up stays a close-up. Damped per frame so the zoom follows the card's width tween; a resize
  // invalidates on its own (R3F), and this asks for the next frame until the zoom has settled.
  useFrame((state, delta) => {
    const lens = state.camera as PerspectiveCameraImpl;
    const fit = Math.min(1, state.size.width / state.size.height / 1.5);
    const store = useSceneStore.getState();
    const close = Math.max(fit, 0.45);
    // The fridge studio (Inventory) frames only the fridge, still wide enough for both doors swung open
    const target = isAngle(viewOf(store)) ? fit : store.tab === "inventory" ? close * STUDIO_ZOOM : close;
    if (Math.abs(lens.zoom - target) < 1e-3) return;
    lens.zoom = MathUtils.damp(lens.zoom, target, 6, delta);
    lens.updateProjectionMatrix();
    state.invalidate();
  });

  useGSAP(
    (_, contextSafe) => {
      // View changes arrive after this function has returned, so their tweens join the context through contextSafe
      const flyTo = contextSafe!((view: View, duration = motionDuration(1.0), ease = "power2.inOut") => {
        const orbit = controls.current;
        if (!orbit) return;
        const [x, y, z] = VIEWS[view].pos;
        const [tx, ty, tz] = VIEWS[view].target;
        const tween = { duration, ease, overwrite: "auto" } as const;
        orbit.enabled = false; // its per-frame update would clamp a close-up back into the orbit limits
        gsap.to(camera.position, { x, y, z, ...tween });
        gsap.to(orbit.target, {
          x: tx,
          y: ty,
          z: tz,
          ...tween,
          onUpdate: () => {
            camera.lookAt(orbit.target);
            invalidate(); // frameloop="demand": a frame per step of the flight (both tweens share its timing)
          },
          onComplete: () => {
            orbit.enabled = isAngle(view);
            // OrbitControls sets touch-action: none; a close-up does not orbit, so a vertical swipe on a phone
            // scrolls the page (the Inventory fridge card is half the screen) while a tap still opens a door
            orbit.domElement?.style.setProperty("touch-action", orbit.enabled ? "none" : "pan-y");
          },
        });
      });

      // Intro: start high and swung round, then settle into the 3/4 view while the cards build up
      const view = viewOf(useSceneStore.getState());
      let alive = true;
      if (view === "iso" && controls.current) {
        camera.position.set(...INTRO_POS);
        controls.current.target.set(...VIEWS.iso.target);
        camera.lookAt(controls.current.target);
        invalidate();
        // Compile every shader before the flight: started cold, its first frames stalled on shader compilation
        // (~1 s worst frame measured 2026-11-21) and the camera seemed to jump
        gl.compileAsync(scene, camera)
          .catch(() => undefined)
          .then(() => alive && flyTo("iso", motionDuration(2.4), "power3.out"));
      } else {
        flyTo(view);
      }
      const off = useSceneStore.subscribe((next, prev) => {
        const to = viewOf(next);
        if (to !== viewOf(prev)) flyTo(to, motionDuration(isAngle(to) && isAngle(viewOf(prev)) ? 0.9 : 1.0));
      });
      return () => {
        alive = false;
        off();
      };
    },
    // revertOnUpdate: the camera is swapped once (makeDefault below); drop the subscription bound to the old one
    { dependencies: [camera, invalidate, gl, scene], revertOnUpdate: true },
  );

  // Orbit limits keep the camera on the open side of the room, above the floor; wide enough for Front and Top
  return (
    <>
      <PerspectiveCamera makeDefault fov={35} position={VIEWS.iso.pos} />
      <OrbitControls
        ref={controls}
        makeDefault
        enablePan={false}
        minDistance={5}
        maxDistance={13}
        minPolarAngle={0.05}
        maxPolarAngle={1.35}
        minAzimuthAngle={-0.25}
        maxAzimuthAngle={1.35}
      />
    </>
  );
}

// Anisotropic filtering: without it the floor, the worktops and the light map smeared at the camera's slant (the
// "blurry" kitchen, 2026-11-28). three clamps it to what the GPU supports
const ANISOTROPY = 16;

function setupLightMap(texture: Texture) {
  texture.flipY = false; // glTF UV convention
  texture.channel = 1; // the GLB's second UV set
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = ANISOTROPY;
  texture.needsUpdate = true;
}

// The 3D effects of 2026-12-01 (toy shader, tilt-shift, grade, fridge and board outlines with the pulse). Off for a
// lag test (2026-12-02: the page dropped to ~20 fps while the fridge outline pulsed under the refracting glass); set
// true to bring them back
const SCENE_FX = false;

// Toy look (user decision 2026-12-01): no scene lights (the light is baked), so a small shader added to every material
// draws what the bake cannot: a highlight from a fixed key light (glossy plastic and glaze) and a soft rim on the
// silhouette (chunky, clay-like shapes). It costs nothing until a frame is drawn
const TOY_GLSL = /* glsl */ `
  vec3 toyView = normalize( vViewPosition );
  vec3 toyKey = normalize( ( viewMatrix * vec4( 0.35, 1.0, 0.75, 0.0 ) ).xyz );
  float toyRim = pow( 1.0 - saturate( dot( normal, toyView ) ), 3.0 );
  float toySpec = uGloss * pow( saturate( dot( normal, normalize( toyKey + toyView ) ) ), uShine );
  totalEmissiveRadiance += toySpec + uRim * toyRim;
`;
type Look = { gloss: number; shine: number; rim: number; tint?: string };
const GLOSSY: Look = { gloss: 0.35, shine: 70, rim: 0.09 }; // enamel, glaze, plastic
const GLASS: Look = { gloss: 0.45, shine: 140, rim: 0.1 };
const FRUIT: Look = { gloss: 0.25, shine: 40, rim: 0.08 };
const SOFT: Look = { gloss: 0.06, shine: 16, rim: 0.08 }; // clay, wood, food
const NONE: Look = { gloss: 0, shine: 1, rim: 0 };
const LOOKS: Record<string, Look> = {
  SFG_Fridge_Green: GLOSSY,
  SFG_Range: GLOSSY,
  SFG_Ceramic: GLOSSY,
  SFG_Plate_Mint: GLOSSY,
  SFG_Plate_Sand: GLOSSY,
  SFG_Plate_Pink: GLOSSY,
  SFG_Sink: GLOSSY,
  SFG_Sink_In: GLOSSY,
  SFG_Shelf: GLOSSY,
  SFG_Bottle_Green: GLASS,
  SFG_Amber: GLASS,
  SFG_Black_Glass: GLASS,
  SFG_Fruit_Orange: FRUIT,
  SFG_Fruit_Red: FRUIT,
  SFG_Fruit_Green: FRUIT,
  SFG_Fruit_Yellow: FRUIT,
  SFG_Tomato: FRUIT,
  SFG_Gingham: { gloss: 0, shine: 1, rim: 0.16, tint: "#fff3dc" }, // cloth: a warm sheen at the edges, no highlight
  // Walls, floor, flat fronts and the lit parts: a grazing rim would wash whole faces, a highlight would blob the floor
  SFG_Wall: NONE,
  SFG_Checker: NONE,
  SFG_Stripes: NONE,
  SFG_Trim: NONE,
  SFG_Base: NONE,
  SFG_Cut: NONE,
  SFG_Plinth: NONE,
  SFG_Counter: NONE,
  SFG_Cab_White: NONE,
  SFG_Window_Glow: NONE,
  SFG_Screen: NONE,
  SFG_Under_Light: NONE,
  SFG_Burner_Red: NONE,
};
const toyed = new WeakSet<MeshStandardMaterial>(); // the GLB scene is cached: inject once per material

function addToyLook(material: MeshStandardMaterial) {
  if (toyed.has(material)) return;
  toyed.add(material);
  const look = LOOKS[material.name] ?? (material.metalness > 0.5 ? NONE : SOFT); // metal: the environment reflects
  const uniforms = {
    uGloss: { value: look.gloss },
    uShine: { value: look.shine },
    uRim: { value: new Color(look.tint ?? "#ffffff").multiplyScalar(look.rim) },
  };
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, uniforms);
    shader.fragmentShader = shader.fragmentShader
      .replace("#include <common>", "#include <common>\nuniform float uGloss;\nuniform float uShine;\nuniform vec3 uRim;")
      .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>\n${TOY_GLSL}`);
  };
  material.customProgramCacheKey = () => "sfg-toy";
  material.needsUpdate = true;
}

// Status colours of DESIGN.md: the fridge outline follows the score band (>= 70, 40-69, below 40), as the score card
const FRESH = "#3FA047";
const SEMI = "#F07A1A";
const SPOILED = "#E0457A";

type Parts = Record<Hotspot, Object3D[]>;
const NO_PARTS: Parts = { fridge: [], pantry: [], calendar: [], cooking: [], scanner: [] };

/** The room. Reports the meshes of each clickable object (for the outlines). */
function KitchenModel({ onParts, pulsing }: { onParts: (parts: Parts) => void; pulsing: boolean }) {
  const { scene } = useGLTF(MODEL_URL);
  const lightMap = useTexture(useIsMobile() ? LIGHTMAP_PHONE : LIGHTMAP_URL, setupLightMap);
  const fridgeLight = useRef<PointLight>(null);
  const opened = useSceneStore((s) => s.fridgeOpen);
  const pantryOpen = useSceneStore((s) => viewOf(s) === "pantry");
  const invalidate = useThree((s) => s.invalidate);
  const hover = useRef<Hotspot | null>(null);

  useEffect(() => {
    const parts: Parts = { fridge: [], pantry: [], calendar: [], cooking: [], scanner: [] };
    scene.traverse((node) => {
      const mesh = node as Mesh;
      if (!mesh.isMesh) return;
      if (SCENE_FX) addToyLook(mesh.material as MeshStandardMaterial);
      const hit = hitOf(mesh);
      if (hit) parts[hit.hotspot].push(mesh);
    });
    onParts(parts);
    invalidate();
  }, [scene, onParts, invalidate]);

  // A spoiled item makes the fridge outline breathe (its pulse): frames at 30 fps while it does (frameloop "demand")
  const pulse = useRef(0);
  useFrame((state) => {
    if (!pulsing || pulse.current) return;
    pulse.current = window.setTimeout(() => {
      pulse.current = 0;
      state.invalidate();
    }, 33);
  });
  useEffect(() => {
    invalidate();
    return () => clearTimeout(pulse.current);
  }, [pulsing, invalidate]);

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
      sharpen(material.map);
      sharpen(material.normalMap);
      material.lightMap = lightMap;
      material.lightMapIntensity = LIGHTMAP_INTENSITY;
      // Metal shows nothing but reflections. Everything else is lit by the bake already: the environment only adds a
      // faint plastic sheen there, or it brightens the room a second time (washed out, 2026-11-28)
      material.envMapIntensity = material.metalness > 0.5 ? 9 : 0.3;
    });
    invalidate(); // plain material edits are invisible to R3F: draw them once
  }, [scene, lightMap, invalidate]);

  useGSAP(
    () => {
      // frameloop="demand": the light and the doors ask for a frame per step while they move
      gsap.to(fridgeLight.current, {
        intensity: opened.length > 0 ? 0.35 : 0,
        duration: motionDuration(0.4),
        overwrite: "auto",
        onUpdate: invalidate,
      });
      for (const [name, motion] of Object.entries(FRIDGE_MOTION)) {
        const part = scene.getObjectByName(name);
        if (!part) continue;
        gsap.to(part[motion.on], {
          [motion.axis]: opened.includes(name as FridgePart) ? motion.open : motion.closed,
          duration: motionDuration(0.6),
          ease: "power3.inOut",
          overwrite: "auto",
          onUpdate: invalidate,
        });
      }
      for (const [name, open] of Object.entries(PANTRY_MOTION)) {
        const door = scene.getObjectByName(name);
        if (!door) continue;
        gsap.to(door.rotation, {
          y: pantryOpen ? open : 0,
          duration: motionDuration(0.6),
          delay: pantryOpen ? motionDuration(0.5) : 0, // once the camera is nearly there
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
        // Hover: a pointer cursor over an object a click opens. shortcut: no hover outline yet, the soft white one did
        // not show on the cream room (tested 2026-12-02); add one once its look is chosen
        onPointerMove={(e: ThreeEvent<PointerEvent>) => {
          const next = hitOf(e.object)?.hotspot ?? null;
          if (next === hover.current) return;
          hover.current = next;
          document.body.style.cursor = next ? "pointer" : "";
        }}
        onPointerOut={() => {
          hover.current = null;
          document.body.style.cursor = "";
        }}
        onClick={(e: ThreeEvent<MouseEvent>) => {
          e.stopPropagation(); // nearest hit only
          const state = useSceneStore.getState();
          const hit = hitOf(e.object);
          if (!hit) return; // any other surface: nothing
          // Facing the fridge (Inventory), each door or the freezer opens on its own click; elsewhere the fridge, the
          // pantry cabinet and the pin board open their pin's tab
          if (viewOf(state) === "fridge" && hit.name in FRIDGE_MOTION) state.toggleFridge(hit.name as FridgePart);
          else state.select(hit.hotspot);
        }}
      />
      {/* The bake was done with everything shut: once a part opens, this lights what it uncovers */}
      <pointLight ref={fridgeLight} position={[1.45, 1.1, -1.62]} intensity={0} distance={2.6} color="#f2f6ff" />
    </>
  );
}

// The pins are plain DOM beside the canvas, not drei <Html>: each <Html> owns a React root of its own, and React 19
// warned "synchronously unmount a root while rendering" and threw NotFoundError (removeChild) whenever the canvas went
// away (sign-out) or the pins re-mounted (2026-11-26). PinTracker, inside the canvas, moves them every drawn frame
const pinSlots: (HTMLDivElement | null)[] = [];
const projected = new Vector3(); // reused: no allocation inside useFrame

function PinTracker() {
  useFrame(({ camera, size }) => {
    HOTSPOT_IDS.forEach((id, i) => {
      const slot = pinSlots[i];
      if (!slot) return;
      projected.set(...PINS[id].at).project(camera);
      const x = ((projected.x + 1) / 2) * size.width;
      const y = ((1 - projected.y) / 2) * size.height;
      slot.style.transform = `translate3d(${x}px, ${y}px, 0)`;
      slot.style.display = projected.z > 1 ? "none" : ""; // behind the camera
    });
  });
  return null;
}

function Hotspots() {
  const L = useLabels();
  const select = useSceneStore((s) => s.select);
  const view = useSceneStore(viewOf);
  // The fridge studio (Inventory) has no pins: they covered the doors; its bar under the fridge has the compartments
  const studio = useSceneStore((s) => s.tab === "inventory");
  const layer = useRef<HTMLDivElement>(null);
  const pins = useRef<(HTMLDivElement | null)[]>([]);
  const [landed, setLanded] = useState(false);
  // A portrait studio card (the 32% tabs, phones) has no room for four labels: the badges keep their number
  const [compact, setCompact] = useState(false);
  useEffect(() => {
    const el = layer.current;
    if (!el) return;
    const fit = () => setCompact(el.clientWidth < el.clientHeight);
    fit();
    const watch = new ResizeObserver(fit);
    watch.observe(el);
    return () => watch.disconnect();
  }, []);

  // Entrance: the pins land one by one as the intro flight comes to rest
  useGSAP(() => {
    gsap.delayedCall(motionDuration(1.6), () => {
      setLanded(true);
      const els = pins.current.filter((el): el is HTMLDivElement => el !== null);
      if (els.length === 0) return;
      gsap.fromTo(
        els,
        { autoAlpha: 0, y: 10 },
        {
          autoAlpha: 1,
          y: 0,
          duration: motionDuration(0.5),
          stagger: 0.07,
          ease: "power3.out",
          clearProps: "transform,opacity,visibility", // hand press and dimming back to the CSS classes
        },
      );
    });
  });

  return (
    // z 21: above the phone Home card's tap-to-open overlay (z-20, AppShell), so a pin opens its own tab; below the
    // header, rail and tab bar (z-30). Only the pins take pointer events: elsewhere the drag reaches the canvas
    <div ref={layer} aria-hidden={studio} className="pointer-events-none absolute inset-0 z-[21] overflow-hidden">
      {HOTSPOT_IDS.map((id, i) => {
        const n = HOTSPOTS[id].n;
        const label = L.hotspot(id);
        const pin = PINS[id];
        const active = view === id;
        // Staging: in a close-up the other pins step back, still reachable
        const dim = !isAngle(view) && view !== "fridge" && !active;
        return (
          // The slot is moved to the projected point; the anchor dot sits on it, badge and leader line hang above
          <div
            key={id}
            ref={(el) => {
              pinSlots[i] = el;
            }}
            className="absolute left-0 top-0"
          >
            <div
              ref={(el) => {
                pins.current[i] = el;
              }}
              className={`flex -translate-x-1/2 -translate-y-full select-none flex-col items-center transition-opacity ${
                !landed || studio ? "invisible" : dim ? "opacity-60 hover:opacity-100" : ""
              }`}
            >
              <button
                type="button"
                aria-label={`${n} ${label}`}
                aria-pressed={active}
                onClick={() => select(id)}
                className={`pointer-events-auto flex h-11 cursor-pointer items-center gap-2 whitespace-nowrap rounded-full border border-black/10 p-1 text-[13px] font-medium leading-4 shadow-md transition-[transform,background-color,color] active:scale-[0.94] ${
                  compact ? "" : "pr-3.5"
                } ${active ? "bg-ink text-white" : "bg-white/95 text-ink hover:bg-white"}`}
              >
                <span
                  className={`flex size-9 items-center justify-center rounded-full text-[12px] tabular-nums ${
                    active ? "bg-white text-ink" : "bg-ink text-white"
                  }`}
                >
                  {n}
                </span>
                {compact ? null : label}
              </button>
              <span aria-hidden className={`${pin.lift} w-px bg-ink/35`} />
              <span aria-hidden className="size-2 rounded-full border-[1.5px] border-white bg-ink" />
            </div>
          </div>
        );
      })}
    </div>
  );
}

useGLTF.preload(MODEL_URL);

/** The 3D studio: fills its card, transparent so the card's soft glow shows behind the room. */
/** Outlines (user decision 2026-12-01), one layer each so their selections stay apart: the fridge in its score band
 * (breathing while something is spoiled) and the pin board in Fairly fresh orange while food is due today. Mounted
 * once the room has reported its parts, with its selection; the default screen blend makes each a soft glow */
function Outlines({ parts, band, dueToday, pulsing }: { parts: Parts; band: string | null; dueToday: boolean; pulsing: boolean }) {
  if (!SCENE_FX || !parts.fridge.length) return null;
  const glow = { edgeStrength: 7, kernelSize: KernelSize.MEDIUM, blur: true, xRay: false };
  return (
    <>
      {band ? <Outline selection={parts.fridge} selectionLayer={10} visibleEdgeColor={band} hiddenEdgeColor={band} pulseSpeed={pulsing ? 0.45 : 0} {...glow} /> : null}
      {dueToday ? <Outline selection={parts.calendar} selectionLayer={11} visibleEdgeColor={SEMI} hiddenEdgeColor={SEMI} {...glow} /> : null}
    </>
  );
}

// Tilt-shift (user decision 2026-12-01): a sharp band a little below the middle, the top and bottom softly out of
// focus, so the room reads as a miniature. Medium on a desktop, very light on a phone; only at the three overview
// angles (a close-up of the fridge or the board stays sharp)
const TILT = { desktop: 0.12, phone: 0.05 };

/** The light grade: a touch more colour and contrast. */
function Grade() {
  if (!SCENE_FX) return null;
  return (
    <>
      <HueSaturation saturation={0.08} />
      <BrightnessContrast contrast={0.05} />
    </>
  );
}

function TiltShift({ blur, samples }: { blur: number; samples: number }) {
  const effect = useRef<ComponentRef<typeof TiltShift2>>(null);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    const apply = (view: View) => {
      if (!effect.current) return;
      gsap.to(effect.current, { blur: isAngle(view) ? blur : 0, duration: motionDuration(0.6), overwrite: "auto", onUpdate: invalidate });
    };
    apply(viewOf(useSceneStore.getState()));
    return useSceneStore.subscribe((next, prev) => {
      if (viewOf(next) !== viewOf(prev)) apply(viewOf(next));
    });
  }, [blur, invalidate]);
  if (!SCENE_FX) return null;
  return <TiltShift2 ref={effect} blur={blur} taper={0.45} start={[0, 0.45]} end={[1, 0.45]} samples={samples} />;
}

export default function KitchenScene() {
  const mobile = useIsMobile();
  const items = useFoodStore((s) => s.items);
  const assessed = items.filter((i) => i.freshness !== "Unchecked");
  const score = freshnessScore(items);
  const band = assessed.length === 0 ? null : score >= 70 ? FRESH : score >= 40 ? SEMI : SPOILED;
  const pulsing = SCENE_FX && items.some((i) => i.freshness === "Rotten") && motionDuration(1) > 0; // never under reduced motion
  const dueToday = items.some((i) => i.freshness === "Semi-Fresh" || (i.freshness === "Fresh" && !!i.bestBefore && daysUntil(i.bestBefore) <= 0));
  const [parts, setParts] = useState<Parts>(NO_PARTS);
  // On a phone only Home and Inventory show the card (display: none elsewhere): stop rendering there to save battery
  const hidden = useSceneStore((s) => mobile && s.tab !== "overview" && s.tab !== "inventory");
  // "demand": the lighting is baked and the room stands still, so a frame is drawn only when something changes
  // (orbit drag, resize, camera flight, doors). Every tween that moves the scene calls invalidate()
  return (
    <>
    <Canvas
      dpr={mobile ? 1 : [1, 1.5]}
      frameloop={hidden ? "never" : "demand"}
      gl={{ alpha: true }}
      style={{ position: "absolute", inset: 0 }}
    >
      <CameraRig />

      {/* Sun, sky and bounce light are baked in Cycles (kitchen_lightmap.jpg), so there are no scene lights.
          The environment is here for reflections only (the steel), hence the low intensity. Built from a few light
          panels instead of the "apartment" preset: that one downloaded a 1.5 MB HDR from a CDN and decoded it on
          the main thread at start-up (2026-11-21) */}
      <Environment resolution={64} environmentIntensity={0.2}>
        <color attach="background" args={["#c9ccd2"]} />
        <Lightformer form="rect" intensity={3} position={[0, 4, 6]} scale={[12, 4, 1]} />
        <Lightformer form="rect" intensity={1.5} position={[-6, 2, 0]} rotation-y={Math.PI / 2} scale={[8, 3, 1]} />
        <Lightformer form="rect" intensity={1.5} position={[6, 2, 0]} rotation-y={-Math.PI / 2} scale={[8, 3, 1]} />
        <Lightformer form="circle" intensity={4} position={[0, 7, 0]} rotation-x={Math.PI / 2} scale={5} />
      </Environment>

      <KitchenModel onParts={setParts} pulsing={pulsing} />
      {/* Rendered once: the furniture does not move. Light, because the bake already darkens the contacts */}
      <ContactShadows position={[0, 0.01, 0]} scale={[4, 4]} far={1.2} blur={2.2} opacity={0.2} frames={1} />

      <PinTracker />

      {/* EffectComposer turns off the renderer's own tone mapping, so it is applied here, after Bloom.
          Neutral keeps the DESIGN.md pastels; ACES would grey them. Bloom only lifts the glowing bits (burner, hood lamp,
          the fridge rim; a lower threshold hazed the cream walls, 2026-11-28). Phones skip it: its blur chain is the most
          expensive pass. A light grade (2026-12-01): a touch more colour and contrast, so the pastels do not look flat */}
      {mobile ? (
        <EffectComposer autoClear={false}>
          <TiltShift blur={TILT.phone} samples={6} />
          <ToneMapping mode={ToneMappingMode.NEUTRAL} />
          <Outlines parts={parts} band={band} dueToday={dueToday} pulsing={pulsing} />
          <Grade />
        </EffectComposer>
      ) : (
        <EffectComposer autoClear={false}>
          <Bloom mipmapBlur luminanceThreshold={1.4} intensity={0.35} />
          <TiltShift blur={TILT.desktop} samples={10} />
          <ToneMapping mode={ToneMappingMode.NEUTRAL} />
          <Outlines parts={parts} band={band} dueToday={dueToday} pulsing={pulsing} />
          <Grade />
        </EffectComposer>
      )}
    </Canvas>
    <Hotspots />
    </>
  );
}
