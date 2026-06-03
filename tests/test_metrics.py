"""Tests for summary metrics and KPI helpers."""

from src import metrics

EXPECTED_COLUMNS = {
    "pitch_id", "pitch_type", "release_speed", "estimated_flight_time",
    "trajectory_length", "horizontal_movement", "vertical_movement",
    "movement_intensity", "release_height", "plate_x", "plate_z",
}


def test_summary_has_expected_columns(summary):
    assert set(summary.columns) == EXPECTED_COLUMNS


def test_summary_row_per_pitch(sample_df, summary):
    assert len(summary) == len(sample_df)


def test_movement_intensity_non_negative(summary):
    assert (summary["movement_intensity"] >= 0).all()


def test_flight_time_positive(summary):
    assert (summary["estimated_flight_time"] > 0).all()


def test_kpis_shape(summary):
    k = metrics.kpis(summary)
    assert set(k) == {
        "total_pitches", "avg_release_speed",
        "max_movement_intensity", "most_common_pitch_type",
    }
    assert k["total_pitches"] == len(summary)
