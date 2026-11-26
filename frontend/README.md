# CanteenAI – Frontend Application

Modern React + TypeScript + Vite + Tailwind CSS dashboard application for CanteenAI – Smart Campus Food Demand Forecasting.

## Architecture

```text
frontend/
├── public/
├── src/
│   ├── assets/               # Static icons, logos, and illustrations
│   ├── components/
│   │   ├── common/           # Shared components (PageHeader, Container)
│   │   ├── layout/           # Global layout shells (Sidebar, TopNav)
│   │   └── ui/               # Atomic UI primitives (Button, Input, Select, Card, Badge, Modal, etc.)
│   ├── pages/                # Application views (to be populated in Phase 3)
│   ├── layouts/              # AppLayout wrappers
│   ├── hooks/                # Custom React hooks
│   ├── services/             # API client & backend service bridges
│   ├── context/              # Global state providers
│   ├── utils/                # Utility helpers (cn class merge, formatters)
│   ├── styles/               # Global CSS & Tailwind directives
│   ├── App.tsx               # Component & Design System showcase
│   └── main.tsx              # Application mount point
├── .env.example
├── package.json
└── README.md
```

## Design System Foundations

- **Background Canvas**: `#F8FAFC`
- **Surface / Cards**: `#FFFFFF` with `rounded-card` (10px) and soft shadow
- **Primary Text**: Dark Charcoal `#0F172A` / `#1E293B`
- **Secondary Text**: Slate `#64748B`
- **Primary Brand Accent**: Sage / Emerald Green (`#16865A`, hover: `#126E4A`)
- **Accent Light Tint**: `#EAF5EF` (Used for navigation highlights and subtle badges)
- **Border**: `#E2E8F0`

## Development Scripts

```bash
# Install dependencies
npm install

# Start Vite development server
npm run dev

# Run TypeScript compilation and build production bundle
npm run build

# Preview production build locally
npm run preview
```

