import React, { useEffect, useState } from 'react';
import { AppLayout } from '@/layouts/AppLayout';
import { PageHeader } from '@/components/common/PageHeader';
import { DemoDataBanner } from '@/components/dashboard/DemoDataBanner';
import { ChartContainer } from '@/components/charts/ChartContainer';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Button } from '@/components/ui/Button';
import { Select } from '@/components/ui/Select';
import { Input } from '@/components/ui/Input';
import { Badge } from '@/components/ui/Badge';
import { EmptyState } from '@/components/ui/EmptyState';
import { Spinner, Skeleton } from '@/components/ui/LoadingState';
import { LineChart } from '@/components/charts/LineChart';
import {
  dashboardService,
  DEMO_FOOD_ITEMS,
  type FoodItemDemand,
  type ForecastResult,
} from '@/services/dashboardService';
import {
  Sparkles,
  Calendar,
  ChefHat,
  ShieldAlert,
  CheckCircle2,
  UtensilsCrossed,
  Layers,
  ArrowRight,
  RotateCcw,
} from 'lucide-react';

export function ForecastPage() {
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);
  const defaultDateStr = tomorrow.toISOString().split('T')[0];

  const [menuItems, setMenuItems] = useState<FoodItemDemand[]>(DEMO_FOOD_ITEMS);
  const [selectedItemId, setSelectedItemId] = useState('item-1'); // Veg Thali
  const [forecastDate, setForecastDate] = useState(defaultDateStr);
  const [period, setPeriod] = useState<'daily' | 'weekly'>('daily');

  // Form validation & API errors
  const [dateError, setDateError] = useState<string | undefined>();
  const [itemError, setItemError] = useState<string | undefined>();
  const [apiError, setApiError] = useState<string | undefined>();

  // Generating & Results state
  const [isGenerating, setIsGenerating] = useState(false);
  const [forecastResult, setForecastResult] = useState<ForecastResult | null>(null);

  useEffect(() => {
    dashboardService.getFoodItems().then((res) => {
      if (res.data?.items?.length) {
        setMenuItems(res.data.items);
      }
    });
  }, []);

  const handleGenerate = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();

    let hasError = false;
    if (!selectedItemId) {
      setItemError('Please select a food item.');
      hasError = true;
    } else {
      setItemError(undefined);
    }

    if (!forecastDate) {
      setDateError('Please select a forecast target date.');
      hasError = true;
    } else {
      setDateError(undefined);
    }

    if (hasError) return;

    setApiError(undefined);
    setIsGenerating(true);

    try {
      const res = await dashboardService.generateDemandForecast({
        itemId: selectedItemId,
        forecastDate,
        period,
      });

      if (res.success && res.data) {
        setForecastResult(res.data);
      } else {
        setForecastResult(null);
        setApiError(res.message || 'Unable to generate forecast.');
      }
    } finally {
      setTimeout(() => {
        setIsGenerating(false);
      }, 350);
    }
  };

  const handleReset = () => {
    setForecastResult(null);
    setDateError(undefined);
    setItemError(undefined);
    setApiError(undefined);
  };

  const chartPoints = forecastResult
    ? forecastResult.hourlyOrDailyBreakdown.map((b) => ({
        label: b.label,
        value: b.predictedDemand,
      }))
    : [];

  return (
    <AppLayout
      pageTitle="AI Demand Forecast"
      breadcrumb="CanteenAI / Forecasting"
    >
      <PageHeader
        title="AI Demand Forecast"
        description="Predict future food demand and plan daily preparation quantities."
        badge={
          <Badge variant={forecastResult?.isDemoSimulation ? 'warning' : 'brand'} hasDot size="sm">
            {forecastResult?.isDemoSimulation ? 'Offline Simulation' : 'Phase 6 ML Model'}
          </Badge>
        }
        actions={
          forecastResult ? (
            <Button
              variant="outline"
              size="sm"
              leftIcon={<RotateCcw className="w-3.5 h-3.5" />}
              onClick={handleReset}
            >
              Reset Parameters
            </Button>
          ) : undefined
        }
      />

      <DemoDataBanner isDemo={Boolean(forecastResult?.isDemoSimulation)} />

      {/* Forecast Controls Form Card */}
      <Card className="mb-8 border-slate-200">
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <CardTitle>Forecast Control Panel</CardTitle>
              <CardDescription>
                Configure target food item, operational date, and planning period
              </CardDescription>
            </div>
            <Badge variant="neutral" size="sm">
              Model Interface Ready
            </Badge>
          </div>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleGenerate} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
            {/* Food Item Selector */}
            <Select
              label="Menu Item"
              required
              value={selectedItemId}
              onChange={(e) => {
                setSelectedItemId(e.target.value);
                if (itemError) setItemError(undefined);
              }}
              error={itemError}
              options={menuItems.map((item) => ({
                value: item.id,
                label: `${item.name} (${item.category})`,
              }))}
            />

            {/* Target Date Selector */}
            <Input
              label="Forecast Target Date"
              type="date"
              required
              value={forecastDate}
              onChange={(e) => {
                setForecastDate(e.target.value);
                if (dateError) setDateError(undefined);
              }}
              error={dateError}
              leftElement={<Calendar className="w-4 h-4 text-slate-400" />}
            />

            {/* Forecast Period Selector */}
            <Select
              label="Planning Horizon"
              value={period}
              onChange={(e) => setPeriod(e.target.value as 'daily' | 'weekly')}
              options={[
                { value: 'daily', label: 'Daily Service Shifts (Hourly)' },
                { value: 'weekly', label: 'Weekly Cycle (7 Days)' },
              ]}
            />

            {/* Action Button */}
            <Button
              type="submit"
              variant="primary"
              className="w-full"
              isLoading={isGenerating}
              leftIcon={<Sparkles className="w-4 h-4" />}
            >
              Generate Forecast
            </Button>
          </form>
        </CardContent>
      </Card>

      {/* API Error Alert */}
      {apiError && (
        <div className="mb-6 p-4 rounded-xl bg-red-50 border border-red-200 text-xs text-red-800 flex items-center gap-2">
          <ShieldAlert className="w-4 h-4 text-red-600 shrink-0" />
          <span>{apiError}</span>
        </div>
      )}

      {/* Loading State during Generation */}
      {isGenerating && (
        <Card className="p-12 border-slate-200 text-center flex flex-col items-center justify-center space-y-4 shadow-card">
          <Spinner size="lg" variant="brand" />
          <div className="space-y-1">
            <h4 className="text-sm font-semibold text-slate-900">
              Generating Forecast Simulation...
            </h4>
            <p className="text-xs text-slate-500 max-w-sm">
              Analyzing historical consumption parameters, day-of-week trends, and buffer margins.
            </p>
          </div>
          <div className="w-48 pt-2">
            <Skeleton className="h-2 w-full rounded-full" />
          </div>
        </Card>
      )}

      {/* Informative Empty State before forecast generation */}
      {!isGenerating && !forecastResult && (
        <EmptyState
          icon={<Sparkles className="w-7 h-7 text-brand-600" />}
          title="No Forecast Generated Yet"
          description="Configure your menu item, target operational date, and planning horizon above, then click 'Generate Forecast' to simulate demand and prep guidance."
          action={
            <Button
              variant="primary"
              size="sm"
              leftIcon={<Sparkles className="w-4 h-4" />}
              onClick={() => handleGenerate()}
            >
              Generate Sample Forecast
            </Button>
          }
          className="py-14 border-slate-200 bg-white shadow-card"
        />
      )}

      {/* Forecast Results View */}
      {!isGenerating && forecastResult && (
        <div className="space-y-6">
          {/* Key Metric Highlights */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="p-5 rounded-card bg-white border border-slate-200 shadow-card space-y-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Predicted Demand
              </span>
              <p className="text-2xl font-bold text-slate-900 pt-0.5">
                {forecastResult.predictedDemandServings}
                <span className="text-xs font-normal text-slate-500 ml-1">servings</span>
              </p>
              <p className="text-[11px] text-slate-400">
                Baseline student consumption estimate
              </p>
            </div>

            <div className="p-5 rounded-card bg-white border border-slate-200 shadow-card space-y-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Recommended Preparation
              </span>
              <p className="text-2xl font-bold text-brand-600 pt-0.5">
                {forecastResult.recommendedPrepServings}
                <span className="text-xs font-normal text-slate-500 ml-1">servings</span>
              </p>
              <p className="text-[11px] text-emerald-600 font-medium">
                Includes +{forecastResult.safetyBufferServings} portion safety buffer (8%)
              </p>
            </div>

            <div className="p-5 rounded-card bg-white border border-slate-200 shadow-card space-y-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Selected Menu Item
              </span>
              <p className="text-base font-bold text-slate-900 pt-1 truncate">
                {forecastResult.itemName}
              </p>
              <p className="text-[11px] text-slate-400">
                Date: {forecastResult.forecastDate}
              </p>
            </div>

            <div className="p-5 rounded-card bg-white border border-slate-200 shadow-card space-y-1">
              <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
                Model Status
              </span>
              <div className="pt-1 flex items-center gap-1.5">
                <Badge variant={forecastResult.isDemoSimulation ? 'warning' : 'brand'} size="sm" hasDot>
                  {forecastResult.isDemoSimulation
                    ? 'Offline Simulation'
                    : `${forecastResult.modelIdentifier || 'ML Model'}${forecastResult.modelVersion ? ` v${forecastResult.modelVersion}` : ''}`}
                </Badge>
              </div>
              <p className="text-[11px] text-slate-400 pt-1">
                {forecastResult.isDemoSimulation
                  ? 'Backend unreachable; demo fallback active'
                  : forecastResult.isSyntheticData
                  ? 'Trained on synthetic pipeline dataset'
                  : 'Phase 6 ML Inference Active'}
              </p>
            </div>
          </div>

          {/* Chart & Recommendation Panel Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Forecast Trend Chart */}
            <div className="lg:col-span-2">
              <ChartContainer
                title="Forecast Distribution Curve"
                description={
                  forecastResult.period === 'daily'
                    ? 'Estimated demand distribution across meal hours'
                    : 'Projected demand progression across the week'
                }
                badge={
                  <Badge variant="neutral" size="sm">
                    {forecastResult.period === 'daily' ? 'Hourly Shifts' : 'Daily Breakdown'}
                  </Badge>
                }
              >
                <LineChart
                  data={chartPoints}
                  valueSuffix=" servings"
                  color="#16865A"
                  height={240}
                />
              </ChartContainer>
            </div>

            {/* Preparation Recommendation Panel */}
            <Card className="lg:col-span-1 border-slate-200 flex flex-col justify-between">
              <CardHeader>
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-lg bg-brand-100 text-brand-700 flex items-center justify-center">
                    <ChefHat className="w-4 h-4" />
                  </div>
                  <div>
                    <CardTitle>Kitchen Action Plan</CardTitle>
                    <CardDescription>Operational prep recommendation</CardDescription>
                  </div>
                </div>
              </CardHeader>

              <CardContent className="space-y-4">
                <div className="p-3.5 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 leading-relaxed space-y-2">
                  <div className="font-semibold text-slate-900 flex items-center gap-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                    <span>Prep Guidance</span>
                  </div>
                  <p>{forecastResult.recommendationNote}</p>
                </div>

                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between py-1.5 border-b border-slate-100 text-slate-600">
                    <span className="flex items-center gap-1.5">
                      <UtensilsCrossed className="w-3.5 h-3.5 text-slate-400" />
                      Baseline Demand:
                    </span>
                    <span className="font-semibold text-slate-900">
                      {forecastResult.predictedDemandServings} portions
                    </span>
                  </div>
                  <div className="flex items-center justify-between py-1.5 border-b border-slate-100 text-slate-600">
                    <span className="flex items-center gap-1.5">
                      <Layers className="w-3.5 h-3.5 text-slate-400" />
                      Safety Margin:
                    </span>
                    <span className="font-semibold text-slate-900">
                      +{forecastResult.safetyBufferServings} portions (8%)
                    </span>
                  </div>
                  <div className="flex items-center justify-between py-1.5 text-slate-600">
                    <span className="flex items-center gap-1.5">
                      <ArrowRight className="w-3.5 h-3.5 text-slate-400" />
                      Total Kitchen Batch:
                    </span>
                    <span className="font-bold text-brand-600">
                      {forecastResult.recommendedPrepServings} portions
                    </span>
                  </div>
                </div>

                {/* Important Notice Callout */}
                <div className="p-3 rounded-lg bg-amber-50/80 border border-amber-200 text-[11px] text-amber-900 space-y-1">
                  <div className="flex items-center gap-1.5 font-semibold text-amber-800">
                    <ShieldAlert className="w-3.5 h-3.5 shrink-0" />
                    <span>Notice on Forecast Authenticity</span>
                  </div>
                  <p className="leading-normal">
                    This preview is generated from illustrative campus parameters. Real model accuracy metrics (e.g. MAE/RMSE) will connect with the Phase 5 ML service. No synthetic accuracy percentages are fabricated.
                  </p>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      )}
    </AppLayout>
  );
}
