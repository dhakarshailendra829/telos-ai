export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        severity: {
          low: "#4ade80",
          medium: "#facc15",
          high: "#fb923c",
          critical: "#ef4444",
        },
      },
    },
  },
  plugins: [],
};
