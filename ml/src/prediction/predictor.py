"""
Demand Prediction Service for CanteenAI.

Loads the serialized model bundle once, reconstructs causal lag/rolling features
from recent item history, and generates non-negative daily or weekly forecasts
via strictly causal recursive multi-step rollout (never using future actuals).
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from ml.src.features.feature_engineering import (
    FEATURE_COLUMNS,
    add_calendar_features,
    add_lag_and_rolling_features,
)
from ml.src.preprocessing.clean_data import clean_and_aggregate_sales
from ml.src.utils.config import load_config, resolve_ml_path
from ml.src.utils.io import load_joblib


class ModelArtifactMissingError(FileNotFoundError):
    """Raised when trained model artifacts are not found on disk."""


class UnsupportedFoodItemError(ValueError):
    """Raised when a requested food_item_id is unknown or lacks catalog metadata."""


class InsufficientHistoryError(ValueError):
    """Raised when history is missing or forecast horizon/gap is unsupported."""


# Meal-shift distribution profiles by category (sum to 1.0)
CATEGORY_SHIFT_PROFILES: Dict[str, List[tuple[str, float]]] = {
    "breakfast": [
        ("08:00 - 10:00 (Peak)", 0.52),
        ("10:00 - 12:00", 0.24),
        ("12:00 - 14:00", 0.10),
        ("14:00 - 16:00", 0.07),
        ("16:00 - 18:30", 0.07),
    ],
    "lunch": [
        ("08:00 - 10:00", 0.05),
        ("10:00 - 12:00", 0.12),
        ("12:00 - 14:00 (Peak)", 0.62),
        ("14:00 - 16:00", 0.15),
        ("16:00 - 18:30", 0.06),
    ],
    "snacks": [
        ("08:00 - 10:00", 0.10),
        ("10:00 - 12:00", 0.18),
        ("12:00 - 14:00", 0.20),
        ("14:00 - 16:00", 0.22),
        ("16:00 - 18:30 (Peak)", 0.30),
    ],
    "beverages": [
        ("08:00 - 10:00 (Morning)", 0.30),
        ("10:00 - 12:00", 0.20),
        ("12:00 - 14:00", 0.20),
        ("14:00 - 16:00", 0.15),
        ("16:00 - 18:30", 0.15),
    ],
}
DEFAULT_SHIFT_PROFILE = CATEGORY_SHIFT_PROFILES["lunch"]


@dataclass
class DailyForecastPoint:
    date: str
    day: str
    predicted_demand: float
    predicted_demand_servings: int


@dataclass
class ForecastPrediction:
    food_item_id: int
    food_item_name: str
    category: str
    forecast_start_date: str
    horizon: str
    predicted_demand_servings: int
    daily_predictions: List[Dict[str, Any]]
    model_identifier: str
    model_version: str
    is_synthetic_model: bool
    used_artifact_history_fallback: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def distribute_daily_to_shifts(total_servings: int, category: str) -> List[Dict[str, Any]]:
    """Distribute a daily serving prediction across canteen meal shifts without rounding drift."""
    profile = CATEGORY_SHIFT_PROFILES.get(category.lower(), DEFAULT_SHIFT_PROFILE)
    if total_servings <= 0:
        return [{"label": label, "predictedDemand": 0} for label, _ in profile]

    raw = [total_servings * w for _, w in profile]
    floors = [int(np.floor(x)) for x in raw]
    remainder = total_servings - sum(floors)
    order = np.argsort([x - f for x, f in zip(raw, floors)])[::-1]
    for idx in order[:remainder]:
        floors[idx] += 1

    return [{"label": label, "predictedDemand": val} for (label, _), val in zip(profile, floors)]


class DemandPredictor:
    """Thread-safe in-memory predictor backed by serialized Phase 6 model bundle."""

    def __init__(self, artifact_path: Optional[Path | str] = None) -> None:
        cfg = load_config()
        default_art = resolve_ml_path(cfg["paths"]["artifacts_dir"]) / "demand_model.joblib"
        self.artifact_path = Path(artifact_path) if artifact_path else default_art
        self._bundle: Optional[Dict[str, Any]] = None
        self.max_gap_days = 60

    def load(self) -> Dict[str, Any]:
        if self._bundle is None:
            if not self.artifact_path.exists():
                raise ModelArtifactMissingError(
                    f"Trained demand model artifact not found at '{self.artifact_path}'."
                )
            bundle = load_joblib(self.artifact_path)
            required_keys = {"model", "encoder", "feature_columns", "model_identifier", "model_version"}
            missing = required_keys - set(bundle.keys())
            if missing:
                raise ModelArtifactMissingError(f"Corrupt or incomplete model bundle; missing keys: {missing}")
            self._bundle = bundle
        return self._bundle

    def reload(self) -> Dict[str, Any]:
        self._bundle = None
        return self.load()

    def _prepare_item_history(
        self,
        bundle: Dict[str, Any],
        food_item_id: int,
        history_df: Optional[pd.DataFrame],
        item_metadata: Optional[Dict[str, Any]] = None,
    ) -> tuple[pd.DataFrame, Dict[str, Any], bool]:
        """Build continuous daily history DataFrame for the requested food_item_id."""
        catalog_map = {int(c["food_item_id"]): c for c in bundle.get("item_catalog", [])}
        used_fallback = False

        if history_df is not None and not history_df.empty:
            item_rows = history_df[history_df["food_item_id"] == food_item_id].copy()
        else:
            item_rows = pd.DataFrame()

        if len(item_rows) >= 14:
            clean_hist, _ = clean_and_aggregate_sales(item_rows)
            meta = {
                "food_item_id": int(food_item_id),
                "food_item_name": str(clean_hist["food_item_name"].iloc[0]),
                "category": str(clean_hist["category"].iloc[0]),
                "unit_price": float(clean_hist["unit_price"].iloc[0]),
            }
            return clean_hist, meta, False

        # Fallback to trained baseline history tail if DB has < 14 days for this known catalog item
        tail_records = [r for r in bundle.get("baseline_history_tail", []) if int(r["food_item_id"]) == food_item_id]
        if tail_records:
            used_fallback = True
            tail_df = pd.DataFrame(tail_records)
            tail_df["sale_date"] = pd.to_datetime(tail_df["sale_date"])
            meta = catalog_map.get(food_item_id) or {
                "food_item_id": int(food_item_id),
                "food_item_name": str(tail_df["food_item_name"].iloc[0]),
                "category": str(tail_df["category"].iloc[0]),
                "unit_price": float(tail_df["unit_price"].iloc[0]),
            }
            return tail_df.sort_values("sale_date").reset_index(drop=True), meta, used_fallback

        # If item is newly added in DB with metadata and not in training catalog, reject cleanly
        # unless sufficient history exists
        if food_item_id not in catalog_map:
            name_hint = item_metadata.get("food_item_name") if item_metadata else None
            raise UnsupportedFoodItemError(
                f"Food item ID {food_item_id}"
                + (f" ({name_hint})" if name_hint else "")
                + " is not supported by the trained model and has fewer than 14 days of sales history."
            )

        raise InsufficientHistoryError(
            f"Insufficient historical data (< 14 days) to construct lag features for food item {food_item_id}."
        )

    def predict(
        self,
        food_item_id: int,
        forecast_start_date: date | str,
        horizon: str = "daily",
        history_df: Optional[pd.DataFrame] = None,
        item_metadata: Optional[Dict[str, Any]] = None,
    ) -> ForecastPrediction:
        """
        Generate non-negative demand forecast for `daily` (1 day) or `weekly` (7 days).
        """
        bundle = self.load()
        if horizon not in ("daily", "weekly"):
            raise ValueError(f"Unsupported horizon '{horizon}'. Must be 'daily' or 'weekly'.")

        start_dt = pd.Timestamp(forecast_start_date).normalize()
        horizon_days = 1 if horizon == "daily" else 7
        end_dt = start_dt + pd.Timedelta(days=horizon_days - 1)

        hist_df, meta, used_fallback = self._prepare_item_history(
            bundle=bundle,
            food_item_id=int(food_item_id),
            history_df=history_df,
            item_metadata=item_metadata,
        )

        hist_df = hist_df.copy()
        hist_df["sale_date"] = pd.to_datetime(hist_df["sale_date"]).dt.normalize()
        # Filter strictly to observations strictly before forecast_start_date if predicting past/present dates
        hist_before_start = hist_df[hist_df["sale_date"] < start_dt].copy()
        if len(hist_before_start) < 14:
            # If user asks for a date inside/before available history, require at least 14 prior days
            raise InsufficientHistoryError(
                f"Need at least 14 days of prior history before {start_dt.date().isoformat()} for item {food_item_id}."
            )

        last_hist_dt = hist_before_start["sale_date"].max()
        gap_days = int((start_dt - last_hist_dt).days)
        if gap_days > self.max_gap_days:
            raise InsufficientHistoryError(
                f"Forecast date {start_dt.date().isoformat()} is {gap_days} days ahead of latest "
                f"available history ({last_hist_dt.date().isoformat()}); max supported rollout gap is {self.max_gap_days} days."
            )

        model = bundle["model"]
        encoder = bundle["encoder"]
        feature_cols = bundle["feature_columns"]
        holidays = bundle.get("holidays", [])

        work_hist = hist_before_start[
            ["food_item_id", "food_item_name", "category", "unit_price", "sale_date", "quantity_sold"]
        ].sort_values("sale_date").copy()

        # Step chronologically day by day from last_hist_dt + 1 through end_dt
        roll_dates = pd.date_range(last_hist_dt + pd.Timedelta(days=1), end_dt, freq="D")
        requested_predictions: List[Dict[str, Any]] = []

        for current_dt in roll_dates:
            step_row = pd.DataFrame(
                [
                    {
                        "food_item_id": int(meta["food_item_id"]),
                        "food_item_name": str(meta["food_item_name"]),
                        "category": str(meta["category"]),
                        "unit_price": float(meta["unit_price"]),
                        "sale_date": current_dt,
                        "quantity_sold": np.nan,
                    }
                ]
            )
            combined = pd.concat([work_hist.tail(30), step_row], ignore_index=True)
            combined = add_calendar_features(combined, holidays=holidays)
            combined = add_lag_and_rolling_features(combined)
            combined = encoder.encode_item_priors(combined)

            target_row = combined.iloc[[-1]]
            raw_pred = float(model.predict(target_row[feature_cols])[0])
            clipped_pred = max(0.0, raw_pred)
            # Zero out closed Sundays if model predicts tiny residual noise
            if int(target_row["is_sunday"].iloc[0]) == 1 and clipped_pred < 5.0:
                clipped_pred = 0.0

            pred_servings = max(0, int(round(clipped_pred)))

            next_hist_entry = pd.DataFrame(
                [
                    {
                        "food_item_id": int(meta["food_item_id"]),
                        "food_item_name": str(meta["food_item_name"]),
                        "category": str(meta["category"]),
                        "unit_price": float(meta["unit_price"]),
                        "sale_date": current_dt,
                        "quantity_sold": float(clipped_pred),
                    }
                ]
            )
            work_hist = pd.concat([work_hist, next_hist_entry], ignore_index=True)

            if current_dt >= start_dt:
                requested_predictions.append(
                    {
                        "date": current_dt.date().isoformat(),
                        "day": current_dt.strftime("%a"),
                        "predicted_demand": round(clipped_pred, 2),
                        "predicted_demand_servings": pred_servings,
                    }
                )

        total_servings = int(sum(p["predicted_demand_servings"] for p in requested_predictions))

        return ForecastPrediction(
            food_item_id=int(meta["food_item_id"]),
            food_item_name=str(meta["food_item_name"]),
            category=str(meta["category"]),
            forecast_start_date=start_dt.date().isoformat(),
            horizon=horizon,
            predicted_demand_servings=total_servings,
            daily_predictions=requested_predictions,
            model_identifier=str(bundle["model_identifier"]),
            model_version=str(bundle["model_version"]),
            is_synthetic_model=bool(bundle.get("is_synthetic", False)),
            used_artifact_history_fallback=used_fallback,
        )


_predictor_singleton: Optional[DemandPredictor] = None


def get_predictor(artifact_path: Optional[Path | str] = None) -> DemandPredictor:
    """Return cached DemandPredictor instance to avoid reloading model per API request."""
    global _predictor_singleton
    if _predictor_singleton is None or (artifact_path is not None and Path(artifact_path) != _predictor_singleton.artifact_path):
        _predictor_singleton = DemandPredictor(artifact_path=artifact_path)
    return _predictor_singleton
