from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.food_item import FoodItem
from app.models.sales import SalesRecord
from app.models.wastage import WastageRecord
from app.schemas.dashboard import (
    DashboardInsightSchema,
    DashboardOverviewResponse,
    DemandByItemSchema,
    KpiMetricsSchema,
    DailySalesPointSchema,
    PopularItemSchema,
    RecentActivitySchema,
)


class DashboardService:
    @staticmethod
    def get_overview(db: Session) -> DashboardOverviewResponse:
        # 1. KPIs from actual database records
        total_sales = db.query(func.sum(SalesRecord.total_amount)).scalar() or 0.0
        total_orders = db.query(func.count(SalesRecord.id)).scalar() or 0
        aov = round(total_sales / total_orders, 2) if total_orders > 0 else 0.0

        wasted_servings = db.query(func.sum(WastageRecord.quantity_wasted)).scalar() or 0.0
        total_units_sold = db.query(func.sum(SalesRecord.quantity_sold)).scalar() or 0
        total_prepared = total_units_sold + wasted_servings
        wastage_rate = round((wasted_servings / total_prepared) * 100, 1) if total_prepared > 0 else 0.0

        kpis = KpiMetricsSchema(
            totalSales=float(total_sales),
            totalOrders=int(total_orders),
            averageOrderValue=float(aov),
            estimatedWastageRate=float(wastage_rate),
            wastedQuantityServings=float(wasted_servings),
            periodLabel="Operational Database Records" if total_orders > 0 else "No Sales Logged Yet",
        )

        # 2. Daily Sales Trend (latest 14 recorded days, returned chronologically ascending)
        trend_rows = (
            db.query(
                SalesRecord.sale_date,
                func.sum(SalesRecord.total_amount).label("revenue"),
                func.count(SalesRecord.id).label("orders"),
            )
            .group_by(SalesRecord.sale_date)
            .order_by(SalesRecord.sale_date.desc())
            .limit(14)
            .all()
        )
        trend_rows = list(reversed(trend_rows))

        sales_trend: List[DailySalesPointSchema] = [
            DailySalesPointSchema(
                date=row.sale_date.isoformat(),
                day=row.sale_date.strftime("%a"),
                revenue=float(row.revenue or 0.0),
                orders=int(row.orders or 0),
            )
            for row in trend_rows
        ]

        # 3. Demand by Food Item & Popular Items (single aggregated query)
        item_rows = (
            db.query(
                FoodItem.name,
                FoodItem.category,
                func.sum(SalesRecord.quantity_sold).label("total_sold"),
                func.sum(SalesRecord.total_amount).label("total_revenue"),
            )
            .join(SalesRecord, FoodItem.id == SalesRecord.food_item_id)
            .group_by(FoodItem.id, FoodItem.name, FoodItem.category)
            .order_by(func.sum(SalesRecord.quantity_sold).desc())
            .limit(10)
            .all()
        )

        demand_by_item: List[DemandByItemSchema] = [
            DemandByItemSchema(
                name=row.name,
                category=row.category,
                servingsSold=int(row.total_sold or 0),
                revenue=float(row.total_revenue or 0.0),
            )
            for row in item_rows[:6]
        ]

        popular_items: List[PopularItemSchema] = []
        for rank, row in enumerate(item_rows[:5], start=1):
            sold = int(row.total_sold or 0)
            pct = round((sold / total_units_sold) * 100, 1) if total_units_sold > 0 else 0.0
            popular_items.append(
                PopularItemSchema(
                    rank=rank,
                    name=row.name,
                    category=row.category.capitalize(),
                    servingsSold=sold,
                    percentageOfTotal=pct,
                )
            )

        # 4. Recent Sales Activity
        recent_sales = (
            db.query(SalesRecord)
            .join(FoodItem)
            .order_by(SalesRecord.sale_date.desc(), SalesRecord.timestamp.desc())
            .limit(10)
            .all()
        )

        recent_activity: List[RecentActivitySchema] = [
            RecentActivitySchema(
                id=f"TX-{sale.id:04d}",
                time=sale.timestamp.strftime("%H:%M"),
                item=sale.food_item.name,
                category=sale.food_item.category.capitalize(),
                quantity=sale.quantity_sold,
                amount=float(sale.total_amount),
                status="Completed",
            )
            for sale in recent_sales
        ]

        # 5. Rule-based Insights computed strictly from actual DB records (empty if no data)
        insights: List[DashboardInsightSchema] = []
        if popular_items:
            top = popular_items[0]
            insights.append(
                DashboardInsightSchema(
                    title="Top Volume Menu Item",
                    type="rush",
                    description=f"{top.name} accounts for {top.percentageOfTotal}% of recorded sales ({top.servingsSold} servings).",
                    recommendation=f"Prioritize prep readiness and raw material staging for {top.name}.",
                )
            )
        if sales_trend:
            peak_day = max(sales_trend, key=lambda d: d.revenue)
            insights.append(
                DashboardInsightSchema(
                    title="Peak Revenue Day",
                    type="velocity",
                    description=f"Highest recorded daily revenue was INR {peak_day.revenue:,.2f} on {peak_day.date} ({peak_day.day}).",
                    recommendation="Align staffing and batch cooking schedules to peak-day volume.",
                )
            )
        if wasted_servings > 0:
            insights.append(
                DashboardInsightSchema(
                    title="Surplus Monitoring",
                    type="warning",
                    description=f"Recorded & estimated wastage stands at {wastage_rate}% ({wasted_servings:.0f} servings).",
                    recommendation="Use AI Demand Forecast with the 8% safety buffer to reduce over-prep.",
                )
            )

        return DashboardOverviewResponse(
            kpis=kpis,
            salesTrend=sales_trend,
            demandByItem=demand_by_item,
            popularItems=popular_items,
            recentActivity=recent_activity,
            insights=insights,
            isDemo=False,
        )


dashboard_service = DashboardService()
