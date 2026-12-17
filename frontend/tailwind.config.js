/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        leaf: {
          50: "#f1f8f1",
          100: "#ddeedd",
          200: "#bcdcbc",
          300: "#8fc390",
          400: "#5da35f",
          500: "#3d8741",
          600: "#2c6b32",
          700: "#25562a",
          800: "#204524",
          900: "#1b3920",
        },
        earth: {
          50: "#faf7f2",
          100: "#f1e9dc",
          200: "#e2d1b8",
          300: "#cfb28a",
          400: "#bb905f",
          500: "#a97a48",
          600: "#91613b",
          700: "#764c32",
          800: "#61402e",
          900: "#513728",
        },
      },
      fontFamily: {
        sans: [
          "Inter",
          "Segoe UI",
          "system-ui",
          "-apple-system",
          "Roboto",
          "Noto Sans Tamil",
          "Noto Sans Devanagari",
          "sans-serif",
        ],
      },
      boxShadow: { card: "0 1px 3px rgba(20, 45, 24, 0.08), 0 8px 24px -12px rgba(20, 45, 24, 0.25)" },
    },
  },
  plugins: [],
};
