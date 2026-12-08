import { Box3, CircleGeometry, CylinderGeometry, Group, Mesh, MeshBasicMaterial, MeshStandardMaterial, PlaneGeometry, PointLight, SphereGeometry, Vector3, type Object3D } from "three";
import { gsap, motionDuration } from "@/lib/motion";

// Touching things in the room (user decision 2026-12-07): the model tags each prop with what a tap does (`react` in
// the glTF extras, set in the .blend on the prop's mesh or on the empty that holds its parts), so a new prop needs no
// code. One-shot reactions are skipped under reduced motion; switches (oven door, hood lamp, tap, toast) still work.

type Draw = () => void;
type Rest = { x: number; y: number; z: number; rx: number; ry: number; rz: number; sx: number; sy: number; sz: number };

/** The prop a tap on `object` plays with: the nearest node the model tagged, or none. */
export function reactorOf(object: Object3D | null) {
  for (let o = object; o; o = o.parent) if (o.userData.react) return o;
  return null;
}

/** Where the node stood when it was first touched: every reaction starts from and returns to it. */
function restOf(node: Object3D): Rest {
  const p = node.position, r = node.rotation, s = node.scale;
  return (node.userData.rest ??= { x: p.x, y: p.y, z: p.z, rx: r.x, ry: r.y, rz: r.z, sx: s.x, sy: s.y, sz: s.z });
}
const busy = (node: Object3D) => gsap.isTweening(node.position) || gsap.isTweening(node.rotation) || gsap.isTweening(node.scale);
const part = (node: Object3D, word: string) => {
  let found: Object3D | null = null;
  node.traverse((o) => void (!found && o !== node && o.name.includes(word) && (found = o)));
  return found as Object3D | null;
};

function bounce(node: Object3D, draw: Draw) {
  const r = restOf(node);
  const squash = (wide: number, tall: number, duration: number, ease = "power1.out") =>
    ({ x: r.sx * wide, y: r.sy * tall, z: r.sz * wide, duration, ease });
  gsap
    .timeline({ onUpdate: draw })
    .to(node.scale, squash(1.1, 0.86, 0.09))
    .to(node.scale, squash(0.94, 1.1, 0.12))
    .to(node.position, { y: r.y + 0.05, duration: 0.16, ease: "power2.out" }, "<")
    .to(node.position, { y: r.y, duration: 0.15, ease: "power2.in" })
    .to(node.scale, squash(1.08, 0.9, 0.07))
    .to(node.scale, squash(1, 1, 0.4, "elastic.out(1, 0.45)"));
}

/** A swing that dies out, around one local axis: a plant rocking in its pot, a picture on its nail. */
function rock(node: Object3D, axis: "x" | "z", from: number, degrees: number, draw: Draw) {
  const a = (degrees * Math.PI) / 180;
  gsap.to(node.rotation, {
    keyframes: [a, -a * 0.65, a * 0.4, -a * 0.2, 0].map((v) => ({ [axis]: from + v, duration: 0.22, ease: "sine.inOut" })),
    onUpdate: draw,
  });
}

const WHITE = () => new MeshBasicMaterial({ color: "#ffffff", transparent: true, opacity: 0, depthWrite: false, toneMapped: false });
const at = new Vector3();
const box = new Box3();

