import type { Metadata, Viewport } from "next";
import { Be_Vietnam_Pro, Doto } from "next/font/google";
import { THEME_SCRIPT } from "@/lib/themeScript";
import { Providers } from "./providers";
import "./globals.css";

// Be Vietnam Pro (user decision 2026-12-09, was Plus Jakarta Sans): drawn for Vietnamese, so stacked marks (ệ, ữ, ặ)
// stay clear and even at 12-13 px. Not variable: only the weights the app uses
const sans = Be_Vietnam_Pro({
  variable: "--font-sans-face",
  subsets: ["latin", "vietnamese"],
  weight: ["300", "400", "500", "600", "700"],
});

// Dot-matrix numerals for the figures (DESIGN.md rule 2); never for words
const doto = Doto({
  variable: "--font-doto",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Smart Food Guardian",
  description: "See what is fresh in your fridge and what to use or throw out first",
};

export const viewport: Viewport = {
  themeColor: "#f3f3f1", // applyTheme() (lib/theme.ts) switches it to the dark canvas
  viewportFit: "cover", // draw under the notch and home indicator; the shell pads with env(safe-area-inset-*)
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    // suppressHydrationWarning: THEME_SCRIPT adds the `dark` class before React loads
    <html lang="en" className={`${sans.variable} ${doto.variable} h-full antialiased`} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      {/* Browser extensions add attributes to <body> before React loads (seen: __processed_…__="true"); this only
          silences that one-level attribute mismatch, real hydration bugs below still report */}
      <body className="min-h-full" suppressHydrationWarning>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
