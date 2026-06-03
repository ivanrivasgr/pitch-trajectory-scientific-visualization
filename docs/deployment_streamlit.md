# Deployment: Streamlit Community Cloud

## Run locally

```bash
pip install -r requirements.txt
python -m src.build_outputs   # writes outputs/ (tables, preview, .vtp)
streamlit run app.py
```

The app reads the generated files under `outputs/`. If they are missing on
first load, the app runs the pipeline once to create them.

## Deploy on Streamlit Community Cloud (free)

1. Push the repo to GitHub (see the README quickstart).
2. Go to share.streamlit.io and sign in with GitHub.
3. **New app** -> pick this repository and branch.
4. Set the main file to `app.py`.
5. Confirm the dependencies come from `requirements.txt`.
6. **Deploy**. The first build installs the light dependency set and starts the
   app.

## How the app uses outputs

The app loads `outputs/tables/pitch_summary.csv` and
`outputs/tables/trajectory_points.csv` for the KPIs, the 3D viewer, and the
secondary chart, and serves `pitch_trajectories.vtp` as a download. Committing
the `outputs/` folder means the deployed app has data immediately and does not
need to regenerate anything.

## If outputs are missing

`load_outputs()` in `app.py` calls the pipeline when the CSVs are absent, so a
fresh deploy still works even if `outputs/` was not committed. The export step
falls back to the built-in `.vtp` writer when PyVista is not installed, so the
app does not need any heavy VTK dependency in the cloud.

## Keeping dependencies Streamlit-friendly

`requirements.txt` is intentionally light: `streamlit`, `plotly`, `pandas`,
`numpy`, `matplotlib`. PyVista and VTK live in `requirements-paraview.txt` and
are only needed locally for validated VTK output. Keeping them out of
`requirements.txt` avoids slow or fragile cloud builds. Do not add `pyvista` to
`requirements.txt` unless you specifically need VTK on the server.
