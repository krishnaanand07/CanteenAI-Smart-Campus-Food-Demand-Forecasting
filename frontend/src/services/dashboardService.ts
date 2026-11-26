/**
 * Dashboard & Analytics API Service Layer
 * Connected to FastAPI backend via centralized apiFetch with structured offline fallback.
 */

import { ALLOW_DEMO_FALLBACK, apiFetch, type ApiResponse } from './api';

export interface KpiMetrics {
  totalSales: number;
  totalOrders: number;
  averageOrderValue: number;
  estimatedWastageRate: number;
  wastedQuantityServings: number;
  periodLabel: string;
}

export interface DailySalesDataPoint {
  date: string;
  day: string;
  revenue: number;
  orders: number;
}

export interface DemandByItemPoint {
  name: string;
  category: string;
  servingsSold: number;
  revenue: number;
}

export interface DashboardInsight {
  title: string;
  type: 'rush' | 'warning' | 'velocity' | string;
  description: string;
  recommendation: string;
}

export interface FoodItemDemand {
  id: string;
  name: string;
  category: 'breakfast' | 'lunch' | 'snacks' | 'beverages';
  dailyDemandServings: number;
  revenue: number;
  trendPercentage: number;
}

export interface PopularItem {
  rank: number;
  name: string;
  category: string;
  servingsSold: number;
  percentageOfTotal: number;
}

export interface RecentActivity {
  id: string;
  time: string;
  item: string;
  category: string;
  quantity: number;
  amount: number;
  status: 'Completed' | 'In Preparation' | 'Delivered';
}

export interface ForecastRequest {
  itemId: string;
  forecastDate: string;
  period: 'daily' | 'weekly';
}

export interface ForecastResult {
  itemId: string;
  itemName: string;
  forecastDate: string;
  period: 'daily' | 'weekly';
  predictedDemandServings: number;
  recommendedPrepServings: number;
  safetyBufferServings: number;
  estimatedWasteReductionServings: number;
  hourlyOrDailyBreakdown: {
    label: string;
    predictedDemand: number;
    recommendedPrep: number;
  }[];
  recommendationNote: string;
  isDemoSimulation: boolean;
  modelIdentifier?: string;
  modelVersion?: string;
  isSyntheticData?: boolean;
  planningDisclaimer?: string;
}

export interface ActualVsPredictedPoint {
  date: string;
  label: string;
  actualDemand: number;
  predictedDemand: number;
}

export interface SalesByItemPoint {
  itemName: string;
  category: string;
  unitsSold: number;
  revenue: number;
}

export interface RecentSaleRow {
  date: string;
  item: string;
  category: string;
  units: number;
  revenue: number;
}

export interface WastageDataPoint {
  date: string;
  label: string;
  estimatedWastage: number;
  recordedWastage?: number;
}

export interface FoodItemWastage {
  itemName: string;
  category: string;
  wastedServings: number;
  wastageRate: number;
  status: 'High Variance' | 'Moderate' | 'Controlled';
}

export interface ModelMetrics {
  modelIdentifier?: string | null;
  modelVersion?: string | null;
  mae: number | null;
  rmse: number | null;
  mape: number | null;
  mapeValid?: boolean | null;
  wape: number | null;
  evaluationDate?: string | null;
  testDataDateRange?: string | null;
  trainingDataDateRange?: string | null;
  trainingSamplesCount: number;
  lastTrainedDate: string | null;
  isModelTrained: boolean;
  isSyntheticData?: boolean;
  statusMessage: string;
}

// Offline-only fallback demo fixtures (never returned when backend responds)
export const DEMO_KPIS: KpiMetrics = {
  totalSales: 48250,
  totalOrders: 1280,
  averageOrderValue: 37.7,
  estimatedWastageRate: 5.8,
  wastedQuantityServings: 78,
  periodLabel: 'Offline Demo Sample',
};

