from datetime import date
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException, status
from app.models.food_item import FoodItem
from app.models.sales import SalesRecord
from app.models.wastage import WastageRecord
from app.schemas.wastage import WastageCreate, WastageAnalyticsResponse, WastageTrendPoint


class WastageService:
    @staticmethod
    def log_wastage(db: Session, wastage_in: WastageCreate) -> WastageRecord:
        item = db.query(FoodItem).filter(FoodItem.id == wastage_in.food_item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Food item ID {wastage_in.food_item_id} not found.",
            )

        record = WastageRecord(
            food_item_id=item.id,
            quantity_wasted=wastage_in.quantity_wasted,
            wastage_date=wastage_in.wastage_date,
            wastage_type=wastage_in.wastage_type,
            notes=wastage_in.notes,
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        return record

    @staticmethod
    def get_all(
        db: Session,
        wastage_type: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[WastageRecord]:
        query = db.query(WastageRecord).join(FoodItem)
        if wastage_type:
            query = query.filter(WastageRecord.wastage_type == wastage_type)
        if start_date:
            query = query.filter(WastageRecord.wastage_date >= start_date)
        if end_date:
            query = query.filter(WastageRecord.wastage_date <= end_date)
        return query.order_by(WastageRecord.wastage_date.desc()).all()

    @staticmethod
    def get_analytics(db: Session) -> WastageAnalyticsResponse:
        # Single grouped query by date + type (avoids 2*N per-date round-trips)
        grouped = (
            db.query(
                WastageRecord.wastage_date,
                WastageRecord.wastage_type,
                func.sum(WastageRecord.quantity_wasted).label("qty"),
            )
            .group_by(WastageRecord.wastage_date, WastageRecord.wastage_type)
            .order_by(WastageRecord.wastage_date.asc())
            .all()
        )

        total_rec = 0.0
        total_est = 0.0
        by_date: Dict[date, Dict[str, float]] = {}
        for w_date, w_type, qty in grouped:
            q_val = float(qty or 0.0)
            if w_type == "recorded":
                total_rec += q_val
            elif w_type == "estimated":
                total_est += q_val
            bucket = by_date.setdefault(w_date, {"recorded": 0.0, "estimated": 0.0})
            bucket[w_type] = bucket.get(w_type, 0.0) + q_val

        recent_dates = sorted(by_date.keys())[-14:]
        trend_points: List[WastageTrendPoint] = [
            WastageTrendPoint(
                date=d_val.isoformat(),
                label=d_val.strftime("%a %d"),
                estimatedWastage=by_date[d_val]["estimated"],
                recordedWastage=by_date[d_val]["recorded"],
            )
            for d_val in recent_dates
        ]

        # Sold totals by item to compute authentic item-level wastage rates
        sold_by_item = {
            row.food_item_id: float(row.sold or 0.0)
            for row in db.query(
                SalesRecord.food_item_id,
                func.sum(SalesRecord.quantity_sold).label("sold"),
            )
            .group_by(SalesRecord.food_item_id)
            .all()
        }

        item_rows = (
            db.query(
                FoodItem.id,
                FoodItem.name,
                FoodItem.category,
                func.sum(WastageRecord.quantity_wasted).label("wasted_servings"),
            )
            .join(WastageRecord, FoodItem.id == WastageRecord.food_item_id)
            .group_by(FoodItem.id, FoodItem.name, FoodItem.category)
            .order_by(func.sum(WastageRecord.quantity_wasted).desc())
            .limit(10)
            .all()
        )

        item_wastage = []
        for row in item_rows:
            wasted = float(row.wasted_servings or 0.0)
            sold = sold_by_item.get(row.id, 0.0)
            denom = sold + wasted
            rate = round((wasted / denom) * 100.0, 1) if denom > 0 else 0.0
            status_label = (
                "High Variance" if rate >= 8.0 or wasted >= 25 else ("Moderate" if rate >= 4.0 or wasted >= 10 else "Controlled")
            )
            item_wastage.append(
                {
                    "itemName": row.name,
                    "category": row.category,
                    "wastedServings": wasted,
                    "wastageRate": rate,
                    "status": status_label,
                }
            )

        return WastageAnalyticsResponse(
            total_recorded_portions=float(total_rec),
            total_estimated_portions=float(total_est),
            trend=trend_points,
            item_wastage=item_wastage,
        )


wastage_service = WastageService()
