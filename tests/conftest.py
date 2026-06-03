"""Shared fixtures: load the sample once, derive points and summary."""

import pandas as pd
import pytest

from src import config, load_data, metrics, trajectory_model


@pytest.fixture(scope="session")
def sample_df() -> pd.DataFrame:
    return load_data.load_pitches(config.SAMPLE_DATA)


@pytest.fixture(scope="session")
def points(sample_df) -> pd.DataFrame:
    return trajectory_model.build_trajectory_points(sample_df)


@pytest.fixture(scope="session")
def summary(sample_df, points) -> pd.DataFrame:
    return metrics.build_summary(sample_df, points)
