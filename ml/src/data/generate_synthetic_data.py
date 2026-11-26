"""
Synthetic Campus Canteen Sales Generator (Pipeline Testing Only).

IMPORTANT: This module generates clearly labeled SYNTHETIC data matching the
8 catalog items seeded in backend/canteen_ai.db. It must NEVER be presented
as real operational canteen sales.
"""

from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path
from typing import Dict, List, Optional
import numpy as np
import pandas as pd

from ml.src.utils.config import load_config, resolve_ml_path
from ml.src.utils.io import ensure_dir, save_json

# Matches backend/scripts/seed_data.py catalog exactly
CATALOG_ITEMS: List[Dict] = [
    {"food_item_id": 1, "food_item_name": "Veg Thali", "category": "lunch", "unit_price": 60.0, "base_demand": 310, "std": 22},
    {"food_item_id": 2, "food_item_name": "Masala Dosa", "category": "breakfast", "unit_price": 45.0, "base_demand": 235, "std": 18},
    {"food_item_id": 3, "food_item_name": "Veg Biryani", "category": "lunch", "unit_price": 80.0, "base_demand": 205, "std": 20},
    {"food_item_id": 4, "food_item_name": "Paneer Kathi Roll", "category": "snacks", "unit_price": 60.0, "base_demand": 175, "std": 16},
    {"food_item_id": 5, "food_item_name": "Samosa (2 pcs)", "category": "snacks", "unit_price": 20.0, "base_demand": 280, "std": 24},
    {"food_item_id": 6, "food_item_name": "Idli Vada Combo", "category": "breakfast", "unit_price": 45.0, "base_demand": 155, "std": 14},
    {"food_item_id": 7, "food_item_name": "South Indian Meal", "category": "lunch", "unit_price": 60.0, "base_demand": 140, "std": 13},
    {"food_item_id": 8, "food_item_name": "Filter Coffee / Tea", "category": "beverages", "unit_price": 15.0, "base_demand": 395, "std": 28},
]

# Day-of-week demand multipliers (Mon=0 .. Sun=6)
DOW_MULTIPLIERS = {
    0: 1.04,  # Monday
    1: 1.07,  # Tuesday
    2: 1.02,  # Wednesday
    3: 0.98,  # Thursday
    4: 1.10,  # Friday
    5: 0.58,  # Saturday (half-day campus)
    6: 0.00,  # Sunday (canteen closed -> zero-sales days)
}

# Campus event spike dates (e.g., Orientation & Tech Fest)
EVENT_SPIKE_DATES = {
    date(2026, 8, 10): 1.28,
    date(2026, 9, 18): 1.35,
    date(2026, 10, 14): 1.32,
}


def generate_synthetic_dataset(
    output_path: Optional[Path | str] = None,
    start_date_str: Optional[str] = None,
    num_days: Optional[int] = None,
    seed: Optional[int] = None,
) -> pd.DataFrame:
    """
    Generate a reproducible synthetic daily sales dataset for pipeline testing.

    Design properties:
    - Preserves exact food_item_id, food_item_name, category, and unit_price from backend catalog.
    - Encodes realistic campus weekly cycles (Mon-Fri peak, Sat reduced, Sun closed).
    - Encodes summer break vs regular semester attendance (May-Jul ~0.72x, Aug-Nov ~1.0x).
    - Encodes documented campus holidays (zero sales) and 3 documented event spikes.
    - Omits closed Sunday rows for half of Sundays and writes explicit 0 for others/holidays
      so preprocessing handles both missing calendar dates and explicit zero-sales records.
    """
    cfg = load_config()
    rng_seed = seed if seed is not None else int(cfg["project"]["random_seed"])
    rng = np.random.default_rng(rng_seed)

    start_dt = date.fromisoformat(start_date_str or cfg["data"]["synthetic_start_date"])
    total_days = int(num_days or cfg["data"]["synthetic_num_days"])
    holidays = {date.fromisoformat(d) for d in cfg["data"].get("holidays", [])}

    rows: List[Dict] = []
    for day_offset in range(total_days):
        current_dt = start_dt + timedelta(days=day_offset)
        dow = current_dt.weekday()
        is_holiday = current_dt in holidays

        # Academic term multiplier: May-Jul summer term vs Aug-Nov regular semester
        term_mult = 0.72 if current_dt.month in (5, 6, 7) else 1.0
        # Slight gradual semester growth in Aug-Nov
        if current_dt.month >= 8:
            term_mult += 0.03 * (current_dt.month - 8)

        dow_mult = DOW_MULTIPLIERS[dow]
        event_mult = EVENT_SPIKE_DATES.get(current_dt, 1.0)

        for item in CATALOG_ITEMS:
            if is_holiday or dow == 6:
                # Documented closure: omit some Sunday rows to represent closed/no-POS days,
                # keep holiday rows with 0 quantity for explicit zero-demand testing.
                if dow == 6 and (day_offset % 2 == 0):
                    continue
                qty = 0
            else:
                # Item-specific affinity (e.g., Wed/Fri Biryani boost, Mon/Tue coffee boost)
                item_boost = 1.0
                if item["food_item_id"] == 3 and dow in (2, 4):
                    item_boost = 1.15
                elif item["food_item_id"] == 8 and dow in (0, 1):
                    item_boost = 1.08
                elif item["food_item_id"] == 5 and dow == 4:
                    item_boost = 1.12

                # Smooth weekly seasonal wave + Gaussian noise
                seasonal = 1.0 + 0.04 * np.sin(2 * np.pi * day_offset / 30.0)
                mean_qty = item["base_demand"] * term_mult * dow_mult * event_mult * item_boost * seasonal
                noise = rng.normal(0.0, item["std"] * term_mult)
                qty = max(0, int(round(mean_qty + noise)))

            rows.append(
                {
                    "sale_date": current_dt.isoformat(),
                    "food_item_id": item["food_item_id"],
                    "food_item_name": item["food_item_name"],
                    "category": item["category"],
                    "quantity_sold": qty,
                    "unit_price": item["unit_price"],
                    "total_amount": round(qty * item["unit_price"], 2),
                    "is_synthetic": True,
                }
            )

    df = pd.DataFrame(rows)

    out_path = Path(output_path) if output_path else resolve_ml_path(cfg["paths"]["synthetic_csv"])
    ensure_dir(out_path.parent)
    df.to_csv(out_path, index=False)

    meta_path = out_path.with_suffix(".meta.json")
    save_json(
        {
            "is_synthetic": True,
            "notice": "SYNTHETIC DATASET FOR PIPELINE TESTING ONLY. NOT REAL CANTEEN SALES.",
            "seed": rng_seed,
            "start_date": start_dt.isoformat(),
            "end_date": (start_dt + timedelta(days=total_days - 1)).isoformat(),
            "num_calendar_days": total_days,
            "num_items": len(CATALOG_ITEMS),
            "row_count": len(df),
            "holidays": sorted(d.isoformat() for d in holidays),
            "event_spikes": {d.isoformat(): m for d, m in EVENT_SPIKE_DATES.items()},
        },
        meta_path,
    )
    return df


if __name__ == "__main__":
    generated = generate_synthetic_dataset()
    print(f"Generated synthetic dataset with {len(generated)} rows.")
