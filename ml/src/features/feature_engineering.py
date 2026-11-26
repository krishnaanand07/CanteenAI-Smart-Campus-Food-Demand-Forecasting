"""
Leakage-free feature engineering for CanteenAI daily food demand forecasting.

Design guarantees:
- All lag features (lag_1, lag_7, lag_14) strictly shift past observations (>= 1 day).
- All rolling features (7-day mean, 14-day mean, 7-day std) operate on shifted series
  so target value y_t NEVER enters features for date t.
- Item-level learned statistics (historical average demand, day-of-week item priors,
  category encoding) are fitted ONLY on the training split via ItemFeatureEncoder.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple
import numpy as np
import pandas as pd


FEATURE_COLUMNS: List[str] = [
    "food_item_id",
    "category_code",
    "unit_price",
    "day_of_week",
    "day_of_month",
    "month",
    "is_weekend",
    "is_sunday",
    "is_holiday",
    "dow_sin",
    "dow_cos",
    "lag_1",
    "lag_7",
    "lag_14",
    "rolling_mean_7",
    "rolling_mean_14",
    "rolling_std_7",
    "item_train_mean",
    "item_train_dow_mean",
]


@dataclass
class ItemFeatureEncoder:
    """
    Fits item-level and category-level priors strictly on training data to prevent leakage.
    Handles unseen or low-volume items gracefully via hierarchical fallbacks.
    """

    category_map: Dict[str, int] = field(default_factory=dict)
    global_train_mean: float = 0.0
    category_train_means: Dict[str, float] = field(default_factory=dict)
    item_train_means: Dict[int, float] = field(default_factory=dict)
    item_dow_train_means: Dict[Tuple[int, int], float] = field(default_factory=dict)
    fitted: bool = False

    def fit(self, train_df: pd.DataFrame) -> "ItemFeatureEncoder":
        if train_df.empty:
            raise ValueError("Cannot fit ItemFeatureEncoder on empty training DataFrame.")

        work = train_df.copy()
        work["sale_date"] = pd.to_datetime(work["sale_date"])
        work["_dow"] = work["sale_date"].dt.dayofweek

        cats = sorted(work["category"].fillna("unknown").astype(str).str.lower().unique())
        self.category_map = {cat: idx for idx, cat in enumerate(cats)}

        self.global_train_mean = float(work["quantity_sold"].mean())
        self.category_train_means = {
            str(cat): float(val)
            for cat, val in work.groupby("category")["quantity_sold"].mean().items()
        }
        self.item_train_means = {
            int(item_id): float(val)
            for item_id, val in work.groupby("food_item_id")["quantity_sold"].mean().items()
        }
        self.item_dow_train_means = {
            (int(item_id), int(dow)): float(val)
            for (item_id, dow), val in work.groupby(["food_item_id", "_dow"])["quantity_sold"].mean().items()
        }
        self.fitted = True
        return self

    def encode_item_priors(self, df: pd.DataFrame) -> pd.DataFrame:
        if not self.fitted:
            raise RuntimeError("ItemFeatureEncoder must be fitted on training data before transform.")

        out = df.copy()
        cats = out["category"].fillna("unknown").astype(str).str.lower()
        out["category_code"] = cats.map(self.category_map).fillna(-1).astype(int)

        def _get_item_mean(row: pd.Series) -> float:
            iid = int(row["food_item_id"])
            if iid in self.item_train_means:
                return self.item_train_means[iid]
            cat = str(row.get("category", "unknown")).lower()
            return self.category_train_means.get(cat, self.global_train_mean)

        def _get_item_dow_mean(row: pd.Series) -> float:
            iid = int(row["food_item_id"])
            dow = int(row["day_of_week"])
            if (iid, dow) in self.item_dow_train_means:
                return self.item_dow_train_means[(iid, dow)]
            return _get_item_mean(row)

        out["item_train_mean"] = out.apply(_get_item_mean, axis=1)
        out["item_train_dow_mean"] = out.apply(_get_item_dow_mean, axis=1)
        return out


def add_calendar_features(
    df: pd.DataFrame,
    holidays: Optional[Sequence[str]] = None,
) -> pd.DataFrame:
    """Attach deterministic calendar features derived solely from sale_date."""
    out = df.copy()
    dt = pd.to_datetime(out["sale_date"])
    holiday_set = {pd.Timestamp(h).normalize() for h in (holidays or [])}

    out["day_of_week"] = dt.dt.dayofweek.astype(int)
    out["day_of_month"] = dt.dt.day.astype(int)
    out["month"] = dt.dt.month.astype(int)
    out["is_weekend"] = (out["day_of_week"] >= 5).astype(int)
    out["is_sunday"] = (out["day_of_week"] == 6).astype(int)
    out["is_holiday"] = dt.dt.normalize().isin(holiday_set).astype(int)
    out["dow_sin"] = np.sin(2.0 * np.pi * out["day_of_week"] / 7.0)
    out["dow_cos"] = np.cos(2.0 * np.pi * out["day_of_week"] / 7.0)
    return out


def add_lag_and_rolling_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute strictly causal lag and rolling statistics per food_item_id.

    Every rolling statistic operates on `series.shift(1)` so the target at date t
    is never included in any feature for date t.
    """
    out = df.sort_values(["food_item_id", "sale_date"]).copy()
    grp = out.groupby("food_item_id")["quantity_sold"]

    out["lag_1"] = grp.shift(1)
    out["lag_7"] = grp.shift(7)
    out["lag_14"] = grp.shift(14)

    shifted = grp.shift(1)
    out["rolling_mean_7"] = shifted.groupby(out["food_item_id"]).transform(
        lambda s: s.rolling(window=7, min_periods=7).mean()
    )
    out["rolling_mean_14"] = shifted.groupby(out["food_item_id"]).transform(
        lambda s: s.rolling(window=14, min_periods=14).mean()
    )
    out["rolling_std_7"] = shifted.groupby(out["food_item_id"]).transform(
        lambda s: s.rolling(window=7, min_periods=7).std(ddof=0)
    )
    return out


def build_feature_matrix(
    clean_df: pd.DataFrame,
    encoder: ItemFeatureEncoder,
    holidays: Optional[Sequence[str]] = None,
    drop_warmup_na: bool = True,
) -> pd.DataFrame:
    """
    Transform a cleaned daily DataFrame into the model-ready feature matrix.
    """
    featured = add_calendar_features(clean_df, holidays=holidays)
    featured = add_lag_and_rolling_features(featured)
    featured = encoder.encode_item_priors(featured)

    if drop_warmup_na:
        lag_cols = ["lag_1", "lag_7", "lag_14", "rolling_mean_7", "rolling_mean_14", "rolling_std_7"]
        featured = featured.dropna(subset=lag_cols).reset_index(drop=True)

    return featured.sort_values(["sale_date", "food_item_id"]).reset_index(drop=True)
