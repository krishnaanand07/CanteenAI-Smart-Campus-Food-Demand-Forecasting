"""Safe JSON and artifact serialization utilities."""

import json
from pathlib import Path
from typing import Any, Dict
import joblib


def ensure_dir(path: Path | str) -> Path:
    """Create directory if it does not exist and return Path."""
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def save_json(data: Dict[str, Any], path: Path | str) -> Path:
    """Write dictionary to JSON with deterministic formatting."""
    p = Path(path)
    ensure_dir(p.parent)
    with p.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, default=str)
    return p


def load_json(path: Path | str) -> Dict[str, Any]:
    """Load a JSON file safely."""
    p = Path(path)
    with p.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def save_joblib(obj: Any, path: Path | str) -> Path:
    """Serialize a Python/sklearn object via joblib."""
    p = Path(path)
    ensure_dir(p.parent)
    joblib.dump(obj, p)
    return p


def load_joblib(path: Path | str) -> Any:
    """Load a joblib artifact only from an expected trusted local path."""
    p = Path(path).resolve()
    if not p.exists() or not p.is_file():
        raise FileNotFoundError(f"Model artifact not found: {p}")
    return joblib.load(p)
