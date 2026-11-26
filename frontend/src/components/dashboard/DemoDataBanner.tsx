import { useState } from 'react';
import { Info, X } from 'lucide-react';
import { Badge } from '@/components/ui/Badge';

export interface DemoDataBannerProps {
  isDemo?: boolean;
}

export function DemoDataBanner({ isDemo = false }: DemoDataBannerProps) {
  const [isDismissed, setIsDismissed] = useState(false);

  if (!isDemo || isDismissed) return null;

  return (
    <div className="mb-6 p-3.5 rounded-xl bg-slate-900 text-white shadow-sm flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 text-xs">
      <div className="flex items-center gap-2.5">
        <div className="p-1.5 rounded-lg bg-slate-800 text-brand-400 shrink-0">
          <Info className="w-4 h-4" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <span className="font-semibold text-white">Offline Fallback Mode</span>
            <Badge variant="brand" size="sm" className="bg-brand-500/20 text-brand-300 border-brand-500/30">
              Demo Sample
            </Badge>
          </div>
          <p className="text-slate-300 text-[11px] mt-0.5 leading-normal">
            Backend API unreachable. Displaying illustrative campus metrics until live server connection is restored.
          </p>
        </div>
      </div>

      <button
        type="button"
        onClick={() => setIsDismissed(true)}
        className="self-end sm:self-center p-1 text-slate-400 hover:text-white rounded-md hover:bg-slate-800 transition-colors"
        aria-label="Dismiss banner"
      >
        <X className="w-4 h-4" />
      </button>
    </div>
  );
}
