import type { Metadata } from "next";
import { Privacy } from "@/components/ui/Privacy";

export const metadata: Metadata = {
  title: "Privacy policy · Smart Food Guardian",
  description: "What Smart Food Guardian stores, who receives data and how to delete it",
};

/** Public (no AuthGate): Google's sign-in screen links here, and people read it before they have an account. */
export default function PrivacyPage() {
  return <Privacy />;
}
