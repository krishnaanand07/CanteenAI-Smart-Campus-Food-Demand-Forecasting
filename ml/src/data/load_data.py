"""
Data loading utilities for CanteenAI ML pipeline.

Prioritizes verified operational records from the backend SQLite database when
sufficient history exists, and otherwise loads the clearly labeled synthetic
dataset for reproducible pipeline testing.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import pandas as pd

from ml.src.data.generate_synthetic_data import generate_synthetic_dataset
from ml.src.utils.config import load_config, resolve_ml_path


@dataclass
class LoadedDataset:
    df: pd.DataFrame
    data_source: str
    is_synthetic: bool
    source_path: str
    notes: str


def load_from_sqlite(db_path: Path | str) -> pd.DataFrame:
    """Load sales records joined with food item metadata from SQLite."""
    db_file = Path(db_path)
    if not db_file.exists():
        return pd.DataFrame()

    conn = sqlite3.connect(str(db_file))
    try:
        query = """
            SELECT
                s.sale_date AS sale_date,
                s.food_item_id AS food_item_id,
                f.name AS food_item_name,
                f.category AS category,
                s.quantity_sold AS quantity_sold,
                s.unit_price AS unit_price,
                s.total_amount AS total_amount
            FROM sales_records s
            INNER JOIN food_items f ON s.food_item_id = f.id
            ORDER BY s.sale_date ASC, s.food_item_id ASC
        """
        df = pd.read_sql_query(query, conn)
        if not df.empty:
            df["is_synthetic"] = False
        return df
    finally:
        conn.close()


def load_sales_data(
    csv_path: Optional[Path | str] = None,
    prefer_db: bool = True,
    auto_generate_synthetic: bool = True,
) -> LoadedDataset:
    """
    Load historical sales data from an explicit CSV, backend database, or synthetic fallback.

    Never presents synthetic data as real operational sales.
    """
    cfg = load_config()

    if csv_path is not None:
        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"Requested sales CSV does not exist: {path}")
        df = pd.read_csv(path)
        is_syn = bool(df["is_synthetic"].all()) if "is_synthetic" in df.columns and len(df) > 0 else ("synthetic" in path.name.lower())
        return LoadedDataset(
            df=df,
            data_source="explicit_csv",
            is_synthetic=is_syn,
            source_path=str(path.resolve()),
            notes="Loaded from explicitly provided CSV path.",
        )

    if prefer_db:
        db_path = resolve_ml_path(cfg["paths"]["backend_db"])
        db_df = load_from_sqlite(db_path)
        min_days = int(cfg["data"].get("min_real_days_required", 45))
        if not db_df.empty and db_df["sale_date"].nunique() >= min_days:
            return LoadedDataset(
                df=db_df,
                data_source="backend_sqlite",
                is_synthetic=False,
                source_path=str(db_path),
                notes=f"Loaded {len(db_df)} real operational records across {db_df['sale_date'].nunique()} days.",
            )

    syn_path = resolve_ml_path(cfg["paths"]["synthetic_csv"])
    if not syn_path.exists():
        if not auto_generate_synthetic:
            raise FileNotFoundError(f"No sufficient DB records and synthetic CSV missing at {syn_path}")
        df = generate_synthetic_dataset(output_path=syn_path)
    else:
        df = pd.read_csv(syn_path)

    return LoadedDataset(
        df=df,
        data_source="synthetic_sample_csv",
        is_synthetic=True,
        source_path=str(syn_path),
        notes=(
            "Backend database contains 0 sales records. Loaded clearly labeled SYNTHETIC "
            "campus sales dataset for pipeline testing only."
        ),
    )
