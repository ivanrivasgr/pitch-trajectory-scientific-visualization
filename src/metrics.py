"""Per-pitch summary metrics and app-level KPI helpers."""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config, trajectory_model


def build_summary(df: pd.DataFrame, points: pd.DataFrame) -> pd.DataFrame:
    """Build one summary row per pitch.

    Movement uses the tracking-style break fields (pfx_x, pfx_z, in feet),
    converted to inches. Flight time and trajectory length come from the
    integrated path.
    """
    lengths = (
        points.groupby("pitch_id")
        .apply(lambda g: trajectory_model.trajectory_length(
            g["x"].to_numpy(), g["y"].to_numpy(), g["z"].to_numpy()
        ), include_groups=False)
        .rename("trajectory_length")
    )

    summary = df[[
        "pitch_id", "pitch_type", "release_speed",
        "plate_x", "plate_z", "release_pos_z",
        "pfx_x", "pfx_z", "release_pos_y", "vy0", "ay",
    ]].copy()

    summary["estimated_flight_time"] = [
        trajectory_model.flight_time(r.release_pos_y, r.vy0, r.ay)
        for r in summary.itertuples()
    ]
    summary = summary.merge(lengths, on="pitch_id", how="left")

    # Break in inches.
    summary["horizontal_movement"] = summary["pfx_x"] * 12.0
    summary["vertical_movement"] = summary["pfx_z"] * 12.0
    summary["movement_intensity"] = np.sqrt(
        summary["horizontal_movement"] ** 2 + summary["vertical_movement"] ** 2
    )
    summary["release_height"] = summary["release_pos_z"]

    cols = [
        "pitch_id", "pitch_type", "release_speed",
        "estimated_flight_time", "trajectory_length",
        "horizontal_movement", "vertical_movement", "movement_intensity",
        "release_height", "plate_x", "plate_z",
    ]
    out = summary[cols].copy()
    numeric = out.select_dtypes("number").columns
    out[numeric] = out[numeric].round(3)
    return out


def kpis(summary: pd.DataFrame) -> dict:
    """Headline numbers used by the app's KPI cards."""
    most_common = summary["pitch_type"].mode().iloc[0]
    return {
        "total_pitches": int(len(summary)),
        "avg_release_speed": round(float(summary["release_speed"].mean()), 1),
        "max_movement_intensity": round(float(summary["movement_intensity"].max()), 1),
        "most_common_pitch_type": config.PITCH_TYPE_LABELS.get(most_common, most_common),
    }
