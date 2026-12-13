/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Esploro brand: ink #14324f (800), gold accent #b79b52
        primary: {
          50: '#f2f5f8',
          100: '#e1e8ef',
          200: '#c3d1df',
          300: '#96afc6',
          400: '#5f84a6',
          500: '#3a6189',
          600: '#24486d',
          700: '#1b3c5e',
          800: '#14324f',
          900: '#0f263d',
          950: '#091827',
        },
        gold: {
          400: '#c9b277',
          500: '#b79b52',
          600: '#9a8142',
        },
      },
    },
  },
  plugins: [],
}
