import { useState, useEffect } from 'react';
import { AppLayout } from '@/layouts/AppLayout';
import { PageHeader } from '@/components/common/PageHeader';
import { KpiCard } from '@/components/dashboard/KpiCard';
import { DemoDataBanner } from '@/components/dashboard/DemoDataBanner';
import { InsightCard } from '@/components/dashboard/InsightCard';
import { ChartContainer } from '@/components/charts/ChartContainer';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { EmptyState } from '@/components/ui/EmptyState';
import { ErrorState } from '@/components/ui/ErrorState';
import { CardSkeleton } from '@/components/ui/LoadingState';
import { LineChart } from '@/components/charts/LineChart';
import { BarChart } from '@/components/charts/BarChart';
import {
  dashboardService,
  type KpiMetrics,
  type DailySalesDataPoint,
  type DemandByItemPoint,
  type PopularItem,
  type RecentActivity,
  type DashboardInsight,
} from '@/services/dashboardService';
import {
  IndianRupee,
  ShoppingBag,
  TrendingUp,
  Trash2,
  Sparkles,
  Clock,
  UtensilsCrossed,
} from 'lucide-react';

const EMPTY_KPIS: KpiMetrics = {
  totalSales: 0,
  totalOrders: 0,
  averageOrderValue: 0,
  estimatedWastageRate: 0,
  wastedQuantityServings: 0,
  periodLabel: 'Operational Database Records',
};

