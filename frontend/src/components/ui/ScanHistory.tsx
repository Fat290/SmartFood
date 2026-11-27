"use client";

import { Bone } from "@/components/ui/Skeleton";
import { useRef } from "react";
import { useQuery } from "@tanstack/react-query";
import { useFormatter, useTranslations } from "next-intl";
import { CardHead } from "@/components/ui/OverviewBento";
import { visionListScansOptions } from "@/lib/api/generated/@tanstack/react-query.gen";
import { popIn, useGSAP } from "@/lib/motion";

/** The three latest scans with their photo, under the Scanner (moved from the dropped 3D Kitchen tab, 2026-11-22). */
export function ScanHistory() {
  const t = useTranslations("focus");
  const c = useTranslations("common");
  const format = useFormatter();
  const scans = useQuery(visionListScansOptions({ query: { limit: 3 } }));
  const root = useRef<HTMLElement>(null);
  // The thumbnails pop in once they load, and again when a new scan joins them
  useGSAP(() => void (scans.data?.length && popIn(".scan-thumb", { stagger: 0.07 })), { dependencies: [scans.data?.[0]?.id], scope: root });
  return (
    <section ref={root} aria-label={t("scanHistory")} className="flex flex-col gap-2">
      <CardHead title={t("scanHistory")} lead={scans.data?.length ? t("latestScans") : t("noScans")} />
      {scans.data?.length ? (
        <ul className="grid grid-cols-3 gap-1">
          {scans.data.map((s) => (
            <li key={s.id} className="scan-thumb flex flex-col gap-1.5 rounded-2xl bg-tile p-1.5">
              {/* eslint-disable-next-line @next/next/no-img-element -- remote Cloudinary / local media thumbnail */}
              <img src={s.image_url} alt="" className="aspect-4/3 w-full rounded-xl object-cover" />
              <span className="px-1 pb-0.5 text-[12px] font-medium leading-4 text-body">
                {format.dateTime(new Date(s.created_at), { day: "numeric", month: "short" })} · {s.status === "done" ? t("items", { count: s.item_count }) : t(`scanStatus.${s.status}`)}
              </span>
            </li>
          ))}
        </ul>
      ) : scans.isPending ? (
        <span role="status" aria-label={c("loading")} className="skeleton-in grid grid-cols-3 gap-1">
          {[0, 1, 2].map((k) => (
            <Bone key={k} i={k} className="aspect-4/3 rounded-2xl" />
          ))}
        </span>
      ) : null}
    </section>
  );
}
