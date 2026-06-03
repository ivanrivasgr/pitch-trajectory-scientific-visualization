# Methodology

This explains how pitches become 3D trajectories, why the output is built for
scientific visualization, and where the simplified model breaks down.

## Pitches as 3D polylines

A pitch is a moving point in space. Sampled over time it traces a curve from
the release point to the plate, so the natural representation is a 3D polyline:
an ordered list of (x, y, z) points connected in sequence. That is exactly what
VTK PolyData stores, which is why the trajectories drop straight into ParaView.

Axes follow the tracking convention used by Statcast-style feeds:

- x: horizontal, catcher's view
- y: distance from the plate (release is far, the plate is near zero)
- z: height above the ground

## The kinematic model

Each pitch is integrated with constant-acceleration motion:

```
position(t) = release_position + velocity * t + 0.5 * acceleration * t^2
```

evaluated per axis using the release position, the initial velocity components
(`vx0`, `vy0`, `vz0`), and the acceleration components (`ax`, `ay`, `az`).

### Time steps

Flight time is found by solving the vertical-plane-of-motion equation for when
the ball reaches the front of home plate (`y = 17/12 ft`):

```
0.5 * ay * t^2 + vy0 * t + (release_pos_y - y_plate) = 0
```

taking the smallest positive root. The trajectory is then sampled at a fixed
number of evenly spaced time steps (40 by default) from release to plate. Even
spacing in time means points bunch slightly where the ball is slower, which is
physically correct.

### Movement intensity

Movement uses the break fields `pfx_x` and `pfx_z` (feet), converted to inches:

```
horizontal_movement = pfx_x * 12
vertical_movement    = pfx_z * 12
movement_intensity   = sqrt(horizontal_movement^2 + vertical_movement^2)
```

In the synthetic sample these break values are derived from the accelerations
as the deviation from a constant-velocity path. Vertical break removes gravity
so it reads as induced movement (a fastball shows positive "ride", a curveball
negative "drop"), matching how tracking systems report it. This is a
simplification: real induced-vertical-break models also separate drag.

## Why scalar fields matter

For scientific visualization, geometry alone is not enough. Each trajectory
carries scalar fields (release speed, pitch-type code, movement, flight time,
length) attached to every point. Those scalars are what let ParaView color by
speed, threshold by movement, or filter by pitch type without any extra
processing. The point is to ship an inspectable dataset, not a picture.

## Why the model is simplified

- Constant acceleration over the flight. Real drag and lift vary with velocity
  and spin along the path; tracking feeds already fit a 9-parameter model that
  this approximates.
- Straight-line segments between samples. Fine at 40 steps; coarser sampling
  would visibly cut corners.
- A single nominal strike zone, not batter-specific.

## What real tracking data would improve

Swapping the synthetic CSV for a real Statcast-style export changes nothing in
the pipeline: the same columns drive the same model. Real data brings true
per-pitch parameters, spin, extension, and batter context, which would make the
trajectories and movement metrics exact rather than illustrative.

## Beyond baseball

The same approach (parametric motion to sampled polylines with scalar fields to
VTK) applies to any spatial-temporal path: projectiles, vehicle tracks, particle
traces, sensor trajectories. The baseball framing is a concrete, legible way to
demonstrate the workflow.
