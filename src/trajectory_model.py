"""Turn pitch kinematics into 3D spatial-temporal trajectories.

Each pitch is integrated with a simplified constant-acceleration model:

    position(t) = release_position + velocity * t + 0.5 * acceleration * t^2

evaluated from release (t=0) to the moment the ball reaches the front of home
plate. Axes follow the tracking convention: x is horizontal, y runs from the
release point toward the plate, z is height. See docs/methodology.md.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def flight_time(release_pos_y: float, vy0: float, ay: float) -> float:
    """Time for the ball to travel from release to the front of the plate.

    Solves y(t) = Y_PLATE for the smallest positive root. Falls back to a
    linear estimate if the path has no acceleration in y.
    """
    a = 0.5 * ay
    b = vy0
    c = release_pos_y - config.Y_PLATE

    if a == 0:
        if b == 0:
            raise ValueError("Pitch has no motion toward the plate (vy0=0, ay=0).")
        return -c / b

    disc = b * b - 4 * a * c
    if disc < 0:
        raise ValueError("Trajectory never reaches the plate (negative discriminant).")
    sqrt_disc = np.sqrt(disc)
    roots = [(-b - sqrt_disc) / (2 * a), (-b + sqrt_disc) / (2 * a)]
    positive = [t for t in roots if t > 0]
    if not positive:
        raise ValueError("No positive flight time found for pitch.")
    return float(min(positive))


def trajectory_positions(row: pd.Series, n_steps: int = config.N_TIME_STEPS):
    """Return time, x, y, z arrays for a single pitch."""
    tf = flight_time(row["release_pos_y"], row["vy0"], row["ay"])
    t = np.linspace(0.0, tf, n_steps)
    x = row["release_pos_x"] + row["vx0"] * t + 0.5 * row["ax"] * t**2
    y = row["release_pos_y"] + row["vy0"] * t + 0.5 * row["ay"] * t**2
    z = row["release_pos_z"] + row["vz0"] * t + 0.5 * row["az"] * t**2
    return t, x, y, z


def trajectory_length(x: np.ndarray, y: np.ndarray, z: np.ndarray) -> float:
    """Total path length as the sum of straight segments between samples."""
    pts = np.column_stack([x, y, z])
    seg = np.diff(pts, axis=0)
    return float(np.sqrt((seg**2).sum(axis=1)).sum())


def build_trajectory_points(
    df: pd.DataFrame, n_steps: int = config.N_TIME_STEPS
) -> pd.DataFrame:
    """Build a long table with one row per pitch per time step."""
    frames = []
    for _, row in df.iterrows():
        t, x, y, z = trajectory_positions(row, n_steps)
        frames.append(
            pd.DataFrame(
                {
                    "pitch_id": row["pitch_id"],
                    "pitch_type": row["pitch_type"],
                    "step": np.arange(n_steps),
                    "t": t,
                    "x": x,
                    "y": y,
                    "z": z,
                }
            )
        )
    points = pd.concat(frames, ignore_index=True)
    if not np.isfinite(points[["x", "y", "z"]].to_numpy()).all():
        raise ValueError("Generated trajectory contains non-finite coordinates.")
    return points
