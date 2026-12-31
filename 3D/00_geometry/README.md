# Geometry

## Prerequisite

To generate the STLs from the geometries, Blender needs to be installed:

* Windows:

  ```bash
  winget install -e -i BlenderFoundation.Blender
  ```

## Coordinate System

The geometry uses a consistent right-handed coordinate system across Blender, OpenFOAM, and ParaView:

* **`+X`**: Streamwise / freestream flow direction (quarter-chord line at $x = 0.15\text{ m}$)
* **`+Y`**: Spanwise direction (wing root flush on the symmetry plane $y = 0$, wingtip at $y = 2.0\text{ m}$)
* **`+Z`**: Lift / upward direction
