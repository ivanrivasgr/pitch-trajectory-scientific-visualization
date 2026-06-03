"""Static 3D preview image of the pitch trajectories."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless rendering
import matplotlib.pyplot as plt  # noqa: E402

from . import config  # noqa: E402

_TYPE_COLORS = {
    "FF": "#e63946",
    "SI": "#f4a261",
    "SL": "#2a9d8f",
    "CU": "#4895ef",
    "CH": "#b5179e",
}


def _draw_strike_zone(ax) -> None:
    z = config.STRIKE_ZONE
    hw, zb, zt = z["x_half_width"], z["z_bottom"], z["z_top"]
    y = config.Y_PLATE
    frame = [
        ([-hw, hw], [y, y], [zb, zb]),
        ([-hw, hw], [y, y], [zt, zt]),
        ([-hw, -hw], [y, y], [zb, zt]),
        ([hw, hw], [y, y], [zb, zt]),
    ]
    for xs, ys, zs in frame:
        ax.plot(xs, ys, zs, color="#cccccc", linewidth=1.0, alpha=0.8)


def make_preview(points, summary, path: Path = config.PREVIEW_PNG) -> Path:
    """Render all trajectories colored by pitch type and save a PNG."""
    path.parent.mkdir(parents=True, exist_ok=True)
    type_by_id = dict(zip(summary["pitch_id"], summary["pitch_type"], strict=False))

    fig = plt.figure(figsize=(10, 7), facecolor="#0e1117")
    ax = fig.add_subplot(111, projection="3d")
    ax.set_facecolor("#0e1117")

    seen = set()
    for pid, g in points.groupby("pitch_id", sort=False):
        ptype = type_by_id.get(pid, "FF")
        color = _TYPE_COLORS.get(ptype, "#8d99ae")
        label = config.PITCH_TYPE_LABELS.get(ptype, ptype) if ptype not in seen else None
        seen.add(ptype)
        ax.plot(g["x"], g["y"], g["z"], color=color, linewidth=1.4, alpha=0.85, label=label)

    _draw_strike_zone(ax)

    ax.set_xlabel("x  (horizontal, ft)", color="#d0d0d0")
    ax.set_ylabel("y  (toward plate, ft)", color="#d0d0d0")
    ax.set_zlabel("z  (height, ft)", color="#d0d0d0")
    ax.set_title("PitchLab 3D: pitch trajectories (synthetic demo data)", color="#f0f0f0")
    ax.tick_params(colors="#9aa0a6")
    pane = (0.07, 0.09, 0.13, 1.0)
    ax.xaxis.set_pane_color(pane)
    ax.yaxis.set_pane_color(pane)
    ax.zaxis.set_pane_color(pane)
    for axis in (ax.xaxis, ax.yaxis, ax.zaxis):
        axis._axinfo["grid"]["color"] = (1, 1, 1, 0.06)
    ax.view_init(elev=14, azim=-72)
    ax.invert_yaxis()  # release (high y) at back, plate (low y) toward viewer
    leg = ax.legend(loc="upper left", facecolor="#161a22", edgecolor="#2a2f3a",
                    labelcolor="#e0e0e0")
    if leg:
        leg.get_frame().set_alpha(0.9)

    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)
    return path
