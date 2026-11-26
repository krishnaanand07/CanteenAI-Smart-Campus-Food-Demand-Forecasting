import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Card, CardContent } from '@/components/ui/Card';
import { Flame, Home, ArrowLeft } from 'lucide-react';

export function NotFoundPage() {
  return (
    <div className="min-h-screen bg-canvas flex flex-col items-center justify-center p-4 selection:bg-brand-100 selection:text-brand-900">
      <div className="w-full max-w-md text-center">
        {/* Brand Logo */}
        <Link to="/" className="inline-flex items-center gap-2 mb-6 group">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-brand-500 text-white shadow-sm ring-2 ring-brand-500/20 group-hover:bg-brand-600 transition-colors">
            <Flame className="w-5 h-5 fill-current" />
          </div>
          <span className="text-xl font-bold tracking-tight text-slate-900">
            Canteen<span className="text-brand-500">AI</span>
          </span>
        </Link>

        <Card className="shadow-lg border-slate-200">
          <CardContent className="p-8 space-y-4">
            <span className="inline-block text-5xl font-black text-slate-300 tracking-tight">
              404
            </span>
            <h1 className="text-xl font-bold text-slate-900">Page Not Found</h1>
            <p className="text-xs text-slate-500 leading-relaxed max-w-sm mx-auto">
              The page you are looking for does not exist or may have been relocated.
              Please verify the address or return to the main landing page.
            </p>

            <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-2.5">
              <Link to="/" className="w-full sm:w-auto">
                <Button
                  variant="primary"
                  size="sm"
                  leftIcon={<Home className="w-3.5 h-3.5" />}
                  className="w-full"
                >
                  Return to Home
                </Button>
              </Link>
              <Button
                variant="outline"
                size="sm"
                leftIcon={<ArrowLeft className="w-3.5 h-3.5" />}
                onClick={() => window.history.back()}
                className="w-full sm:w-auto"
              >
                Go Back
              </Button>
            </div>
          </CardContent>
        </Card>

        <p className="mt-6 text-xs text-slate-400">
          CanteenAI • Campus Demand Forecasting
        </p>
      </div>
    </div>
  );
}

