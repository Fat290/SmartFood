import { Suspense } from "react";
import { AppShell } from "@/components/ui/AppShell";
import { AuthGate } from "@/components/ui/SignIn";

/** The only route: the sign-in screen, or the rail, pill nav, the 3D studio card and the active tab. */
export default function HomePage() {
  return (
    // Suspense: shelf life, the date and the calendar read today's date, so this renders per request, not at prerender
    <Suspense fallback={null}>
      <AuthGate>
        <AppShell />
      </AuthGate>
    </Suspense>
  );
}
