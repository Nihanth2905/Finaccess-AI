/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#effcf6",
          100: "#d8f6e8",
          600: "#13804f",
          700: "#106642",
          900: "#124c35"
        }
      }
    }
  },
  plugins: []
};
