"use client";
import { useEffect, useState } from "react";
import { getWordcloud } from "../lib/api";

export default function WordCloudPanel() {
  const [image, setImage] = useState<string | null>(null);
  const [keywords, setKeywords] = useState<{ word: string; weight: number }[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getWordcloud(50)
      .then((data) => {
        setImage(data.image_base64);
        setKeywords(data.keywords || []);
      })
      .finally(() => setLoading(false));
  }, []);

  const maxWeight = Math.max(1, ...keywords.map((k) => k.weight));

  return (
    <div className="bg-panel border border-border rounded-xl p-5">
      <h3 className="text-acid font-semibold mb-3 font-mono-cw">TOP 50 SPAM KEYWORDS</h3>
      {loading ? (
        <div className="text-gray-500 text-sm">Loading...</div>
      ) : image ? (
        <img src={`data:image/png;base64,${image}`} alt="Spam word cloud" className="rounded-lg w-full" />
      ) : keywords.length > 0 ? (
        <div className="flex flex-wrap gap-2 justify-center py-4">
          {keywords.map((k) => (
            <span
              key={k.word}
              style={{ fontSize: `${12 + (k.weight / maxWeight) * 28}px` }}
              className="text-acid font-mono-cw"
              title={`weight: ${k.weight}`}
            >
              {k.word}
            </span>
          ))}
        </div>
      ) : (
        <div className="text-gray-500 text-sm">
          No dataset found. Run <code>python data/generate_sample_dataset.py</code> on the backend first.
        </div>
      )}
    </div>
  );
}
