"""
Reproducible end-to-end training & evaluation pipeline for CanteenAI.

Steps:
1. Load historical sales (SQLite operational DB if sufficient, else labeled synthetic CSV).
2. Validate data quality and save validation report.
3. Preprocess into continuous daily item-level series (preserving zero-demand days & spikes).
4. Compute strictly causal calendar/lag/rolling features (no future leakage).
5. Chronologically split dates into Train (70%), Validation (15%), Holdout Test (15%).
6. Fit ItemFeatureEncoder strictly on Train split; run expanding-window CV on Train+Val.
7. Train & compare Naive Baseline, Moving Average Baseline, Random Forest,
   Gradient Boosting (sklearn), XGBoost, and LightGBM on Validation set.
8. Select best model on Validation RMSE/MAE, refit on Train+Val (with fresh encoder on Train+Val),
   and evaluate ONCE on the untouched Holdout Test set (1-step & 7-day recursive rollout).
9. Persist model bundle, metadata, comparison results, evaluation metrics, and diagnostic plots.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from ml.src.data.load_data import load_sales_data
from ml.src.data.validate_data import validate_sales_dataframe
from ml.src.evaluation.eda import run_eda
from ml.src.evaluation.metrics import evaluate_predictions
from ml.src.features.feature_engineering import (
    FEATURE_COLUMNS,
    ItemFeatureEncoder,
    add_calendar_features,
    add_lag_and_rolling_features,
)
from ml.src.models.baseline import MovingAverageBaseline, NaiveSeasonalBaseline
from ml.src.models.gradient_boosting import build_gradient_boosting, build_lightgbm, build_xgboost
from ml.src.models.model_comparison import (
    chronological_split_by_date,
    expanding_window_cv,
    rank_models,
)
from ml.src.models.random_forest import build_random_forest
from ml.src.preprocessing.clean_data import clean_and_aggregate_sales
from ml.src.utils.config import load_config, resolve_ml_path
from ml.src.utils.io import ensure_dir, save_joblib, save_json


def _recursive_horizon_evaluate(
    model: Any,
    encoder: ItemFeatureEncoder,
    history_clean_df: pd.DataFrame,
    test_clean_df: pd.DataFrame,
    holidays: List[str],
    horizon_days: int = 7,
) -> Dict[str, Any]:
    """
    Evaluate true multi-day recursive forecasting over the first `horizon_days` of test_clean_df
    without ever reading test-period actuals as lag inputs.
    """
    test_dates = sorted(pd.to_datetime(test_clean_df["sale_date"]).unique())[:horizon_days]
    if not test_dates:
        return {}

    hist = history_clean_df.copy()
    hist["sale_date"] = pd.to_datetime(hist["sale_date"])
    test_sub = test_clean_df.copy()
    test_sub["sale_date"] = pd.to_datetime(test_sub["sale_date"])

    all_true: List[float] = []
    all_pred: List[float] = []
    all_ids: List[int] = []
    all_names: List[str] = []

    item_meta = (
        hist[["food_item_id", "food_item_name", "category", "unit_price"]]
        .drop_duplicates(subset=["food_item_id"])
        .sort_values("food_item_id")
    )

    for target_dt in test_dates:
        # Build one placeholder row per item for target_dt using ONLY prior history (actuals <= train_val, preds for earlier test dates)
        step_rows = item_meta.copy()
        step_rows["sale_date"] = target_dt
        step_rows["quantity_sold"] = np.nan

        combined = pd.concat([hist[["food_item_id", "food_item_name", "category", "unit_price", "sale_date", "quantity_sold"]], step_rows], ignore_index=True)
        combined = add_calendar_features(combined, holidays=holidays)
        combined = add_lag_and_rolling_features(combined)
        combined = encoder.encode_item_priors(combined)

        target_slice = combined[combined["sale_date"] == target_dt].sort_values("food_item_id").copy()
        preds = np.maximum(0.0, model.predict(target_slice[FEATURE_COLUMNS]))

        actual_slice = (
            test_sub[test_sub["sale_date"] == target_dt]
            .sort_values("food_item_id")
        )
        merged = actual_slice.merge(
            pd.DataFrame({"food_item_id": target_slice["food_item_id"].values, "y_pred": preds}),
            on="food_item_id",
            how="inner",
        )
        all_true.extend(merged["quantity_sold"].tolist())
        all_pred.extend(merged["y_pred"].tolist())
        all_ids.extend(merged["food_item_id"].astype(int).tolist())
        all_names.extend(merged["food_item_name"].astype(str).tolist())

        # Feed predicted demand (rounded non-negative) into history for next recursive step
        next_hist = target_slice[["food_item_id", "food_item_name", "category", "unit_price", "sale_date"]].copy()
        next_hist["quantity_sold"] = preds
        hist = pd.concat([hist, next_hist], ignore_index=True)

    metrics = evaluate_predictions(all_true, all_pred, item_ids=all_ids, item_names=all_names)
    metrics["horizon_days"] = len(test_dates)
    metrics["start_date"] = pd.Timestamp(test_dates[0]).date().isoformat()
    metrics["end_date"] = pd.Timestamp(test_dates[-1]).date().isoformat()
    return metrics


def _save_evaluation_plots(
    test_df: pd.DataFrame,
    y_pred: np.ndarray,
    selected_model_name: str,
    fitted_model: Any,
    reports_dir: Path,
    is_synthetic: bool,
) -> None:
    tag = "[SYNTHETIC]" if is_synthetic else "[OPERATIONAL]"

    # 1. Total daily actual vs predicted on untouched holdout test period
    plot_df = test_df[["sale_date", "food_item_name", "quantity_sold"]].copy()
    plot_df["predicted"] = y_pred
    daily = plot_df.groupby("sale_date", as_index=False)[["quantity_sold", "predicted"]].sum()

    fig, ax = plt.subplots(figsize=(10.5, 4.5))
    ax.plot(daily["sale_date"], daily["quantity_sold"], marker="o", linewidth=2, color="#0F172A", label="Actual Demand")
    ax.plot(daily["sale_date"], daily["predicted"], marker="s", linewidth=2, linestyle="--", color="#16865A", label=f"Predicted ({selected_model_name})")
    ax.set_title(f"Holdout Test: Actual vs Predicted Total Daily Demand {tag}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Total Servings")
    ax.legend()
    fig.tight_layout()
    fig.savefig(reports_dir / "test_actual_vs_predicted.png", dpi=150)
    plt.close(fig)

    # 2. Feature importances if available
    if hasattr(fitted_model, "feature_importances_"):
        importances = pd.Series(fitted_model.feature_importances_, index=FEATURE_COLUMNS).sort_values(ascending=True)
        fig, ax = plt.subplots(figsize=(9, 5.5))
        importances.plot(kind="barh", color="#16865A", ax=ax)
        ax.set_title(f"Feature Importances – {selected_model_name} {tag}")
        ax.set_xlabel("Importance")
        fig.tight_layout()
        fig.savefig(reports_dir / "model_feature_importance.png", dpi=150)
        plt.close(fig)


def run_training_pipeline(
    csv_path: Optional[Path | str] = None,
    artifacts_dir: Optional[Path | str] = None,
    reports_dir: Optional[Path | str] = None,
    run_eda_charts: bool = True,
) -> Dict[str, Any]:
    """Execute the complete training, chronological validation, holdout test evaluation, and artifact export."""
    cfg = load_config()
    seed = int(cfg["project"]["random_seed"])
    np.random.seed(seed)

    art_dir = Path(artifacts_dir) if artifacts_dir else resolve_ml_path(cfg["paths"]["artifacts_dir"])
    rep_dir = Path(reports_dir) if reports_dir else resolve_ml_path(cfg["paths"]["reports_dir"])
    ensure_dir(art_dir)
    ensure_dir(rep_dir)

    # 1. Load & Validate
    loaded = load_sales_data(csv_path=csv_path)
    val_report = validate_sales_dataframe(loaded.df, report_path=rep_dir / "validation_report.json")
    if not val_report.passed:
        raise RuntimeError(f"Data validation failed with errors: {val_report.errors}")

    # 2. Preprocess
    clean_df, clean_summary = clean_and_aggregate_sales(
        loaded.df,
        processed_output_path=resolve_ml_path(cfg["paths"]["processed_csv"]),
        summary_output_path=rep_dir / "cleaning_summary.json",
    )

    if run_eda_charts:
        run_eda(clean_df=clean_df, reports_dir=rep_dir, is_synthetic=loaded.is_synthetic)

    # 3. Causal feature construction (calendar + shifted lags/rollings)
    holidays = list(cfg["data"].get("holidays", []))
    causal_df = add_calendar_features(clean_df, holidays=holidays)
    causal_df = add_lag_and_rolling_features(causal_df)
    lag_cols = ["lag_1", "lag_7", "lag_14", "rolling_mean_7", "rolling_mean_14", "rolling_std_7"]
    model_df = causal_df.dropna(subset=lag_cols).sort_values(["sale_date", "food_item_id"]).reset_index(drop=True)

    # Save causal feature preview CSV
    feat_preview_enc = ItemFeatureEncoder().fit(model_df)
    # Note: preview file is for inspection only; training fits encoders strictly per split.
    feat_out_path = resolve_ml_path(cfg["paths"]["features_csv"])
    ensure_dir(feat_out_path.parent)
    feat_preview_enc.encode_item_priors(model_df).to_csv(feat_out_path, index=False)

    # 4. Chronological split
    splits = chronological_split_by_date(
        model_df,
        train_fraction=float(cfg["split"]["train_fraction"]),
        val_fraction=float(cfg["split"]["val_fraction"]),
        test_fraction=float(cfg["split"]["test_fraction"]),
    )

    # Fit encoder ONLY on Train split for validation comparison
    train_encoder = ItemFeatureEncoder().fit(splits.train_df)
    train_feat = train_encoder.encode_item_priors(splits.train_df)
    val_feat = train_encoder.encode_item_priors(splits.val_df)

    # 5. Candidate models
    model_builders: Dict[str, Callable[[], Any]] = {
        "naive_seasonal_lag7": lambda: NaiveSeasonalBaseline(),
        "moving_average_7d": lambda: MovingAverageBaseline(),
        "random_forest": lambda: build_random_forest(cfg["models"].get("random_forest")),
        "gradient_boosting": lambda: build_gradient_boosting(cfg["models"].get("gradient_boosting")),
        "xgboost": lambda: build_xgboost(cfg["models"].get("xgboost")),
        "lightgbm": lambda: build_lightgbm(cfg["models"].get("lightgbm")),
    }

    train_val_raw = pd.concat([splits.train_df, splits.val_df], ignore_index=True)
    n_cv_folds = int(cfg["split"].get("expanding_window_folds", 3))

    comparison_rows: List[Dict[str, Any]] = []
    for name, builder in model_builders.items():
        model = builder()
        model.fit(train_feat[FEATURE_COLUMNS], train_feat["quantity_sold"])

        train_preds = np.maximum(0.0, model.predict(train_feat[FEATURE_COLUMNS]))
        val_preds = np.maximum(0.0, model.predict(val_feat[FEATURE_COLUMNS]))

        train_metrics = evaluate_predictions(train_feat["quantity_sold"].values, train_preds)
        val_metrics = evaluate_predictions(val_feat["quantity_sold"].values, val_preds)

        cv_result = expanding_window_cv(train_val_raw, builder, n_folds=n_cv_folds)

        comparison_rows.append(
            {
                "model_identifier": name,
                "train_mae": train_metrics["mae"],
                "train_rmse": train_metrics["rmse"],
                "val_mae": val_metrics["mae"],
                "val_rmse": val_metrics["rmse"],
                "val_mape": val_metrics["mape"],
                "val_mape_valid": val_metrics["mape_valid"],
                "val_wape": val_metrics["wape"],
                "cv_mean_mae": cv_result["mean_mae"],
                "cv_mean_rmse": cv_result["mean_rmse"],
                "cv_folds": cv_result["folds"],
            }
        )

    ranked = rank_models(comparison_rows, metric="val_rmse")
    best_model_name = ranked[0]["model_identifier"]

    # 6. Refit winning model on Train+Val (with ItemFeatureEncoder fitted strictly on Train+Val)
    train_val_encoder = ItemFeatureEncoder().fit(train_val_raw)
    train_val_feat = train_val_encoder.encode_item_priors(train_val_raw)
    test_feat = train_val_encoder.encode_item_priors(splits.test_df)

    final_model = model_builders[best_model_name]()
    final_model.fit(train_val_feat[FEATURE_COLUMNS], train_val_feat["quantity_sold"])

    # Evaluate ONCE on untouched holdout test period (1-step ahead)
    test_preds = np.maximum(0.0, final_model.predict(test_feat[FEATURE_COLUMNS]))
    test_metrics = evaluate_predictions(
        test_feat["quantity_sold"].values,
        test_preds,
        item_ids=test_feat["food_item_id"].values,
        item_names=test_feat["food_item_name"].values,
    )

    # Also evaluate 7-day recursive rollout on holdout test start (no future actuals used)
    train_val_clean_end = pd.to_datetime(splits.val_date_range[1])
    history_for_rec = clean_df[pd.to_datetime(clean_df["sale_date"]) <= train_val_clean_end].copy()
    test_clean = clean_df[pd.to_datetime(clean_df["sale_date"]) > train_val_clean_end].copy()
    recursive_metrics = _recursive_horizon_evaluate(
        model=final_model,
        encoder=train_val_encoder,
        history_clean_df=history_for_rec,
        test_clean_df=test_clean,
        holidays=holidays,
        horizon_days=7,
    )

    _save_evaluation_plots(
        test_df=test_feat,
        y_pred=test_preds,
        selected_model_name=best_model_name,
        fitted_model=final_model,
        reports_dir=rep_dir,
        is_synthetic=loaded.is_synthetic,
    )

    # 7. Save reproducible artifacts
    trained_at = datetime.now(timezone.utc).isoformat()
    model_version = str(cfg["project"]["model_version"])

    # Store recent clean daily tail per item inside bundle so predictor can also bootstrap from artifacts if DB has 0 rows
    recent_history_tail = clean_df.sort_values(["food_item_id", "sale_date"]).groupby("food_item_id").tail(30).copy()
    recent_history_tail["sale_date"] = pd.to_datetime(recent_history_tail["sale_date"]).dt.strftime("%Y-%m-%d")

    item_catalog = (
        clean_df[["food_item_id", "food_item_name", "category", "unit_price"]]
        .drop_duplicates(subset=["food_item_id"])
        .sort_values("food_item_id")
        .to_dict(orient="records")
    )

    artifact_bundle = {
        "model": final_model,
        "encoder": train_val_encoder,
        "feature_columns": FEATURE_COLUMNS,
        "holidays": holidays,
        "model_identifier": best_model_name,
        "model_version": model_version,
        "trained_at": trained_at,
        "is_synthetic": loaded.is_synthetic,
        "data_source": loaded.data_source,
        "item_catalog": item_catalog,
        "baseline_history_tail": recent_history_tail.to_dict(orient="records"),
    }
    bundle_path = save_joblib(artifact_bundle, art_dir / "demand_model.joblib")

    metadata = {
        "model_identifier": best_model_name,
        "model_version": model_version,
        "training_date": trained_at,
        "random_seed": seed,
        "feature_names": FEATURE_COLUMNS,
        "data_source": loaded.data_source,
        "is_synthetic": loaded.is_synthetic,
        "raw_row_count": clean_summary.raw_rows,
        "cleaned_row_count": clean_summary.final_rows,
        "modeling_row_count": int(len(model_df)),
        "training_samples_count": int(len(train_val_feat)),
        "splits": {
            "train": {"rows": int(len(splits.train_df)), "date_range": list(splits.train_date_range)},
            "validation": {"rows": int(len(splits.val_df)), "date_range": list(splits.val_date_range)},
            "test": {"rows": int(len(splits.test_df)), "date_range": list(splits.test_date_range)},
        },
        "training_data_date_range": [splits.train_date_range[0], splits.val_date_range[1]],
        "test_data_date_range": list(splits.test_date_range),
        "selection_criterion": "Lowest validation RMSE on chronological validation split (tie-break: validation MAE).",
        "holdout_test_metrics": test_metrics,
        "recursive_7d_test_metrics": recursive_metrics,
        "artifact_path": str(bundle_path),
    }
    save_json(metadata, art_dir / "model_metadata.json")
    save_json({"models": ranked, "selected_model": best_model_name}, art_dir / "model_comparison.json")

    eval_payload = {
        "model_identifier": best_model_name,
        "model_version": model_version,
        "evaluation_date": trained_at,
        "last_trained_date": trained_at,
        "training_samples_count": int(len(train_val_feat)),
        "training_data_date_range": f"{splits.train_date_range[0]} to {splits.val_date_range[1]}",
        "test_data_date_range": f"{splits.test_date_range[0]} to {splits.test_date_range[1]}",
        "mae": test_metrics["mae"],
        "rmse": test_metrics["rmse"],
        "mape": test_metrics["mape"] if test_metrics["mape_valid"] else None,
        "mape_valid": test_metrics["mape_valid"],
        "mape_excluded_zero_count": test_metrics["mape_excluded_zero_count"],
        "mape_zero_handling_method": test_metrics["mape_zero_handling_method"],
        "wape": test_metrics["wape"],
        "is_model_trained": True,
        "is_synthetic_data": loaded.is_synthetic,
        "recursive_7d_mae": recursive_metrics.get("mae"),
        "recursive_7d_rmse": recursive_metrics.get("rmse"),
        "per_item_test_metrics": test_metrics.get("per_item", {}),
        "status_message": (
            f"Evaluated {best_model_name} (v{model_version}) on untouched holdout test period "
            f"{splits.test_date_range[0]} to {splits.test_date_range[1]}. "
            + ("Trained on SYNTHETIC pipeline dataset (no operational POS data in DB yet)." if loaded.is_synthetic else "Trained on operational sales records.")
        ),
    }
    save_json(eval_payload, art_dir / "evaluation_metrics.json")

    return {
        "metadata": metadata,
        "comparison": ranked,
        "evaluation": eval_payload,
    }


if __name__ == "__main__":
    out = run_training_pipeline()
    print("Selected model:", out["metadata"]["model_identifier"])
    print("Model comparison (Validation):")
    for row in out["comparison"]:
        print(
            f"  {row['model_identifier']:22s} | val_MAE={row['val_mae']:7.3f} | "
            f"val_RMSE={row['val_rmse']:7.3f} | val_MAPE={str(row['val_mape']):>7s} | CV_RMSE={row['cv_mean_rmse']}"
        )
    ev = out["evaluation"]
    print(f"Holdout Test ({ev['test_data_date_range']}): MAE={ev['mae']}, RMSE={ev['rmse']}, MAPE={ev['mape']}%, WAPE={ev['wape']}%")
    print(f"7-Day Recursive Test: MAE={ev['recursive_7d_mae']}, RMSE={ev['recursive_7d_rmse']}")
