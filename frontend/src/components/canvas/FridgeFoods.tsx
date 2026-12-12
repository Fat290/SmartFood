"use client";

import { createPortal, useFrame, useThree } from "@react-three/fiber";
import { useGLTF } from "@react-three/drei";
import { Suspense, useEffect, useMemo, useRef, useState } from "react";
import { AnimationMixer, LoopOnce, type AnimationAction, type Group, type Mesh, type Object3D } from "three";
import { motionDuration } from "@/lib/motion";
import { useFoodStore } from "@/store/useFoodStore";
import { restock, type Slot } from "./foodModels";
import type { KitchenParts } from "./parts";

/** Draco decoder on our own server: the default fetches it from a CDN, which the CSP forbids. */
export const DRACO = "/draco/";

/** One food on its shelf. A new one waits outside until its door is open and is then put in; one that was used or
 * thrown away is taken out, unless nobody can see it. */
function Food({ slot, parts, onMove, onGone }: { slot: Slot; parts: KitchenParts; onMove: () => void; onGone: (key: string) => void }) {
  const { scene, animations } = useGLTF(`/models/foods/${slot.model}.glb`, DRACO);
  const invalidate = useThree((s) => s.invalidate);
  const group = useRef<Group>(null);
  const waiting = useRef(slot.fresh);
  const action = useRef<AnimationAction | null>(null);
  const [body, mixer] = useMemo(() => {
    const copy = scene.clone();
    copy.traverse((o) => {
      const mesh = o as Mesh;
      if (mesh.isMesh) mesh.castShadow = mesh.receiveShadow = !(mesh.material as { transparent?: boolean }).transparent;
    });
    return [copy, new AnimationMixer(copy)];
  }, [scene]);

  useEffect(() => {
    onMove(); // it throws a shadow now
    return () => void mixer.stopAllAction();
  }, [mixer, onMove]);
  useEffect(invalidate, [slot.leaving, invalidate]);

  useFrame((_, delta) => {
    const open = parts.isOpen(slot.area.door);
    const play = (clip: string) => {
      action.current?.stop();
      action.current = mixer.clipAction(animations.find((a) => a.name === clip)!).reset().setLoop(LoopOnce, 1).play();
      action.current.clampWhenFinished = true;
    };
    if (slot.leaving && action.current?.getClip().name !== "Take_Out") {
      if (!open || waiting.current) return onGone(slot.key);
      play("Take_Out");
    } else if (waiting.current && open) {
      waiting.current = false;
      play("Drop_In");
    }
    group.current!.visible = !waiting.current;
    if (!action.current?.isRunning()) return;
    mixer.update(motionDuration(1) === 0 ? 60 : Math.min(delta, 1 / 15));
    onMove();
    if (slot.leaving && !action.current.isRunning()) onGone(slot.key);
  });

  return (
    <group ref={group} position={slot.at} rotation-y={slot.area.front === 1 ? 0 : Math.PI} userData={{ food: slot.id ?? undefined }}>
      <primitive object={body} />
    </group>
  );
}

/** The household's food in the 3D fridge, each in its own compartment. */
export function FridgeFoods({ kitchen, parts, onMove }: { kitchen: Object3D; parts: KitchenParts; onMove: () => void }) {
  const items = useFoodStore((s) => (s.isLoading || s.error ? null : s.items));
  const [shown, setShown] = useState<{ items: typeof items; slots: Slot[] }>({ items: null, slots: [] });
  // Adjusted while rendering, not in an effect: the slots follow the list, but remember where everything stood
  if (items && items !== shown.items) setShown({ items, slots: restock(shown.items && shown.slots, items) });
  const gone = useMemo(() => (key: string) => setShown((s) => ({ ...s, slots: s.slots.filter((slot) => slot.key !== key) })), []);

  return shown.slots.map((slot) => (
    <Suspense key={slot.key} fallback={null}>
      {createPortal(<Food slot={slot} parts={parts} onMove={onMove} onGone={gone} />, (slot.area.node && kitchen.getObjectByName(slot.area.node)) || kitchen, undefined)}
    </Suspense>
  ));
}
