# Mesh: NACA 2412 (3D Half-Wing)

Generates the 3D `snappyHexMesh` computational mesh for the [NACA 2412 half-wing](../../00_geometry/naca2412/README.md).

## Domain & Refinement Setup

* **Wing bounding box:** $X \in [0.00, 0.60]\text{ m}$, $Y \in [0.00, 2.00]\text{ m}$, $Z \in [-0.03, 0.10]\text{ m}$

* **Background mesh (`blockMeshDict`):**

  * Domain: $X \in [-6, 14]\text{ m}$, $Y \in [0, 8]\text{ m}$, $Z \in [-6, 6]\text{ m}$
  * Base cells (Level 0): $50 \times 20 \times 30 = 30{,}000$ cubic cells ($\Delta_0 = 0.40\text{ m}$)
  * Patches:
    * `inlet` ($x = -6$)
    * `outlet` ($x = 14$)
    * `symmetry` ($y = 0$, `symmetryPlane`)
    * `farfield` ($y = 8$, $z = \pm 6$)

* **Boundary layers (`addLayersControls`):** 5 prism layers on `wingSkin`, `wingTE`, and `wingTip`
  (`expansionRatio 1.2`, `finalLayerThickness 0.45`, `featureAngle 130`, relative sizes); no layers on `wingRoot`
  (clipped at `symmetry`).

* **Snapping & quality (`snapControls` / `meshQualityControls`):** `nSmoothPatch 5`, `nRelaxIter 8`, `nSolveIter 50`,
  `nFeatureSnapIter 15`, `multiRegionFeatureSnap true`, and `maxBoundarySkewness 15` (relaxed `20`) to avoid vertex
  rollback dents while snapping cleanly along the multi-region trailing edge.

* **Storage:** `writeCompression on;` in [system/controlDict](./system/controlDict) stores `polyMesh` gzip-compressed on disk.

### Refinement Levels (`snappyHexMeshDict`)

| Region / Feature | Type | Level | Cell Size ($\Delta_0 = 400\text{ mm}$) | Purpose |
| --- | --- | :---: | :---: | --- |
| `wakeBox` | Volume (`inside`) | `2` | $100\text{ mm}$ | Far wake downstream of the wing |
| `nearWakeBox` | Volume (`inside`) | `3` | $50\text{ mm}$ | Near wake and downwash region |
| `wingBox` | Volume (`inside`) | `4` | $25\text{ mm}$ | Immediate surroundings of the wing |
| `tipVortexBox` | Volume (`inside`) | `4` | $25\text{ mm}$ | Wingtip vortex roll-up corridor |
| `wingRoot` | Surface (`wall`) | `(5 5)` | $12.5\text{ mm}$ | Root cap flush with `symmetry` ($y = 0$) |
| `wingSkin` | Surface (`wall`) | `(6 6)` | $6.25\text{ mm}$ | Upper & lower aerodynamic surfaces (uniform to avoid mid-wing level-jump dents) |
| `wingTip` | Surface (`wall`) | `(5 6)` | $12.5\text{–}6.25\text{ mm}$ | Square wingtip cap |
| `wing.eMesh` | Feature edges | `7` | $3.125\text{ mm}$ | Explicit snapping of sharp edges (tip, root, TE) |
| `wingTE` | Surface (`wall`) | `(9 9)` | $0.78\text{ mm}$ | Blunt trailing edge ($2.0\text{–}3.0\text{ mm}$, $\approx 2.6\text{–}3.8$ cells across thickness) |

## Generated Result

![View from side where the wing is attached to the `symmetryPlane`](./screenshots/view_xz.png)

![Zoomed in view from side where the wing is attached to the `symmetryPlane`](./screenshots/view_xz_zoom.png)

![View from the front](./screenshots/view_yz.png)

![3D view of the entire geometry (red = `outlet`, white = `inlet`, green = `symmetryPlane`, blue = `wing`, not shown here the 3 `farfield` planes)](./screenshots/view_3D.png)
