import io
import csv
from datetime import date, datetime, timezone
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from app.models.food_item import FoodItem
from app.models.forecast import ForecastHistory
from app.models.sales import SalesRecord
from app.schemas.sales import (
    ActualVsPredictedPoint,
    SaleCreate,
    SaleBulkUploadResponse,
    BulkUploadRowError,
    RecentSaleTableRow,
    SalesAnalyticsResponse,
    SalesByItemPoint,
    DailySalesAnalyticsPoint,
)


class SalesService:
    @staticmethod
    def create_sale(db: Session, sale_in: SaleCreate) -> SalesRecord:
        # Validate food item
        item = db.query(FoodItem).filter(FoodItem.id == sale_in.food_item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Food item with ID {sale_in.food_item_id} does not exist.",
            )

        sale_dt = sale_in.sale_date or date.today()
        total_amount = round(sale_in.quantity_sold * item.unit_price, 2)

        sale = SalesRecord(
            food_item_id=item.id,
            quantity_sold=sale_in.quantity_sold,
            unit_price=item.unit_price,
            total_amount=total_amount,
            sale_date=sale_dt,
            timestamp=datetime.now(timezone.utc),
        )
        db.add(sale)
        db.commit()
        db.refresh(sale)
        return sale

    @staticmethod
    def get_sales(
        db: Session,
        skip: int = 0,
        limit: int = 50,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        food_item_id: Optional[int] = None,
    ) -> Tuple[List[SalesRecord], int]:
        query = db.query(SalesRecord)
        if food_item_id:
            query = query.filter(SalesRecord.food_item_id == food_item_id)
        if start_date:
            query = query.filter(SalesRecord.sale_date >= start_date)
        if end_date:
            query = query.filter(SalesRecord.sale_date <= end_date)

        total_count = query.count()
        records = query.order_by(SalesRecord.sale_date.desc(), SalesRecord.timestamp.desc()).offset(skip).limit(limit).all()
        return records, total_count

    @staticmethod
    def get_by_id(db: Session, sale_id: int) -> SalesRecord:
        record = db.query(SalesRecord).filter(SalesRecord.id == sale_id).first()
        if not record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Sales record with ID {sale_id} not found.",
            )
        return record

    @staticmethod
    def bulk_upload_csv(db: Session, file_content: str) -> SaleBulkUploadResponse:
        reader = csv.DictReader(io.StringIO(file_content))
        successful = 0
        failed = 0
        errors: List[BulkUploadRowError] = []

        # Cache food items for quick lookup
        food_items_by_name = {f.name.lower().strip(): f for f in db.query(FoodItem).all()}
        food_items_by_id = {f.id: f for f in db.query(FoodItem).all()}

        new_sales: List[SalesRecord] = []

        for row_idx, row in enumerate(reader, start=2):  # line 1 is headers
            try:
                # 1. Resolve food item
                target_item: Optional[FoodItem] = None
                if "food_item_id" in row and row["food_item_id"].strip():
                    target_item = food_items_by_id.get(int(row["food_item_id"].strip()))
                elif "item_name" in row and row["item_name"].strip():
                    target_item = food_items_by_name.get(row["item_name"].strip().lower())
                elif "food_name" in row and row["food_name"].strip():
                    target_item = food_items_by_name.get(row["food_name"].strip().lower())

                if not target_item:
                    errors.append(
                        BulkUploadRowError(
                            row_index=row_idx,
                            error=f"Unrecognized food item: '{row.get('item_name') or row.get('food_item_id')}'",
                        )
                    )
                    failed += 1
                    continue

                # 2. Parse quantity
                qty_raw = row.get("quantity") or row.get("quantity_sold") or "0"
                quantity = int(qty_raw.strip())
                if quantity <= 0:
                    errors.append(
                        BulkUploadRowError(
                            row_index=row_idx,
                            error=f"Quantity sold must be positive, got {quantity}",
                        )
                    )
                    failed += 1
                    continue

                # 3. Parse date
                sale_dt = date.today()
                if "sale_date" in row and row["sale_date"].strip():
                    sale_dt = datetime.strptime(row["sale_date"].strip(), "%Y-%m-%d").date()

                total_amount = round(quantity * target_item.unit_price, 2)

                new_sales.append(
                    SalesRecord(
                        food_item_id=target_item.id,
                        quantity_sold=quantity,
                        unit_price=target_item.unit_price,
                        total_amount=total_amount,
                        sale_date=sale_dt,
                        timestamp=datetime.now(timezone.utc),
                    )
                )
                successful += 1
            except Exception as e:
                errors.append(
                    BulkUploadRowError(row_index=row_idx, error=f"Invalid row format: {str(e)}")
                )
                failed += 1

        if new_sales:
            db.add_all(new_sales)
            db.commit()

        return SaleBulkUploadResponse(
            total_processed=successful + failed,
            successful_count=successful,
            failed_count=failed,
            errors=errors,
        )

    @staticmethod
    def get_analytics(
        db: Session,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> SalesAnalyticsResponse:
        query = db.query(SalesRecord)
        if start_date:
            query = query.filter(SalesRecord.sale_date >= start_date)
        if end_date:
            query = query.filter(SalesRecord.sale_date <= end_date)

        total_rev = query.with_entities(func.sum(SalesRecord.total_amount)).scalar() or 0.0
        total_units = query.with_entities(func.sum(SalesRecord.quantity_sold)).scalar() or 0

        # Group by sale_date
        daily_query = (
            db.query(
                SalesRecord.sale_date,
                func.sum(SalesRecord.total_amount).label("revenue"),
                func.count(SalesRecord.id).label("orders"),
            )
            .group_by(SalesRecord.sale_date)
            .order_by(SalesRecord.sale_date.asc())
        )
        if start_date:
            daily_query = daily_query.filter(SalesRecord.sale_date >= start_date)
        if end_date:
            daily_query = daily_query.filter(SalesRecord.sale_date <= end_date)

        daily_rows = daily_query.all()
        trend = [
            DailySalesAnalyticsPoint(
                date=row.sale_date.isoformat(),
                day=row.sale_date.strftime("%a"),
                revenue=float(row.revenue or 0.0),
                orders=int(row.orders or 0),
            )
            for row in daily_rows
        ]

        return SalesAnalyticsResponse(
            total_revenue=float(total_rev),
            total_units_sold=int(total_units),
            date_range_start=start_date,
            date_range_end=end_date,
            historical_trend=trend,
            sales_by_item=SalesService._get_sales_by_item(db, start_date, end_date),
            actual_vs_predicted=SalesService._get_actual_vs_predicted(db, start_date, end_date),
            recent_sales=SalesService._get_recent_sales_rows(db, start_date, end_date),
        )

    @staticmethod
    def _get_sales_by_item(
        db: Session,
        start_date: Optional[date],
        end_date: Optional[date],
    ) -> List[SalesByItemPoint]:
        q = (
            db.query(
                FoodItem.name,
                FoodItem.category,
                func.sum(SalesRecord.quantity_sold).label("units"),
                func.sum(SalesRecord.total_amount).label("revenue"),
            )
            .join(SalesRecord, FoodItem.id == SalesRecord.food_item_id)
        )
        if start_date:
            q = q.filter(SalesRecord.sale_date >= start_date)
        if end_date:
            q = q.filter(SalesRecord.sale_date <= end_date)
        rows = q.group_by(FoodItem.id, FoodItem.name, FoodItem.category).order_by(func.sum(SalesRecord.total_amount).desc()).limit(10).all()
        return [
            SalesByItemPoint(
                itemName=r.name,
                category=r.category,
                unitsSold=int(r.units or 0),
                revenue=float(r.revenue or 0.0),
            )
            for r in rows
        ]

    @staticmethod
    def _get_actual_vs_predicted(
        db: Session,
        start_date: Optional[date],
        end_date: Optional[date],
    ) -> List[ActualVsPredictedPoint]:
        """Compare real daily sales totals against recorded daily forecasts for matching dates."""
        actual_q = db.query(
            SalesRecord.sale_date,
            func.sum(SalesRecord.quantity_sold).label("actual_qty"),
        )
        if start_date:
            actual_q = actual_q.filter(SalesRecord.sale_date >= start_date)
        if end_date:
            actual_q = actual_q.filter(SalesRecord.sale_date <= end_date)
        actuals = {r.sale_date: float(r.actual_qty or 0.0) for r in actual_q.group_by(SalesRecord.sale_date).all()}
        if not actuals:
            return []

        pred_q = (
            db.query(
                ForecastHistory.forecast_date,
                func.avg(ForecastHistory.predicted_quantity).label("pred_qty"),
            )
            .filter(ForecastHistory.forecast_horizon == "daily")
            .group_by(ForecastHistory.forecast_date)
            .order_by(ForecastHistory.forecast_date.asc())
        )
        preds = {r.forecast_date: float(r.pred_qty or 0.0) for r in pred_q.all()}

        common_dates = sorted(set(actuals.keys()) & set(preds.keys()))[-14:]
        return [
            ActualVsPredictedPoint(
                date=dt.isoformat(),
                label=dt.strftime("%a %d"),
                actualDemand=round(actuals[dt], 2),
                predictedDemand=round(preds[dt], 2),
            )
            for dt in common_dates
        ]

    @staticmethod
    def _get_recent_sales_rows(
        db: Session,
        start_date: Optional[date],
        end_date: Optional[date],
    ) -> List[RecentSaleTableRow]:
        q = (
            db.query(
                SalesRecord.sale_date,
                FoodItem.name,
                FoodItem.category,
                func.sum(SalesRecord.quantity_sold).label("units"),
                func.sum(SalesRecord.total_amount).label("revenue"),
            )
            .join(FoodItem, FoodItem.id == SalesRecord.food_item_id)
        )
        if start_date:
            q = q.filter(SalesRecord.sale_date >= start_date)
        if end_date:
            q = q.filter(SalesRecord.sale_date <= end_date)
        rows = (
            q.group_by(SalesRecord.sale_date, FoodItem.id, FoodItem.name, FoodItem.category)
            .order_by(SalesRecord.sale_date.desc(), func.sum(SalesRecord.total_amount).desc())
            .limit(15)
            .all()
        )
        return [
            RecentSaleTableRow(
                date=r.sale_date.isoformat(),
                item=r.name,
                category=r.category.capitalize(),
                units=int(r.units or 0),
                revenue=float(r.revenue or 0.0),
            )
            for r in rows
        ]


sales_service = SalesService()

