"use client";

export default function ScanGauge({ confidence, label }: { confidence: number; label: string }) {
  const pct = Math.round(confidence * 100);
  const isSpam = label === "spam";
  const color = isSpam ? "#ff2b4e" : "#aaff00";
  const radius = 70;
  const circumference = Math.PI * radius; // half circle
  const offset = circumference * (1 - pct / 100);

  return (
    <div className="flex flex-col items-center">
      <svg width="180" height="100" viewBox="0 0 180 100">
        <path
          d="M10 90 A70 70 0 0 1 170 90"
          fill="none"
          stroke="#1c2733"
          strokeWidth="14"
          strokeLinecap="round"
        />
        <path
          d="M10 90 A70 70 0 0 1 170 90"
          fill="none"
          stroke={color}
          strokeWidth="14"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          style={{ filter: `drop-shadow(0 0 6px ${color})`, transition: "stroke-dashoffset 0.6s ease" }}
        />
      </svg>
      <div className="-mt-8 text-3xl font-bold font-mono-cw" style={{ color }}>
        {pct}%
      </div>
      <div className="text-xs uppercase tracking-widest text-gray-400 mt-1">spam probability</div>
    </div>
  );
}
