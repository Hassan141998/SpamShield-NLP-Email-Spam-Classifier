import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: "#060a10",
        acid: "#aaff00",
        acidDim: "#8fe600",
        spamRed: "#ff2b4e",
        panel: "#0d131c",
        border: "#1c2733",
      },
      fontFamily: {
        grotesk: ["'Space Grotesk'", "sans-serif"],
        mono: ["'Courier New'", "monospace"],
      },
      boxShadow: {
        acidGlow: "0 0 12px rgba(170,255,0,0.55)",
        redGlow: "0 0 10px rgba(255,43,78,0.65)",
      },
      keyframes: {
        scanline: {
          "0%": { transform: "translateY(-100%)" },
          "100%": { transform: "translateY(100%)" },
        },
        pulseGlow: {
          "0%, 100%": { opacity: "0.6" },
          "50%": { opacity: "1" },
        },
      },
      animation: {
        scanline: "scanline 1.6s linear infinite",
        pulseGlow: "pulseGlow 1.8s ease-in-out infinite",
      },
    },
  },
  plugins: [],
};
export default config;