export function OverviewPage() {
  const [kpis, setKpis] = useState<KpiMetrics>(EMPTY_KPIS);
  const [salesTrend, setSalesTrend] = useState<DailySalesDataPoint[]>([]);
  const [demandByItem, setDemandByItem] = useState<DemandByItemPoint[]>([]);
  const [popularItems, setPopularItems] = useState<PopularItem[]>([]);
  const [recentActivity, setRecentActivity] = useState<RecentActivity[]>([]);
  const [insights, setInsights] = useState<DashboardInsight[]>([]);
  const [isDemo, setIsDemo] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const loadData = async () => {
    setIsLoading(true);
    setLoadError(null);
    const res = await dashboardService.getDashboardOverview();
    if (res.success && res.data) {
      setKpis(res.data.kpis);
      setSalesTrend(res.data.salesTrend);
      setDemandByItem(res.data.demandByItem);
      setPopularItems(res.data.popularItems);
      setRecentActivity(res.data.recentActivity);
      setInsights(res.data.insights);
      setIsDemo(res.data.isDemo);
    } else {
      setLoadError(res.message || 'Unable to fetch operational overview.');
    }
    setIsLoading(false);
  };

  useEffect(() => {
    loadData();
  }, []);

  const lineChartData = salesTrend.map((d) => ({
    label: `${d.day} (${d.date.slice(5)})`,
    value: d.revenue,
  }));

  const barChartData = demandByItem.map((item) => ({
    label: item.name.split(' ')[0],
    value: item.servingsSold,
    sublabel: item.name,
  }));

  return (
    <AppLayout pageTitle="Overview" breadcrumb="CanteenAI / Operations">
      <PageHeader
        title="Overview"
        description="Monitor canteen demand, sales performance and food preparation insights."
        badge={
          <Badge variant={isDemo ? 'warning' : 'brand'} hasDot size="sm">
            {isDemo ? 'Offline Demo' : 'Live Database'}
          </Badge>
        }
      />

      <DemoDataBanner isDemo={isDemo} />

      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
          <CardSkeleton />
        </div>
      ) : loadError ? (
        <ErrorState
          title="Unable to Load Dashboard Overview"
          message={loadError}
          onRetry={loadData}
        />
      ) : (
        <>
          {/* KPI Cards Row */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            <KpiCard
              title="Total Sales"
              value={`₹${kpis.totalSales.toLocaleString('en-IN')}`}
              subtitle={kpis.periodLabel}
              icon={IndianRupee}
              badgeText={isDemo ? 'Demo' : 'Live DB'}
            />

            <KpiCard
              title="Total Orders"
              value={kpis.totalOrders.toLocaleString('en-IN')}
              subtitle="Recorded sales transactions"
              icon={ShoppingBag}
              badgeText={isDemo ? 'Demo' : 'Live DB'}
            />

            <KpiCard
              title="Average Order Value"
              value={`₹${kpis.averageOrderValue.toFixed(2)}`}
              subtitle="Average transaction revenue"
              icon={TrendingUp}
              badgeText={isDemo ? 'Demo' : 'Live DB'}
            />

            <KpiCard
              title="Estimated Food Wastage"
              value={`${kpis.estimatedWastageRate}%`}
              subtitle={`${kpis.wastedQuantityServings} surplus portions logged`}
              icon={Trash2}
              badgeText={isDemo ? 'Demo' : 'Live DB'}
            />
          </div>

          {/* Analytics Charts Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <ChartContainer
              title="Daily Sales Trend"
              description="Recorded gross revenue across recent operational days (₹)"
              badge={
                <Badge variant="neutral" size="sm">
                  {salesTrend.length > 0 ? `${salesTrend.length} Days` : 'No Sales'}
                </Badge>
              }
            >
              {lineChartData.length > 0 ? (
                <LineChart
                  data={lineChartData}
                  valuePrefix="₹"
                  color="#16865A"
                  height={230}
                />
              ) : (
                <EmptyState
                  title="No Sales Trend Recorded"
                  description="Log POS sales or upload a sales CSV via the backend API to visualize daily revenue trends."
                  className="py-10"
                />
              )}
            </ChartContainer>

            <ChartContainer
              title="Demand by Food Item"
              description="Total serving quantities recorded per menu item"
              badge={
                <Badge variant="neutral" size="sm">
                  Servings Sold
                </Badge>
              }
            >
              {barChartData.length > 0 ? (
                <BarChart
                  data={barChartData}
                  color="#16865A"
                  height={230}
                  valueSuffix=" servings"
                />
              ) : (
                <EmptyState
                  title="No Item Demand Recorded"
                  description="Once sales records are added to the database, item-wise demand volume appears here."
                  className="py-10"
                />
              )}
            </ChartContainer>
          </div>

          {/* Popular Items & Recent Activity */}
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
            <Card className="lg:col-span-1 border-slate-200">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Popular Food Items</CardTitle>
                    <CardDescription>Top selling items from recorded sales</CardDescription>
                  </div>
                  <UtensilsCrossed className="w-4 h-4 text-slate-400" />
                </div>
              </CardHeader>
              <CardContent>
                {popularItems.length > 0 ? (
                  <div className="space-y-3.5">
                    {popularItems.map((item) => (
                      <div key={item.name} className="space-y-1">
                        <div className="flex items-center justify-between text-xs">
                          <span className="font-semibold text-slate-800 flex items-center gap-2">
                            <span className="w-4 h-4 rounded-full bg-slate-100 text-slate-600 flex items-center justify-center text-[10px] font-bold">
                              {item.rank}
                            </span>
                            {item.name}
                          </span>
                          <span className="text-slate-500 font-mono text-[11px]">
                            {item.servingsSold} ({item.percentageOfTotal}%)
                          </span>
                        </div>
                        <div className="w-full bg-slate-100 h-1.5 rounded-full overflow-hidden">
                          <div
                            className="bg-brand-500 h-full rounded-full"
                            style={{ width: `${Math.min(100, item.percentageOfTotal)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <EmptyState
                    title="No Popular Items Yet"
                    description="Record sales transactions to compute item rankings."
                    className="py-6"
                  />
                )}
              </CardContent>
            </Card>

            <Card className="lg:col-span-2 border-slate-200">
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div>
                    <CardTitle>Recent Sales Activity</CardTitle>
                    <CardDescription>Latest recorded transactions in database</CardDescription>
                  </div>
                  <Clock className="w-4 h-4 text-slate-400" />
                </div>
              </CardHeader>
              <CardContent className="p-0">
                {recentActivity.length > 0 ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead className="bg-slate-50 text-slate-500 font-semibold border-b border-slate-100 uppercase tracking-wider text-[10px]">
                        <tr>
                          <th className="py-2.5 px-4">TX ID</th>
                          <th className="py-2.5 px-3">Item</th>
                          <th className="py-2.5 px-3">Category</th>
                          <th className="py-2.5 px-3 text-center">Qty</th>
                          <th className="py-2.5 px-3">Amount</th>
                          <th className="py-2.5 px-3">Time</th>
                          <th className="py-2.5 px-4 text-right">Status</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 text-slate-700">
                        {recentActivity.map((tx) => (
                          <tr key={tx.id} className="hover:bg-slate-50/60 transition-colors">
                            <td className="py-2.5 px-4 font-mono font-medium text-slate-500 text-[11px]">
                              {tx.id}
                            </td>
                            <td className="py-2.5 px-3 font-semibold text-slate-900">
                              {tx.item}
                            </td>
                            <td className="py-2.5 px-3 text-slate-500">{tx.category}</td>
                            <td className="py-2.5 px-3 text-center font-mono">{tx.quantity}</td>
                            <td className="py-2.5 px-3 font-medium text-slate-900">
                              ₹{tx.amount}
                            </td>
                            <td className="py-2.5 px-3 text-slate-400 text-[11px] font-mono">
                              {tx.time}
                            </td>
                            <td className="py-2.5 px-4 text-right">
                              <Badge variant="success" size="sm" hasDot>
                                {tx.status}
                              </Badge>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div className="p-6">
                    <EmptyState
                      title="No Sales Transactions Yet"
                      description="Your database is connected and ready. New POS transactions will appear here immediately."
                      className="py-6"
                    />
                  </div>
                )}
              </CardContent>
            </Card>
          </div>

          {/* AI & Rule-Based Insights Section */}
          <Card className="border-brand-200/80 bg-brand-50/20">
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="w-8 h-8 rounded-lg bg-brand-100 text-brand-700 flex items-center justify-center">
                    <Sparkles className="w-4 h-4" />
                  </div>
                  <div>
                    <CardTitle className="text-brand-950">Operational Demand Insights</CardTitle>
                    <CardDescription>
                      Rule-based insights derived strictly from recorded database metrics
                    </CardDescription>
                  </div>
                </div>
                <Badge variant="brand" size="sm">
                  {insights.length > 0 ? 'Data-Backed Rules' : 'Awaiting Sales Data'}
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              {insights.length > 0 ? (
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  {insights.map((ins) => (
                    <InsightCard
                      key={ins.title}
                      title={ins.title}
                      type={ins.type === 'warning' ? 'warning' : ins.type === 'velocity' ? 'velocity' : 'rush'}
                      description={ins.description}
                      recommendation={ins.recommendation}
                      badgeText="Computed Rule"
                    />
                  ))}
                </div>
              ) : (
                <EmptyState
                  title="No Operational Insights Available Yet"
                  description="Operational insights are generated strictly from real sales and wastage records—no synthetic alerts are fabricated when sales history is empty."
                  className="py-6 bg-white/70"
                />
              )}
            </CardContent>
          </Card>
        </>
      )}
    </AppLayout>
  );
}
