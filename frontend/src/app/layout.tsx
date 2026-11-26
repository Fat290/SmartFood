import type { Metadata, Viewport } from "next";
import { Doto, Plus_Jakarta_Sans } from "next/font/google";
import { Providers } from "./providers";
import "./globals.css";

const jakarta = Plus_Jakarta_Sans({
  variable: "--font-jakarta",
  subsets: ["latin", "vietnamese"],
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
  themeColor: "#f3f3f1",
  viewportFit: "cover", // draw under the notch and home indicator; the shell pads with env(safe-area-inset-*)
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className={`${jakarta.variable} ${doto.variable} h-full antialiased`}>
      {/* Browser extensions add attributes to <body> before React loads (seen: __processed_…__="true"); this only
          silences that one-level attribute mismatch, real hydration bugs below still report */}
      <body className="min-h-full" suppressHydrationWarning>
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
