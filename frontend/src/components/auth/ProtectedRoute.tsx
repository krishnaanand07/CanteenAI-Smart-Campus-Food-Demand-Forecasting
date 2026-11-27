import React, { useEffect, useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '@/context/AuthContext';
import { Spinner } from '@/components/ui/LoadingState';

export function ProtectedRoute({ children }: { children: React.ReactElement }) {
  const { isAuthenticated, isLoading } = useAuth();
  const location = useLocation();
  const [isSlowWake, setIsSlowWake] = useState(false);

  useEffect(() => {
    if (!isLoading) {
      setIsSlowWake(false);
      return;
    }
    const timer = window.setTimeout(() => setIsSlowWake(true), 3500);
    return () => window.clearTimeout(timer);
  }, [isLoading]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-canvas flex flex-col items-center justify-center gap-3 px-4 text-center">
        <Spinner size="lg" variant="brand" />
        <p className="text-xs font-medium text-slate-600">Verifying session...</p>
        {isSlowWake && (
          <p className="text-[11px] text-slate-400 max-w-xs">
            Waking up the backend server after inactivity. This can take 30–50 seconds on first load.
          </p>
        )}
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location }} />;
  }

  return children;
}
