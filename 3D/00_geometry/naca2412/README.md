# Geometry: NACA 2412

This directory defines the 3D half-wing geometry using the **NACA 2412** airfoil.

![NACA 2412 airfoil explained: maximum thickness (12% of chord) is at 30% chord and maximum camber (2% of chord) is at 40% chord [[source]](https://rcsky.de/glossar/profil-aerodynamik-rc-modellbau-171)](./naca_2412_profile_explained.png)

## Directory Structure

* [generate_wing.py](./generate_wing.py): parametric Blender script that builds and validates the wing mesh and exports `wing.blend` and `wing.stl`.
* [render_views.py](./render_views.py): headless Blender script that renders engineering views (`X/Y`, `X/Z`, `Y/Z`, and `3D`) into [renders/](./renders/).
* [wing.blend](./wing.blend): saved Blender scene (metric units, `1 BU = 1 m`).
* [wing.stl](./wing.stl): watertight ASCII STL (solid name `wing`) for `snappyHexMesh`.

To regenerate the geometry and preview renders after editing parameters in [generate_wing.py](./generate_wing.py):

```bash
blender --background --python generate_wing.py
blender --background wing.blend --python render_views.py
```

## Wing Geometry Parameters

| Parameter | Symbol | Value |
| --- | --- | --- |
| Airfoil | — | NACA 2412 |
| Semi-span (half-wingspan, root to tip) | $b/2$ | 2.0 m |
| Root chord | $c_{\text{root}}$ | 0.60 m |
| Tip chord | $c_{\text{tip}}$ | 0.40 m |
| Reference line (sweep & twist axis) | — | Quarter-chord line ($0.25\,c$) |
| Root incidence angle (mounting angle) | $i$ | +2° (nose up) |
| Quarter-chord sweep angle | $\Lambda_{c/4}$ | 0° |
| Dihedral angle | $\Gamma$ | 2° |
| Geometric twist (washout, root to tip) | $\varepsilon$ | -2° (tip incidence: 0°) |
| Wingtip shape | — | Straight cut (square tip) |
| Trailing-edge thickness (blunt TE) | $t_{\text{TE}}$ | 0.5% of $c$ (3.0 mm root, 2.0 mm tip) |

## Derived Reference Quantities (for OpenFOAM `forceCoeffs`)

| Quantity | Symbol | Value |
| --- | --- | --- |
| Full wingspan | $b$ | 4.0 m |
| Taper ratio | $\lambda = c_{\text{tip}} / c_{\text{root}}$ | 0.667 |
| Half-wing planform area | $S_{\text{half}}$ | 1.00 m² (full $S = 2.00\text{ m}^2$) |
| Mean geometric chord | $\bar{c}$ | 0.50 m |
| Mean aerodynamic chord | $\text{MAC}$ | 0.507 m |
| Aspect ratio | $AR = b^2 / S$ | 8.0 |

## Preview Views

RGB origin triad at `(0, 0, 0)`: **Red** = `+X`, **Green** = `+Y`, **Blue** = `+Z`.

| X/Y (Top / Planform) | X/Z (Side / Airfoil at Root) |
| --- | --- |
| ![X/Y view](./renders/view_xy.png) | ![X/Z view](./renders/view_xz.png) |

| Y/Z (Front / Dihedral) | 3D Perspective (from `-X, -Y, +Z`) |
| --- | --- |
| ![Y/Z view](./renders/view_yz.png) | ![3D view](./renders/view_3d.png) |
