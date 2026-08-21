import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        deadlock: {
          bg: "#0a0a0f",
          surface: "#12121a",
          border: "#1e1e2e",
          primary: "#6366f1",
          success: "#22c55e",
          warning: "#f59e0b",
          danger: "#ef4444",
          mismatch: "#f43f5e",
          reality: "#3b82f6",
          belief: "#a855f7",
          action: "#22d3ee",
        },
      },
    },
  },
  plugins: [],
};
export default config;
