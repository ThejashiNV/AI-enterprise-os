import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Agent status vocabulary — reused across the Mission Live View.
        status: {
          pending: "#64748b",
          running: "#2563eb",
          done: "#16a34a",
          failed: "#dc2626",
          waiting: "#d97706",
        },
      },
    },
  },
  plugins: [],
};

export default config;
