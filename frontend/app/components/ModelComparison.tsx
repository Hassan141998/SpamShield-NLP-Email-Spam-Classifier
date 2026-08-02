"use client";
import { ModelResult } from "../lib/api";

const LABELS: Record<string, string> = {
  tfidf_nb: "TF-IDF + Naive Bayes",
  lstm: "LSTM",
  distilbert: "DistilBERT",
  heuristic_fallback: "Heuristic (no model trained)",
};

export default function ModelComparison({ comparison, modelUsed }: { comparison: Record<string, ModelResult>; modelUsed: string }) {
  const entries = Object.entries(comparison);
  return (
    <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 w-full">
      {entries.map(([key, result]) => {
        const active = key === modelUsed;
        const unavailable = result.unavailable || result.confidence === null;
        const isSpam = result.label === "spam";
        return (
          <div
            key={key}
            className={`rounded-lg border p-3 font-mono-cw ${
              active ? "border-acid shadow-acidGlow" : "border-border"
            } bg-panel`}
          >
            <div className="text-xs uppercase tracking-wide text-gray-400">{LABELS[key] || key}</div>
            {unavailable ? (
              <div className="text-sm text-gray-500 mt-2">model not trained yet</div>
            ) : (
              <>
                <div className={`text-lg font-bold mt-1 ${isSpam ? "text-spamRed" : "text-acid"}`}>
                  {result.label?.toUpperCase()}
                </div>
                <div className="text-sm text-gray-300">{Math.round((result.confidence || 0) * 100)}% confidence</div>
              </>
            )}
          </div>
        );
      })}
    </div>
  );
}
