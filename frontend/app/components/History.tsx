"use client";
import { useEffect, useState } from "react";
import { getHistory, reportFalsePositive } from "../lib/api";

export default function History() {
  const [rows, setRows] = useState<any[]>([]);
  const [filter, setFilter] = useState("all");
  const [loading, setLoading] = useState(false);

  async function load() {
    setLoading(true);
    try {
      const data = await getHistory(filter);
      setRows(data.history);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filter]);

  async function handleReport(scanId: number) {
    await reportFalsePositive(scanId);
    alert("Reported as false positive — added to retraining queue.");
  }

  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

  return (
    <div className="bg-panel border border-border rounded-xl p-5">
      <div className="flex justify-between items-center mb-3 flex-wrap gap-2">
        <h3 className="text-acid font-semibold font-mono-cw">SCAN HISTORY</h3>
        <div className="flex gap-2 items-center">
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            className="bg-bg border border-border rounded px-2 py-1 text-sm text-gray-300"
          >
            <option value="all">All</option>
            <option value="spam">Spam only</option>
            <option value="legitimate">Legitimate only</option>
          </select>
          <a
            href={`${apiUrl}/api/history/export`}
            className="text-xs px-3 py-1 border border-acid text-acid rounded hover:shadow-acidGlow"
          >
            Export CSV
          </a>
        </div>
      </div>
      {loading ? (
        <div className="text-gray-500 text-sm">Loading...</div>
      ) : (
        <div className="max-h-80 overflow-y-auto space-y-2">
          {rows.length === 0 && <div className="text-gray-500 text-sm">No scans yet.</div>}
          {rows.map((r) => (
            <div key={r.id} className="flex justify-between items-center border-b border-border py-2 text-sm">
              <div className="truncate max-w-[45%] text-gray-300">{r.subject_preview}</div>
              <div className={r.result === "spam" ? "text-spamRed" : "text-acid"}>
                {r.result?.toUpperCase()} · {Math.round((r.confidence || 0) * 100)}%
              </div>
              <div className="text-gray-500 text-xs">{r.model_used}</div>
              <button
                onClick={() => handleReport(r.id)}
                className="text-xs text-gray-400 hover:text-spamRed underline"
              >
                Report FP
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
