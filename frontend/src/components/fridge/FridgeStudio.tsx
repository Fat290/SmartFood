"use client";

import { useState, type ReactNode } from "react";
import { ExpiringPriority, priorityOf } from "@/components/fridge/ExpiringPriority";
import { HealthCard } from "@/components/fridge/HealthCard";
import { InventoryList } from "@/components/fridge/InventoryList";
import { PreservationInspector } from "@/components/fridge/PreservationInspector";
import { compartmentOf } from "@/components/fridge/compartments";
import { byUrgency, useFoodStore } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

/** Fridge Preservation Studio (the Inventory tab, 2026-11-21), the right side of the 42 / 58 split: the fridge's
 * health and what to use first, the food list with its quick actions, and the Preservation Inspector of the food
 * picked in the list. The 3D studio card on the left zooms into the compartment picked by pin or chip. */
export function FridgeStudio({ switcher }: { switcher: ReactNode }) {
  const items = useFoodStore((s) => s.items);
  const compartment = useSceneStore((s) => s.compartment);
  const [picked, setPicked] = useState<string | null>(null);
  const inFridge = items.filter((i) => i.location !== "Pantry");
  const scope = compartment ? items.filter((i) => compartmentOf(i) === compartment) : inFridge;
  // The inspected food: the one picked, else the most urgent of the compartment (or of the fridge)
  const fallback = priorityOf(scope)[0] ?? [...scope].sort(byUrgency)[0];
  const item = items.find((i) => i.id === picked) ?? fallback;

  return (
    <div className="flex flex-col gap-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <HealthCard items={scope} />
        <ExpiringPriority items={scope} onPick={setPicked} />
      </div>
      <InventoryList items={items} selectedId={item?.id ?? null} onSelect={setPicked} switcher={switcher} />
      <PreservationInspector item={item} />
    </div>
  );
}
