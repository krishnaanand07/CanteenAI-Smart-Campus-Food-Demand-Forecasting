"""
Exploratory Data Analysis (EDA) generator for CanteenAI.

Produces quantitative summaries and Matplotlib/Seaborn charts in ml/reports/.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from ml.src.data.load_data import load_sales_data
from ml.src.data.validate_data import validate_sales_dataframe
from ml.src.preprocessing.clean_data import clean_and_aggregate_sales
from ml.src.utils.config import load_config, resolve_ml_path
from ml.src.utils.io import ensure_dir, save_json

sns.set_theme(style="whitegrid", palette="deep")


def run_eda(
    clean_df: Optional[pd.DataFrame] = None,
    reports_dir: Optional[Path | str] = None,
    is_synthetic: Optional[bool] = None,
) -> Dict[str, Any]:
    """Run full EDA on cleaned daily demand data and save charts + summary JSON."""
    cfg = load_config()
    out_dir = Path(reports_dir) if reports_dir else resolve_ml_path(cfg["paths"]["reports_dir"])
    ensure_dir(out_dir)

    if clean_df is None:
        loaded = load_sales_data()
        is_synthetic = loaded.is_synthetic
        validate_sales_dataframe(loaded.df, report_path=out_dir / "validation_report.json")
        clean_df, _ = clean_and_aggregate_sales(
            loaded.df,
            processed_output_path=resolve_ml_path(cfg["paths"]["processed_csv"]),
            summary_output_path=out_dir / "cleaning_summary.json",
        )
    else:
        is_synthetic = bool(clean_df["is_synthetic"].all()) if is_synthetic is None and "is_synthetic" in clean_df.columns else bool(is_synthetic)

    df = clean_df.copy()
    df["sale_date"] = pd.to_datetime(df["sale_date"])
    df["day_name"] = df["sale_date"].dt.day_name()
    df["day_of_week"] = df["sale_date"].dt.dayofweek
    df["month_label"] = df["sale_date"].dt.to_period("M").astype(str)
    df["day_type"] = df["day_of_week"].map(
        lambda d: "Sunday (Closed)" if d == 6 else ("Saturday" if d == 5 else "Weekday (Mon-Fri)")
    )

    data_tag = "[SYNTHETIC PIPELINE DATA]" if is_synthetic else "[OPERATIONAL DATA]"

    # 1. Daily total demand trend
    daily_total = df.groupby("sale_date", as_index=False)["quantity_sold"].sum()
    fig, ax = plt.subplots(figsize=(12, 4.5))
    ax.plot(daily_total["sale_date"], daily_total["quantity_sold"], color="#16865A", linewidth=1.6, label="Total Daily Servings")
    ax.plot(
        daily_total["sale_date"],
        daily_total["quantity_sold"].rolling(7, min_periods=1).mean(),
        color="#0F172A",
        linestyle="--",
        linewidth=1.5,
        label="7-Day Moving Average",
    )
    ax.set_title(f"Daily Total Canteen Demand {data_tag}")
    ax.set_xlabel("Date")
    ax.set_ylabel("Total Servings Sold")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "eda_daily_demand.png", dpi=150)
    plt.close(fig)

    # 2. Weekday vs Weekend / Day-of-Week pattern
    dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    dow_stats = df.groupby(["sale_date", "day_name"], as_index=False)["quantity_sold"].sum()
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    sns.barplot(data=dow_stats, x="day_name", y="quantity_sold", order=dow_order, ax=ax, errorbar="sd", color="#16865A")
    ax.set_title(f"Average Total Daily Demand by Day of Week {data_tag}")
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Total Servings Sold")
    fig.tight_layout()
    fig.savefig(out_dir / "eda_weekday_vs_weekend.png", dpi=150)
    plt.close(fig)

    # 3. Food-item popularity & variability
    item_stats = (
        df.groupby(["food_item_id", "food_item_name", "category"], as_index=False)
        .agg(
            mean_daily=("quantity_sold", "mean"),
            std_daily=("quantity_sold", "std"),
            non_zero_mean=("quantity_sold", lambda s: float(s[s > 0].mean()) if (s > 0).any() else 0.0),
            total_sold=("quantity_sold", "sum"),
            zero_days=("quantity_sold", lambda s: int((s == 0).sum())),
            missing_filled_days=("is_missing_date_filled", "sum") if "is_missing_date_filled" in df.columns else ("quantity_sold", lambda s: 0),
        )
        .sort_values("total_sold", ascending=False)
    )
    item_stats["cv"] = (item_stats["std_daily"] / item_stats["mean_daily"].replace(0, pd.NA)).fillna(0.0)

    fig, ax = plt.subplots(figsize=(10.5, 5))
    sns.barplot(data=item_stats, y="food_item_name", x="non_zero_mean", hue="category", dodge=False, ax=ax)
    ax.set_title(f"Average Active-Day Demand by Food Item {data_tag}")
    ax.set_xlabel("Mean Servings (Active Operating Days)")
    ax.set_ylabel("Food Item")
    fig.tight_layout()
    fig.savefig(out_dir / "eda_item_popularity_variability.png", dpi=150)
    plt.close(fig)

    # 4. Monthly demand patterns
    monthly_total = df.groupby("month_label", as_index=False)["quantity_sold"].sum()
    fig, ax = plt.subplots(figsize=(9, 4.2))
    sns.barplot(data=monthly_total, x="month_label", y="quantity_sold", color="#2563EB", ax=ax)
    ax.set_title(f"Monthly Total Servings Sold {data_tag}")
    ax.set_xlabel("Month")
    ax.set_ylabel("Total Servings")
    fig.tight_layout()
    fig.savefig(out_dir / "eda_monthly_trends.png", dpi=150)
    plt.close(fig)

    # 5. Outlier / variability boxplot on active days (quantity_sold > 0)
    active_df = df[df["quantity_sold"] > 0]
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.boxplot(data=active_df, x="food_item_name", y="quantity_sold", ax=ax, color="#10B981")
    ax.set_title(f"Active-Day Demand Distribution & Outliers by Item {data_tag}")
    ax.set_xlabel("Food Item")
    ax.set_ylabel("Daily Servings Sold")
    ax.tick_params(axis="x", rotation=25)
    fig.tight_layout()
    fig.savefig(out_dir / "eda_outliers_boxplot.png", dpi=150)
    plt.close(fig)

    day_type_summary = (
        df.groupby(["sale_date", "day_type"], as_index=False)["quantity_sold"]
        .sum()
        .groupby("day_type")["quantity_sold"]
        .agg(["count", "mean", "std", "min", "max"])
        .round(2)
        .to_dict(orient="index")
    )

    summary = {
        "is_synthetic": is_synthetic,
        "date_min": df["sale_date"].min().date().isoformat(),
        "date_max": df["sale_date"].max().date().isoformat(),
        "calendar_days": int(df["sale_date"].nunique()),
        "total_item_day_rows": int(len(df)),
        "total_zero_demand_rows": int((df["quantity_sold"] == 0).sum()),
        "daily_total_mean": round(float(daily_total["quantity_sold"].mean()), 2),
        "daily_total_std": round(float(daily_total["quantity_sold"].std()), 2),
        "day_type_summary": day_type_summary,
        "monthly_totals": {str(r["month_label"]): int(r["quantity_sold"]) for _, r in monthly_total.iterrows()},
        "item_statistics": item_stats.round(2).to_dict(orient="records"),
        "charts_generated": [
            "eda_daily_demand.png",
            "eda_weekday_vs_weekend.png",
            "eda_item_popularity_variability.png",
            "eda_monthly_trends.png",
            "eda_outliers_boxplot.png",
        ],
    }
    save_json(summary, out_dir / "eda_summary.json")
    return summary


if __name__ == "__main__":
    result = run_eda()
    print("EDA completed. Charts:", result["charts_generated"])
