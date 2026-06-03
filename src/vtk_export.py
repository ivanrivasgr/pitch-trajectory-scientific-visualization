"""Export pitch trajectories to ParaView-compatible VTK PolyData (.vtp).

Each pitch becomes a polyline carrying per-point scalar fields (release speed,
pitch-type code, movement, flight time, length) so ParaView can color, filter,
and tube the trajectories directly.

PyVista is used when available because it produces validated output. If it is
not installed, a self-contained ASCII .vtp writer is used so the pipeline still
runs with no heavy dependencies. This keeps the Streamlit app's requirements
light while the local pipeline stays ParaView-ready.
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

import numpy as np
import pandas as pd

from . import config

# Scalar fields attached to every point along a pitch's polyline.
_POINT_FIELDS = [
    "pitch_type_code",
    "release_speed",
    "movement_intensity",
    "horizontal_movement",
    "vertical_movement",
    "estimated_flight_time",
    "trajectory_length",
]


def _assemble(points: pd.DataFrame, summary: pd.DataFrame):
    """Flatten the long trajectory table into points, lines, and scalars."""
    summary_by_id = summary.set_index("pitch_id")
    pitch_ids = points["pitch_id"].drop_duplicates().tolist()

    coords = []
    connectivity = []
    offsets = []
    scalars = {f: [] for f in _POINT_FIELDS}
    cursor = 0

    for pid in pitch_ids:
        g = points[points["pitch_id"] == pid]
        xyz = g[["x", "y", "z"]].to_numpy()
        n = len(xyz)
        coords.append(xyz)
        connectivity.extend(range(cursor, cursor + n))
        cursor += n
        offsets.append(cursor)

        meta = summary_by_id.loc[pid]
        ptype = config.PITCH_TYPE_CODES.get(meta["pitch_type"], -1)
        per_pitch = {
            "pitch_type_code": ptype,
            "release_speed": meta["release_speed"],
            "movement_intensity": meta["movement_intensity"],
            "horizontal_movement": meta["horizontal_movement"],
            "vertical_movement": meta["vertical_movement"],
            "estimated_flight_time": meta["estimated_flight_time"],
            "trajectory_length": meta["trajectory_length"],
        }
        for f in _POINT_FIELDS:
            scalars[f].extend([per_pitch[f]] * n)

    points_arr = np.vstack(coords).astype(np.float32)
    scalars = {f: np.asarray(v, dtype=np.float32) for f, v in scalars.items()}
    return points_arr, np.asarray(connectivity), np.asarray(offsets), scalars


def _write_with_pyvista(points_arr, connectivity, offsets, scalars, path: Path) -> None:
    import pyvista as pv

    # VTK line format: [n, i0, i1, ..., n2, j0, ...]
    lines = []
    start = 0
    for end in offsets:
        idx = connectivity[start:end]
        lines.append(len(idx))
        lines.extend(idx.tolist())
        start = end

    mesh = pv.PolyData(points_arr, lines=np.asarray(lines))
    for name, values in scalars.items():
        mesh.point_data[name] = values
    mesh.save(path)


def _write_vtp_xml(points_arr, connectivity, offsets, scalars, path: Path) -> None:
    """Minimal ASCII VTK XML PolyData writer (fallback, no dependencies)."""
    n_points = len(points_arr)
    n_lines = len(offsets)

    def fmt(arr):
        return " ".join(repr(float(v)) for v in arr)

    parts = [
        '<?xml version="1.0"?>',
        '<VTKFile type="PolyData" version="1.0" byte_order="LittleEndian">',
        "  <PolyData>",
        f'    <Piece NumberOfPoints="{n_points}" NumberOfVerts="0" '
        f'NumberOfLines="{n_lines}" NumberOfStrips="0" NumberOfPolys="0">',
        "      <Points>",
        '        <DataArray type="Float32" NumberOfComponents="3" format="ascii">',
        "          " + fmt(points_arr.reshape(-1)),
        "        </DataArray>",
        "      </Points>",
        "      <Lines>",
        '        <DataArray type="Int64" Name="connectivity" format="ascii">',
        "          " + " ".join(str(int(v)) for v in connectivity),
        "        </DataArray>",
        '        <DataArray type="Int64" Name="offsets" format="ascii">',
        "          " + " ".join(str(int(v)) for v in offsets),
        "        </DataArray>",
        "      </Lines>",
        "      <PointData>",
    ]
    for name, values in scalars.items():
        parts.append(
            f'        <DataArray type="Float32" Name="{escape(name)}" format="ascii">'
        )
        parts.append("          " + fmt(values))
        parts.append("        </DataArray>")
    parts += [
        "      </PointData>",
        "    </Piece>",
        "  </PolyData>",
        "</VTKFile>",
    ]
    path.write_text("\n".join(parts))


def export_vtp(points: pd.DataFrame, summary: pd.DataFrame, path: Path) -> Path:
    """Write all trajectories to a single .vtp file. Returns the path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    arrays = _assemble(points, summary)
    try:
        _write_with_pyvista(*arrays, path)
    except ImportError:
        _write_vtp_xml(*arrays, path)
    return path


def export_by_pitch_type(points: pd.DataFrame, summary: pd.DataFrame, out_dir: Path) -> list[Path]:
    """Write one .vtp per pitch type. Returns the list of written paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for ptype, group in summary.groupby("pitch_type"):
        ids = group["pitch_id"]
        sub_points = points[points["pitch_id"].isin(ids)]
        target = out_dir / f"{ptype}.vtp"
        export_vtp(sub_points, group, target)
        written.append(target)
    return written


def write_pvd(vtp_path: Path, pvd_path: Path) -> Path:
    """Write a small .pvd collection pointing at the main .vtp (timestep 0)."""
    rel = vtp_path.name
    content = (
        '<?xml version="1.0"?>\n'
        '<VTKFile type="Collection" version="1.0" byte_order="LittleEndian">\n'
        "  <Collection>\n"
        f'    <DataSet timestep="0" group="" part="0" file="{rel}"/>\n'
        "  </Collection>\n"
        "</VTKFile>\n"
    )
    pvd_path.write_text(content)
    return pvd_path
