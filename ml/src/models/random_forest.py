"""Random Forest Regressor builder for CanteenAI."""

from __future__ import annotations

from typing import Any, Dict, Optional
from sklearn.ensemble import RandomForestRegressor


def build_random_forest(params: Optional[Dict[str, Any]] = None) -> RandomForestRegressor:
    default_params: Dict[str, Any] = {
        "n_estimators": 200,
        "max_depth": 12,
        "min_samples_leaf": 3,
        "random_state": 42,
        "n_jobs": -1,
    }
    if params:
        default_params.update(params)
    return RandomForestRegressor(**default_params)
