"use client";

export default function ShieldIcon({ scanning, spam }: { scanning: boolean; spam: boolean | null }) {
  const color = spam === null ? "#aaff00" : spam ? "#ff2b4e" : "#aaff00";
  return (
    <svg
      width="72"
      height="72"
      viewBox="0 0 100 100"
      className={scanning ? "animate-pulseGlow" : ""}
      style={{ filter: `drop-shadow(0 0 10px ${color})` }}
    >
      <path
        d="M50 5 L90 20 V50 C90 75 72 92 50 98 C28 92 10 75 10 50 V20 Z"
        fill="none"
        stroke={color}
        strokeWidth="4"
      />
      {spam === true && (
        <path d="M35 35 L65 65 M65 35 L35 65" stroke={color} strokeWidth="6" strokeLinecap="round" />
      )}
      {spam === false && (
        <path d="M32 52 L45 65 L70 38" stroke={color} strokeWidth="6" fill="none" strokeLinecap="round" strokeLinejoin="round" />
      )}
    </svg>
  );
}
