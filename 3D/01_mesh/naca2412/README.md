# Mesh: NACA 2412 (3D Half-Wing)

Generates the 3D `snappyHexMesh` computational mesh for the [NACA 2412 half-wing](../../00_geometry/naca2412/README.md).

## Domain & Refinement Setup

* **Wing bounding box:** $X \in [0.00, 0.60]\text{ m}$, $Y \in [0.00, 2.00]\text{ m}$, $Z \in [-0.03, 0.10]\text{ m}$
* **Background mesh (`blockMeshDict`):**
  * Domain: $X \in [-6, 14]\text{ m}$, $Y \in [0, 8]\text{ m}$, $Z \in [-6, 6]\text{ m}$
  * Base cells (Level 0): $50 \times 20 \times 30 = 30{,}000$ cubic cells ($\Delta_0 = 0.40\text{ m}$)
  * Patches: `inlet` ($x = -6$), `outlet` ($x = 14$), `symmetry` ($y = 0$, `symmetryPlane`), `farfield` ($y = 8$, $z = \pm 6$)
* **Refinement (`snappyHexMeshDict`):**
  * `wakeBox`: Level 2 ($100\text{ mm}$)
  * `nearWakeBox`: Level 3 ($50\text{ mm}$)
  * `wingBox` & `tipVortexBox`: Level 4 ($25\text{ mm}$)
  * `wing` surface: Level 5–6 ($12.5\text{–}6.25\text{ mm}$)
  * `wing.eMesh` feature edges (blunt TE & square tip): Level 7 ($3.125\text{ mm}$)
  * Boundary layers on `wing`: 5 prism layers (`expansionRatio 1.2`, `finalLayerThickness 0.45`, relative sizes)
* **Storage:** `writeCompression on;` in [system/controlDict](./system/controlDict) stores `polyMesh` gzip-compressed on disk.

## Generated Result

![View from side where the wing is attached to the `symmetryPlane`](./screenshots/view_xz.png)

![Zoomed in view from side where the wing is attached to the `symmetryPlane`](./screenshots/view_xz_zoom.png)

![View from the front](./screenshots/view_yz.png)

![3D view of the entire geometry (red = `outlet`, white = `inlet`, green = `symmetryPlane`, blue = `wing`, not shown here the 3 `farfield` planes)](./screenshots/view_3D.png)
