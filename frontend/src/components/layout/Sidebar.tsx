import { Link, useLocation } from 'react-router-dom';
import { cn } from '@/utils/cn';
import { useAuth } from '@/context/AuthContext';
import {
  LayoutDashboard,
  TrendingUp,
  BarChart3,
  Flame,
  ChevronLeft,
  ChevronRight,
  ShieldCheck,
} from 'lucide-react';

export interface SidebarProps {
  isCollapsed: boolean;
  onToggleCollapse: () => void;
  onCloseMobile?: () => void;
  className?: string;
}

export function Sidebar({
  isCollapsed,
  onToggleCollapse,
  onCloseMobile,
  className,
}: SidebarProps) {
  const location = useLocation();
  const { user } = useAuth();
  const displayName = user?.fullName || 'Campus User';
  const initials = displayName
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() || '')
    .join('') || 'CA';
  const roleLabel = user?.role ? user.role.replace(/_/g, ' ') : 'Canteen Admin';

  const navItems = [
    {
      to: '/dashboard',
      name: 'Overview',
      icon: LayoutDashboard,
      badge: undefined,
    },
    {
      to: '/dashboard/forecast',
      name: 'AI Demand Forecast',
      icon: TrendingUp,
      badge: 'AI',
    },
    {
      to: '/dashboard/performance',
      name: 'Sales & Performance',
      icon: BarChart3,
      badge: undefined,
    },
  ];

  return (
    <aside
      className={cn(
        'relative flex flex-col border-r border-slate-200 bg-white transition-all duration-300 select-none z-30 shrink-0 h-screen sticky top-0',
        isCollapsed ? 'w-[72px]' : 'w-64',
        className
      )}
    >
      {/* Brand Section */}
      <div className="h-16 flex items-center px-4 border-b border-slate-100 justify-between">
        <Link to="/" className="flex items-center gap-3 overflow-hidden group">
          <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-brand-500 text-white shadow-sm ring-2 ring-brand-500/20 group-hover:bg-brand-600 transition-colors">
            <Flame className="w-5 h-5 fill-current" />
          </div>
          {!isCollapsed && (
            <div className="flex flex-col min-w-0 transition-opacity duration-200">
              <span className="text-base font-bold tracking-tight text-slate-900 truncate flex items-center gap-1">
                Canteen<span className="text-brand-500">AI</span>
              </span>
              <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider truncate">
                Demand Intelligence
              </span>
            </div>
          )}
        </Link>
      </div>

      {/* Navigation Links */}
      <div className="flex-1 overflow-y-auto py-5 px-3 space-y-1.5">
        {!isCollapsed && (
          <h4 className="px-3 text-[11px] font-bold text-slate-400 tracking-wider uppercase mb-2">
            Main Dashboard
          </h4>
        )}

        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = location.pathname === item.to;

          return (
            <div key={item.to} className="relative group">
              <Link
                to={item.to}
                onClick={onCloseMobile}
                className={cn(
                  'w-full flex items-center gap-3 px-3 py-2.5 text-xs font-medium rounded-lg transition-all duration-150 relative',
                  isActive
                    ? 'bg-brand-100/70 text-brand-700 font-semibold shadow-xs'
                    : 'text-slate-600 hover:bg-slate-100/80 hover:text-slate-900',
                  isCollapsed && 'justify-center px-2'
                )}
              >
                {isActive && (
                  <span className="absolute left-0 top-1.5 bottom-1.5 w-1 bg-brand-500 rounded-r-md" />
                )}
                <Icon
                  className={cn(
                    'w-4 h-4 shrink-0 transition-colors',
                    isActive ? 'text-brand-600' : 'text-slate-400 group-hover:text-slate-700'
                  )}
                />
                {!isCollapsed && <span className="truncate flex-1">{item.name}</span>}
                {!isCollapsed && item.badge && (
                  <span
                    className={cn(
                      'text-[10px] font-bold px-1.5 py-0.5 rounded-full',
                      isActive ? 'bg-brand-500 text-white' : 'bg-slate-100 text-slate-600'
                    )}
                  >
                    {item.badge}
                  </span>
                )}
              </Link>

              {/* Tooltip for Collapsed State */}
              {isCollapsed && (
                <div className="pointer-events-none absolute left-full top-1/2 -translate-y-1/2 ml-2 hidden group-hover:flex items-center z-50">
                  <div className="rounded-md bg-slate-900 px-2.5 py-1 text-xs font-medium text-white shadow-md whitespace-nowrap">
                    {item.name}
                    {item.badge && (
                      <span className="ml-1.5 text-[10px] text-brand-300 font-bold">
                        ({item.badge})
                      </span>
                    )}
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Campus Unit Context Box */}
      {!isCollapsed && (
        <div className="p-3 mx-3 mb-3 rounded-lg bg-slate-50 border border-slate-200/80 text-xs space-y-1">
          <div className="flex items-center gap-1.5 text-slate-700 font-semibold text-[11px]">
            <ShieldCheck className="w-3.5 h-3.5 text-brand-500" />
            <span>Campus Unit</span>
          </div>
          <p className="text-[11px] text-slate-500 font-medium">
            Anurag Central Canteen (Hyd)
          </p>
        </div>
      )}

      {/* User Profile Section at Bottom */}
      <div className="p-3 border-t border-slate-100 flex items-center justify-between">
        {!isCollapsed ? (
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="relative">
              <div className="w-8 h-8 rounded-full bg-brand-100 border border-brand-200 text-brand-700 font-semibold flex items-center justify-center text-xs shrink-0">
                {initials}
              </div>
              <span className="absolute bottom-0 right-0 w-2 h-2 rounded-full bg-emerald-500 ring-1.5 ring-white" />
            </div>
            <div className="flex flex-col min-w-0">
              <span className="text-xs font-semibold text-slate-900 truncate">
                {displayName}
              </span>
              <span className="text-[10px] text-slate-400 truncate capitalize">
                {roleLabel}
              </span>
            </div>
          </div>
        ) : (
          <div className="w-8 h-8 rounded-full bg-brand-100 text-brand-700 font-semibold flex items-center justify-center text-xs mx-auto">
            {initials}
          </div>
        )}

        {/* Collapse toggle */}
        <button
          type="button"
          onClick={onToggleCollapse}
          className="p-1.5 text-slate-400 hover:text-slate-700 hover:bg-slate-100 rounded-lg transition-colors ml-auto"
          title={isCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          aria-label={isCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
        >
          {isCollapsed ? (
            <ChevronRight className="w-4 h-4" />
          ) : (
            <ChevronLeft className="w-4 h-4" />
          )}
        </button>
      </div>
    </aside>
  );
}
