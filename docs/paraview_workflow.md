# ParaView workflow

The pipeline writes `outputs/paraview/pitch_trajectories.vtp`: one polyline per
pitch, each carrying scalar fields for coloring and filtering. These steps
assume ParaView 5.11 or newer.

## 1. Install and open ParaView

Download ParaView from paraview.org/download and install it. Launch it; you get
a Pipeline Browser (left), a 3D view (center), and the Properties panel.

## 2. Open the trajectories

`File -> Open`, select `outputs/paraview/pitch_trajectories.vtp`, then click
**Apply** in the Properties panel. Sixty pitch polylines appear. You can also
open `pitch_trajectories.pvd`, or individual files under `by_pitch_type/`.

## 3. Color by release speed

In the Properties panel (or the coloring toolbar), set **Coloring** to
`release_speed`. Click **Rescale to Data Range** so the color map spans the
actual speeds, and **Edit Color Map** to pick a perceptual ramp such as Viridis
or Cool to Warm.

## 4. Inspect scalar fields

Switch coloring between `movement_intensity`, `horizontal_movement`,
`vertical_movement`, `estimated_flight_time`, and `pitch_type_code` to read each
field. Use **Find Data** or hover with the **Hover Points On** tool to read raw
values at a point.

## 5. Apply the Tube filter

Thin lines are hard to read in 3D. Select the dataset, then
`Filters -> Common -> Tube` (or `Filters -> Alphabetical -> Tube`), set a small
radius (for example 0.03), and **Apply**. The tubes inherit the scalar coloring,
which makes speed and movement much easier to see.

## 6. Filter by pitch type or movement (Threshold)

`Filters -> Common -> Threshold`. Set the scalar to `pitch_type_code` and a
range of `0` to `0` to isolate four-seam fastballs (FF=0, SI=1, SL=2, CU=3,
CH=4), or set it to `movement_intensity` to show only high-movement pitches.
**Apply**. **Clip** works similarly if you want a spatial cut.

## 7. Camera and lighting

Use the orientation axes and the toolbar presets (`-Y` gives a catcher's-eye
view down the trajectories). For a cleaner look, open
`View -> Light Inspector` and reduce highlights, and turn on
`View -> Background` to set a dark gradient.

## 8. Export a screenshot or animation

`File -> Save Screenshot` for a still. For a flythrough, open
`View -> Animation View`, add a camera track, set keyframes, and
`File -> Save Animation`.

## Scalar field reference

- `pitch_type_code`: FF=0, SI=1, SL=2, CU=3, CH=4
- `release_speed`: mph
- `movement_intensity`: total break in inches
- `horizontal_movement` / `vertical_movement`: break components, inches
- `estimated_flight_time`: seconds, release to plate
- `trajectory_length`: feet along the sampled path

## Limitations

The trajectories come from a simplified constant-acceleration model sampled at
40 points (see methodology.md). They are visually faithful and good for
demonstrating the visualization workflow, but they are not a substitute for a
full aerodynamic simulation.
