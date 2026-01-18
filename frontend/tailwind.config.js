/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // UK Government Design System colors
        'gov-blue': '#1d70b8',
        'gov-blue-dark': '#003078',
        'gov-green': '#00703c',
        'gov-red': '#d4351c',
        'gov-yellow': '#ffdd00',
        'gov-grey': {
          50: '#f8f8f8',
          100: '#f3f2f1',
          200: '#e6e6e6',
          300: '#d2d2d2',
          400: '#b5b5b5',
          500: '#6f777b',
          600: '#505a5f',
          700: '#383f43',
          800: '#282d30',
          900: '#0b0c0c',
        }
      },
      fontFamily: {
        'sans': ['GDS Transport', 'Arial', 'sans-serif'],
      }
    },
  },
  plugins: [],
}