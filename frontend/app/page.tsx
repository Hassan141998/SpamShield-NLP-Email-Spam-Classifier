"use client";
import { useState } from "react";
import ShieldIcon from "./components/ShieldIcon";
import ScanGauge from "./components/ScanGauge";
import ModelComparison from "./components/ModelComparison";
import BatchScan from "./components/BatchScan";
import History from "./components/History";
import WordCloudPanel from "./components/WordCloudPanel";
import { classifyEmail, ClassifyResponse } from "./lib/api";

type Tab = "scan" | "batch" | "history" | "wordcloud";

function renderHighlighted(text: string, suspicious: ClassifyResponse["suspicious_words"]) {
  if (!suspicious || suspicious.length === 0) return text;
  const sorted = [...suspicious].sort((a, b) => a.start - b.start);
  const parts: React.ReactNode[] = [];
  let cursor = 0;
  sorted.forEach((s, i) => {
    if (s.start > cursor) parts.push(text.slice(cursor, s.start));
    parts.push(
      <span key={i} className="suspicious">
        {text.slice(s.start, s.end)}
        <span className="tooltip">{s.reason}</span>
      </span>
    );
    cursor = s.end;
  });
  if (cursor < text.length) parts.push(text.slice(cursor));
  return parts;
}

export default function Home() {
  const [tab, setTab] = useState<Tab>("scan");
  const [subject, setSubject] = useState("");
  const [body, setBody] = useState("");
  const [selectedModel, setSelectedModel] = useState<string>("");
  const [scanning, setScanning] = useState(false);
  const [result, setResult] = useState<ClassifyResponse | null>(null);
  const [error, setError] = useState("");

  async function handleScan() {
    if (!body.trim()) {
      setError("Please paste the email body first.");
      return;
    }
    setError("");
    setScanning(true);
    setResult(null);
    try {
      const data = await classifyEmail(subject, body, selectedModel || undefined);
      // small delay so the scan animation is visible
      setTimeout(() => {
        setResult(data);
        setScanning(false);
      }, 700);
    } catch (e: any) {
      setError(e.message || "Scan failed. Is the backend running?");
      setScanning(false);
    }
  }

  return (
    <main className="max-w-5xl mx-auto px-4 py-10">
      <header className="flex items-center gap-4 mb-8">
        <ShieldIcon scanning={scanning} spam={result ? result.label === "spam" : null} />
        <div>
          <h1 className="text-3xl font-bold text-acid font-mono-cw tracking-tight">SpamShield</h1>
          <p className="text-gray-400 text-sm">NLP email spam classifier — TF-IDF/NB · LSTM · DistilBERT</p>
        </div>
      </header>

      <nav className="flex gap-2 mb-6 flex-wrap">
        {(["scan", "batch", "history", "wordcloud"] as Tab[]).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 rounded-md text-sm font-mono-cw uppercase tracking-wide border ${
              tab === t ? "border-acid text-acid shadow-acidGlow" : "border-border text-gray-400"
            }`}
          >
            {t}
          </button>
        ))}
      </nav>

      {tab === "scan" && (
        <div className="space-y-6">
          <div className="bg-panel border border-border rounded-xl p-5">
            <input
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              placeholder="Subject..."
              className="w-full bg-bg border border-border rounded-md px-3 py-2 mb-3 text-gray-100 focus:outline-none focus:border-acid"
            />
            <textarea
              value={body}
              onChange={(e) => setBody(e.target.value)}
              placeholder="Paste email body here..."
              rows={8}
              className="w-full bg-bg border border-border rounded-md px-3 py-2 text-gray-100 focus:outline-none focus:border-acid font-mono-cw text-sm"
            />
            <div className="flex justify-between items-center mt-3 flex-wrap gap-2">
              <select
                value={selectedModel}
                onChange={(e) => setSelectedModel(e.target.value)}
                className="bg-bg border border-border rounded px-2 py-1 text-sm text-gray-300"
              >
                <option value="">Ensemble (all models)</option>
                <option value="tfidf_nb">TF-IDF + Naive Bayes</option>
                <option value="lstm">LSTM</option>
                <option value="distilbert">DistilBERT</option>
              </select>
              <button
                onClick={handleScan}
                disabled={scanning}
                className="px-6 py-2 rounded-md bg-acid text-black font-bold hover:shadow-acidGlow disabled:opacity-50 relative overflow-hidden scan-overlay-btn"
              >
                {scanning ? "Scanning..." : "Scan Email"}
              </button>
            </div>
            {error && <div className="text-spamRed mt-3 text-sm">{error}</div>}
          </div>

          {scanning && (
            <div className="scan-overlay bg-panel border border-acid rounded-xl p-8 text-center text-acid font-mono-cw">
              Analyzing email content...
            </div>
          )}

          {result && !scanning && (
            <div className="space-y-6">
              <div className="flex flex-col md:flex-row gap-6 items-center bg-panel border border-border rounded-xl p-6">
                <div
                  className={`text-2xl font-bold font-mono-cw ${
                    result.label === "spam" ? "text-spamRed" : "text-acid"
                  }`}
                >
                  {result.label === "spam" ? "SPAM 🚫" : "LEGITIMATE ✅"}
                </div>
                <ScanGauge confidence={result.confidence} label={result.label} />
              </div>

              <div className="bg-panel border border-border rounded-xl p-6">
                <h3 className="text-acid font-semibold mb-3 font-mono-cw">HIGHLIGHTED CONTENT</h3>
                <p className="whitespace-pre-wrap leading-relaxed text-gray-200 text-sm">
                  {renderHighlighted(`${subject}\n${body}`, result.suspicious_words)}
                </p>
              </div>

              <div className="bg-panel border border-border rounded-xl p-6">
                <h3 className="text-acid font-semibold mb-3 font-mono-cw">MODEL COMPARISON</h3>
                <ModelComparison comparison={result.model_comparison} modelUsed={result.model_used} />
              </div>
            </div>
          )}
        </div>
      )}

      {tab === "batch" && <BatchScan />}
      {tab === "history" && <History />}
      {tab === "wordcloud" && <WordCloudPanel />}
    </main>
  );
}
