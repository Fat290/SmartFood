import type { Metadata } from "next";
import { NotFound } from "@/components/ui/NotFound";

export const metadata: Metadata = { title: "404 · Smart Food Guardian" };

export default function NotFoundPage() {
  return <NotFound />;
}
