"use client";
import { useState } from "react";
import { batchScan } from "../lib/api";

export default function BatchScan() {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState("");

  async function handleScan() {
    if (!file) return;
    setLoading(true);
    setError("");
    try {
      const data = await batchScan(file);
      setResult(data);
    } catch (e: any) {
      setError(e.message || "Batch scan failed");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="bg-panel border border-border rounded-xl p-5">
      <h3 className="text-acid font-semibold mb-3 font-mono-cw">BATCH SCAN (.csv / .txt)</h3>
      <div className="flex gap-3 items-center flex-wrap">
        <input
          type="file"
          accept=".csv,.txt"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
          className="text-sm text-gray-300"
        />
        <button
          onClick={handleScan}
          disabled={!file || loading}
          className="px-4 py-2 rounded-md bg-acid text-black font-bold hover:shadow-acidGlow disabled:opacity-40"
        >
          {loading ? "Scanning..." : "Scan Batch"}
        </button>
      </div>
      {error && <div className="text-spamRed mt-3">{error}</div>}
      {result && (
        <div className="mt-4">
          <div className="text-sm text-gray-300 mb-2">
            {result.total} emails — <span className="text-spamRed">{result.spam_count} spam</span> /{" "}
            <span className="text-acid">{result.legitimate_count} legitimate</span>
          </div>
          <div className="max-h-64 overflow-y-auto space-y-2">
            {result.results.map((r: any) => (
              <div key={r.scan_id} className="flex justify-between border-b border-border py-1 text-sm">
                <span className="truncate max-w-[60%] text-gray-300">{r.subject || "(no subject)"}</span>
                <span className={r.label === "spam" ? "text-spamRed" : "text-acid"}>
                  {r.label.toUpperCase()} · {Math.round(r.confidence * 100)}%
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
