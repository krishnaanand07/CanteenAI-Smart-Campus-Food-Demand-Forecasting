"""
Data validation module for CanteenAI historical sales datasets.

Performs non-destructive auditing of schema, missing values, duplicates,
dates, quantities, pricing consistency, missing dates, demand spikes,
and food-item identity integrity.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from ml.src.utils.io import save_json

REQUIRED_COLUMNS = [
    "sale_date",
    "food_item_id",
    "food_item_name",
    "quantity_sold",
    "unit_price",
    "total_amount",
]


@dataclass
class ValidationReport:
    passed: bool
    row_count: int
    num_items: int
    date_min: Optional[str]
    date_max: Optional[str]
    missing_columns: List[str] = field(default_factory=list)
    missing_values: Dict[str, int] = field(default_factory=dict)
    exact_duplicate_rows: int = 0
    same_day_item_duplicates: int = 0
    invalid_date_rows: int = 0
    negative_quantity_rows: int = 0
    zero_quantity_rows: int = 0
    non_positive_price_rows: int = 0
    total_amount_mismatch_rows: int = 0
    identity_conflicts: List[Dict[str, Any]] = field(default_factory=list)
    missing_dates_per_item: Dict[str, int] = field(default_factory=dict)
    demand_spikes: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def validate_sales_dataframe(
    df: pd.DataFrame,
    report_path: Optional[Path | str] = None,
) -> ValidationReport:
    """
    Validate raw sales DataFrame without silently deleting unusual observations.
    """
    errors: List[str] = []
    warnings: List[str] = []

    if df.empty:
        report = ValidationReport(
            passed=False,
            row_count=0,
            num_items=0,
            date_min=None,
            date_max=None,
            errors=["Dataset is empty (0 rows)."],
        )
        if report_path:
            save_json(report.to_dict(), report_path)
        return report

    missing_cols = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing_cols:
        errors.append(f"Missing required columns: {missing_cols}")

    missing_vals = {col: int(df[col].isna().sum()) for col in df.columns if int(df[col].isna().sum()) > 0}
    if missing_vals:
        warnings.append(f"Detected missing values: {missing_vals}")

    exact_dups = int(df.duplicated().sum())
    if exact_dups > 0:
        warnings.append(f"Detected {exact_dups} exact duplicate rows.")

    same_day_dups = 0
    if {"sale_date", "food_item_id"}.issubset(df.columns):
        same_day_dups = int(df.duplicated(subset=["sale_date", "food_item_id"]).sum())
        if same_day_dups > 0:
            warnings.append(
                f"Detected {same_day_dups} multiple-transaction rows sharing (sale_date, food_item_id); "
                "preprocessing will aggregate daily totals per item."
            )

    # Date validation
    invalid_dates = 0
    date_min = None
    date_max = None
    parsed_dates = pd.Series(dtype="datetime64[ns]")
    if "sale_date" in df.columns:
        parsed_dates = pd.to_datetime(df["sale_date"], errors="coerce")
        invalid_dates = int(parsed_dates.isna().sum())
        if invalid_dates > 0:
            errors.append(f"Found {invalid_dates} rows with unparseable sale_date values.")
        valid_dates = parsed_dates.dropna()
        if not valid_dates.empty:
            date_min = valid_dates.min().date().isoformat()
            date_max = valid_dates.max().date().isoformat()

    # Quantity & pricing validation
    neg_qty = 0
    zero_qty = 0
    if "quantity_sold" in df.columns:
        qty = pd.to_numeric(df["quantity_sold"], errors="coerce")
        nan_qty = int(qty.isna().sum())
        if nan_qty > 0:
            errors.append(f"Found {nan_qty} non-numeric quantity_sold values.")
        neg_qty = int((qty < 0).sum())
        zero_qty = int((qty == 0).sum())
        if neg_qty > 0:
            errors.append(f"Found {neg_qty} impossible negative quantity_sold values.")
        if zero_qty > 0:
            warnings.append(f"Found {zero_qty} zero-quantity rows (preserved if legitimate closed/zero-sales days).")

    bad_price = 0
    if "unit_price" in df.columns:
        price = pd.to_numeric(df["unit_price"], errors="coerce")
        bad_price = int((price <= 0).sum() + price.isna().sum())
        if bad_price > 0:
            errors.append(f"Found {bad_price} rows with non-positive or invalid unit_price.")

    mismatch_total = 0
    if {"quantity_sold", "unit_price", "total_amount"}.issubset(df.columns):
        qty = pd.to_numeric(df["quantity_sold"], errors="coerce")
        price = pd.to_numeric(df["unit_price"], errors="coerce")
        total = pd.to_numeric(df["total_amount"], errors="coerce")
        diff = (qty * price - total).abs()
        mismatch_total = int((diff > 0.05).sum())
        if mismatch_total > 0:
            warnings.append(f"Found {mismatch_total} rows where total_amount != quantity_sold * unit_price.")

    # Food-item identity check: 1:1 mapping between food_item_id and food_item_name
    identity_conflicts: List[Dict[str, Any]] = []
    num_items = 0
    if {"food_item_id", "food_item_name"}.issubset(df.columns):
        num_items = int(df["food_item_id"].nunique())
        name_counts = df.groupby("food_item_id")["food_item_name"].nunique()
        for item_id, cnt in name_counts.items():
            if cnt > 1:
                names = df.loc[df["food_item_id"] == item_id, "food_item_name"].unique().tolist()
                identity_conflicts.append({"food_item_id": int(item_id), "names": names})
                errors.append(f"Food item ID {item_id} maps to multiple names: {names}")

    # Missing dates per item & demand spikes (aggregated daily)
    missing_dates_map: Dict[str, int] = {}
    spikes: List[Dict[str, Any]] = []
    if not parsed_dates.isna().all() and {"food_item_id", "quantity_sold"}.issubset(df.columns):
        work = df.copy()
        work["_dt"] = parsed_dates
        work = work.dropna(subset=["_dt"])
        work["_qty"] = pd.to_numeric(work["quantity_sold"], errors="coerce").fillna(0)
        full_dates = pd.date_range(work["_dt"].min(), work["_dt"].max(), freq="D")

        daily = work.groupby(["food_item_id", "_dt"], as_index=False)["_qty"].sum()
        for item_id, grp in daily.groupby("food_item_id"):
            item_key = str(item_id)
            present = set(grp["_dt"])
            missing_cnt = int(len(full_dates) - len(present))
            if missing_cnt > 0:
                missing_dates_map[item_key] = missing_cnt

            non_zero = grp.loc[grp["_qty"] > 0, "_qty"]
            if len(non_zero) >= 10:
                q1, q3 = float(non_zero.quantile(0.25)), float(non_zero.quantile(0.75))
                iqr = q3 - q1
                upper_fence = q3 + 1.5 * iqr if iqr > 0 else float(non_zero.mean() + 3 * non_zero.std())
                outliers = grp[grp["_qty"] > upper_fence]
                for _, row in outliers.iterrows():
                    spikes.append(
                        {
                            "food_item_id": int(item_id),
                            "sale_date": row["_dt"].date().isoformat(),
                            "quantity_sold": float(row["_qty"]),
                            "upper_fence": round(upper_fence, 2),
                        }
                    )

        if missing_dates_map:
            warnings.append(
                f"Missing calendar dates detected for items {missing_dates_map}; "
                "preprocessing will explicitly construct continuous daily series."
            )
        if spikes:
            warnings.append(
                f"Detected {len(spikes)} unusual high-demand spike observations (preserved in dataset)."
            )

    passed = len(errors) == 0
    report = ValidationReport(
        passed=passed,
        row_count=int(len(df)),
        num_items=num_items,
        date_min=date_min,
        date_max=date_max,
        missing_columns=missing_cols,
        missing_values=missing_vals,
        exact_duplicate_rows=exact_dups,
        same_day_item_duplicates=same_day_dups,
        invalid_date_rows=invalid_dates,
        negative_quantity_rows=neg_qty,
        zero_quantity_rows=zero_qty,
        non_positive_price_rows=bad_price,
        total_amount_mismatch_rows=mismatch_total,
        identity_conflicts=identity_conflicts,
        missing_dates_per_item=missing_dates_map,
        demand_spikes=spikes,
        warnings=warnings,
        errors=errors,
    )

    if report_path:
        save_json(report.to_dict(), report_path)

    return report
