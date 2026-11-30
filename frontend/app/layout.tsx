import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "QGENIX — Question Bank Generator",
  description:
    "Upload PDF or DOCX course material and generate a validated question bank with answers, explanations, and PDF export.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="h-full antialiased">
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
