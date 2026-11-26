import type { ReactNode, ComponentType } from 'react';
import { Card } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { cn } from '@/utils/cn';

export interface KpiCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: ComponentType<{ className?: string }>;
  trend?: {
    value: string;
    isPositive: boolean;
  };
  badgeText?: string;
  className?: string;
  footer?: ReactNode;
}

export function KpiCard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  badgeText = 'Demo Data',
  className,
  footer,
}: KpiCardProps) {
  return (
    <Card className={cn('p-5 space-y-3 relative overflow-hidden', className)}>
      <div className="flex items-start justify-between">
        <div className="space-y-0.5">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            {title}
          </span>
          <div className="flex items-baseline gap-2 pt-1">
            <span className="text-2xl font-bold tracking-tight text-slate-900">
              {value}
            </span>
            {trend && (
              <span
                className={cn(
                  'text-xs font-bold',
                  trend.isPositive ? 'text-emerald-600' : 'text-amber-600'
                )}
              >
                {trend.isPositive ? '↑' : '↓'} {trend.value}
              </span>
            )}
          </div>
        </div>

        <div className="flex flex-col items-end gap-1.5">
          {Icon && (
            <div className="w-9 h-9 rounded-xl bg-slate-50 border border-slate-200/80 text-brand-600 flex items-center justify-center">
              <Icon className="w-4 h-4" />
            </div>
          )}
          {badgeText && (
            <Badge variant="neutral" size="sm" className="text-[10px] px-1.5 py-0 bg-slate-100/80 text-slate-500">
              {badgeText}
            </Badge>
          )}
        </div>
      </div>

      {subtitle && (
        <p className="text-xs text-slate-500 leading-normal pt-0.5">{subtitle}</p>
      )}

      {footer && <div className="pt-2 border-t border-slate-100">{footer}</div>}
    </Card>
  );
}

