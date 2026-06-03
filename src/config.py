"""Central configuration: paths, required columns, and physical constants.

One place to retarget the pipeline at a real pitch-tracking export or change
output locations without touching the rest of the code.
"""

from __future__ import annotations

from pathlib import Path

# --- Paths -----------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
SAMPLE_DATA = DATA_DIR / "sample" / "sample_pitches.csv"

OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TABLES_DIR = OUTPUTS_DIR / "tables"
PREVIEWS_DIR = OUTPUTS_DIR / "previews"
PARAVIEW_DIR = OUTPUTS_DIR / "paraview"
BY_TYPE_DIR = PARAVIEW_DIR / "by_pitch_type"

SUMMARY_CSV = TABLES_DIR / "pitch_summary.csv"
TRAJECTORY_CSV = TABLES_DIR / "trajectory_points.csv"
PREVIEW_PNG = PREVIEWS_DIR / "trajectory_preview.png"
VTP_PATH = PARAVIEW_DIR / "pitch_trajectories.vtp"
PVD_PATH = PARAVIEW_DIR / "pitch_trajectories.pvd"

# --- Physical constants / model parameters ---------------------------------
GRAVITY = -32.174        # ft/s^2
Y_PLATE = 17.0 / 12.0    # front edge of home plate, feet from the tip
MPH_PER_FTS = 1.0 / 1.467
N_TIME_STEPS = 40        # points sampled along each trajectory

# --- Schema ----------------------------------------------------------------
REQUIRED_COLUMNS = [
    "pitch_id", "pitcher_id", "pitch_type", "release_speed",
    "release_pos_x", "release_pos_y", "release_pos_z",
    "plate_x", "plate_z", "pfx_x", "pfx_z",
    "vx0", "vy0", "vz0", "ax", "ay", "az",
]
NUMERIC_COLUMNS = [
    c for c in REQUIRED_COLUMNS
    if c not in ("pitch_id", "pitcher_id", "pitch_type")
]

PITCH_TYPE_LABELS = {
    "FF": "Four-Seam Fastball",
    "SI": "Sinker",
    "SL": "Slider",
    "CU": "Curveball",
    "CH": "Changeup",
}
# Stable integer codes so ParaView can color/threshold by pitch type.
PITCH_TYPE_CODES = {"FF": 0, "SI": 1, "SL": 2, "CU": 3, "CH": 4}

# Strike zone reference (feet). Width is the 17-inch plate; height is a typical
# zone, not batter-specific.
STRIKE_ZONE = {
    "x_half_width": 17.0 / 24.0,
    "z_bottom": 1.5,
    "z_top": 3.5,
}
