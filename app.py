"""PitchLab 3D: Scientific Pitch Trajectory Viewer.

An interactive MVP over the pipeline outputs. Renders pitch trajectories as 3D
spatial-temporal curves with a strike-zone reference, filters, and downloads.
Run with:  streamlit run app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.colors import sample_colorscale

sys.path.append(str(Path(__file__).resolve().parent))
from src import config  # noqa: E402

st.set_page_config(
    page_title="PitchLab 3D",
    page_icon="O",
    layout="wide",
    initial_sidebar_state="expanded",
)

TYPE_COLORS = {
    "FF": "#e63946",
    "SI": "#f4a261",
    "SL": "#2dd4bf",
    "CU": "#4cc9f0",
    "CH": "#c77dff",
}

CSS = """
<style>
.block-container {padding-top: 2rem; padding-bottom: 2rem; max-width: 1400px;}
#MainMenu, footer {visibility: hidden;}
.pl-title {font-size: 2.1rem; font-weight: 700; letter-spacing: -0.5px; margin-bottom: 0;}
.pl-sub {color: #9aa4b2; font-size: 1.02rem; margin-top: 0.2rem;}
.pl-note {color: #6b7280; font-size: 0.82rem; margin-top: 0.1rem;}
.kpi-grid {display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin: 18px 0 6px 0;}
.kpi {background: #161a22; border: 1px solid #232936; border-radius: 14px; padding: 16px 18px;}
.kpi .label {color: #8b95a5; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.6px;}
.kpi .value {color: #f1f3f6; font-size: 1.72rem; font-weight: 700;
  margin-top: 4px; line-height: 1.1;}
.kpi .unit {color: #6b7280; font-size: 0.82rem; font-weight: 500;}
.section {font-size: 1.15rem; font-weight: 650; margin: 22px 0 6px 0; color: #e6e9ef;}
hr {border-color: #232936;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_outputs():
    """Load pipeline outputs, generating them once if they are absent."""
    if not (config.SUMMARY_CSV.exists() and config.TRAJECTORY_CSV.exists()):
        from src import build_outputs
        build_outputs.run()
    summary = pd.read_csv(config.SUMMARY_CSV)
    points = pd.read_csv(config.TRAJECTORY_CSV)
    return summary, points


def endpoints(points: pd.DataFrame, pitch_ids):
    """First (release) and last (plate) sample of each selected pitch."""
    sub = points[points["pitch_id"].isin(pitch_ids)]
    first = sub.groupby("pitch_id", sort=False).first().reset_index()
    last = sub.groupby("pitch_id", sort=False).last().reset_index()
    return first, last


def build_figure(points, summary, *, color_mode, show_release, show_plate,
                 show_zone, show_plane, max_pitches):
    pitch_ids = summary["pitch_id"].tolist()[:max_pitches]
    smeta = summary.set_index("pitch_id")
    fig = go.Figure()

    continuous = color_mode in ("Release Speed", "Movement Intensity")
    if continuous:
        field = "release_speed" if color_mode == "Release Speed" else "movement_intensity"
        scale = "Turbo" if field == "release_speed" else "Plasma"
        vals = smeta.loc[pitch_ids, field]
        vmin, vmax = float(vals.min()), float(vals.max())
        spread = (vmax - vmin) or 1.0

    seen = set()
    for pid in pitch_ids:
        g = points[points["pitch_id"] == pid]
        m = smeta.loc[pid]
        if continuous:
            v = (m[field] - vmin) / spread
            color = sample_colorscale(scale, [float(v)])[0]
            show_legend = False
            legendgroup = None
            name = pid
        else:
            color = TYPE_COLORS.get(m["pitch_type"], "#8d99ae")
            legendgroup = m["pitch_type"]
            show_legend = m["pitch_type"] not in seen
            seen.add(m["pitch_type"])
            name = config.PITCH_TYPE_LABELS.get(m["pitch_type"], m["pitch_type"])

        fig.add_trace(go.Scatter3d(
            x=g["x"], y=g["y"], z=g["z"], mode="lines",
            line=dict(color=color, width=4),
            name=name, legendgroup=legendgroup, showlegend=show_legend,
            hovertemplate=(
                f"<b>{pid}</b><br>{config.PITCH_TYPE_LABELS.get(m['pitch_type'], m['pitch_type'])}"
                f"<br>Release: {m['release_speed']:.1f} mph"
                f"<br>Movement: {m['movement_intensity']:.1f} in<extra></extra>"
            ),
        ))

    first, last = endpoints(points, pitch_ids)

    if continuous:
        # Release markers double as the colorbar anchor.
        marker_vals = smeta.loc[first["pitch_id"], field].to_numpy()
        fig.add_trace(go.Scatter3d(
            x=first["x"], y=first["y"], z=first["z"], mode="markers",
            marker=dict(size=4 if show_release else 0.1,
                        color=marker_vals, colorscale=scale, showscale=True,
                        opacity=1.0 if show_release else 0.0,
                        colorbar=dict(title=color_mode, x=1.02, thickness=14, len=0.6)),
            hoverinfo="skip", showlegend=False,
        ))
    elif show_release:
        fig.add_trace(go.Scatter3d(
            x=first["x"], y=first["y"], z=first["z"], mode="markers",
            marker=dict(size=4, color="#f1f3f6", symbol="circle"),
            name="Release point", hoverinfo="skip", showlegend=True,
        ))

    if show_plate:
        fig.add_trace(go.Scatter3d(
            x=last["x"], y=last["y"], z=last["z"], mode="markers",
            marker=dict(size=3, color="#94a3b8", symbol="x"),
            name="Plate crossing", hoverinfo="skip", showlegend=not continuous,
        ))

    if show_zone:
        z = config.STRIKE_ZONE
        hw, zb, zt, y = z["x_half_width"], z["z_bottom"], z["z_top"], config.Y_PLATE
        fig.add_trace(go.Scatter3d(
            x=[-hw, hw, hw, -hw, -hw], y=[y] * 5, z=[zb, zb, zt, zt, zb],
            mode="lines", line=dict(color="#d6dae2", width=3),
            name="Strike zone", hoverinfo="skip", showlegend=not continuous,
        ))

    if show_plane:
        fig.add_trace(go.Mesh3d(
            x=[-1.6, 1.6, 1.6, -1.6], y=[0.0, 0.0, 2.6, 2.6], z=[0, 0, 0, 0],
            i=[0, 0], j=[1, 2], k=[2, 3],
            color="#4895ef", opacity=0.08, hoverinfo="skip", showlegend=False,
        ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0e1117", plot_bgcolor="#0e1117",
        height=620, margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(bgcolor="rgba(22,26,34,0.7)", bordercolor="#232936", borderwidth=1,
                    x=0.01, y=0.99),
        scene=dict(
            xaxis=dict(title="x · horizontal (ft)", backgroundcolor="#0e1117",
                       gridcolor="#222838", zerolinecolor="#2a3040"),
            yaxis=dict(title="y · toward plate (ft)", autorange="reversed",
                       backgroundcolor="#0e1117", gridcolor="#222838", zerolinecolor="#2a3040"),
            zaxis=dict(title="z · height (ft)", backgroundcolor="#0e1117",
                       gridcolor="#222838", zerolinecolor="#2a3040"),
            camera=dict(eye=dict(x=1.7, y=1.5, z=0.55)),
            aspectmode="manual", aspectratio=dict(x=1, y=2.2, z=0.8),
        ),
    )
    return fig


# --- Data ------------------------------------------------------------------
summary, points = load_outputs()

# --- Header ----------------------------------------------------------------
st.markdown('<div class="pl-title">PitchLab 3D</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="pl-sub">Scientific visualization MVP for 3D pitch trajectories, '
    'with ParaView-ready exports.</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="pl-note">Sample data is synthetic demo data, not official tracking data.</div>',
    unsafe_allow_html=True)

# --- Sidebar controls ------------------------------------------------------
st.sidebar.header("Controls")
present_types = [t for t in config.PITCH_TYPE_LABELS if t in set(summary["pitch_type"])]
type_filter = st.sidebar.multiselect(
    "Pitch type", options=present_types, default=present_types,
    format_func=lambda t: config.PITCH_TYPE_LABELS.get(t, t))

smin, smax = float(summary["release_speed"].min()), float(summary["release_speed"].max())
speed_range = st.sidebar.slider("Release speed (mph)", smin, smax, (smin, smax), step=0.5)

color_mode = st.sidebar.radio("Color by", ["Pitch Type", "Release Speed", "Movement Intensity"])

st.sidebar.markdown("---")
show_release = st.sidebar.checkbox("Release points", value=True)
show_plate = st.sidebar.checkbox("Plate endpoints", value=True)
show_zone = st.sidebar.checkbox("Strike zone", value=True)
show_plane = st.sidebar.checkbox("Reference plane", value=True)

# --- Filtering -------------------------------------------------------------
mask = (
    summary["pitch_type"].isin(type_filter)
    & summary["release_speed"].between(*speed_range)
)
filtered = summary[mask].reset_index(drop=True)

max_n = max(len(filtered), 1)
limit = st.sidebar.slider("Max pitches displayed", 1, max_n, max_n) if max_n > 1 else 1

# --- KPI cards -------------------------------------------------------------
if filtered.empty:
    st.warning("No pitches match the current filters. Widen the selection in the sidebar.")
    st.stop()

most_common = filtered["pitch_type"].mode().iloc[0]
kpi_html = f"""
<div class="kpi-grid">
  <div class="kpi"><div class="label">Total pitches</div>
    <div class="value">{len(filtered)}</div></div>
  <div class="kpi"><div class="label">Avg release speed</div>
    <div class="value">{filtered['release_speed'].mean():.1f}<span class="unit">
      mph</span></div></div>
  <div class="kpi"><div class="label">Max movement intensity</div>
    <div class="value">{filtered['movement_intensity'].max():.1f}<span class="unit">
      in</span></div></div>
  <div class="kpi"><div class="label">Most common pitch</div>
    <div class="value">{config.PITCH_TYPE_LABELS.get(most_common, most_common)}</div></div>
</div>
"""
st.markdown(kpi_html, unsafe_allow_html=True)

# --- 3D viewer -------------------------------------------------------------
st.markdown('<div class="section">3D trajectory viewer</div>', unsafe_allow_html=True)
fig = build_figure(
    points, filtered, color_mode=color_mode,
    show_release=show_release, show_plate=show_plate,
    show_zone=show_zone, show_plane=show_plane, max_pitches=limit,
)
st.plotly_chart(fig, width='stretch', config={"displaylogo": False})

# --- Secondary analytics ---------------------------------------------------
st.markdown('<div class="section">Release speed vs movement</div>', unsafe_allow_html=True)
scatter = go.Figure()
for ptype, grp in filtered.groupby("pitch_type"):
    scatter.add_trace(go.Scatter(
        x=grp["release_speed"], y=grp["movement_intensity"], mode="markers",
        name=config.PITCH_TYPE_LABELS.get(ptype, ptype),
        marker=dict(size=9, color=TYPE_COLORS.get(ptype, "#8d99ae"),
                    line=dict(width=0.5, color="#0e1117")),
    ))
scatter.update_layout(
    template="plotly_dark", paper_bgcolor="#0e1117", plot_bgcolor="#0e1117",
    height=340, margin=dict(l=10, r=10, t=10, b=10),
    xaxis_title="Release speed (mph)", yaxis_title="Movement intensity (in)",
    legend=dict(bgcolor="rgba(22,26,34,0.6)"),
)
st.plotly_chart(scatter, width='stretch', config={"displaylogo": False})

# --- Data preview ----------------------------------------------------------
with st.expander("Data preview (pitch summary)"):
    st.dataframe(filtered, width='stretch', height=240)

# --- Downloads -------------------------------------------------------------
st.markdown('<div class="section">Downloads</div>', unsafe_allow_html=True)
c1, c2, c3 = st.columns(3)
with c1:
    st.download_button("pitch_summary.csv", summary.to_csv(index=False),
                       "pitch_summary.csv", "text/csv", width='stretch')
with c2:
    st.download_button("trajectory_points.csv", points.to_csv(index=False),
                       "trajectory_points.csv", "text/csv", width='stretch')
with c3:
    if config.VTP_PATH.exists():
        st.download_button("pitch_trajectories.vtp", config.VTP_PATH.read_bytes(),
                           "pitch_trajectories.vtp", "application/xml",
                           width='stretch')
    else:
        st.button("pitch_trajectories.vtp (run pipeline)", disabled=True,
                  width='stretch')
st.caption(
    "The .vtp file opens in ParaView as 3D polylines with scalar fields "
    "(release speed, movement, pitch type). See docs/paraview_workflow.md.")
