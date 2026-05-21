import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: ["class"],
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        background: "#080A0F",
        panel: "#111827",
        line: "#263244",
        cyan: "#22D3EE",
        lime: "#A3E635",
      },
      boxShadow: {
        glow: "0 0 36px rgba(34, 211, 238, 0.14)",
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
};

export default config;
