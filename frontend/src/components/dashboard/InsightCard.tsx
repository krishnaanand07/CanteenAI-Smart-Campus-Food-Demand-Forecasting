import type { ReactNode } from 'react';
import { Card, CardContent } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { cn } from '@/utils/cn';
import { ArrowUpRight, AlertTriangle, Lightbulb } from 'lucide-react';

export interface InsightCardProps {
  title: string;
  description: ReactNode;
  recommendation?: string;
  type?: 'rush' | 'warning' | 'velocity';
  badgeText?: string;
  className?: string;
}

export function InsightCard({
  title,
  description,
  recommendation,
  type = 'rush',
  badgeText = 'Illustrative Demo',
  className,
}: InsightCardProps) {
  const configs = {
    rush: {
      icon: ArrowUpRight,
      iconColor: 'text-brand-600',
      bgColor: 'bg-brand-50/60',
      borderColor: 'border-brand-200/70',
      tagColor: 'text-brand-700',
    },
    warning: {
      icon: AlertTriangle,
      iconColor: 'text-amber-600',
      bgColor: 'bg-amber-50/60',
      borderColor: 'border-amber-200/70',
      tagColor: 'text-amber-800',
    },
    velocity: {
      icon: Lightbulb,
      iconColor: 'text-blue-600',
      bgColor: 'bg-blue-50/60',
      borderColor: 'border-blue-200/70',
      tagColor: 'text-blue-800',
    },
  };

  const config = configs[type];
  const Icon = config.icon;

  return (
    <Card className={cn('p-4 space-y-2.5 bg-white border border-slate-200 shadow-xs', className)}>
      <CardContent className="p-0 space-y-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-1.5 font-semibold text-xs text-slate-800">
            <Icon className={cn('w-4 h-4', config.iconColor)} />
            <span>{title}</span>
          </div>
          {badgeText && (
            <Badge variant="neutral" size="sm" className="text-[10px] bg-slate-100 text-slate-500 font-medium">
              {badgeText}
            </Badge>
          )}
        </div>

        <div className="text-xs text-slate-600 leading-relaxed">
          {description}
        </div>

        {recommendation && (
          <div className="pt-1.5 border-t border-slate-100 text-[11px] text-slate-500 font-medium flex items-center gap-1.5">
            <span className="text-brand-600 font-semibold">Guidance:</span>
            <span>{recommendation}</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
}

