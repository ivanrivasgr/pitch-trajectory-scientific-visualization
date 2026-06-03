"""Tests for schema and numeric validation in load_data."""

import pytest

from src import config, load_data


def test_sample_loads(sample_df):
    assert len(sample_df) > 0
    for col in config.REQUIRED_COLUMNS:
        assert col in sample_df.columns


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_data.load_pitches(tmp_path / "nope.csv")


def test_missing_columns_raise(sample_df):
    df = sample_df.drop(columns=["vx0", "ay"])
    with pytest.raises(ValueError):
        load_data.validate_columns(df)


def test_missing_values_raise(sample_df):
    df = sample_df.copy()
    df.loc[0, "vy0"] = None
    with pytest.raises(ValueError):
        load_data.validate_numeric(df)


def test_non_finite_values_raise(sample_df):
    df = sample_df.copy()
    df.loc[0, "az"] = float("inf")
    with pytest.raises(ValueError):
        load_data.validate_numeric(df)


def test_load_from_written_csv(tmp_path, sample_df):
    p = tmp_path / "pitches.csv"
    sample_df.to_csv(p, index=False)
    loaded = load_data.load_pitches(p)
    assert len(loaded) == len(sample_df)
