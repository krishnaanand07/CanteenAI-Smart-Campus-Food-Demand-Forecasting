import { useCallback, useEffect, useState } from 'react';
import { AppLayout } from '@/layouts/AppLayout';
import { PageHeader } from '@/components/common/PageHeader';
import { DemoDataBanner } from '@/components/dashboard/DemoDataBanner';
import { ChartContainer } from '@/components/charts/ChartContainer';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { Select } from '@/components/ui/Select';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { CardSkeleton } from '@/components/ui/LoadingState';
import { ComparisonChart } from '@/components/charts/ComparisonChart';
import { LineChart } from '@/components/charts/LineChart';
import { BarChart } from '@/components/charts/BarChart';
import {
  dashboardService,
  type ActualVsPredictedPoint,
  type FoodItemWastage,
  type ModelMetrics,
  type RecentSaleRow,
  type SalesByItemPoint,
  type WastageDataPoint,
} from '@/services/dashboardService';
import {
  BarChart3,
  Trash2,
  TrendingDown,
  Info,
  Clock,
  Cpu,
} from 'lucide-react';

export function PerformancePage() {
  const [dateRange, setDateRange] = useState('7d');
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [actualVsPredicted, setActualVsPredicted] = useState<ActualVsPredictedPoint[]>([]);
  const [salesByItem, setSalesByItem] = useState<SalesByItemPoint[]>([]);
  const [recentSales, setRecentSales] = useState<RecentSaleRow[]>([]);
  const [wastageTrend, setWastageTrend] = useState<WastageDataPoint[]>([]);
  const [itemWastage, setItemWastage] = useState<FoodItemWastage[]>([]);
  const [totalRecordedWastage, setTotalRecordedWastage] = useState(0);
  const [totalEstimatedWastage, setTotalEstimatedWastage] = useState(0);
  const [modelMetrics, setModelMetrics] = useState<ModelMetrics | null>(null);

  const loadAnalytics = useCallback(async (selectedRange: string) => {
    setIsLoading(true);
    setLoadError(null);
    const [salesRes, wastageRes, evalRes] = await Promise.all([
      dashboardService.getSalesAnalytics(selectedRange),
      dashboardService.getWastageAnalytics(),
      dashboardService.getModelEvaluationMetrics(),
    ]);

    if (!salesRes.success && !wastageRes.success) {
      setLoadError(salesRes.message || wastageRes.message || 'Unable to load performance analytics.');
    }

    if (salesRes.success && salesRes.data) {
      setActualVsPredicted(salesRes.data.actualVsPredicted);
      setSalesByItem(salesRes.data.salesByItem);
      setRecentSales(salesRes.data.recentSales);
    }

    if (wastageRes.success && wastageRes.data) {
      setWastageTrend(wastageRes.data.trend);
      setItemWastage(wastageRes.data.itemWastage);
      setTotalRecordedWastage(wastageRes.data.totalRecordedPortions);
      setTotalEstimatedWastage(wastageRes.data.totalEstimatedPortions);
    }

    if (evalRes.data) {
      setModelMetrics(evalRes.data);
    }

    setIsLoading(false);
  }, []);

  useEffect(() => {
    loadAnalytics(dateRange);
  }, [dateRange, loadAnalytics]);

  const comparisonData = actualVsPredicted.map((pt) => ({
    label: pt.label,
    seriesA: pt.actualDemand,
    seriesB: pt.predictedDemand,
  }));

  const wastageLineData = wastageTrend.map((pt) => ({
    label: pt.label,
    value: pt.estimatedWastage + (pt.recordedWastage ?? 0),
  }));

  const salesByItemData = salesByItem.slice(0, 6).map((item) => ({
    label: item.itemName.split(' ')[0],
    value: item.revenue,
    sublabel: `₹${item.revenue.toLocaleString('en-IN')}`,
  }));

  return (
    <AppLayout pageTitle="Sales & Performance" breadcrumb="CanteenAI / Analytics">
      <PageHeader
        title="Sales & Performance"
        description="Analyze historical sales, forecast performance and food wastage."
        badge={
          <Badge variant="brand" hasDot size="sm">
            Operational Analytics
          </Badge>
        }
        actions={
          <div className="flex items-center gap-2">
            <div className="w-44">
              <Select
                value={dateRange}
                onChange={(e) => setDateRange(e.target.value)}
                options={[
                  { value: '7d', label: 'Last 7 Days' },
                  { value: '14d', label: 'Last 14 Days' },
                  { value: '30d', label: 'Last 30 Days' },
                  { value: 'semester', label: 'Current Semester' },
                ]}
              />
            </div>
          </div>
        }
      />

      <DemoDataBanner isDemo={false} />

      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
          <CardSkeleton />
          <CardSkeleton />
        </div>
      ) : loadError ? (
        <ErrorState
          title="Unable to Load Performance Analytics"
          message={loadError}
          onRetry={() => loadAnalytics(dateRange)}
        />
      ) : (
        <>
          {/* 1. Actual vs Predicted Demand Comparison Section */}
          <div className="mb-8">
            <ChartContainer
              title="Actual Demand vs. Predicted Demand"
              description="Compare recorded daily sales totals against saved daily model forecasts"
              badge={
                <Badge variant="neutral" size="sm">
                  {comparisonData.length > 0 ? `${comparisonData.length} Matched Days` : 'No Matched Pairs'}
                </Badge>
              }
            >
              {comparisonData.length > 0 ? (
                <ComparisonChart
                  data={comparisonData}
                  seriesAName="Actual Demand"
                  seriesBName="Predicted Demand"
                  height={260}
                />
              ) : (
                <EmptyState
                  title="No Matched Actual vs. Predicted Pairs Yet"
                  description="Generate forecasts and record actual daily sales for matching dates to compare predicted vs. actual demand."
                  className="py-10"
                />
              )}
            </ChartContainer>
          </div>

          {/* 2. Sales by Food Item & Food Wastage Analytics Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <ChartContainer
              title="Gross Sales by Food Item"
              description="Revenue generated per menu item for selected period (₹)"
              badge={
                <Badge variant="neutral" size="sm">
                  {salesByItemData.length > 0 ? `Top ${salesByItemData.length} Items` : 'No Sales'}
                </Badge>
              }
            >
              {salesByItemData.length > 0 ? (
                <BarChart
                  data={salesByItemData}
                  color="#16865A"
                  height={220}
                  valueSuffix=" ₹"
                />
              ) : (
                <EmptyState
                  title="No Item Sales in Selected Range"
                  description="Record sales transactions in the database to view revenue by food item."
                  className="py-10"
                />
              )}
            </ChartContainer>

            <ChartContainer
              title="Food Wastage Trend"
              description={`Recorded (${totalRecordedWastage} portions) & estimated (${totalEstimatedWastage} portions) daily surplus`}
              badge={
                <Badge variant="warning" size="sm">
                  Surplus Monitor
                </Badge>
              }
            >
              {wastageLineData.length > 0 ? (
                <LineChart
                  data={wastageLineData}
                  color="#D97706"
                  valueSuffix=" servings"
                  height={220}
                />
              ) : (
                <EmptyState
                  title="No Wastage Logs Recorded"
                  description="Recorded kitchen surplus and estimated over-prep variance will display here once logged."
                  className="py-10"
                />
              )}
            </ChartContainer>
          </div>

          {/* 3. Food Wastage Item Ranking & Distinction */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
            <Card className="lg:col-span-1 border-slate-200 p-5 space-y-3 bg-slate-50/50">
              <div className="flex items-center gap-2 text-slate-800 font-semibold text-xs">
                <Trash2 className="w-4 h-4 text-amber-600" />
                <span>Wastage Distinction Guide</span>
              </div>
              <div className="space-y-2.5 text-xs text-slate-600 leading-relaxed">
                <div className="p-3 bg-white rounded-lg border border-slate-200/80">
                  <span className="font-bold text-slate-900 block mb-0.5">
                    Recorded Surplus ({totalRecordedWastage} portions)
                  </span>
                  <span>
                    Physical plate returns and counter leftovers measured and entered into the disposal register.
                  </span>
                </div>
                <div className="p-3 bg-white rounded-lg border border-slate-200/80">
                  <span className="font-bold text-slate-900 block mb-0.5">
                    Estimated Wastage ({totalEstimatedWastage} portions)
                  </span>
                  <span>
                    Variance between batch preparation orders and completed POS receipts prior to manual logging.
                  </span>
                </div>
              </div>
            </Card>

            <Card className="lg:col-span-2 border-slate-200">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Food Items with Higher Surplus</CardTitle>
                    <CardDescription>
                      Menu offerings with logged recorded or estimated wastage
                    </CardDescription>
                  </div>
                  <TrendingDown className="w-4 h-4 text-amber-500" />
                </div>
              </CardHeader>
              <CardContent className="space-y-3">
                {itemWastage.length > 0 ? (
                  itemWastage.map((item) => (
                    <div
                      key={item.itemName}
                      className="p-3 rounded-lg border border-slate-100 bg-slate-50/40 flex items-center justify-between gap-4"
                    >
                      <div className="space-y-0.5 min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="font-semibold text-slate-900 text-xs truncate">
                            {item.itemName}
                          </span>
                          <Badge variant="neutral" size="sm" className="text-[10px]">
                            {item.category}
                          </Badge>
                        </div>
                        <p className="text-[11px] text-slate-500 font-mono">
                          {item.wastedServings} wasted portions recorded
                        </p>
                      </div>

                      <div className="flex items-center gap-3 shrink-0">
                        <div className="text-right">
                          <span className="text-xs font-bold text-slate-900 block">
                            {item.wastageRate}%
                          </span>
                          <span className="text-[10px] text-slate-400">wastage rate</span>
                        </div>
                        <Badge
                          variant={
                            item.status === 'High Variance'
                              ? 'error'
                              : item.status === 'Moderate'
                              ? 'warning'
                              : 'success'
                          }
                          size="sm"
                        >
                          {item.status}
                        </Badge>
                      </div>
                    </div>
                  ))
                ) : (
                  <EmptyState
                    title="No Surplus Variances Recorded"
                    description="Item-level wastage rankings will populate from /api/wastage records."
                    className="py-8"
                  />
                )}
              </CardContent>
            </Card>
          </div>

          {/* 4. Historical Sales Table Section */}
          <Card className="mb-8 border-slate-200">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <BarChart3 className="w-4 h-4 text-brand-600" />
                  <div>
                    <CardTitle>Historical Sales Log</CardTitle>
                    <CardDescription>
                      Aggregated item-by-day operational sales records
                    </CardDescription>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 text-xs text-slate-400 font-medium">
                  <Clock className="w-3.5 h-3.5" />
                  <span>Showing {recentSales.length} records</span>
                </div>
              </div>
            </CardHeader>
            <CardContent className="p-0">
              {recentSales.length > 0 ? (
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-100 uppercase tracking-wider text-[10px]">
                      <tr>
                        <th className="py-2.5 px-4">Date</th>
                        <th className="py-2.5 px-3">Food Item</th>
                        <th className="py-2.5 px-3">Category</th>
                        <th className="py-2.5 px-3 text-center">Units Sold</th>
                        <th className="py-2.5 px-4 text-right">Gross Revenue</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100 text-slate-700">
                      {recentSales.map((row, idx) => (
                        <tr key={`${row.date}-${row.item}-${idx}`} className="hover:bg-slate-50/60 transition-colors">
                          <td className="py-2.5 px-4 font-mono text-slate-500 text-[11px]">
                            {row.date}
                          </td>
                          <td className="py-2.5 px-3 font-semibold text-slate-900">
                            {row.item}
                          </td>
                          <td className="py-2.5 px-3 text-slate-500">{row.category}</td>
                          <td className="py-2.5 px-3 text-center font-mono font-medium">
                            {row.units}
                          </td>
                          <td className="py-2.5 px-4 text-right font-medium text-slate-900">
                            ₹{row.revenue.toLocaleString('en-IN')}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <div className="p-6">
                  <EmptyState
                    title="No Historical Sales in Selected Period"
                    description="Import historical POS records via POST /api/sales or POST /api/sales/bulk-upload to inspect item-level history."
                    className="py-6"
                  />
                </div>
              )}
            </CardContent>
          </Card>

          {/* 5. Model Evaluation Section */}
          <Card className="border-slate-200">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Cpu className="w-4 h-4 text-slate-500" />
                  <div>
                    <CardTitle>Model Evaluation Scorecard</CardTitle>
                    <CardDescription>
                      Holdout test set error metrics from the Phase 6 ML pipeline
                    </CardDescription>
                  </div>
                </div>
                <Badge variant={modelMetrics?.isModelTrained ? 'brand' : 'neutral'} size="sm">
                  {modelMetrics?.isModelTrained ? 'Evaluated' : 'Not Evaluated'}
                </Badge>
              </div>
            </CardHeader>
            <CardContent className="space-y-5">
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 space-y-1">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                    MAE (Mean Absolute Error)
                  </span>
                  <p className={`text-xl font-bold font-mono pt-1 ${modelMetrics?.mae != null ? 'text-slate-900' : 'text-slate-400'}`}>
                    {modelMetrics?.mae != null ? modelMetrics.mae.toFixed(2) : '--'}{' '}
                    <span className="text-xs font-normal text-slate-400">servings</span>
                  </p>
                  <p className="text-[11px] text-slate-400">
                    Average magnitude of forecast errors
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 space-y-1">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                    RMSE (Root Mean Squared Error)
                  </span>
                  <p className={`text-xl font-bold font-mono pt-1 ${modelMetrics?.rmse != null ? 'text-slate-900' : 'text-slate-400'}`}>
                    {modelMetrics?.rmse != null ? modelMetrics.rmse.toFixed(2) : '--'}{' '}
                    <span className="text-xs font-normal text-slate-400">servings</span>
                  </p>
                  <p className="text-[11px] text-slate-400">
                    Penalizes large forecast variances
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 space-y-1">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                    MAPE (Percentage Error)
                  </span>
                  <p className={`text-xl font-bold font-mono pt-1 ${modelMetrics?.mape != null ? 'text-slate-900' : 'text-slate-400'}`}>
                    {modelMetrics?.mape != null ? `${modelMetrics.mape.toFixed(2)}` : '--'}{' '}
                    <span className="text-xs font-normal text-slate-400">%</span>
                  </p>
                  <p className="text-[11px] text-slate-400">
                    Computed strictly on non-zero actuals
                  </p>
                </div>
              </div>

              {modelMetrics?.isModelTrained ? (
                <div className="p-4 rounded-xl bg-emerald-50/70 border border-emerald-200 text-xs text-slate-700 space-y-1.5">
                  <div className="flex flex-wrap items-center gap-2 font-semibold text-emerald-900">
                    <span>Model: {modelMetrics.modelIdentifier} (v{modelMetrics.modelVersion || '1.0.0'})</span>
                    {modelMetrics.isSyntheticData && (
                      <Badge variant="warning" size="sm">Synthetic Pipeline Data</Badge>
                    )}
                  </div>
                  <p className="text-[11px] text-slate-600">{modelMetrics.statusMessage}</p>
                  <p className="text-[11px] text-slate-500 font-mono">
                    Holdout Test Range: {modelMetrics.testDataDateRange || 'N/A'} | Training Samples: {modelMetrics.trainingSamplesCount} | Evaluated: {modelMetrics.evaluationDate || 'N/A'}
                  </p>
                </div>
              ) : (
                <EmptyState
                  icon={<Cpu className="w-6 h-6 text-slate-400" />}
                  title="Model Evaluation Metrics Unavailable"
                  description={
                    modelMetrics?.statusMessage ||
                    'Evaluation scores are not fabricated. Execute the ML training pipeline to generate authentic holdout test metrics.'
                  }
                  className="py-8 bg-slate-50/50 border-slate-200"
                />
              )}

              <div className="p-4 rounded-xl bg-slate-100/70 border border-slate-200 text-xs text-slate-600 flex items-start gap-3">
                <Info className="w-4 h-4 text-slate-500 shrink-0 mt-0.5" />
                <div className="space-y-1">
                  <p className="font-semibold text-slate-800">
                    Mathematical Note on Zero Actual Values in MAPE
                  </p>
                  <p className="leading-relaxed text-[11px]">
                    When computing MAPE = (1/n) * Σ |(Actual - Predicted) / Actual|, days with zero sales (such as Sunday closures or campus holidays) cause division-by-zero distortions. CanteenAI computes MAPE strictly on non-zero actuals (`y_true &gt; 0`) and reports WAPE (`Σ|Actual - Predicted| / ΣActual`) alongside it.
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </>
      )}
    </AppLayout>
  );
}
