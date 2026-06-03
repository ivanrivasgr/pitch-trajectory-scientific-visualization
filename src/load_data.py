"""Load pitch data and validate it before any modeling happens."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from . import config


def load_pitches(path: str | Path | None = None) -> pd.DataFrame:
    """Read a pitch CSV and validate schema and numeric fields.

    Raises FileNotFoundError if the path is missing, and ValueError if
    required columns are absent or numeric fields contain missing/infinite
    values.
    """
    path = Path(path) if path is not None else config.SAMPLE_DATA
    if not path.exists():
        raise FileNotFoundError(f"Pitch data file not found: {path}")

    df = pd.read_csv(path)
    validate_columns(df)
    validate_numeric(df)
    return df


def validate_columns(df: pd.DataFrame) -> None:
    """Ensure every required column is present."""
    missing = [c for c in config.REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Input is missing required columns: {missing}. "
            f"Found: {list(df.columns)}"
        )


def validate_numeric(df: pd.DataFrame) -> None:
    """Ensure numeric fields parse and contain no NaN or infinite values."""
    for col in config.NUMERIC_COLUMNS:
        values = pd.to_numeric(df[col], errors="coerce")
        if values.isna().any():
            bad = df.loc[values.isna(), "pitch_id"].tolist()
            raise ValueError(f"Column '{col}' has missing/unparseable values: {bad}")
        if not np.isfinite(values).all():
            bad = df.loc[~np.isfinite(values), "pitch_id"].tolist()
            raise ValueError(f"Column '{col}' has non-finite values: {bad}")
