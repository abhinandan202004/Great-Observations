import type { Metadata } from "next";
import { JetBrains_Mono, Manrope, Silkscreen } from "next/font/google";
import { Suspense } from "react";
import "./globals.css";
import { CurrentNav, NavLinks } from "./nav";
import { SignalStream } from "./ops-motion";

// Self-hosted at build time by next/font: no request to Google from the browser.
const silkscreen = Silkscreen({
  weight: "400",
  subsets: ["latin"],
  variable: "--font-silkscreen",
});
const manrope = Manrope({ subsets: ["latin"], variable: "--font-manrope" });
const jetbrains = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains",
});

export const metadata: Metadata = {
  title: "InfraWatch",
  description:
    "Unified observability, incident management and root cause analysis.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={`${silkscreen.variable} ${manrope.variable} ${jetbrains.variable}`}
    >
      <body>
        <header className="site-header">
          {/* The path is unknown while a page with a dynamic id prerenders: same links, unmarked. */}
          <Suspense fallback={<NavLinks path={null} />}>
            <CurrentNav />
          </Suspense>
        </header>
        {/* Shown only when the page is an observability one (main[data-theme="ops"]). */}
        <SignalStream />
        {children}
      </body>
    </html>
  );
}
