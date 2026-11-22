"use client";

import dynamic from "next/dynamic";

/** The 3D kitchen inside the studio card. WebGL cannot render on the server, hence ssr: false. */
export const KitchenCanvas = dynamic(() => import("./KitchenScene"), { ssr: false });