export const DEMO_SALES_TREND: DailySalesDataPoint[] = [
  { date: '2026-11-19', day: 'Thu', revenue: 42100, orders: 1120 },
  { date: '2026-11-20', day: 'Fri', revenue: 46800, orders: 1240 },
  { date: '2026-11-21', day: 'Sat', revenue: 28400, orders: 740 },
  { date: '2026-11-22', day: 'Sun', revenue: 16200, orders: 420 },
  { date: '2026-11-23', day: 'Mon', revenue: 49500, orders: 1310 },
  { date: '2026-11-24', day: 'Tue', revenue: 51200, orders: 1360 },
  { date: '2026-11-25', day: 'Wed', revenue: 48250, orders: 1280 },
];

export const DEMO_FOOD_ITEMS: FoodItemDemand[] = [
  { id: 'item-1', name: 'Veg Thali', category: 'lunch', dailyDemandServings: 320, revenue: 19200, trendPercentage: 4.5 },
  { id: 'item-2', name: 'Masala Dosa', category: 'breakfast', dailyDemandServings: 245, revenue: 11025, trendPercentage: 6.2 },
  { id: 'item-3', name: 'Veg Biryani', category: 'lunch', dailyDemandServings: 210, revenue: 16800, trendPercentage: 2.1 },
  { id: 'item-4', name: 'Paneer Kathi Roll', category: 'snacks', dailyDemandServings: 185, revenue: 11100, trendPercentage: 8.4 },
  { id: 'item-5', name: 'Samosa (2 pcs)', category: 'snacks', dailyDemandServings: 290, revenue: 5800, trendPercentage: -1.8 },
  { id: 'item-6', name: 'Idli Vada Combo', category: 'breakfast', dailyDemandServings: 160, revenue: 7200, trendPercentage: 1.5 },
  { id: 'item-7', name: 'South Indian Meal', category: 'lunch', dailyDemandServings: 140, revenue: 8400, trendPercentage: -0.8 },
  { id: 'item-8', name: 'Filter Coffee / Tea', category: 'beverages', dailyDemandServings: 410, revenue: 6150, trendPercentage: 3.0 },
];

export const DEMO_POPULAR_ITEMS: PopularItem[] = [
  { rank: 1, name: 'Filter Coffee / Tea', category: 'Beverages', servingsSold: 410, percentageOfTotal: 20.8 },
  { rank: 2, name: 'Veg Thali', category: 'Lunch', servingsSold: 320, percentageOfTotal: 16.2 },
  { rank: 3, name: 'Samosa (2 pcs)', category: 'Snacks', servingsSold: 290, percentageOfTotal: 14.7 },
  { rank: 4, name: 'Masala Dosa', category: 'Breakfast', servingsSold: 245, percentageOfTotal: 12.4 },
  { rank: 5, name: 'Veg Biryani', category: 'Lunch', servingsSold: 210, percentageOfTotal: 10.6 },
];

export const DEMO_RECENT_ACTIVITY: RecentActivity[] = [
  { id: 'TX-9104', time: '13:42', item: 'Veg Thali', category: 'Lunch', quantity: 2, amount: 120, status: 'Completed' },
  { id: 'TX-9103', time: '13:38', item: 'Veg Biryani', category: 'Lunch', quantity: 1, amount: 80, status: 'Completed' },
];

export const DEMO_ACTUAL_VS_PREDICTED: ActualVsPredictedPoint[] = [];
export const DEMO_WASTAGE_TREND: WastageDataPoint[] = [];
export const DEMO_ITEM_WASTAGE: FoodItemWastage[] = [];

function computeStartDateParam(dateRange?: string): string {
  const now = new Date();
  const daysBack =
    dateRange === '7d' ? 7 : dateRange === '14d' ? 14 : dateRange === '30d' ? 30 : 180;
  const start = new Date(now);
  start.setDate(now.getDate() - daysBack);
  return `?start_date=${start.toISOString().split('T')[0]}`;
}

