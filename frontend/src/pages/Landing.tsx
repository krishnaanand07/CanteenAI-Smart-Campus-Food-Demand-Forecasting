import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/ui/Button';
import { Badge } from '@/components/ui/Badge';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import {
  Flame,
  TrendingUp,
  ChefHat,
  BarChart3,
  Trash2,
  History,
  Lightbulb,
  ArrowRight,
  CheckCircle2,
  Menu,
  X,
  UploadCloud,
  Cpu,
  Layers,
  Sparkles,
  ShieldCheck,
} from 'lucide-react';

export function LandingPage() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const features = [
    {
      icon: TrendingUp,
      title: 'AI-Based Demand Forecasting',
      description:
        'Leverage predictive machine learning models to anticipate meal demand before prep shifts begin, reducing guesswork.',
    },
    {
      icon: ChefHat,
      title: 'Smart Preparation Recommendations',
      description:
        'Receive actionable daily food prep quantities tailored to historical meal service patterns and academic schedules.',
    },
    {
      icon: BarChart3,
      title: 'Sales Performance Analytics',
      description:
        'Track revenue trends, meal velocity, and peak canteen hours through clear, aggregated operational metrics.',
    },
    {
      icon: Trash2,
      title: 'Food Waste Monitoring',
      description:
        'Log unsold servings and monitor variance between prepared quantities and consumed portions over time.',
    },
    {
      icon: History,
      title: 'Historical Sales Analysis',
      description:
        'Examine historical consumption records across academic semesters to spot recurring demand cycles.',
    },
    {
      icon: Lightbulb,
      title: 'Data-Driven Insights',
      description:
        'Identify your most popular menu items, slow-moving items, and day-of-week consumption fluctuations.',
    },
  ];

  const steps = [
    {
      step: '01',
      title: 'Upload or Enter Sales Data',
      description:
        'Import historical daily transaction logs or enter daily meal service counts through structured templates.',
      icon: UploadCloud,
    },
    {
      step: '02',
      title: 'Generate Demand Forecasts',
      description:
        'Our trained gradient boosting and time-series pipelines analyze consumption patterns against campus calendar variables.',
      icon: Cpu,
    },
    {
      step: '03',
      title: 'Review Recommendations & Prep',
      description:
        'Access precise preparation estimates, align kitchen staff, minimize food surplus, and track variance.',
      icon: Layers,
    },
  ];

  const benefits = [
    {
      title: 'Reduce Unnecessary Preparation',
      description:
        'Avoid over-cooking perishable dishes by aligning kitchen batches with predicted student turnouts.',
    },
    {
      title: 'Improve Demand Planning',
      description:
        'Anticipate high-traffic weekdays versus exam periods and holidays through academic-calendar-aware forecasting.',
    },
    {
      title: 'Understand Popular Food Items',
      description:
        'Distinguish consistent staple sellers from low-demand offerings to streamline daily canteen menus.',
    },
    {
      title: 'Make Better Inventory Decisions',
      description:
        'Procure raw materials, fresh produce, and dairy based on forecasted consumption requirements.',
    },
  ];

  return (
    <div className="min-h-screen bg-canvas text-slate-900 flex flex-col font-sans selection:bg-brand-100 selection:text-brand-900">
      {/* Top Header / Navbar */}
      <header className="sticky top-0 z-40 bg-white/95 backdrop-blur-md border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          {/* Brand Logo */}
          <Link to="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-500 text-white shadow-sm ring-2 ring-brand-500/20">
              <Flame className="w-5 h-5 fill-current" />
            </div>
            <div className="flex flex-col">
              <span className="text-base font-bold tracking-tight text-slate-900 flex items-center gap-1">
                Canteen<span className="text-brand-500">AI</span>
              </span>
              <span className="text-[10px] font-semibold text-slate-400 uppercase tracking-wider">
                Demand Intelligence
              </span>
            </div>
          </Link>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center gap-8">
            <a
              href="#home"
              className="text-xs font-semibold text-slate-600 hover:text-brand-600 transition-colors"
            >
              Home
            </a>
            <a
              href="#features"
              className="text-xs font-semibold text-slate-600 hover:text-brand-600 transition-colors"
            >
              Features
            </a>
            <a
              href="#how-it-works"
              className="text-xs font-semibold text-slate-600 hover:text-brand-600 transition-colors"
            >
              How It Works
            </a>
            <a
              href="#about"
              className="text-xs font-semibold text-slate-600 hover:text-brand-600 transition-colors"
            >
              About
            </a>
          </nav>

          {/* Action Buttons */}
          <div className="hidden sm:flex items-center gap-3">
            <Link to="/login">
              <Button variant="ghost" size="sm">
                Login
              </Button>
            </Link>
            <Link to="/signup">
              <Button
                variant="primary"
                size="sm"
                rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
              >
                Get Started
              </Button>
            </Link>
          </div>

          {/* Mobile Menu Toggle Button */}
          <button
            type="button"
            className="md:hidden p-2 text-slate-600 hover:text-slate-900 rounded-lg hover:bg-slate-100"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            aria-label="Toggle navigation menu"
          >
            {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        {/* Mobile Navigation Drawer */}
        {mobileMenuOpen && (
          <div className="md:hidden bg-white border-b border-slate-200 px-4 pt-2 pb-5 space-y-3 shadow-lg">
            <a
              href="#home"
              onClick={() => setMobileMenuOpen(false)}
              className="block px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 rounded-lg"
            >
              Home
            </a>
            <a
              href="#features"
              onClick={() => setMobileMenuOpen(false)}
              className="block px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 rounded-lg"
            >
              Features
            </a>
            <a
              href="#how-it-works"
              onClick={() => setMobileMenuOpen(false)}
              className="block px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 rounded-lg"
            >
              How It Works
            </a>
            <a
              href="#about"
              onClick={() => setMobileMenuOpen(false)}
              className="block px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50 rounded-lg"
            >
              About
            </a>
            <div className="pt-2 border-t border-slate-100 flex flex-col gap-2">
              <Link to="/login" onClick={() => setMobileMenuOpen(false)}>
                <Button variant="outline" size="sm" className="w-full">
                  Login
                </Button>
              </Link>
              <Link to="/signup" onClick={() => setMobileMenuOpen(false)}>
                <Button variant="primary" size="sm" className="w-full">
                  Get Started
                </Button>
              </Link>
            </div>
          </div>
        )}
      </header>

      {/* Hero Section */}
      <section id="home" className="pt-12 pb-16 sm:pt-20 sm:pb-24 overflow-hidden">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center max-w-3xl mx-auto space-y-5">
            <div className="inline-flex">
              <Badge variant="brand" hasDot size="md">
                Smart Campus Food Demand Forecasting
              </Badge>
            </div>

            <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-slate-900 leading-[1.15]">
              Smarter Food Planning for Every Campus.
            </h1>

            <p className="text-base sm:text-lg text-slate-600 leading-relaxed max-w-2xl mx-auto">
              Predict food demand, optimize daily preparation, reduce food waste, and make
              data-driven decisions for your campus canteen.
            </p>

            <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-3">
              <Link to="/signup" className="w-full sm:w-auto">
                <Button
                  size="lg"
                  variant="primary"
                  className="w-full sm:w-auto"
                  rightIcon={<ArrowRight className="w-4 h-4" />}
                >
                  Get Started
                </Button>
              </Link>
              <a href="#features" className="w-full sm:w-auto">
                <Button size="lg" variant="outline" className="w-full sm:w-auto">
                  Explore Features
                </Button>
              </a>
            </div>

            <div className="pt-4 flex items-center justify-center gap-6 text-xs text-slate-500 font-medium">
              <span className="flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-brand-600" />
                Designed for University Canteens
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-brand-600" />
                Campus Calendar Aware
              </span>
            </div>
          </div>

          {/* Professional Analytics Preview Card */}
          <div className="mt-12 sm:mt-16 relative max-w-5xl mx-auto">
            <div className="rounded-2xl border border-slate-200/90 bg-white p-2 sm:p-4 shadow-xl">
              {/* Mock Dashboard Topbar */}
              <div className="flex items-center justify-between pb-3 px-2 border-b border-slate-100">
                <div className="flex items-center gap-2">
                  <span className="w-3 h-3 rounded-full bg-slate-200" />
                  <span className="w-3 h-3 rounded-full bg-slate-200" />
                  <span className="w-3 h-3 rounded-full bg-slate-200" />
                  <span className="ml-2 text-xs font-semibold text-slate-600">
                    CanteenAI – Central Campus Unit Preview
                  </span>
                </div>
                <Badge variant="brand" size="sm" hasDot>
                  Live Simulation
                </Badge>
              </div>

              {/* Mock Dashboard Content Grid */}
              <div className="pt-4 grid grid-cols-1 md:grid-cols-3 gap-4">
                {/* Metric 1 */}
                <div className="p-4 rounded-xl bg-slate-50/80 border border-slate-200/60">
                  <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    Predicted Demand (Tomorrow)
                  </p>
                  <p className="text-2xl font-bold text-slate-900 mt-1">1,420 servings</p>
                  <p className="text-xs text-brand-700 font-medium mt-1 flex items-center gap-1">
                    <Sparkles className="w-3.5 h-3.5" />
                    Optimal Prep Target
                  </p>
                </div>

                {/* Metric 2 */}
                <div className="p-4 rounded-xl bg-slate-50/80 border border-slate-200/60">
                  <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    Today&apos;s Active Menu
                  </p>
                  <p className="text-2xl font-bold text-slate-900 mt-1">18 Items</p>
                  <p className="text-xs text-slate-500 font-medium mt-1">
                    4 Meal Categories
                  </p>
                </div>

                {/* Metric 3 */}
                <div className="p-4 rounded-xl bg-slate-50/80 border border-slate-200/60">
                  <p className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    Model Accuracy Status
                  </p>
                  <p className="text-2xl font-bold text-slate-900 mt-1">Low Error Band</p>
                  <p className="text-xs text-emerald-700 font-medium mt-1">
                    Cross-validated on semester logs
                  </p>
                </div>
              </div>

              {/* Mock Chart Area */}
              <div className="mt-4 p-5 rounded-xl bg-white border border-slate-200/80">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                      Forecast vs. Actual Consumption Curve
                    </h4>
                    <p className="text-[11px] text-slate-500">
                      7-day historical lookback with predicted peak service periods
                    </p>
                  </div>
                  <div className="flex items-center gap-4 text-xs font-medium">
                    <span className="flex items-center gap-1.5 text-slate-600">
                      <span className="w-2.5 h-2.5 rounded-full bg-slate-300" />
                      Historical
                    </span>
                    <span className="flex items-center gap-1.5 text-brand-700 font-semibold">
                      <span className="w-2.5 h-2.5 rounded-full bg-brand-500" />
                      AI Forecast
                    </span>
                  </div>
                </div>

                {/* SVG Graph Illustration */}
                <div className="h-44 sm:h-52 w-full pt-2">
                  <svg className="w-full h-full overflow-visible" viewBox="0 0 600 160">
                    <defs>
                      <linearGradient id="brandFill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#16865A" stopOpacity="0.15" />
                        <stop offset="100%" stopColor="#16865A" stopOpacity="0.0" />
                      </linearGradient>
                    </defs>
                    {/* Grid lines */}
                    <line x1="0" y1="30" x2="600" y2="30" stroke="#F1F5F9" strokeWidth="1" />
                    <line x1="0" y1="70" x2="600" y2="70" stroke="#F1F5F9" strokeWidth="1" />
                    <line x1="0" y1="110" x2="600" y2="110" stroke="#F1F5F9" strokeWidth="1" />
                    <line x1="0" y1="150" x2="600" y2="150" stroke="#E2E8F0" strokeWidth="1" />

                    {/* Historical Line */}
                    <path
                      d="M 20 120 Q 90 100, 160 85 T 300 70 T 420 80 T 580 60"
                      fill="none"
                      stroke="#94A3B8"
                      strokeWidth="2"
                      strokeDasharray="4 4"
                    />

                    {/* Predicted Fill & Line */}
                    <path
                      d="M 20 125 Q 90 95, 160 80 T 300 65 T 420 50 T 580 40 L 580 150 L 20 150 Z"
                      fill="url(#brandFill)"
                    />
                    <path
                      d="M 20 125 Q 90 95, 160 80 T 300 65 T 420 50 T 580 40"
                      fill="none"
                      stroke="#16865A"
                      strokeWidth="2.5"
                    />

                    {/* Data Points */}
                    <circle cx="160" cy="80" r="4" fill="#16865A" stroke="#FFFFFF" strokeWidth="2" />
                    <circle cx="300" cy="65" r="4" fill="#16865A" stroke="#FFFFFF" strokeWidth="2" />
                    <circle cx="420" cy="50" r="4" fill="#16865A" stroke="#FFFFFF" strokeWidth="2" />
                    <circle cx="580" cy="40" r="4" fill="#16865A" stroke="#FFFFFF" strokeWidth="2" />
                  </svg>
                </div>

                <div className="flex justify-between text-[11px] font-medium text-slate-400 pt-2 border-t border-slate-100">
                  <span>Mon (Breakfast)</span>
                  <span>Tue (Lunch)</span>
                  <span>Wed (Snacks)</span>
                  <span>Thu (Lunch)</span>
                  <span>Fri (Peak Service)</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section id="features" className="py-16 sm:py-24 bg-white border-y border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
          <div className="text-center max-w-2xl mx-auto space-y-3">
            <Badge variant="brand" size="sm">
              Capabilities
            </Badge>
            <h2 className="text-2xl sm:text-4xl font-bold tracking-tight text-slate-900">
              Complete Food Demand Intelligence
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              Designed specifically for university campus dynamics — handling fluctuating
              attendances, exam seasons, and diverse menu offerings.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feat) => {
              const Icon = feat.icon;
              return (
                <Card key={feat.title} isHoverable className="bg-canvas/50">
                  <CardHeader>
                    <div className="w-10 h-10 rounded-xl bg-brand-100/80 text-brand-700 flex items-center justify-center mb-2">
                      <Icon className="w-5 h-5" />
                    </div>
                    <CardTitle className="text-sm font-semibold">{feat.title}</CardTitle>
                    <CardDescription>{feat.description}</CardDescription>
                  </CardHeader>
                </Card>
              );
            })}
          </div>
        </div>
      </section>

      {/* How It Works Section */}
      <section id="how-it-works" className="py-16 sm:py-24 bg-canvas">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-14">
          <div className="text-center max-w-2xl mx-auto space-y-3">
            <Badge variant="neutral" size="sm">
              Process
            </Badge>
            <h2 className="text-2xl sm:text-4xl font-bold tracking-tight text-slate-900">
              How CanteenAI Works
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              A straightforward three-step workflow designed for canteen supervisors, head chefs,
              and campus administrative officers.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8 relative">
            {steps.map((st) => {
              const StepIcon = st.icon;
              return (
                <div
                  key={st.step}
                  className="p-6 bg-white border border-slate-200 rounded-card shadow-card space-y-4 relative"
                >
                  <div className="flex items-center justify-between">
                    <div className="w-10 h-10 rounded-xl bg-slate-100 text-slate-800 flex items-center justify-center">
                      <StepIcon className="w-5 h-5 text-brand-600" />
                    </div>
                    <span className="text-2xl font-black text-slate-200 tracking-tight">
                      {st.step}
                    </span>
                  </div>
                  <h3 className="text-base font-semibold text-slate-900">{st.title}</h3>
                  <p className="text-xs text-slate-600 leading-relaxed">{st.description}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Benefits Section */}
      <section id="about" className="py-16 sm:py-24 bg-white border-t border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-14">
          <div className="text-center max-w-2xl mx-auto space-y-3">
            <Badge variant="brand" size="sm">
              Campus Impact
            </Badge>
            <h2 className="text-2xl sm:text-4xl font-bold tracking-tight text-slate-900">
              Why Campus Canteens Choose CanteenAI
            </h2>
            <p className="text-sm text-slate-600 leading-relaxed">
              Transform reactive cooking into informed planning with transparent insights.
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {benefits.map((b) => (
              <div
                key={b.title}
                className="p-5 rounded-card border border-slate-200 bg-canvas/30 space-y-2.5"
              >
                <div className="flex items-center gap-2 text-brand-600 font-semibold text-sm">
                  <CheckCircle2 className="w-4 h-4 shrink-0" />
                  <h4>{b.title}</h4>
                </div>
                <p className="text-xs text-slate-600 leading-relaxed">{b.description}</p>
              </div>
            ))}
          </div>

          {/* Bottom CTA Card */}
          <Card className="bg-slate-900 text-white border-slate-800 p-8 sm:p-10 text-center space-y-5 shadow-xl">
            <CardContent className="p-0 space-y-4 max-w-xl mx-auto">
              <h3 className="text-xl sm:text-2xl font-bold text-white tracking-tight">
                Ready to Upgrade Your Campus Food Planning?
              </h3>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
                Experience structured meal forecasting built for student and faculty cafeterias.
              </p>
              <div className="pt-2 flex flex-col sm:flex-row items-center justify-center gap-3">
                <Link to="/signup" className="w-full sm:w-auto">
                  <Button
                    size="md"
                    variant="primary"
                    className="w-full sm:w-auto"
                    rightIcon={<ArrowRight className="w-3.5 h-3.5" />}
                  >
                    Create Free Account
                  </Button>
                </Link>
                <Link to="/login" className="w-full sm:w-auto">
                  <Button
                    size="md"
                    variant="outline"
                    className="w-full sm:w-auto bg-slate-800 text-white border-slate-700 hover:bg-slate-750"
                  >
                    Sign In
                  </Button>
                </Link>
              </div>
            </CardContent>
          </Card>
        </div>
      </section>

      {/* Footer */}
      <footer className="mt-auto bg-white border-t border-slate-200 py-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
          <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
            <div className="space-y-1.5 max-w-sm">
              <div className="flex items-center gap-2">
                <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-brand-500 text-white">
                  <Flame className="w-4 h-4 fill-current" />
                </div>
                <span className="text-base font-bold text-slate-900">
                  Canteen<span className="text-brand-500">AI</span>
                </span>
              </div>
              <p className="text-xs text-slate-500 leading-relaxed">
                Demand intelligence and waste reduction for university cafeteria operations.
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-6 text-xs font-medium text-slate-600">
              <a href="#home" className="hover:text-brand-600 transition-colors">
                Home
              </a>
              <a href="#features" className="hover:text-brand-600 transition-colors">
                Features
              </a>
              <a href="#how-it-works" className="hover:text-brand-600 transition-colors">
                How It Works
              </a>
              <Link to="/login" className="hover:text-brand-600 transition-colors">
                Login
              </Link>
              <Link to="/signup" className="hover:text-brand-600 transition-colors">
                Signup
              </Link>
            </div>
          </div>

          <div className="pt-6 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs text-slate-400">
            <p>© {new Date().getFullYear()} CanteenAI. Major Capstone Project, Anurag University.</p>
            <p>Smart Campus Food Demand Forecasting</p>
          </div>
        </div>
      </footer>
    </div>
  );
}

