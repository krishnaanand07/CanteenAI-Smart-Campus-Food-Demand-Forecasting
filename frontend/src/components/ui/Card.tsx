import type { HTMLAttributes } from 'react';
import { cn } from '@/utils/cn';

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  variant?: 'default' | 'flat' | 'subtle';
  isHoverable?: boolean;
}

export function Card({
  className,
  variant = 'default',
  isHoverable = false,
  children,
  ...props
}: CardProps) {
  const variants = {
    default: 'bg-white border border-slate-200 shadow-card',
    flat: 'bg-white border border-slate-200',
    subtle: 'bg-slate-50/70 border border-slate-200/80',
  };

  return (
    <div
      className={cn(
        'rounded-card transition-all duration-150',
        variants[variant],
        isHoverable && 'hover:shadow-card-hover hover:border-slate-300',
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardHeader({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn('p-5 border-b border-slate-100 flex flex-col space-y-1', className)} {...props}>
      {children}
    </div>
  );
}

export function CardTitle({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLHeadingElement>) {
  return (
    <h3 className={cn('text-base font-semibold text-slate-900 tracking-tight', className)} {...props}>
      {children}
    </h3>
  );
}

export function CardDescription({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLParagraphElement>) {
  return (
    <p className={cn('text-xs text-slate-500 leading-relaxed', className)} {...props}>
      {children}
    </p>
  );
}

export function CardContent({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn('p-5', className)} {...props}>
      {children}
    </div>
  );
}

export function CardFooter({
  className,
  children,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn('p-4 px-5 bg-slate-50/50 border-t border-slate-100 flex items-center justify-between rounded-b-card', className)} {...props}>
      {children}
    </div>
  );
}
