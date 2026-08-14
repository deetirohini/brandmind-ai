/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        twitter: "#1d9bf0",
        linkedin: "#0a66c2",
        instagram: "#e1306c",
        threads: "#000000",
      },
    },
  },
  plugins: [],
};
