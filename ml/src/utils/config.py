"""Configuration loader for the CanteenAI ML pipeline."""

from pathlib import Path
from typing import Any, Dict
import yaml

ML_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG_PATH = ML_ROOT / "config.yaml"


def load_config(config_path: Path | str | None = None) -> Dict[str, Any]:
    """Load YAML pipeline configuration and resolve relative paths against ml/ root."""
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH
    with path.open("r", encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    return cfg


def resolve_ml_path(relative_or_abs: str | Path) -> Path:
    """Resolve a path relative to the ml/ root directory."""
    p = Path(relative_or_abs)
    return p if p.is_absolute() else (ML_ROOT / p).resolve()
