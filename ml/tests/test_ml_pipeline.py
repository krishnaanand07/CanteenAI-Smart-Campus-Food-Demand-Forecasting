"""Automated unit & integration tests for the CanteenAI ML pipeline."""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
import sys
import numpy as np
import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from ml.src.data.validate_data import validate_sales_dataframe
from ml.src.evaluation.metrics import compute_mape, evaluate_predictions
from ml.src.features.feature_engineering import (
    FEATURE_COLUMNS,
    ItemFeatureEncoder,
    add_calendar_features,
    add_lag_and_rolling_features,
    build_feature_matrix,
)
from ml.src.models.baseline import MovingAverageBaseline, NaiveSeasonalBaseline
from ml.src.models.model_comparison import chronological_split_by_date
from ml.src.models.random_forest import build_random_forest
from ml.src.prediction.predictor import (
    DemandPredictor,
    ModelArtifactMissingError,
    UnsupportedFoodItemError,
)
from ml.src.prediction.recommendation import recommend_preparation_quantity
from ml.src.preprocessing.clean_data import clean_and_aggregate_sales
from ml.src.training.train import run_training_pipeline


def _make_controlled_sales(num_days: int = 75) -> pd.DataFrame:
    """Create a small controlled daily sales DataFrame with missing dates and zero-demand days."""
    start = date(2026, 8, 1)
    rows = []
    for d in range(num_days):
        dt = start + timedelta(days=d)
        for iid, name, cat, price, base in [
            (1, "Veg Thali", "lunch", 60.0, 200),
            (2, "Masala Dosa", "breakfast", 45.0, 140),
        ]:
            # Omit every 14th day to test missing-date filling, and set Sundays to 0
            if d % 14 == 5:
                continue
            qty = 0 if dt.weekday() == 6 else base + (d % 7) * 5
            rows.append(
                {
                    "sale_date": dt.isoformat(),
                    "food_item_id": iid,
                    "food_item_name": name,
                    "category": cat,
                    "quantity_sold": qty,
                    "unit_price": price,
                    "total_amount": round(qty * price, 2),
                    "is_synthetic": True,
                }
            )
    return pd.DataFrame(rows)


def test_data_validation_detects_issues_without_silent_deletion():
    df = _make_controlled_sales(30)
    bad = df.copy()
    bad.loc[0, "quantity_sold"] = -5
    bad.loc[1, "sale_date"] = "not-a-date"
    report = validate_sales_dataframe(bad)
    assert report.passed is False
    assert report.negative_quantity_rows == 1
    assert report.invalid_date_rows == 1

    clean_valid = validate_sales_dataframe(df)
    assert clean_valid.passed is True
    assert len(clean_valid.missing_dates_per_item) == 2


def test_preprocessing_constructs_continuous_daily_grid_and_preserves_zeros():
    df = _make_controlled_sales(35)
    # Add an extra same-day transaction to verify aggregation
    extra = df.iloc[[0]].copy()
    extra["quantity_sold"] = 10
    extra["total_amount"] = 600.0
    raw = pd.concat([df, extra], ignore_index=True)

    clean_df, summary = clean_and_aggregate_sales(raw)
    assert summary.num_items == 2
    assert summary.final_rows == 35 * 2
    assert summary.zero_demand_rows > 0
    assert summary.filled_missing_calendar_rows > 0


def test_feature_engineering_and_leakage_prevention():
    raw = _make_controlled_sales(60)
    clean_df, _ = clean_and_aggregate_sales(raw)

    # Modify a future date's quantity_sold dramatically and verify earlier features do NOT change
    modified_clean = clean_df.copy()
    last_date = modified_clean["sale_date"].max()
    modified_clean.loc[modified_clean["sale_date"] == last_date, "quantity_sold"] = 99999.0

    # Fit encoder strictly on early dates (prior to last_date)
    train_slice = clean_df[clean_df["sale_date"] < last_date - pd.Timedelta(days=10)]
    enc_a = ItemFeatureEncoder().fit(train_slice)
    enc_b = ItemFeatureEncoder().fit(modified_clean[modified_clean["sale_date"] < last_date - pd.Timedelta(days=10)])

    feat_a = build_feature_matrix(clean_df, enc_a)
    feat_b = build_feature_matrix(modified_clean, enc_b)

    early_a = feat_a[feat_a["sale_date"] < last_date][FEATURE_COLUMNS].reset_index(drop=True)
    early_b = feat_b[feat_b["sale_date"] < last_date][FEATURE_COLUMNS].reset_index(drop=True)
    pd.testing.assert_frame_equal(early_a, early_b)