/** What the reactions need beside the model: steam, the tap's stream, the hood lamp. Returns the cleanup. */
export function prepare(scene: Object3D, draw: Draw) {
  const extra = new Group();
  scene.add(extra);

  // Steam: five puffs that rise from wherever they are sent
  const puffGeometry = new SphereGeometry(1, 12, 8);
  const puffs = [0, 1, 2, 3, 4].map(() => new Mesh(puffGeometry, WHITE()));
  extra.add(...puffs);
  const steam = (from: Vector3) =>
    puffs.forEach((puff, i) => {
      gsap.killTweensOf([puff.position, puff.scale, puff.material]);
      puff.position.copy(from);
      puff.scale.setScalar(0.02);
      const delay = i * 0.14;
      gsap.to(puff.position, { x: from.x + (i % 2 ? 0.03 : -0.03), y: from.y + 0.32, duration: 1.3, delay, ease: "power1.out", onUpdate: draw });
      gsap.to(puff.scale, { x: 0.07, y: 0.07, z: 0.07, duration: 1.3, delay });
      gsap.fromTo(puff.material, { opacity: 0 }, { keyframes: [{ opacity: 0.45, duration: 0.35 }, { opacity: 0, duration: 0.95 }], delay });
    });

  // The tap's stream: a thin column that grows down from the nozzle to the basin
  const water = new Mesh(new CylinderGeometry(0.011, 0.013, 1, 10).translate(0, -0.5, 0), new MeshBasicMaterial({ color: "#9fd4ee", transparent: true, opacity: 0.8, toneMapped: false }));
  water.visible = false;
  extra.add(water);

  // The sink floods (user decision 2026-12-08): while the tap runs the water rises in Sink_Basin; at the rim it spills
  // over the room side (+x: the sink stands against the left wall) as a thin sheet, and a puddle spreads on the floor.
  // Tap off: the basin drains and the puddle dries
  const RIM = 0.043, BOTTOM = 0.055, FLOOR = 0.006; // the basin's wall and bottom thickness; the puddle's height, m
  const FILL = 8, DRAIN = 4; // s
  scene.updateWorldMatrix(true, true);
  const basin = scene.getObjectByName("Sink_Basin");
  const lo = new Vector3(), hi = new Vector3(1, 1, 1);
  if (basin) {
    box.setFromObject(basin);
    scene.worldToLocal(lo.copy(box.min));
    scene.worldToLocal(hi.copy(box.max));
  }
  const empty = lo.y + BOTTOM, full = hi.y + 0.003;
  const midZ = (lo.z + hi.z) / 2, length = hi.z - lo.z - RIM * 2;
  const wet = new MeshStandardMaterial({ color: "#bfe4f2", emissive: "#6fa9c4", emissiveIntensity: 0.45, roughness: 0.05, transparent: true, opacity: 0.6, depthWrite: false });
  const film = wet.clone(); // the sheet and the puddle are thin: mostly clear, with the room's gleam
  film.opacity = 0.34;
  film.emissiveIntensity = 0.2;
  const pool = new Mesh(new PlaneGeometry(hi.x - lo.x - RIM * 2, length).rotateX(-Math.PI / 2), wet);
  pool.position.set((lo.x + hi.x) / 2, empty, midZ);
  const lip = new Mesh(new PlaneGeometry(RIM + 0.012, length - 0.08).rotateX(-Math.PI / 2), wet);
  lip.position.set(hi.x - RIM / 2 + 0.006, full, midZ);
  const fall = new Mesh(new PlaneGeometry(length - 0.08, 1).translate(0, -0.5, 0).rotateY(Math.PI / 2), film); // hangs from its top edge
  fall.position.set(hi.x + 0.012, full, midZ);
  const spill = new Group().add(lip, fall);
  const puddle = new Mesh(new CircleGeometry(1, 40).rotateX(-Math.PI / 2), film.clone());
  puddle.position.set(hi.x + 0.22, FLOOR, midZ);
  puddle.scale.set(0.001, 1, 0.001);
  pool.visible = spill.visible = puddle.visible = false;
  extra.add(pool, spill, puddle);
  /** The tap was opened or shut: fill and spill, or drain and dry. */
  const flood = (on: boolean) => {
    gsap.killTweensOf([pool.position, fall.scale, puddle.scale, puddle.material]);
    const level = (pool.position.y - empty) / (full - empty); // 0 empty, 1 at the rim
    pool.visible = true;
    gsap.to(pool.position, {
      y: on ? full : empty,
      duration: motionDuration(on ? FILL * (1 - level) : DRAIN * level),
      ease: on ? "none" : "power1.in",
      onUpdate: () => {
        if (on && !gsap.isTweening(water.scale)) water.scale.y = water.position.y - pool.position.y; // the stream ends on the water
        draw();
      },
      onComplete: () => {
        pool.visible = on;
        if (!on) return;
        spill.visible = puddle.visible = true;
        fall.position.y = full;
        fall.scale.y = 0.001;
        puddle.material.opacity = film.opacity;
        gsap.to(fall.scale, { y: full - FLOOR, duration: motionDuration(0.45), ease: "power2.in", onUpdate: draw });
        gsap.to(puddle.scale, { x: 0.34, z: 0.46, duration: motionDuration(5), delay: motionDuration(0.45), ease: "power2.out", onUpdate: draw });
      },
    });
    if (on || !spill.visible) return;
    // Shut: the sheet's top edge falls to the floor, then the puddle dries
    gsap.to(fall.scale, { y: 0.001, duration: motionDuration(0.35), ease: "power2.in", onUpdate: () => void (fall.position.y = FLOOR + fall.scale.y), onComplete: () => void (spill.visible = false) });
    gsap.to(puddle.material, { opacity: 0, duration: motionDuration(DRAIN), onUpdate: draw, onComplete: () => void ((puddle.visible = false), puddle.scale.set(0.001, 1, 0.001)) });
  };

  // The hood's lamp over the hob (the bake has no such light: it only adds while it is on)
  const lamp = new PointLight("#ffd9a8", 0, 1.8);
  extra.add(lamp);

  // Toast waits down in the toaster: the model has it popped up, where its baked light is right
  scene.traverse((o) => void (typeof o.userData.drop === "number" && !o.userData.down && ((o.position.y -= o.userData.drop), (o.userData.down = true))));

  // The wall clock shows the real time (hands modelled at 12, turning around the wall's normal)
  const clock = scene.getObjectByName("Grp_Clock");
  const hands = () => {
    const now = new Date();
    const minutes = now.getMinutes() + now.getSeconds() / 60;
    return { hour: (-((now.getHours() % 12) + minutes / 60) / 12) * Math.PI * 2, minute: (-minutes / 60) * Math.PI * 2 };
  };
  const tick = () => {
    const hour = clock && part(clock, "Hour"), minute = clock && part(clock, "Minute");
    if (!hour || !minute || gsap.isTweening(minute.rotation)) return;
    const t = hands();
    hour.rotation.z = t.hour;
    minute.rotation.z = t.minute;
    draw();
  };
  tick();
  const timer = setInterval(tick, 30_000);

  const still = () => motionDuration(1) === 0;

  /** Play the reaction of a tagged node. */
  const play = (node: Object3D) => {
    const kind = node.userData.react as string;
    const r = restOf(node);
    // Switches first: they work under reduced motion too (their tweens then take no time)
    if (kind === "oven") {
      node.userData.on = !node.userData.on;
      return void gsap.to(node.rotation, { x: node.userData.on ? r.rx + (node.userData.open ?? 1.2) : r.rx, duration: motionDuration(0.7), ease: "power3.inOut", overwrite: "auto", onUpdate: draw });
    }
    if (kind === "hood") {
      node.userData.on = !node.userData.on;
      node.getWorldPosition(at);
      scene.worldToLocal(at);
      lamp.position.copy(at);
      return void gsap.to(lamp, { intensity: node.userData.on ? 0.9 : 0, duration: motionDuration(0.3), overwrite: "auto", onUpdate: draw });
    }
    if (kind === "tap") {
      node.userData.on = !node.userData.on;
      const nozzle = part(node, "Nozzle") ?? node;
      box.setFromObject(nozzle);
      scene.worldToLocal(at.set((box.min.x + box.max.x) / 2, box.min.y, (box.min.z + box.max.z) / 2));
      water.position.copy(at);
      water.visible = true;
      gsap.to(water.scale, { y: node.userData.on ? (basin ? at.y - pool.position.y : (node.userData.stream ?? 0.35)) : 0.001, duration: motionDuration(0.25), ease: "power2.in", overwrite: "auto", onUpdate: draw, onComplete: () => void (water.visible = !!node.userData.on) });
      // `stream`, not `drop`: a `drop` lowers the node at start-up (the toast), which sank the whole tap out of sight
      node.traverse((o) => void (o.name.includes("Handle") && gsap.to(o.rotation, { y: node.userData.on ? 0.7 : 0, duration: motionDuration(0.25), overwrite: "auto" })));
      if (basin) flood(node.userData.on);
      return;
    }
    if (kind === "toaster") {
      const lever = part(node, "Lever");
      const slices: Object3D[] = [];
      node.traverse((o) => void (typeof o.userData.drop === "number" && slices.push(o)));
      if (!slices.length || slices.some((s) => gsap.isTweening(s.position))) return;
      const up = !slices[0].userData.down; // popped: a tap pushes it back down; down: the lever goes, then it pops
      const timeline = gsap.timeline({ onUpdate: draw });
      if (!up && lever) timeline.to(lever.position, { y: "-=0.03", duration: motionDuration(0.15), yoyo: true, repeat: 1, repeatDelay: motionDuration(0.7) });
      slices.forEach((s) => {
        timeline.to(s.position, { y: s.position.y + (up ? -1 : 1) * s.userData.drop, duration: motionDuration(up ? 0.25 : 0.35), ease: up ? "power2.in" : "back.out(3)" }, up ? 0 : motionDuration(0.85));
        s.userData.down = up;
      });
      return;
    }
    if (still() || busy(node)) return;
    if (kind === "sway") return rock(node, "z", r.rz, 5, draw);
    if (kind === "swing") return rock(node, node.userData.axis === "z" ? "z" : "x", node.userData.axis === "z" ? r.rz : r.rx, node.userData.amp ?? 6, draw);
    if (kind === "spin") return void gsap.fromTo(node.rotation, { y: r.ry }, { y: r.ry + Math.PI * 2, duration: 1, ease: "power2.inOut", onUpdate: draw });
    if (kind === "twist") return void gsap.to(node.rotation, { z: r.rz - Math.PI / 2, duration: 0.25, yoyo: true, repeat: 1, repeatDelay: 0.3, ease: "power2.inOut", onUpdate: draw });
    if (kind === "nudge") {
      const [x, , z] = (node.userData.out as number[] | undefined) ?? [0, 0, 1];
      return void gsap.to(node.position, { x: r.x + x * 0.03, z: r.z + z * 0.03, duration: 0.09, yoyo: true, repeat: 1, ease: "power2.out", onUpdate: draw });
    }
    if (kind === "clock") {
      const minute = part(node, "Minute"), hour = part(node, "Hour");
      if (!minute || !hour || gsap.isTweening(minute.rotation)) return;
      const t = hands(); // the hands race once round and settle back on the time
      gsap.fromTo(minute.rotation, { z: t.minute + Math.PI * 4 }, { z: t.minute, duration: 1.4, ease: "power3.out", onUpdate: draw });
      gsap.fromTo(hour.rotation, { z: t.hour + Math.PI * 2 }, { z: t.hour, duration: 1.4, ease: "power3.out" });
      return;
    }
    bounce(node, draw);
    if (kind === "kettle") {
      box.setFromObject(node);
      steam(scene.worldToLocal(at.set((box.min.x + box.max.x) / 2, box.max.y, (box.min.z + box.max.z) / 2)).clone());
    }
  };

  return {
    play,
    dispose: () => {
      clearInterval(timer);
      scene.remove(extra);
      extra.traverse((o) => void (o as Mesh).geometry?.dispose());
    },
  };
}
