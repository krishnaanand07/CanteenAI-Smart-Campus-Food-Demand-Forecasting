"""
Reusable data preprocessing pipeline for CanteenAI.

Responsibilities:
- Parse and normalize dates to chronological order.
- Handle exact duplicates and missing values explicitly (with documented audit log).
- Aggregate POS/transaction rows to daily item-level demand.
- Reindex onto a continuous daily calendar per food item, preserving legitimate
  zero-demand days (e.g. Sundays, holidays) without dropping outliers/spikes.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

from ml.src.utils.io import ensure_dir, save_json


@dataclass
class CleaningSummary:
    raw_rows: int
    dropped_invalid_date_rows: int
    dropped_negative_qty_rows: int
    dropped_exact_duplicates: int
    aggregated_daily_rows: int
    filled_missing_calendar_rows: int
    final_rows: int
    num_items: int
    date_min: str
    date_max: str
    zero_demand_rows: int
    notes: List[str]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def clean_and_aggregate_sales(
    raw_df: pd.DataFrame,
    processed_output_path: Optional[Path | str] = None,
    summary_output_path: Optional[Path | str] = None,
) -> Tuple[pd.DataFrame, CleaningSummary]:
    """
    Clean raw sales records and construct a continuous daily item-level series.

    Does NOT fit any target-dependent encoders or scalers (zero leakage).
    Does NOT remove demand spikes or zero-demand days.
    """
    if raw_df.empty:
        raise ValueError("Cannot preprocess an empty DataFrame.")

    df = raw_df.copy()
    raw_rows = len(df)
    notes: List[str] = []

    # 1. Exact duplicate removal
    before_dup = len(df)
    df = df.drop_duplicates()
    dropped_exact_dups = before_dup - len(df)
    if dropped_exact_dups > 0:
        notes.append(f"Removed {dropped_exact_dups} exact duplicate rows.")

    # 2. Parse sale_date
    df["sale_date"] = pd.to_datetime(df["sale_date"], errors="coerce").dt.normalize()
    invalid_date_mask = df["sale_date"].isna()
    dropped_invalid_dates = int(invalid_date_mask.sum())
    if dropped_invalid_dates > 0:
        df = df.loc[~invalid_date_mask].copy()
        notes.append(f"Excluded {dropped_invalid_dates} rows with unparseable sale_date.")

    # 3. Validate numeric quantity and unit_price
    df["quantity_sold"] = pd.to_numeric(df["quantity_sold"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

    invalid_qty_mask = df["quantity_sold"].isna() | (df["quantity_sold"] < 0)
    dropped_neg_qty = int(invalid_qty_mask.sum())
    if dropped_neg_qty > 0:
        df = df.loc[~invalid_qty_mask].copy()
        notes.append(f"Excluded {dropped_neg_qty} rows with missing or negative quantity_sold.")

    # Fill missing total_amount deterministically from quantity * unit_price
    if "total_amount" not in df.columns:
        df["total_amount"] = df["quantity_sold"] * df["unit_price"]
    else:
        df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")
        missing_total = df["total_amount"].isna()
        if missing_total.any():
            df.loc[missing_total, "total_amount"] = (
                df.loc[missing_total, "quantity_sold"] * df.loc[missing_total, "unit_price"]
            )

    if "category" not in df.columns:
        df["category"] = "unknown"
    df["category"] = df["category"].fillna("unknown").astype(str).str.strip().str.lower()
    df["food_item_name"] = df["food_item_name"].astype(str).str.strip()
    df["food_item_id"] = df["food_item_id"].astype(int)

    is_synthetic = bool(df["is_synthetic"].all()) if "is_synthetic" in df.columns else False

    # 4. Aggregate by (food_item_id, sale_date)
    daily_df = (
        df.sort_values(["food_item_id", "sale_date"])
        .groupby(["food_item_id", "sale_date"], as_index=False)
        .agg(
            food_item_name=("food_item_name", "first"),
            category=("category", "first"),
            unit_price=("unit_price", "median"),
            quantity_sold=("quantity_sold", "sum"),
            total_amount=("total_amount", "sum"),
        )
    )
    aggregated_rows = len(daily_df)

    # 5. Construct continuous daily grid across [min_date, max_date] for every item
    min_dt = daily_df["sale_date"].min()
    max_dt = daily_df["sale_date"].max()
    full_dates = pd.date_range(min_dt, max_dt, freq="D")

    item_meta = (
        daily_df[["food_item_id", "food_item_name", "category", "unit_price"]]
        .drop_duplicates(subset=["food_item_id"])
        .sort_values("food_item_id")
    )

    reindexed_frames: List[pd.DataFrame] = []
    for _, meta in item_meta.iterrows():
        item_id = int(meta["food_item_id"])
        item_slice = daily_df[daily_df["food_item_id"] == item_id].set_index("sale_date")
        grid = item_slice.reindex(full_dates)
        was_missing = grid["quantity_sold"].isna()

        grid["food_item_id"] = item_id
        grid["food_item_name"] = meta["food_item_name"]
        grid["category"] = meta["category"]
        grid["unit_price"] = float(meta["unit_price"])
        grid["quantity_sold"] = grid["quantity_sold"].fillna(0).astype(float)
        grid["total_amount"] = grid["total_amount"].fillna(0.0).astype(float)
        grid["is_missing_date_filled"] = was_missing.astype(int)
        grid["is_synthetic"] = is_synthetic

        grid = grid.reset_index().rename(columns={"index": "sale_date"})
        reindexed_frames.append(grid)

    clean_df = pd.concat(reindexed_frames, ignore_index=True)
    clean_df = clean_df.sort_values(["sale_date", "food_item_id"]).reset_index(drop=True)

    filled_missing = int(clean_df["is_missing_date_filled"].sum())
    if filled_missing > 0:
        notes.append(
            f"Constructed continuous daily grid: filled {filled_missing} missing calendar "
            "item-date rows with 0 demand (preserving closure/zero-sales days)."
        )
    notes.append("Preserved all non-negative demand observations including event spikes (no outlier deletion).")

    summary = CleaningSummary(
        raw_rows=raw_rows,
        dropped_invalid_date_rows=dropped_invalid_dates,
        dropped_negative_qty_rows=dropped_neg_qty,
        dropped_exact_duplicates=dropped_exact_dups,
        aggregated_daily_rows=aggregated_rows,
        filled_missing_calendar_rows=filled_missing,
        final_rows=len(clean_df),
        num_items=int(clean_df["food_item_id"].nunique()),
        date_min=min_dt.date().isoformat(),
        date_max=max_dt.date().isoformat(),
        zero_demand_rows=int((clean_df["quantity_sold"] == 0).sum()),
        notes=notes,
    )

    if processed_output_path:
        out_p = Path(processed_output_path)
        ensure_dir(out_p.parent)
        out_df = clean_df.copy()
        out_df["sale_date"] = out_df["sale_date"].dt.strftime("%Y-%m-%d")
        out_df.to_csv(out_p, index=False)

    if summary_output_path:
        save_json(summary.to_dict(), summary_output_path)

    return clean_df, summary
