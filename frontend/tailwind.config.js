/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          50: '#f0f4fa',
          100: '#dce5f2',
          200: '#b8cbe5',
          300: '#8ba8d3',
          400: '#5b81be',
          500: '#3962a6',
          600: '#294c8a',
          700: '#1f3b6e',
          800: '#162c54',
          900: '#0f1f3d',
          950: '#091329',
        },
        brand: {
          purple: '#6d28d9',
          violet: '#7c3aed',
          indigo: '#4f46e5',
          lightPurple: '#f5f3ff',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
      boxShadow: {
        soft: '0 4px 20px -2px rgba(15, 31, 61, 0.06)',
        card: '0 10px 30px -5px rgba(15, 31, 61, 0.08)',
      },
    },
  },
  plugins: [],
};