def test_chronological_split_has_no_date_overlap():
    raw = _make_controlled_sales(60)
    clean_df, _ = clean_and_aggregate_sales(raw)
    clean_df = add_calendar_features(clean_df)
    clean_df = add_lag_and_rolling_features(clean_df).dropna().reset_index(drop=True)

    splits = chronological_split_by_date(clean_df, 0.70, 0.15, 0.15)
    train_dates = set(splits.train_df["sale_date"])
    val_dates = set(splits.val_df["sale_date"])
    test_dates = set(splits.test_df["sale_date"])

    assert train_dates.isdisjoint(val_dates)
    assert val_dates.isdisjoint(test_dates)
    assert train_dates.isdisjoint(test_dates)
    assert max(train_dates) < min(val_dates)
    assert max(val_dates) < min(test_dates)


def test_metrics_and_zero_demand_mape_handling():
    # All-zero actuals -> MAPE must be invalid/None
    res_all_zero = compute_mape([0, 0, 0], [5, 10, 0])
    assert res_all_zero["mape_valid"] is False
    assert res_all_zero["mape"] is None
    assert res_all_zero["mape_excluded_zero_count"] == 3

    # Mixed zero and non-zero actuals -> excludes zero actuals cleanly
    ev = evaluate_predictions([0, 100, 200], [10, 110, 180], item_ids=[1, 1, 1], item_names=["Veg Thali"] * 3)
    assert ev["mape_valid"] is True
    assert ev["mape_excluded_zero_count"] == 1
    assert ev["mape"] == pytest.approx(10.0, rel=1e-4)
    assert ev["mae"] == pytest.approx(40.0 / 3.0, rel=1e-4)


def test_training_prediction_clipping_and_errors(tmp_path: Path):
    raw = _make_controlled_sales(80)
    csv_path = tmp_path / "controlled.csv"
    raw.to_csv(csv_path, index=False)

    art_dir = tmp_path / "artifacts"
    rep_dir = tmp_path / "reports"
    result = run_training_pipeline(
        csv_path=csv_path,
        artifacts_dir=art_dir,
        reports_dir=rep_dir,
        run_eda_charts=False,
    )
    assert (art_dir / "demand_model.joblib").exists()
    assert (art_dir / "evaluation_metrics.json").exists()
    assert result["evaluation"]["is_model_trained"] is True

    # Missing artifact raises ModelArtifactMissingError
    missing_pred = DemandPredictor(artifact_path=tmp_path / "does_not_exist.joblib")
    with pytest.raises(ModelArtifactMissingError):
        missing_pred.predict(food_item_id=1, forecast_start_date="2026-10-21", horizon="daily")

    # Loaded predictor generates non-negative daily & weekly forecasts
    predictor = DemandPredictor(artifact_path=art_dir / "demand_model.joblib")
    daily_pred = predictor.predict(food_item_id=1, forecast_start_date="2026-10-21", horizon="daily")
    assert daily_pred.predicted_demand_servings >= 0
    assert len(daily_pred.daily_predictions) == 1

    weekly_pred = predictor.predict(food_item_id=1, forecast_start_date="2026-10-21", horizon="weekly")
    assert len(weekly_pred.daily_predictions) == 7
    assert all(p["predicted_demand_servings"] >= 0 for p in weekly_pred.daily_predictions)

    # Unsupported food item raises UnsupportedFoodItemError
    with pytest.raises(UnsupportedFoodItemError):
        predictor.predict(food_item_id=999, forecast_start_date="2026-10-21", horizon="daily")


def test_negative_prediction_clipping_and_recommendation():
    # Verify baseline & evaluation clip negative inputs
    ev = evaluate_predictions([10.0], [-25.0])
    assert ev["mae"] == pytest.approx(10.0)

    rec = recommend_preparation_quantity(predicted_demand=250, safety_buffer_rate=0.08)
    assert rec.predicted_demand_servings == 250
    assert rec.safety_buffer_servings == 20
    assert rec.recommended_prep_servings == 270
    assert "not a guaranteed requirement" in rec.planning_disclaimer.lower()

    rec_zero = recommend_preparation_quantity(predicted_demand=-15, safety_buffer_rate=0.08)
    assert rec_zero.predicted_demand_servings == 0
    assert rec_zero.recommended_prep_servings == 0


def test_baseline_and_rf_sanity():
    raw = _make_controlled_sales(50)
    clean_df, _ = clean_and_aggregate_sales(raw)
    enc = ItemFeatureEncoder().fit(clean_df)
    feat = build_feature_matrix(clean_df, enc)

    nb = NaiveSeasonalBaseline().fit(feat[FEATURE_COLUMNS], feat["quantity_sold"])
    ma = MovingAverageBaseline().fit(feat[FEATURE_COLUMNS], feat["quantity_sold"])
    rf = build_random_forest({"n_estimators": 20, "random_state": 42}).fit(feat[FEATURE_COLUMNS], feat["quantity_sold"])

    for m in (nb, ma, rf):
        preds = m.predict(feat[FEATURE_COLUMNS])
        assert len(preds) == len(feat)
        assert np.all(preds >= 0)
