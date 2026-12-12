import type { Metadata } from "next";
import "./globals.css";
import "./research.css";

const title = "FinReplay OS · Evidence before confidence";
const description = "Replay Apple and Microsoft share forecasts from dated disclosures, test rounding sensitivity and explore 30 historical cases.";

export const metadata: Metadata = {
  metadataBase: new URL("https://finreplay-evidence.limingrui2.chatgpt.site"),
  title,
  description,
  openGraph: {
    type: "website",
    title,
    description,
    images: [{ url: "/og.png", width: 1200, height: 630, alt: "Current pace versus holding the balance. At the third quarter, projecting the current pace beats holding the balance in all five Apple years. For Microsoft in the same fiscal years, only two wins survive uncertainty from rounded disclosures." }],
  },
  twitter: {
    card: "summary_large_image",
    title,
    description,
    images: ["/og.png"],
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