class DashboardService {
  async getDashboardOverview(): Promise<
    ApiResponse<{
      kpis: KpiMetrics;
      salesTrend: DailySalesDataPoint[];
      demandByItem: DemandByItemPoint[];
      popularItems: PopularItem[];
      recentActivity: RecentActivity[];
      insights: DashboardInsight[];
      isDemo: boolean;
    }>
  > {
    try {
      const response = await apiFetch('/dashboard/overview', { timeoutMs: 5000 });
      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data: {
            kpis: data.kpis,
            salesTrend: data.salesTrend || [],
            demandByItem: data.demandByItem || [],
            popularItems: data.popularItems || [],
            recentActivity: data.recentActivity || [],
            insights: data.insights || [],
            isDemo: false,
          },
        };
      }
      const errBody = await response.json().catch(() => ({}));
      return {
        success: false,
        statusCode: response.status,
        message: errBody?.detail || `Failed to load dashboard overview (HTTP ${response.status}).`,
      };
    } catch {
      if (ALLOW_DEMO_FALLBACK) {
        return {
          success: true,
          data: {
            kpis: DEMO_KPIS,
            salesTrend: DEMO_SALES_TREND,
            demandByItem: DEMO_FOOD_ITEMS.slice(0, 6).map((i) => ({
              name: i.name,
              category: i.category,
              servingsSold: i.dailyDemandServings,
              revenue: i.revenue,
            })),
            popularItems: DEMO_POPULAR_ITEMS,
            recentActivity: DEMO_RECENT_ACTIVITY,
            insights: [],
            isDemo: true,
          },
        };
      }
      return {
        success: false,
        statusCode: 503,
        message: 'Backend server unreachable. Unable to load dashboard overview.',
      };
    }
  }

  async getFoodItems(): Promise<ApiResponse<{ items: FoodItemDemand[]; isDemo: boolean }>> {
    try {
      const response = await apiFetch('/items?active_only=true', { timeoutMs: 4000 });
      if (response.ok) {
        const data = await response.json();
        const mapped: FoodItemDemand[] = (Array.isArray(data) ? data : []).map((item: any) => ({
          id: String(item.id).startsWith('item-') ? String(item.id) : `item-${item.id}`,
          name: item.name,
          category: item.category,
          dailyDemandServings: item.dailyDemandServings ?? 0,
          revenue: item.revenue ?? 0,
          trendPercentage: item.trendPercentage ?? 0,
        }));
        return { success: true, data: { items: mapped, isDemo: false } };
      }
    } catch {
      // Fallback handled below
    }

    if (ALLOW_DEMO_FALLBACK) {
      return { success: true, data: { items: DEMO_FOOD_ITEMS, isDemo: true } };
    }
    return {
      success: false,
      statusCode: 503,
      message: 'Unable to load menu catalog from backend.',
    };
  }

  async generateDemandForecast(payload: ForecastRequest): Promise<ApiResponse<ForecastResult>> {
    try {
      const response = await apiFetch('/forecast/generate', {
        method: 'POST',
        timeoutMs: 8000,
        body: JSON.stringify(payload),
      });
      if (response.ok) {
        const data = await response.json();
        return { success: true, data };
      }
      const errBody = await response.json().catch(() => ({}));
      return {
        success: false,
        statusCode: response.status,
        message: errBody?.detail || `Forecast API returned HTTP ${response.status}.`,
      };
    } catch {
      if (!ALLOW_DEMO_FALLBACK) {
        return {
          success: false,
          statusCode: 503,
          message: 'Backend forecast service unreachable. Please check server status.',
        };
      }
    }

    const matchedItem = DEMO_FOOD_ITEMS.find((i) => i.id === payload.itemId) || DEMO_FOOD_ITEMS[0];
    const baseDemand = matchedItem.dailyDemandServings;
    const safetyBuffer = Math.round(baseDemand * 0.08);
    const recommendedPrep = baseDemand + safetyBuffer;
    return {
      success: true,
      data: {
        itemId: matchedItem.id,
        itemName: matchedItem.name,
        forecastDate: payload.forecastDate,
        period: payload.period,
        predictedDemandServings: baseDemand,
        recommendedPrepServings: recommendedPrep,
        safetyBufferServings: safetyBuffer,
        estimatedWasteReductionServings: Math.round(safetyBuffer * 0.6),
        hourlyOrDailyBreakdown: [
          { label: '08:00 - 10:00', predictedDemand: Math.round(baseDemand * 0.15), recommendedPrep: Math.round(recommendedPrep * 0.15) },
          { label: '10:00 - 12:00', predictedDemand: Math.round(baseDemand * 0.12), recommendedPrep: Math.round(recommendedPrep * 0.12) },
          { label: '12:00 - 14:00 (Peak)', predictedDemand: Math.round(baseDemand * 0.45), recommendedPrep: Math.round(recommendedPrep * 0.45) },
          { label: '14:00 - 16:00', predictedDemand: Math.round(baseDemand * 0.14), recommendedPrep: Math.round(recommendedPrep * 0.14) },
          { label: '16:00 - 18:30', predictedDemand: Math.round(baseDemand * 0.14), recommendedPrep: Math.round(recommendedPrep * 0.14) },
        ],
        recommendationNote: `Offline fallback simulation for ${matchedItem.name}: prep ${recommendedPrep} servings.`,
        isDemoSimulation: true,
      },
    };
  }

  async getSalesAnalytics(dateRange?: string): Promise<
    ApiResponse<{
      totalRevenue: number;
      totalUnitsSold: number;
      historicalTrend: DailySalesDataPoint[];
      salesByItem: SalesByItemPoint[];
      actualVsPredicted: ActualVsPredictedPoint[];
      recentSales: RecentSaleRow[];
      isDemo: boolean;
    }>
  > {
    try {
      const qs = dateRange ? computeStartDateParam(dateRange) : '';
      const response = await apiFetch(`/analytics/sales${qs}`, { timeoutMs: 5000 });
      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data: {
            totalRevenue: Number(data.total_revenue ?? 0),
            totalUnitsSold: Number(data.total_units_sold ?? 0),
            historicalTrend: data.historical_trend || [],
            salesByItem: data.sales_by_item || [],
            actualVsPredicted: data.actual_vs_predicted || [],
            recentSales: data.recent_sales || [],
            isDemo: false,
          },
        };
      }
      const errBody = await response.json().catch(() => ({}));
      return {
        success: false,
        statusCode: response.status,
        message: errBody?.detail || `Failed to load sales analytics (HTTP ${response.status}).`,
      };
    } catch {
      return {
        success: false,
        statusCode: 503,
        message: 'Backend server unreachable. Unable to load sales analytics.',
      };
    }
  }

  async getWastageAnalytics(): Promise<
    ApiResponse<{
      totalRecordedPortions: number;
      totalEstimatedPortions: number;
      trend: WastageDataPoint[];
      itemWastage: FoodItemWastage[];
      isDemo: boolean;
    }>
  > {
    try {
      const response = await apiFetch('/analytics/wastage', { timeoutMs: 5000 });
      if (response.ok) {
        const data = await response.json();
        return {
          success: true,
          data: {
            totalRecordedPortions: Number(data.total_recorded_portions ?? 0),
            totalEstimatedPortions: Number(data.total_estimated_portions ?? 0),
            trend: data.trend || [],
            itemWastage: data.item_wastage || [],
            isDemo: false,
          },
        };
      }
      const errBody = await response.json().catch(() => ({}));
      return {
        success: false,
        statusCode: response.status,
        message: errBody?.detail || `Failed to load wastage analytics (HTTP ${response.status}).`,
      };
    } catch {
      return {
        success: false,
        statusCode: 503,
        message: 'Backend server unreachable. Unable to load wastage analytics.',
      };
    }
  }

  async getModelEvaluationMetrics(): Promise<ApiResponse<ModelMetrics>> {
    try {
      const response = await apiFetch('/models/evaluation', { timeoutMs: 5000 });
      if (response.ok) {
        const data = await response.json();
        return { success: true, data };
      }
      const errBody = await response.json().catch(() => ({}));
      return {
        success: false,
        statusCode: response.status,
        message: errBody?.detail || `Evaluation endpoint returned HTTP ${response.status}.`,
      };
    } catch {
      return {
        success: true,
        data: {
          mae: null,
          rmse: null,
          mape: null,
          wape: null,
          trainingSamplesCount: 0,
          lastTrainedDate: null,
          isModelTrained: false,
          statusMessage:
            'Backend evaluation service unreachable. No synthetic metrics are fabricated.',
        },
      };
    }
  }
}

export const dashboardService = new DashboardService();
