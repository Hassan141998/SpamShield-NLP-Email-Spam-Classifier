const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type SuspiciousWord = {
  word: string;
  reason: string;
  start: number;
  end: number;
  category: string;
};

export type ModelResult = {
  label: string | null;
  confidence: number | null;
  unavailable?: boolean;
};

export type ClassifyResponse = {
  scan_id: number;
  label: string;
  confidence: number;
  model_used: string;
  suspicious_words: SuspiciousWord[];
  model_comparison: Record<string, ModelResult>;
};

export async function classifyEmail(subject: string, body: string, model?: string): Promise<ClassifyResponse> {
  const res = await fetch(`${API_URL}/api/classify-email`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ subject, body, model }),
  });
  if (!res.ok) throw new Error(`Classify failed: ${res.status}`);
  return res.json();
}

export async function batchScan(file: File, model?: string) {
  const formData = new FormData();
  formData.append("file", file);
  const url = new URL(`${API_URL}/api/batch-scan`);
  if (model) url.searchParams.set("model", model);
  const res = await fetch(url.toString(), { method: "POST", body: formData });
  if (!res.ok) throw new Error(`Batch scan failed: ${res.status}`);
  return res.json();
}

export async function getHistory(filter = "all", limit = 100) {
  const res = await fetch(`${API_URL}/api/history?filter=${filter}&limit=${limit}`);
  if (!res.ok) throw new Error(`History failed: ${res.status}`);
  return res.json();
}

export async function reportFalsePositive(scanId: number) {
  const res = await fetch(`${API_URL}/api/report-false-positive`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ scan_id: scanId }),
  });
  if (!res.ok) throw new Error(`Report failed: ${res.status}`);
  return res.json();
}

export async function getWordcloud(topN = 50) {
  const res = await fetch(`${API_URL}/api/wordcloud?top_n=${topN}`);
  if (!res.ok) throw new Error(`Wordcloud failed: ${res.status}`);
  return res.json();
}

export async function getModelsStatus() {
  const res = await fetch(`${API_URL}/api/models/status`);
  if (!res.ok) throw new Error(`Models status failed: ${res.status}`);
  return res.json();
}
