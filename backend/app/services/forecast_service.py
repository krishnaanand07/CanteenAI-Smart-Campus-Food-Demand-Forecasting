import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional
import pandas as pd
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.core.config import settings
from app.models.food_item import FoodItem
from app.models.forecast import ForecastHistory
from app.models.sales import SalesRecord
from app.schemas.forecast import ForecastGenerateRequest, ForecastResultResponse

# Ensure workspace root is importable so `ml.src.*` resolves from backend/
PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.src.prediction.predictor import (
    DemandPredictor,
    InsufficientHistoryError,
    ModelArtifactMissingError,
    UnsupportedFoodItemError,
    distribute_daily_to_shifts,
    get_predictor,
)
from ml.src.prediction.recommendation import recommend_preparation_quantity

DEFAULT_ARTIFACT_PATH = (
    Path(settings.MODEL_ARTIFACT_PATH)
    if settings.MODEL_ARTIFACT_PATH
    else PROJECT_ROOT / "ml" / "artifacts" / "demand_model.joblib"
)
DEFAULT_SAFETY_BUFFER_RATE = float(settings.CANTEEN_SAFETY_BUFFER_RATE)


class ForecastService:
    @staticmethod
    def _load_item_sales_history(db: Session, item: FoodItem) -> Optional[pd.DataFrame]:
        records = (
            db.query(SalesRecord)
            .filter(SalesRecord.food_item_id == item.id)
            .order_by(SalesRecord.sale_date.asc())
            .all()
        )
        if not records:
            return None
        return pd.DataFrame(
            [
                {
                    "sale_date": r.sale_date.isoformat(),
                    "food_item_id": item.id,
                    "food_item_name": item.name,
                    "category": item.category,
                    "quantity_sold": int(r.quantity_sold),
                    "unit_price": float(r.unit_price),
                    "total_amount": float(r.total_amount),
                }
                for r in records
            ]
        )

    @staticmethod
    def generate_forecast(
        db: Session,
        req: ForecastGenerateRequest,
        allow_baseline_preview: bool = False,
        artifact_path: Optional[Path | str] = None,
        safety_buffer_rate: float = DEFAULT_SAFETY_BUFFER_RATE,
    ) -> ForecastResultResponse:
        """
        Generate demand forecast using the trained Phase 6 ML pipeline,
        compute kitchen preparation recommendation, persist ForecastHistory,
        and return structured breakdown.
        """
        # 1. Resolve food item ID (e.g. 'item-1' or 1)
        raw_id = str(req.itemId).replace("item-", "")
        try:
            item_id = int(raw_id)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid food item identifier: '{req.itemId}'",
            )

        item = db.query(FoodItem).filter(FoodItem.id == item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Food item with ID {item_id} not found.",
            )

        if allow_baseline_preview:
            predicted_demand = 300
            rec = recommend_preparation_quantity(predicted_demand, safety_buffer_rate=safety_buffer_rate)
            history_entry = ForecastHistory(
                food_item_id=item.id,
                forecast_date=req.forecastDate,
                forecast_horizon=req.period,
                predicted_quantity=float(rec.predicted_demand_servings),
                recommended_prep_quantity=float(rec.recommended_prep_servings),
                model_identifier="baseline_moving_avg_preview",
                created_at=datetime.now(timezone.utc),
            )
            db.add(history_entry)
            db.commit()

            return ForecastResultResponse(
                itemId=f"item-{item.id}",
                itemName=item.name,
                forecastDate=req.forecastDate.isoformat(),
                period=req.period,
                predictedDemandServings=rec.predicted_demand_servings,
                recommendedPrepServings=rec.recommended_prep_servings,
                safetyBufferServings=rec.safety_buffer_servings,
                estimatedWasteReductionServings=rec.estimated_waste_reduction_servings,
                hourlyOrDailyBreakdown=[
                    {"label": "08:00 - 10:00", "predictedDemand": 45, "recommendedPrep": 48},
                    {"label": "10:00 - 12:00", "predictedDemand": 36, "recommendedPrep": 39},
                    {"label": "12:00 - 14:00 (Peak)", "predictedDemand": 135, "recommendedPrep": 146},
                    {"label": "14:00 - 16:00", "predictedDemand": 42, "recommendedPrep": 45},
                    {"label": "16:00 - 18:30", "predictedDemand": 42, "recommendedPrep": 45},
                ],
                recommendationNote=rec.planning_disclaimer,
                isDemoSimulation=True,
                modelIdentifier="baseline_moving_avg_preview",
                planningDisclaimer=rec.planning_disclaimer,
            )

        # 2. Load cached predictor & retrieve DB sales history
        target_artifact = Path(artifact_path) if artifact_path is not None else DEFAULT_ARTIFACT_PATH
        try:
            predictor: DemandPredictor = get_predictor(target_artifact)
            history_df = ForecastService._load_item_sales_history(db, item)
            pred = predictor.predict(
                food_item_id=item.id,
                forecast_start_date=req.forecastDate,
                horizon=req.period,
                history_df=history_df,
                item_metadata={
                    "food_item_id": item.id,
                    "food_item_name": item.name,
                    "category": item.category,
                    "unit_price": item.unit_price,
                },
            )
        except ModelArtifactMissingError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"ML model artifacts unavailable: {exc}",
            )
        except UnsupportedFoodItemError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(exc),
            )
        except InsufficientHistoryError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=str(exc),
            )
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=str(exc),
            )
        except Exception as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to generate demand forecast: {exc}",
            )

        # 3. Compute separate preparation recommendation
        rec = recommend_preparation_quantity(
            pred.predicted_demand_servings,
            safety_buffer_rate=safety_buffer_rate,
        )

        # 4. Build hourly (daily horizon) or daily (weekly horizon) breakdown
        if req.period == "daily":
            shifts = distribute_daily_to_shifts(rec.predicted_demand_servings, item.category)
            breakdown = []
            for s in shifts:
                shift_rec = recommend_preparation_quantity(s["predictedDemand"], safety_buffer_rate=safety_buffer_rate)
                breakdown.append(
                    {
                        "label": s["label"],
                        "predictedDemand": s["predictedDemand"],
                        "recommendedPrep": shift_rec.recommended_prep_servings,
                    }
                )
        else:
            breakdown = []
            for d_pt in pred.daily_predictions:
                day_rec = recommend_preparation_quantity(
                    d_pt["predicted_demand_servings"],
                    safety_buffer_rate=safety_buffer_rate,
                )
                breakdown.append(
                    {
                        "label": f"{d_pt['day']} ({d_pt['date'][5:]})",
                        "predictedDemand": d_pt["predicted_demand_servings"],
                        "recommendedPrep": day_rec.recommended_prep_servings,
                    }
                )

        # 5. Persist ForecastHistory
        history_entry = ForecastHistory(
            food_item_id=item.id,
            forecast_date=req.forecastDate,
            forecast_horizon=req.period,
            predicted_quantity=float(rec.predicted_demand_servings),
            recommended_prep_quantity=float(rec.recommended_prep_servings),
            model_identifier=pred.model_identifier,
            created_at=datetime.now(timezone.utc),
        )
        db.add(history_entry)
        db.commit()

        source_note = (
            " (Note: model trained on synthetic pipeline data; baseline tail used because DB sales_records is empty.)"
            if pred.is_synthetic_model and pred.used_artifact_history_fallback
            else ""
        )

        return ForecastResultResponse(
            itemId=f"item-{item.id}",
            itemName=item.name,
            forecastDate=req.forecastDate.isoformat(),
            period=req.period,
            predictedDemandServings=rec.predicted_demand_servings,
            recommendedPrepServings=rec.recommended_prep_servings,
            safetyBufferServings=rec.safety_buffer_servings,
            estimatedWasteReductionServings=rec.estimated_waste_reduction_servings,
            hourlyOrDailyBreakdown=breakdown,
            recommendationNote=f"{rec.planning_disclaimer}{source_note}",
            isDemoSimulation=False,
            modelIdentifier=pred.model_identifier,
            modelVersion=pred.model_version,
            isSyntheticData=pred.is_synthetic_model,
            planningDisclaimer=rec.planning_disclaimer,
        )

    @staticmethod
    def get_history(db: Session, food_item_id: Optional[int] = None) -> List[ForecastHistory]:
        query = db.query(ForecastHistory).join(FoodItem)
        if food_item_id:
            query = query.filter(ForecastHistory.food_item_id == food_item_id)
        return query.order_by(ForecastHistory.created_at.desc()).limit(50).all()

    @staticmethod
    def get_by_id(db: Session, forecast_id: int) -> ForecastHistory:
        fh = db.query(ForecastHistory).filter(ForecastHistory.id == forecast_id).first()
        if not fh:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Forecast history with ID {forecast_id} not found.",
            )
        return fh


forecast_service = ForecastService()
