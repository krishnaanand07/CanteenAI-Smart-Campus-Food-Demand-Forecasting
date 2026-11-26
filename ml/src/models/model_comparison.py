"""
Chronological splitting, expanding-window cross-validation, and model comparison.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Tuple
import numpy as np
import pandas as pd

from ml.src.evaluation.metrics import evaluate_predictions
from ml.src.features.feature_engineering import FEATURE_COLUMNS, ItemFeatureEncoder


@dataclass
class ChronologicalSplits:
    train_df: pd.DataFrame
    val_df: pd.DataFrame
    test_df: pd.DataFrame
    train_date_range: Tuple[str, str]
    val_date_range: Tuple[str, str]
    test_date_range: Tuple[str, str]


def chronological_split_by_date(
    df: pd.DataFrame,
    train_fraction: float = 0.70,
    val_fraction: float = 0.15,
    test_fraction: float = 0.15,
) -> ChronologicalSplits:
    """
    Split a time-series DataFrame strictly by chronological unique dates.
    No date ever appears in more than one split.
    """
    if not np.isclose(train_fraction + val_fraction + test_fraction, 1.0, atol=1e-6):
        raise ValueError("Split fractions must sum to 1.0.")

    work = df.copy()
    work["sale_date"] = pd.to_datetime(work["sale_date"])
    unique_dates = np.sort(work["sale_date"].unique())
    n_dates = len(unique_dates)
    if n_dates < 6:
        raise ValueError(f"Insufficient unique dates ({n_dates}) for train/val/test split.")

    train_end_idx = max(1, int(np.floor(n_dates * train_fraction)))
    val_end_idx = max(train_end_idx + 1, int(np.floor(n_dates * (train_fraction + val_fraction))))
    if val_end_idx >= n_dates:
        val_end_idx = n_dates - 1

    train_dates = set(unique_dates[:train_end_idx])
    val_dates = set(unique_dates[train_end_idx:val_end_idx])
    test_dates = set(unique_dates[val_end_idx:])

    train_df = work[work["sale_date"].isin(train_dates)].sort_values(["sale_date", "food_item_id"]).reset_index(drop=True)
    val_df = work[work["sale_date"].isin(val_dates)].sort_values(["sale_date", "food_item_id"]).reset_index(drop=True)
    test_df = work[work["sale_date"].isin(test_dates)].sort_values(["sale_date", "food_item_id"]).reset_index(drop=True)

    return ChronologicalSplits(
        train_df=train_df,
        val_df=val_df,
        test_df=test_df,
        train_date_range=(pd.Timestamp(min(train_dates)).date().isoformat(), pd.Timestamp(max(train_dates)).date().isoformat()),
        val_date_range=(pd.Timestamp(min(val_dates)).date().isoformat(), pd.Timestamp(max(val_dates)).date().isoformat()),
        test_date_range=(pd.Timestamp(min(test_dates)).date().isoformat(), pd.Timestamp(max(test_dates)).date().isoformat()),
    )


def expanding_window_cv(
    df: pd.DataFrame,
    model_builder: Callable[[], Any],
    n_folds: int = 3,
) -> Dict[str, Any]:
    """
    Perform expanding-window chronological CV.
    Fits ItemFeatureEncoder inside each fold's training partition to prevent leakage.
    """
    work = df.copy()
    work["sale_date"] = pd.to_datetime(work["sale_date"])
    unique_dates = np.sort(work["sale_date"].unique())
    n_dates = len(unique_dates)
    if n_dates < (n_folds + 2):
        raise ValueError("Not enough dates for expanding-window cross-validation.")

    # Reserve at least 45% of dates for the initial fold training window
    init_train_end = max(2, int(np.floor(n_dates * 0.45)))
    remaining = n_dates - init_train_end
    fold_size = max(1, remaining // n_folds)

    fold_metrics: List[Dict[str, Any]] = []
    for fold_idx in range(n_folds):
        tr_end = init_train_end + fold_idx * fold_size
        va_end = min(n_dates, tr_end + fold_size)
        if tr_end >= n_dates or va_end <= tr_end:
            break

        tr_dates = set(unique_dates[:tr_end])
        va_dates = set(unique_dates[tr_end:va_end])

        tr_slice = work[work["sale_date"].isin(tr_dates)].copy()
        va_slice = work[work["sale_date"].isin(va_dates)].copy()

        enc = ItemFeatureEncoder().fit(tr_slice)
        tr_feat = enc.encode_item_priors(tr_slice)
        va_feat = enc.encode_item_priors(va_slice)

        model = model_builder()
        model.fit(tr_feat[FEATURE_COLUMNS], tr_feat["quantity_sold"])
        preds = np.maximum(0.0, model.predict(va_feat[FEATURE_COLUMNS]))

        m = evaluate_predictions(va_feat["quantity_sold"].values, preds)
        m["fold"] = fold_idx + 1
        m["val_start"] = pd.Timestamp(min(va_dates)).date().isoformat()
        m["val_end"] = pd.Timestamp(max(va_dates)).date().isoformat()
        fold_metrics.append(m)

    if not fold_metrics:
        return {"folds": [], "mean_mae": None, "mean_rmse": None}

    return {
        "folds": fold_metrics,
        "mean_mae": round(float(np.mean([f["mae"] for f in fold_metrics])), 4),
        "mean_rmse": round(float(np.mean([f["rmse"] for f in fold_metrics])), 4),
    }


def rank_models(comparison_rows: List[Dict[str, Any]], metric: str = "val_rmse") -> List[Dict[str, Any]]:
    """Sort model comparison entries ascending by validation error metric."""
    return sorted(comparison_rows, key=lambda r: (r.get(metric, float("inf")), r.get("val_mae", float("inf"))))
