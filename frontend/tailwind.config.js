/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        canvas: '#F8FAFC',
        surface: '#FFFFFF',
        brand: {
          50: '#F0FDF4',
          100: '#EAF5EF',
          200: '#C7E8D8',
          300: '#94D4B5',
          400: '#48B884',
          500: '#16865A', // Primary brand accent
          600: '#126E4A', // Hover
          700: '#0E573B',
          800: '#0B422D',
          900: '#072E1F',
        },
        slate: {
          850: '#151F32',
          950: '#0B0F19',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
      },
      boxShadow: {
        card: '0 1px 3px 0 rgba(15, 23, 42, 0.05), 0 1px 2px -1px rgba(15, 23, 42, 0.05)',
        'card-hover': '0 4px 6px -1px rgba(15, 23, 42, 0.07), 0 2px 4px -2px rgba(15, 23, 42, 0.05)',
        dropdown: '0 10px 15px -3px rgba(15, 23, 42, 0.08), 0 4px 6px -4px rgba(15, 23, 42, 0.04)',
      },
      borderRadius: {
        'card': '0.625rem', // 10px
      }
    },
  },
  plugins: [],
}

