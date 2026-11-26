"""
Evaluation metrics for CanteenAI demand forecasting.

Implements MAE, RMSE, MAPE (with explicit non-zero actual handling), and WAPE,
plus per-food-item breakdown reporting.
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Sequence
import numpy as np
import pandas as pd


def compute_mae(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    if len(yt) == 0:
        raise ValueError("Cannot compute MAE on empty array.")
    return float(np.mean(np.abs(yt - yp)))


def compute_rmse(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    if len(yt) == 0:
        raise ValueError("Cannot compute RMSE on empty array.")
    return float(np.sqrt(np.mean((yt - yp) ** 2)))


def compute_mape(y_true: Sequence[float], y_pred: Sequence[float]) -> Dict[str, Any]:
    """
    Compute Mean Absolute Percentage Error (%) strictly on non-zero actuals.

    Zero-value handling policy:
    - Observations where y_true == 0 (e.g., Sunday closures or campus holidays)
      are excluded from the MAPE denominator to avoid division-by-zero distortion.
    - The excluded zero count and evaluated non-zero count are always returned.
    - If fewer than 1 non-zero actual exists, MAPE is returned as None (invalid).
    """
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    if len(yt) == 0:
        raise ValueError("Cannot compute MAPE on empty array.")

    non_zero_mask = yt > 0
    excluded_zeros = int((~non_zero_mask).sum())
    eval_count = int(non_zero_mask.sum())

    if eval_count == 0:
        return {
            "mape": None,
            "mape_valid": False,
            "mape_evaluated_count": 0,
            "mape_excluded_zero_count": excluded_zeros,
            "mape_zero_handling_method": "exclude_zero_actuals (no non-zero actuals present; undefined)",
        }

    mape_val = float(np.mean(np.abs((yt[non_zero_mask] - yp[non_zero_mask]) / yt[non_zero_mask])) * 100.0)
    return {
        "mape": round(mape_val, 4),
        "mape_valid": True,
        "mape_evaluated_count": eval_count,
        "mape_excluded_zero_count": excluded_zeros,
        "mape_zero_handling_method": "exclude_zero_actuals (computed strictly on y_true > 0)",
    }


def compute_wape(y_true: Sequence[float], y_pred: Sequence[float]) -> Optional[float]:
    """Compute Weighted Absolute Percentage Error (%) across all observations."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.asarray(y_pred, dtype=float)
    total_actual = float(np.sum(np.abs(yt)))
    if total_actual <= 0:
        return None
    return float(np.sum(np.abs(yt - yp)) / total_actual * 100.0)


def evaluate_predictions(
    y_true: Sequence[float],
    y_pred: Sequence[float],
    item_ids: Optional[Sequence[int]] = None,
    item_names: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Compute overall and optional per-food-item regression metrics."""
    yt = np.asarray(y_true, dtype=float)
    yp = np.maximum(0.0, np.asarray(y_pred, dtype=float))

    mae = round(compute_mae(yt, yp), 4)
    rmse = round(compute_rmse(yt, yp), 4)
    mape_info = compute_mape(yt, yp)
    wape_raw = compute_wape(yt, yp)
    wape = round(wape_raw, 4) if wape_raw is not None else None

    result: Dict[str, Any] = {
        "sample_count": int(len(yt)),
        "mae": mae,
        "rmse": rmse,
        "mape": mape_info["mape"],
        "mape_valid": mape_info["mape_valid"],
        "mape_evaluated_count": mape_info["mape_evaluated_count"],
        "mape_excluded_zero_count": mape_info["mape_excluded_zero_count"],
        "mape_zero_handling_method": mape_info["mape_zero_handling_method"],
        "wape": wape,
    }

    if item_ids is not None:
        df_eval = pd.DataFrame(
            {
                "food_item_id": list(item_ids),
                "food_item_name": list(item_names) if item_names is not None else [str(i) for i in item_ids],
                "y_true": yt,
                "y_pred": yp,
            }
        )
        per_item: Dict[str, Dict[str, Any]] = {}
        for iid, grp in df_eval.groupby("food_item_id"):
            m_info = compute_mape(grp["y_true"].values, grp["y_pred"].values)
            w_val = compute_wape(grp["y_true"].values, grp["y_pred"].values)
            per_item[str(int(iid))] = {
                "food_item_id": int(iid),
                "food_item_name": str(grp["food_item_name"].iloc[0]),
                "sample_count": int(len(grp)),
                "mae": round(compute_mae(grp["y_true"].values, grp["y_pred"].values), 4),
                "rmse": round(compute_rmse(grp["y_true"].values, grp["y_pred"].values), 4),
                "mape": m_info["mape"],
                "mape_valid": m_info["mape_valid"],
                "mape_excluded_zero_count": m_info["mape_excluded_zero_count"],
                "wape": round(w_val, 4) if w_val is not None else None,
            }
        result["per_item"] = per_item

    return result
