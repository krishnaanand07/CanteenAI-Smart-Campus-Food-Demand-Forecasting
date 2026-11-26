import { lazy, Suspense } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { AuthProvider } from '@/context/AuthContext';
import { ProtectedRoute } from '@/components/auth/ProtectedRoute';
import { Spinner } from '@/components/ui/LoadingState';
import { LandingPage } from '@/pages/Landing';
import { LoginPage } from '@/pages/Login';
import { SignupPage } from '@/pages/Signup';
import { NotFoundPage } from '@/pages/NotFound';

// Lazy-load authenticated dashboard views to keep initial public bundle lightweight
const OverviewPage = lazy(() =>
  import('@/pages/dashboard/Overview').then((m) => ({ default: m.OverviewPage }))
);
const ForecastPage = lazy(() =>
  import('@/pages/dashboard/Forecast').then((m) => ({ default: m.ForecastPage }))
);
const PerformancePage = lazy(() =>
  import('@/pages/dashboard/Performance').then((m) => ({ default: m.PerformancePage }))
);

function DashboardLoader() {
  return (
    <div className="min-h-screen bg-canvas flex flex-col items-center justify-center gap-3">
      <Spinner size="lg" variant="brand" />
      <p className="text-xs font-medium text-slate-500">Loading workspace...</p>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Suspense fallback={<DashboardLoader />}>
          <Routes>
            {/* Public Routes */}
            <Route path="/" element={<LandingPage />} />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/signup" element={<SignupPage />} />

            {/* Three Protected Primary Dashboard Routes */}
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <OverviewPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard/forecast"
              element={
                <ProtectedRoute>
                  <ForecastPage />
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard/performance"
              element={
                <ProtectedRoute>
                  <PerformancePage />
                </ProtectedRoute>
              }
            />

            {/* Catch-all 404 Route */}
            <Route path="*" element={<NotFoundPage />} />
          </Routes>
        </Suspense>
      </BrowserRouter>
    </AuthProvider>
  );
}
