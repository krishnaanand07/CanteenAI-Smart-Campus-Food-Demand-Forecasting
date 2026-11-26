from typing import List, Optional
from pydantic import BaseModel


class KpiMetricsSchema(BaseModel):
    totalSales: float
    totalOrders: int
    averageOrderValue: float
    estimatedWastageRate: float
    wastedQuantityServings: float
    periodLabel: str


class DailySalesPointSchema(BaseModel):
    date: str
    day: str
    revenue: float
    orders: int


class PopularItemSchema(BaseModel):
    rank: int
    name: str
    category: str
    servingsSold: int
    percentageOfTotal: float


class RecentActivitySchema(BaseModel):
    id: str
    time: str
    item: str
    category: str
    quantity: int
    amount: float
    status: str


class DemandByItemSchema(BaseModel):
    name: str
    category: str
    servingsSold: int
    revenue: float


class DashboardInsightSchema(BaseModel):
    title: str
    type: str  # rush | warning | velocity
    description: str
    recommendation: str


class DashboardOverviewResponse(BaseModel):
    kpis: KpiMetricsSchema
    salesTrend: List[DailySalesPointSchema]
    demandByItem: List[DemandByItemSchema] = []
    popularItems: List[PopularItemSchema]
    recentActivity: List[RecentActivitySchema]
    insights: List[DashboardInsightSchema] = []
    isDemo: bool = False


class ModelMetricsResponse(BaseModel):
    modelIdentifier: Optional[str] = None
    modelVersion: Optional[str] = None
    mae: Optional[float] = None
    rmse: Optional[float] = None
    mape: Optional[float] = None
    mapeValid: Optional[bool] = None
    wape: Optional[float] = None
    evaluationDate: Optional[str] = None
    testDataDateRange: Optional[str] = None
    trainingDataDateRange: Optional[str] = None
    trainingSamplesCount: int = 0
    lastTrainedDate: Optional[str] = None
    isModelTrained: bool = False
    isSyntheticData: bool = False
    statusMessage: str
