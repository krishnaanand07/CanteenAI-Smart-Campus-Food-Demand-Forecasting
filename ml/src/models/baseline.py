"""
Baseline forecasting models for CanteenAI.

Provides non-ML reference benchmarks required before evaluating tree/boosting models:
1. NaiveSeasonalBaseline: uses same-weekday demand from 7 days prior (lag_7), falling
   back to lag_1 or item training mean when unavailable.
2. MovingAverageBaseline: uses strictly causal 7-day shifted rolling mean (rolling_mean_7).
"""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class NaiveSeasonalBaseline:
    model_name: str = "naive_seasonal_lag7"
    fallback_mean: float = 0.0

    def fit(self, X: pd.DataFrame, y: pd.Series) -> "NaiveSeasonalBaseline":
        self.fallback_mean = float(np.mean(y)) if len(y) > 0 else 0.0
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        preds = X["lag_7"].copy()
        if "lag_1" in X.columns:
            preds = preds.fillna(X["lag_1"])
        preds = preds.fillna(self.fallback_mean)
        return np.maximum(0.0, preds.to_numpy(dtype=float))


@dataclass
class MovingAverageBaseline:
    model_name: str = "moving_average_7d"
    fallback_mean: float = 0.0

    def fit(self, X: pd.DataFrame, y: pd.Series) -> "MovingAverageBaseline":
        self.fallback_mean = float(np.mean(y)) if len(y) > 0 else 0.0
        return self

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        preds = X["rolling_mean_7"].fillna(self.fallback_mean)
        return np.maximum(0.0, preds.to_numpy(dtype=float))
