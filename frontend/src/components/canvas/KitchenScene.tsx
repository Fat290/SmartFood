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
import { Bloom, EffectComposer, ToneMapping } from "@react-three/postprocessing";
import { ToneMappingMode } from "postprocessing";
import { useEffect, useRef, useState, type ComponentRef } from "react";
import {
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

// Built and exported by scripts/build_kitchen_scene.py (run in Blender). That script and the numbers below
// share one coordinate system: metres, Y up, room x -5..5, z -3..4 (open front), walls 3.2 high.
const MODEL_URL = "/models/kitchen_scene.glb";
const LIGHTMAP_URL = "/models/kitchen_lightmap.jpg";
// The bake stores lighting / 3 (LIGHTMAP_RANGE in the build script) and three divides a light map by PI
const LIGHTMAP_INTENSITY = 3 * Math.PI;

// The three overview angles, then one close-up per object (DESIGN.md, Tabs)
const VIEWS: Record<View, { pos: Vec3; target: Vec3 }> = {
  iso: { pos: [7.75, 8.4, 9.2], target: [-0.35, 1.2, -0.4] },
  front: { pos: [0.2, 4.6, 14.2], target: [0, 1.1, -0.5] },
  top: { pos: [0.4, 16.5, 2.6], target: [0, 0, -0.2] },
  fridge: { pos: [3.0, 2.5, 1.6], target: [3.0, 0.95, -2.4] }, // from above, to see into the freezer drawer
  pantry: { pos: [-1.7, 1.6, 1.0], target: [-4.9, 1.32, 0.2] },
  cooking: { pos: [2.9, 2.4, 1.9], target: [1.18, 0.95, -0.6] },
  scanner: { pos: [-1.7, 2.0, 1.6], target: [-0.2, 1.0, -0.55] },
  calendar: { pos: [-2.3, 1.75, 2.7], target: [-4.96, 1.7, 2.0] },
};
const isAngle = (view: View) => view in ANGLES;
const STUDIO_ZOOM = 1.5; // Inventory tab, on top of the fridge close-up

// Where the camera starts before the intro flight: higher, further out and swung towards the window side
const INTRO_POS: Vec3 = [3.5, 13, 17];

// Where each pin's anchor dot sits: on top of the object it belongs to. lift: leader length in px, longer for the
// scanner so its badge clears the stove's in the 3/4 view (the two objects share the island)


const PINS: Record<Hotspot, { at: Vec3; lift: string }> = {
  fridge: { at: [3.0, 1.86, -2.2], lift: "h-7" },
  cooking: { at: [1.55, 1.0, -0.7], lift: "h-7" },
  pantry: { at: [-4.8, 1.85, -0.2], lift: "h-7" },
  scanner: { at: [-0.7, 1.05, -0.4], lift: "h-16" },
};

// How each fridge part opens. The doors swing around Y (their origin is the hinge); the freezer slides out along z.
const FRIDGE_MOTION: Record<
  FridgePart,
  { on: "rotation" | "position"; axis: "y" | "z"; open: number; closed: number }
> = {
  Fridge_Door_L: { on: "rotation", axis: "y", open: -1.75, closed: 0 },
  Fridge_Door_R: { on: "rotation", axis: "y", open: 1.75, closed: 0 },
  Fridge_Drawer: { on: "position", axis: "z", open: -1.94, closed: -2.39 },
};

/** Name of the fridge object a hit belongs to, walking up from the clicked mesh. */
function fridgeObjectOf(object: Object3D | null) {
  for (let o = object; o; o = o.parent) if (o.name.startsWith("Fridge_")) return o.name;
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
        minDistance={9}
        maxDistance={22}
        minPolarAngle={0.05}
        maxPolarAngle={1.35}
        minAzimuthAngle={-0.25}
        maxAzimuthAngle={1.35}
      />
    </>
  );
}

function setupLightMap(texture: Texture) {
  texture.flipY = false; // glTF UV convention
  texture.channel = 1; // the GLB's second UV set
  texture.colorSpace = SRGBColorSpace;
  texture.needsUpdate = true;
}

function KitchenModel() {
  const { scene } = useGLTF(MODEL_URL);
  const lightMap = useTexture(LIGHTMAP_URL, setupLightMap);
  const fridgeLight = useRef<PointLight>(null);
  const opened = useSceneStore((s) => s.fridgeOpen);
  const invalidate = useThree((s) => s.invalidate);

  useEffect(() => {
    scene.traverse((node) => {
      const mesh = node as Mesh;
      if (!mesh.isMesh) return;
      const material = mesh.material as MeshStandardMaterial;
      material.lightMap = lightMap;
      material.lightMapIntensity = LIGHTMAP_INTENSITY;
      // Metal shows nothing but reflections, and the environment is kept dim for everything else
      if (material.metalness > 0.5) material.envMapIntensity = 9;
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
    },
    { dependencies: [opened, scene, invalidate] },
  );

  return (
    <>
      <primitive
        object={scene}
        onClick={(e: ThreeEvent<MouseEvent>) => {
          e.stopPropagation(); // nearest hit only
          const state = useSceneStore.getState();
          const name = fridgeObjectOf(e.object);
          if (!name) return; // any other surface: nothing
          // Facing the fridge (Inventory), each door or the freezer opens on its own click; elsewhere the fridge
          // opens the Inventory tab
          if (viewOf(state) === "fridge" && name in FRIDGE_MOTION) state.toggleFridge(name as FridgePart);
          else state.select("fridge");
        }}
      />
      {/* The bake was done with everything shut: once a part opens, this lights what it uncovers */}
      <pointLight ref={fridgeLight} position={[3, 1.1, -2.62]} intensity={0} distance={2.6} color="#f2f6ff" />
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
export default function KitchenScene() {
  const mobile = useIsMobile();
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

      <KitchenModel />
      {/* Rendered once: the furniture does not move. Light, because the bake already darkens the contacts */}
      <ContactShadows position={[0, 0.01, 0.5]} scale={[10, 7]} far={1.2} blur={2.2} opacity={0.2} frames={1} />

      <PinTracker />

      {/* EffectComposer turns off the renderer's own tone mapping, so it is applied here, after Bloom.
          Neutral keeps the DESIGN.md pastels; ACES would grey them. Phones skip Bloom (the LED glow): its blur
          chain is the most expensive pass */}
      {mobile ? (
        <EffectComposer>
          <ToneMapping mode={ToneMappingMode.NEUTRAL} />
        </EffectComposer>
      ) : (
        <EffectComposer>
          <Bloom mipmapBlur luminanceThreshold={1.1} intensity={0.6} />
          <ToneMapping mode={ToneMappingMode.NEUTRAL} />
        </EffectComposer>
      )}
    </Canvas>
    <Hotspots />
    </>
  );
}
