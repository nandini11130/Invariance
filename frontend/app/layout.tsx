import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Invariant — Governance & Remediation Tower",
  description: "Zero-trust OMS-to-WMS NACK triage and remediation control tower.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
