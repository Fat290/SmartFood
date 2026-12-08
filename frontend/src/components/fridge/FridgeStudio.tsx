"use client";

import { Refrigerator } from "lucide-react";
import { useTranslations } from "next-intl";
import { CompartmentBar } from "@/components/fridge/CompartmentBar";
import { InventoryList } from "@/components/fridge/InventoryList";
import { PreservationInspector } from "@/components/fridge/PreservationInspector";
import { useFoodStore } from "@/store/useFoodStore";
import { useSceneStore } from "@/store/useSceneStore";

/** The Fridge tab (v6, 2026-12-05): zone tiles that filter, the food list with its actions, and how to open the fridge
 * in the room. The food picked (in the list, or a Home "Check" button) opens its Preservation Inspector under its own
 * row; a second tap closes it (user decision 2026-12-05: at the foot of the list it was out of sight). */
export function FridgeStudio() {
  const t = useTranslations("fridge");
  const items = useFoodStore((s) => s.items);
  const loading = useFoodStore((s) => s.isLoading);
  const picked = useSceneStore((s) => s.inspected);
  const setPicked = useSceneStore((s) => s.inspect);
  const item = items.find((i) => i.id === picked);

  return (
    <div className="flex flex-col gap-3">
      <div className="px-2">
        <CompartmentBar />
      </div>
      <InventoryList
        items={items}
        selectedId={item?.id ?? null}
        onSelect={(id) => setPicked(id === item?.id ? null : id)}
        detail={item ? <PreservationInspector item={item} /> : null}
        loading={loading}
      />
      <p className="mx-2 flex items-center gap-2.5 rounded-2xl bg-lime/40 px-3 py-2.5 text-[13px] font-medium leading-5">
        <Refrigerator size={16} strokeWidth={1.5} aria-hidden className="shrink-0" />
        {t("doorHint")}
      </p>
    </div>
  );
}
