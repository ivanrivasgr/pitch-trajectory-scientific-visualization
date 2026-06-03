"""Tests for the kinematic trajectory model."""

import numpy as np

from src import config, trajectory_model


def test_flight_time_is_reasonable():
    # ~54 ft to plate at fastball speed lands around 0.4 s.
    tf = trajectory_model.flight_time(release_pos_y=54.0, vy0=-137.0, ay=28.0)
    assert 0.3 < tf < 0.6


def test_trajectory_has_expected_shape(sample_df):
    row = sample_df.iloc[0]
    t, x, y, z = trajectory_model.trajectory_positions(row, n_steps=config.N_TIME_STEPS)
    assert len(t) == len(x) == len(y) == len(z) == config.N_TIME_STEPS


def test_trajectory_ends_near_plate(sample_df):
    row = sample_df.iloc[0]
    _, _, y, _ = trajectory_model.trajectory_positions(row)
    assert np.isclose(y[-1], config.Y_PLATE, atol=1e-6)


def test_build_points_row_count(sample_df, points):
    assert len(points) == len(sample_df) * config.N_TIME_STEPS


def test_no_nan_coordinates(points):
    assert np.isfinite(points[["x", "y", "z"]].to_numpy()).all()


def test_trajectory_length_positive(points):
    g = points[points["pitch_id"] == points["pitch_id"].iloc[0]]
    length = trajectory_model.trajectory_length(
        g["x"].to_numpy(), g["y"].to_numpy(), g["z"].to_numpy()
    )
    # Path should be at least the straight release-to-plate distance (~50 ft).
    assert length > 45
