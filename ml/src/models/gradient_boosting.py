"""Gradient Boosting model builders (sklearn GBR, XGBoost, LightGBM)."""

from __future__ import annotations

from typing import Any, Dict, Optional
from sklearn.ensemble import GradientBoostingRegressor


def build_gradient_boosting(params: Optional[Dict[str, Any]] = None) -> GradientBoostingRegressor:
    default_params: Dict[str, Any] = {
        "n_estimators": 200,
        "learning_rate": 0.05,
        "max_depth": 5,
        "min_samples_leaf": 5,
        "subsample": 0.85,
        "random_state": 42,
    }
    if params:
        default_params.update(params)
    return GradientBoostingRegressor(**default_params)


def build_xgboost(params: Optional[Dict[str, Any]] = None) -> Any:
    from xgboost import XGBRegressor

    default_params: Dict[str, Any] = {
        "n_estimators": 250,
        "learning_rate": 0.05,
        "max_depth": 5,
        "subsample": 0.85,
        "colsample_bytree": 0.85,
        "random_state": 42,
        "n_jobs": -1,
    }
    if params:
        default_params.update(params)
    return XGBRegressor(**default_params)


def build_lightgbm(params: Optional[Dict[str, Any]] = None) -> Any:
    from lightgbm import LGBMRegressor

    default_params: Dict[str, Any] = {
        "n_estimators": 250,
        "learning_rate": 0.05,
        "num_leaves": 31,
        "subsample": 0.85,
        "colsample_bytree": 0.85,
        "random_state": 42,
        "n_jobs": -1,
        "verbose": -1,
    }
    if params:
        default_params.update(params)
    return LGBMRegressor(**default_params)
