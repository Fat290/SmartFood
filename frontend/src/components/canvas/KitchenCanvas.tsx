"use client";

import dynamic from "next/dynamic";
import { FridgeSketch } from "@/components/ui/Skeleton";

/** The 3D kitchen inside the studio card. WebGL cannot render on the server, hence ssr: false. */
export const KitchenCanvas = dynamic(() => import("./KitchenScene"), {
  ssr: false,
  // The scene's code is the biggest chunk of the app: draw the fridge outline in its place until it arrives
  loading: () => (
    <span className="skeleton-in absolute inset-0 flex items-center justify-center">
      <FridgeSketch className="h-40" />
    </span>
  ),
});
