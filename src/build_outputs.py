"""Pipeline entry point.

Run from the repo root:

    python -m src.build_outputs                 # uses the bundled sample data
    python -m src.build_outputs --input my.csv  # any Statcast-style export

Generates the trajectory tables, a static preview, and ParaView-ready .vtp
files, then prints where everything landed.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from . import (
    config,
    load_data,
    metrics,
    trajectory_model,
    visualization_preview,
    vtk_export,
)


def run(input_path: str | Path | None = None) -> dict:
    """Execute the full pipeline and return paths + summary frame."""
    df = load_data.load_pitches(input_path)

    points = trajectory_model.build_trajectory_points(df)
    summary = metrics.build_summary(df, points)

    for d in (config.TABLES_DIR, config.PREVIEWS_DIR, config.PARAVIEW_DIR, config.BY_TYPE_DIR):
        d.mkdir(parents=True, exist_ok=True)

    summary.to_csv(config.SUMMARY_CSV, index=False)
    points.to_csv(config.TRAJECTORY_CSV, index=False)

    visualization_preview.make_preview(points, summary, config.PREVIEW_PNG)

    vtk_export.export_vtp(points, summary, config.VTP_PATH)
    vtk_export.export_by_pitch_type(points, summary, config.BY_TYPE_DIR)
    vtk_export.write_pvd(config.VTP_PATH, config.PVD_PATH)

    return {"summary": summary, "n_pitches": len(summary)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--input", default=None,
        help="Path to a pitch CSV (default: bundled sample data).",
    )
    args = parser.parse_args()

    try:
        result = run(args.input)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(f"Pipeline failed: {exc}") from exc

    print(f"Processed {result['n_pitches']} pitches.\n")
    print("Outputs written:")
    for label, path in [
        ("summary table", config.SUMMARY_CSV),
        ("trajectory points", config.TRAJECTORY_CSV),
        ("preview image", config.PREVIEW_PNG),
        ("ParaView .vtp", config.VTP_PATH),
        ("ParaView .pvd", config.PVD_PATH),
        ("per-type .vtp dir", config.BY_TYPE_DIR),
    ]:
        print(f"  {label:20s} {path}")


if __name__ == "__main__":
    main()
