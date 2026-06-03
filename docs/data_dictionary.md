# Data dictionary

## Input: `data/sample/sample_pitches.csv`

Synthetic, physically consistent demo data. Columns mirror Statcast-style
tracking exports. Not official data.

| Column          | Type   | Unit    | Description |
|-----------------|--------|---------|-------------|
| `pitch_id`      | string | -       | Unique pitch identifier. |
| `pitcher_id`    | string | -       | Synthetic pitcher identifier. |
| `pitch_type`    | string | -       | One of FF, SI, SL, CU, CH. |
| `release_speed` | float  | mph     | Speed out of hand (magnitude of release velocity). |
| `release_pos_x` | float  | ft      | Horizontal release position (catcher's view). |
| `release_pos_y` | float  | ft      | Release distance from the plate (~54 ft). |
| `release_pos_z` | float  | ft      | Release height. |
| `plate_x`       | float  | ft      | Horizontal location at the front of the plate. |
| `plate_z`       | float  | ft      | Height at the front of the plate. |
| `pfx_x`         | float  | ft      | Horizontal break (deviation from a straight path). |
| `pfx_z`         | float  | ft      | Induced vertical break (gravity removed). |
| `vx0`           | float  | ft/s    | Initial velocity, x. |
| `vy0`           | float  | ft/s    | Initial velocity, y (negative, toward plate). |
| `vz0`           | float  | ft/s    | Initial velocity, z. |
| `ax`            | float  | ft/s^2  | Acceleration, x. |
| `ay`            | float  | ft/s^2  | Acceleration, y. |
| `az`            | float  | ft/s^2  | Acceleration, z (includes gravity). |

Pitch type codes used in the ParaView export: FF=0, SI=1, SL=2, CU=3, CH=4.

## Output: `outputs/tables/trajectory_points.csv`

One row per pitch per time step (40 steps per pitch by default).

| Column       | Type   | Unit | Description |
|--------------|--------|------|-------------|
| `pitch_id`   | string | -    | Pitch identifier. |
| `pitch_type` | string | -    | Pitch type code. |
| `step`       | int    | -    | Time-step index, 0 to N-1. |
| `t`          | float  | s    | Time since release. |
| `x`          | float  | ft   | Horizontal position. |
| `y`          | float  | ft   | Distance from plate. |
| `z`          | float  | ft   | Height. |

## Output: `outputs/tables/pitch_summary.csv`

One row per pitch.

| Column                  | Type   | Unit   | Description |
|-------------------------|--------|--------|-------------|
| `pitch_id`              | string | -      | Pitch identifier. |
| `pitch_type`            | string | -      | Pitch type code. |
| `release_speed`         | float  | mph    | Speed out of hand. |
| `estimated_flight_time` | float  | s      | Modeled release-to-plate time. |
| `trajectory_length`     | float  | ft     | Path length along the sampled curve. |
| `horizontal_movement`   | float  | in     | `pfx_x * 12`. |
| `vertical_movement`     | float  | in     | `pfx_z * 12`. |
| `movement_intensity`    | float  | in     | Magnitude of total break. |
| `release_height`        | float  | ft     | `release_pos_z`. |
| `plate_x`               | float  | ft     | Plate-crossing horizontal location. |
| `plate_z`               | float  | ft     | Plate-crossing height. |

## Output: `outputs/paraview/pitch_trajectories.vtp`

VTK PolyData. One polyline per pitch with per-point scalar fields:
`pitch_type_code`, `release_speed`, `movement_intensity`, `horizontal_movement`,
`vertical_movement`, `estimated_flight_time`, `trajectory_length`.

`by_pitch_type/<TYPE>.vtp` holds the same structure split per pitch type, and
`pitch_trajectories.pvd` is a small collection wrapper.

## Note on synthetic data

The sample is generated from realistic per-pitch-type velocity and acceleration
ranges, then integrated so plate location and movement are internally
consistent with the kinematics. It is for demonstration only. The pipeline
reads the columns above, so a real tracking export with the same schema runs
unchanged.
