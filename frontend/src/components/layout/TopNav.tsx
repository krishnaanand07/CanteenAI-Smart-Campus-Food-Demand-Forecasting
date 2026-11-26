import { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { cn } from '@/utils/cn';
import { useAuth } from '@/context/AuthContext';
import {
  Search,
  Bell,
  Calendar,
  User,
  LogOut,
  ChevronDown,
  Menu,
  ShieldCheck,
  Sliders,
} from 'lucide-react';

export interface TopNavProps {
  pageTitle?: string;
  breadcrumb?: string;
  onOpenMobileMenu?: () => void;
  className?: string;
}

export function TopNav({
  pageTitle = 'Design System & Architecture',
  breadcrumb = 'CanteenAI / Foundation',
  onOpenMobileMenu,
  className,
}: TopNavProps) {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  const displayName = user?.fullName || 'Campus Administrator';
  const displayEmail = user?.email || '';
  const roleLabel = user?.role ? user.role.replace(/_/g, ' ') : 'Canteen Admin';
  const initials = displayName
    .split(/\s+/)
    .filter(Boolean)
    .slice(0, 2)
    .map((p) => p[0]?.toUpperCase() || '')
    .join('') || 'CA';

  const handleSignOut = async () => {
    setIsProfileOpen(false);
    await logout();
    navigate('/login', { replace: true });
  };

  // Formatted date: "Wednesday, Nov 25, 2026"
  const currentDate = new Intl.DateTimeFormat('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  }).format(new Date());

  // Close dropdown on outside click
  useEffect(() => {
    function handleClickOutside(event: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setIsProfileOpen(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  return (
    <header
      className={cn(
        'h-16 px-4 sm:px-6 bg-white border-b border-slate-200 flex items-center justify-between sticky top-0 z-20 shadow-xs',
        className
      )}
    >
      {/* Left: Mobile trigger & Breadcrumbs */}
      <div className="flex items-center gap-3">
        {onOpenMobileMenu && (
          <button
            type="button"
            onClick={onOpenMobileMenu}
            className="lg:hidden p-1.5 text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-lg"
            aria-label="Open sidebar"
          >
            <Menu className="w-5 h-5" />
          </button>
        )}

        <div className="flex flex-col">
          <div className="flex items-center gap-1.5 text-[11px] text-slate-400 font-medium tracking-wide uppercase">
            <span>{breadcrumb}</span>
          </div>
          <h2 className="text-sm font-semibold text-slate-900 tracking-tight">
            {pageTitle}
          </h2>
        </div>
      </div>

      {/* Middle: Search Field */}
      <div className="hidden md:flex items-center max-w-sm w-full mx-6">
        <div className="relative w-full">
          <Search className="w-4 h-4 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            placeholder="Search items, predictions, reports... (⌘K)"
            className="w-full h-8.5 rounded-lg border border-slate-200 bg-slate-50/70 pl-9 pr-3 text-xs text-slate-800 placeholder:text-slate-400 focus:outline-none focus:border-brand-500 focus:bg-white focus:ring-2 focus:ring-brand-500/15 transition-all"
          />
        </div>
      </div>

      {/* Right: Date, Notifications, User Avatar & Menu */}
      <div className="flex items-center gap-2 sm:gap-4">
        {/* Date Display */}
        <div className="hidden lg:flex items-center gap-1.5 text-xs text-slate-500 px-2.5 py-1 rounded-md bg-slate-50 border border-slate-200/60">
          <Calendar className="w-3.5 h-3.5 text-brand-600" />
          <span>{currentDate}</span>
        </div>

        {/* Notifications */}
        <button
          type="button"
          className="relative p-2 text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-lg transition-colors"
          title="Notifications"
        >
          <Bell className="w-4 h-4" />
          <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-brand-500 ring-2 ring-white" />
        </button>

        <div className="h-5 w-px bg-slate-200" />

        {/* User Profile Dropdown */}
        <div className="relative" ref={dropdownRef}>
          <button
            type="button"
            onClick={() => setIsProfileOpen(!isProfileOpen)}
            className="flex items-center gap-2.5 p-1 rounded-lg hover:bg-slate-50 transition-colors text-left"
          >
            <div className="relative">
              <div className="w-8 h-8 rounded-full bg-brand-100 border border-brand-200 text-brand-700 font-semibold flex items-center justify-center text-xs">
                {initials}
              </div>
              <span className="absolute bottom-0 right-0 w-2 h-2 rounded-full bg-emerald-500 ring-1.5 ring-white" />
            </div>

            <div className="hidden sm:flex flex-col">
              <span className="text-xs font-semibold text-slate-900 leading-tight">
                {displayName}
              </span>
              <span className="text-[11px] text-slate-400 font-medium capitalize">
                {roleLabel}
              </span>
            </div>

            <ChevronDown className="w-3.5 h-3.5 text-slate-400 hidden sm:block" />
          </button>

          {/* Profile Menu Popup */}
          {isProfileOpen && (
            <div className="absolute right-0 mt-2 w-56 rounded-xl bg-white shadow-dropdown border border-slate-200/80 py-1.5 z-50 animate-in fade-in slide-in-from-top-2">
              <div className="px-4 py-2 border-b border-slate-100 sm:hidden">
                <p className="text-xs font-semibold text-slate-900">{displayName}</p>
                {displayEmail && <p className="text-[11px] text-slate-400 truncate">{displayEmail}</p>}
              </div>

              <div className="px-3 py-1.5 text-[10px] font-semibold tracking-wider text-slate-400 uppercase">
                Account & Role
              </div>

              <button
                type="button"
                className="w-full flex items-center gap-2.5 px-3 py-2 text-xs text-slate-700 hover:bg-slate-50 transition-colors"
                onClick={() => setIsProfileOpen(false)}
              >
                <User className="w-3.5 h-3.5 text-slate-400" />
                <span className="truncate">{displayEmail || 'Manager Profile'}</span>
              </button>

              <button
                type="button"
                className="w-full flex items-center gap-2.5 px-3 py-2 text-xs text-slate-700 hover:bg-slate-50 transition-colors"
                onClick={() => {
                  setIsProfileOpen(false);
                  navigate('/dashboard');
                }}
              >
                <ShieldCheck className="w-3.5 h-3.5 text-slate-400" />
                <span className="capitalize">{roleLabel}</span>
              </button>

              <button
                type="button"
                className="w-full flex items-center gap-2.5 px-3 py-2 text-xs text-slate-700 hover:bg-slate-50 transition-colors"
                onClick={() => {
                  setIsProfileOpen(false);
                  navigate('/dashboard/forecast');
                }}
              >
                <Sliders className="w-3.5 h-3.5 text-slate-400" />
                <span>Forecasting Console</span>
              </button>

              <div className="h-px bg-slate-100 my-1" />

              <button
                type="button"
                className="w-full flex items-center gap-2.5 px-3 py-2 text-xs text-red-600 hover:bg-red-50/70 transition-colors font-medium"
                onClick={handleSignOut}
              >
                <LogOut className="w-3.5 h-3.5 text-red-500" />
                <span>Sign Out</span>
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
}
