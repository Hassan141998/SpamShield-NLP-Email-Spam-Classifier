import "./globals.css";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "SpamShield — NLP Email Spam Classifier",
  description: "Scan emails for spam using TF-IDF/NB, LSTM, and DistilBERT models.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-bg">{children}</body>
    </html>
  );
}
