import type { Metadata } from "next";
import "./globals.css";
import "./research.css";

const title = "FinReplay OS · Evidence before confidence";
const description = "Replay Apple’s year-end share forecasts using the filings available at each date. Explore 30 historical cases, compare results and download the evidence.";

export const metadata: Metadata = {
  metadataBase: new URL("https://finreplay-evidence.limingrui2.chatgpt.site"),
  title,
  description,
  openGraph: {
    type: "website",
    title,
    description,
    images: [{ url: "/og.png", width: 1731, height: 909, alt: "FinReplay OS public read-only evidence" }],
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
