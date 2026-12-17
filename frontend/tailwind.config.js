/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        // Warm "harvest" palette: saffron / terracotta instead of green.
        brand: {
          50: "#fdf8f1",
          100: "#f9ecd8",
          200: "#f2d6ae",
          300: "#e8b97c",
          400: "#dc9749",
          500: "#cf7c28",
          600: "#b7611d",
          700: "#964a1a",
          800: "#7a3d1b",
          900: "#65331a",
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
      boxShadow: { card: "0 1px 3px rgba(45, 30, 20, 0.08), 0 8px 24px -12px rgba(45, 30, 20, 0.25)" },
    },
  },
  plugins: [],
};
