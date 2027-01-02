"""
Parametric 3D NACA 4-digit half-wing generator for Blender (tested with Blender 5.3).

Generates:
  - wing.blend : Saved Blender scene with metric units (1 BU = 1 m)
  - wing.stl   : Watertight ASCII STL ready for OpenFOAM snappyHexMesh

Coordinate convention (Blender, OpenFOAM, ParaView):
  +X : Streamwise / flow direction (root LE at x = 0 before incidence rotation)
  +Y : Spanwise direction (root flush on symmetry plane y = 0, tip at y = SEMI_SPAN)
  +Z : Lift / upward direction

Usage (headless):
  blender --background --python generate_wing.py
"""

from __future__ import annotations

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

# =============================================================================
# Wing Geometry Parameters (all lengths in meters, angles in degrees)
# =============================================================================
NACA_CODE = "2412"          # 4-digit NACA airfoil (m=2%, p=40%, t=12%)
SEMI_SPAN = 2.0             # Half wingspan (semi-span, root to tip) [m]
ROOT_CHORD = 0.60           # Root chord c_root [m]
TIP_CHORD = 0.40            # Tip chord c_tip [m]
REF_CHORD = 0.25            # Reference line fraction of chord (0.25 = quarter-chord)
ROOT_INCIDENCE_DEG = 2.0    # Root incidence angle i (+ = nose up) [deg]
SWEEP_DEG = 0.0             # Sweep angle Lambda along REF_CHORD line (+ = aft) [deg]
DIHEDRAL_DEG = 2.0          # Dihedral angle Gamma (+ = upward) [deg]
TWIST_DEG = -2.0            # Geometric twist epsilon from root to tip (- = washout) [deg]
TE_THICKNESS_RATIO = 0.005  # Blunt trailing-edge thickness as fraction of local chord (0.5%)

# Mesh resolution (tuned for clean curvature and snappyHexMesh feature capture)
N_AIRFOIL_POINTS = 100      # Points per surface (upper and lower, cosine-clustered)
N_SPAN_SEGMENTS = 50        # Number of spanwise subdivisions (root to tip)

# Output settings
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLEND_OUTPUT_PATH = os.path.join(SCRIPT_DIR, "wing.blend")
STL_OUTPUT_PATH = os.path.join(SCRIPT_DIR, "wing.stl")
OBJECT_NAME = "wing"        # Blender mesh object name

# Multi-region ASCII STL solid names for OpenFOAM snappyHexMesh
REGION_NAMES = (
    "wingSkin",  # 0: upper and lower aerodynamic wing surfaces
    "wingTE",    # 1: blunt trailing-edge strip
    "wingTip",   # 2: flat square wingtip cap (y = SEMI_SPAN)
    "wingRoot",  # 3: flat root cap (y = 0, flush with symmetryPlane)
)
REGION_SKIN = 0
REGION_TE = 1
REGION_TIP = 2
REGION_ROOT = 3


# =============================================================================
# Airfoil Generation (NACA 4-digit with controlled finite trailing edge)
# =============================================================================
def parse_naca4(code: str) -> tuple[float, float, float]:
    """Parse a 4-digit NACA code into (max_camber m, camber_pos p, thickness t)."""
    if len(code) != 4 or not code.isdigit():
        raise ValueError(f"Expected 4-digit NACA code, got: {code!r}")
    m = int(code[0]) / 100.0
    p = int(code[1]) / 10.0
    t = int(code[2:4]) / 100.0
    return m, p, t


def generate_naca4_section(
    code: str,
    n_points: int,
    te_thickness_ratio: float,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """
    Generate normalized (x, z) coordinates for upper and lower surfaces of a
    NACA 4-digit airfoil with exact finite trailing-edge thickness.

    Returns:
        upper: [(x_0, z_0), ..., (x_n, z_n)] from LE (i=0) to TE (i=n)
        lower: [(x_0, z_0), ..., (x_n, z_n)] from LE (i=0) to TE (i=n)
    Note: upper[0] == lower[0] == (0.0, 0.0) (shared leading-edge point).
    """
    m, p, t = parse_naca4(code)

    # Adjust a4 coefficient from closed-TE value (-0.1036) to match requested TE thickness:
    # At xi = 1, 2 * yt(1) = 10 * t * (0.2969 - 0.1260 - 0.3516 + 0.2843 + a4)
    # Closed polynomial sum is 0.0000 when a4 = -0.1036.
    a4 = -0.1036 + (te_thickness_ratio / (10.0 * t))

    upper: list[tuple[float, float]] = []
    lower: list[tuple[float, float]] = []

    for i in range(n_points + 1):
        # Cosine spacing clusters points smoothly at leading and trailing edges
        beta = math.pi * i / n_points
        xi = 0.5 * (1.0 - math.cos(beta))

        # Half-thickness distribution
        yt = 5.0 * t * (
            0.2969 * math.sqrt(xi)
            - 0.1260 * xi
            - 0.3516 * (xi ** 2)
            + 0.2843 * (xi ** 3)
            + a4 * (xi ** 4)
        )

        # Mean camber line and slope
        if m == 0.0 or p == 0.0:
            yc = 0.0
            dyc_dx = 0.0
        elif xi < p:
            yc = (m / (p ** 2)) * (2.0 * p * xi - xi ** 2)
            dyc_dx = (2.0 * m / (p ** 2)) * (p - xi)
        else:
            yc = (m / ((1.0 - p) ** 2)) * ((1.0 - 2.0 * p) + 2.0 * p * xi - xi ** 2)
            dyc_dx = (2.0 * m / ((1.0 - p) ** 2)) * (p - xi)

        theta = math.atan(dyc_dx)
        sin_t = math.sin(theta)
        cos_t = math.cos(theta)

        if i == 0:
            upper.append((0.0, 0.0))
            lower.append((0.0, 0.0))
        else:
            xu = xi - yt * sin_t
            zu = yc + yt * cos_t
            xl = xi + yt * sin_t
            zl = yc - yt * cos_t
            upper.append((xu, zu))
            lower.append((xl, zl))

    return upper, lower


def transform_section_point(
    x_norm: float,
    z_norm: float,
    eta: float,
) -> Vector:
    """
    Map a normalized 2D airfoil coordinate (x_norm, z_norm) at span fraction
    eta in [0, 1] to 3D world coordinates (X, Y, Z).
    """
    y = eta * SEMI_SPAN
    chord = ROOT_CHORD + eta * (TIP_CHORD - ROOT_CHORD)

    # Reference line (quarter-chord) position in X and Z
    x_ref_root = REF_CHORD * ROOT_CHORD
    x_ref = x_ref_root + y * math.tan(math.radians(SWEEP_DEG))
    z_ref = y * math.tan(math.radians(DIHEDRAL_DEG))

    # Local coordinates relative to the reference chord point
    dx = (x_norm - REF_CHORD) * chord
    dz = z_norm * chord

    # Local incidence + twist angle (+ = nose up, i.e., LE moves +Z, TE moves -Z)
    # Corresponds to a positive right-hand rotation around +Y.
    angle = math.radians(ROOT_INCIDENCE_DEG + eta * TWIST_DEG)
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)

    x_rot = dx * cos_a + dz * sin_a
    z_rot = -dx * sin_a + dz * cos_a

    return Vector((x_ref + x_rot, y, z_ref + z_rot))


# =============================================================================
# Blender Mesh Construction
# =============================================================================
def clear_scene() -> None:
    """Reset the Blender scene to a clean state with metric units."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.length_unit = "METERS"
    scene.unit_settings.scale_length = 1.0


def build_wing_mesh() -> bpy.types.Object:
    """Build a watertight, manifold 3D wing mesh with structured root/tip caps."""
    upper_2d, lower_2d = generate_naca4_section(
        NACA_CODE,
        N_AIRFOIL_POINTS,
        TE_THICKNESS_RATIO,
    )
    n_pts = N_AIRFOIL_POINTS

    # Closed airfoil profile vertex order (2 * n_pts vertices per spanwise station):
    #   index 0            : Leading edge (shared)
    #   index 1 .. n_pts   : Upper surface from LE to upper TE
    #   index n_pts+1 .. 2*n_pts-1 : Lower surface from lower TE back to LE
    profile_2d: list[tuple[float, float]] = [upper_2d[0]]
    profile_2d.extend(upper_2d[1:])               # n_pts vertices (1 .. n_pts)
    profile_2d.extend(reversed(lower_2d[1:]))     # n_pts - 1 vertices (n_pts+1 .. 2*n_pts-1)
    # Wait: lower_2d[n_pts] IS included as index n_pts+1 (lower TE),
    # and lower_2d[1] is index 2*n_pts-1 (just before LE).
    # Let's verify count: 1 + n_pts + n_pts = 2*n_pts + 1?
    # Note: lower_2d has length n_pts + 1 (indices 0..n_pts), so lower_2d[1:] has length n_pts!
    # Therefore profile_2d has length 1 + n_pts + n_pts = 2 * n_pts + 1.
    n_loop = len(profile_2d)

    bm = bmesh.new()

    # Spanwise stations: slight clustering near root and tip is optional;
    # here we use uniform spacing for consistent aspect ratio across the span.
    stations: list[list[bmesh.types.BMVert]] = []
    for j in range(N_SPAN_SEGMENTS + 1):
        eta = j / N_SPAN_SEGMENTS
        ring: list[bmesh.types.BMVert] = []
        for x_norm, z_norm in profile_2d:
            co = transform_section_point(x_norm, z_norm, eta)
            ring.append(bm.verts.new(co))
        stations.append(ring)

    bm.verts.ensure_lookup_table()

    # 1. Lofted wing skin (upper surface, blunt trailing edge, lower surface)
    #    k == n_pts connects upper TE (index n_pts) to lower TE (index n_pts + 1).
    for j in range(N_SPAN_SEGMENTS):
        r0 = stations[j]
        r1 = stations[j + 1]
        for k in range(n_loop):
            k_next = (k + 1) % n_loop
            face = bm.faces.new((r0[k], r0[k_next], r1[k_next], r1[k]))
            face.material_index = REGION_TE if k == n_pts else REGION_SKIN

    # Helper to access upper/lower vertex indices in a ring:
    #   LE        = 0
    #   upper[i]  = i                    for i in 1 .. n_pts
    #   lower[i]  = 2 * n_pts + 1 - i    for i in 1 .. n_pts
    # Check:
    #   lower[n_pts] = n_pts + 1 (right after upper[n_pts] = n_pts -> trailing edge!)
    #   lower[1]     = 2 * n_pts = n_loop - 1 (right before LE = 0!)
    def add_structured_cap(
        ring: list[bmesh.types.BMVert],
        flip: bool,
        region_idx: int,
    ) -> None:
        # Leading-edge triangle
        tri = (ring[0], ring[1], ring[n_loop - 1])
        face = bm.faces.new(tuple(reversed(tri)) if flip else tri)
        face.material_index = region_idx

        # Structured quads from LE toward TE
        for i in range(1, n_pts):
            u0 = ring[i]
            u1 = ring[i + 1]
            l1 = ring[n_loop - (i + 1)]
            l0 = ring[n_loop - i]
            quad = (u0, u1, l1, l0)
            face = bm.faces.new(tuple(reversed(quad)) if flip else quad)
            face.material_index = region_idx

    # 2. Root cap at y = 0 (normal pointing -Y) and tip cap at y = SEMI_SPAN (normal pointing +Y)
    add_structured_cap(stations[0], flip=False, region_idx=REGION_ROOT)
    add_structured_cap(stations[-1], flip=True, region_idx=REGION_TIP)

    # Recalculate face normals consistently outward
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)

    # Validate mesh topology before writing
    non_manifold_edges = [e for e in bm.edges if not e.is_manifold]
    boundary_edges = [e for e in bm.edges if e.is_boundary]
    non_contiguous_edges = [e for e in bm.edges if not e.is_contiguous]
    zero_area_faces = [f for f in bm.faces if f.calc_area() <= 1e-12]
    volume = bm.calc_volume(signed=True)

    print("=== Mesh Validation ===")
    print(f"Vertices            : {len(bm.verts)}")
    print(f"Edges               : {len(bm.edges)}")
    print(f"Faces               : {len(bm.faces)}")
    print(f"Non-manifold edges  : {len(non_manifold_edges)}")
    print(f"Boundary edges      : {len(boundary_edges)}")
    print(f"Non-contiguous edges: {len(non_contiguous_edges)}")
    print(f"Zero-area faces     : {len(zero_area_faces)}")
    print(f"Signed volume       : {volume:.6f} m^3")

    if non_manifold_edges or boundary_edges or non_contiguous_edges or zero_area_faces:
        bm.free()
        raise RuntimeError("Mesh validation failed: geometry is not watertight/manifold!")

    if volume <= 0.0:
        # Flip normals if signed volume came out negative
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
        volume = bm.calc_volume(signed=True)
        print(f"Flipped normals -> Signed volume: {volume:.6f} m^3")

    mesh = bpy.data.meshes.new(OBJECT_NAME)
    bm.to_mesh(mesh)
    bm.free()

    # Register one material slot per STL region (index order matches REGION_NAMES)
    for reg_name in REGION_NAMES:
        mat = bpy.data.materials.new(name=reg_name)
        mesh.materials.append(mat)

    mesh.update()

    wing_obj = bpy.data.objects.new(OBJECT_NAME, mesh)
    bpy.context.collection.objects.link(wing_obj)

    # Set flat shading on caps/TE and smooth shading along wing skin for viewport clarity
    # (does not affect STL geometry, which stores pure triangle facets)
    for poly in mesh.polygons:
        poly.use_smooth = False

    return wing_obj


def add_scene_lighting_and_camera() -> None:
    """Add a clean camera and sun light so wing.blend opens nicely in Blender."""
    scene = bpy.context.scene

    # Sun light
    light_data = bpy.data.lights.new(name="Sun", type="SUN")
    light_data.energy = 3.0
    light_obj = bpy.data.objects.new(name="Sun", object_data=light_data)
    light_obj.location = (2.0, -2.0, 4.0)
    light_obj.rotation_euler = (math.radians(35.0), math.radians(15.0), math.radians(30.0))
    bpy.context.collection.objects.link(light_obj)

    # Camera framed on the half-wing
    cam_data = bpy.data.cameras.new(name="Camera")
    cam_data.lens = 50.0
    cam_obj = bpy.data.objects.new(name="Camera", object_data=cam_data)
    cam_obj.location = (-2.2, 3.2, 1.4)
    target = Vector((0.30, 1.0, 0.04))
    direction = target - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(cam_obj)
    scene.camera = cam_obj


def export_ascii_stl(wing_obj: bpy.types.Object, filepath: str) -> None:
    """
    Export the wing mesh as a multi-region OpenFOAM-compatible ASCII STL
    (1:1 world coordinates), writing one `solid <region>` block per region in
    REGION_NAMES so snappyHexMesh can apply per-region refinement and layers.
    """
    mesh = wing_obj.data
    mesh.calc_loop_triangles()

    world_mat = wing_obj.matrix_world
    world_verts = [world_mat @ v.co for v in mesh.vertices]

    triangles_by_region: dict[int, list[tuple[Vector, Vector, Vector]]] = {
        idx: [] for idx in range(len(REGION_NAMES))
    }

    for tri in mesh.loop_triangles:
        v0, v1, v2 = (world_verts[i] for i in tri.vertices)
        triangles_by_region[tri.material_index].append((v0, v1, v2))

    print("=== Multi-Region STL Export ===")
    with open(filepath, "w", encoding="utf-8", newline="\n") as f:
        for idx, reg_name in enumerate(REGION_NAMES):
            tris = triangles_by_region[idx]
            if not tris:
                raise RuntimeError(f"STL region {reg_name!r} has no triangles!")
            print(f"  solid {reg_name:<10s}: {len(tris):6d} triangles")
            f.write(f"solid {reg_name}\n")
            for v0, v1, v2 in tris:
                normal = (v1 - v0).cross(v2 - v0)
                length = normal.length
                if length <= 1e-15:
                    raise RuntimeError(f"Degenerate triangle found in region {reg_name!r}")
                normal /= length
                f.write(f"facet normal {normal.x:.8g} {normal.y:.8g} {normal.z:.8g}\n")
                f.write(" outer loop\n")
                f.write(f"  vertex {v0.x:.8g} {v0.y:.8g} {v0.z:.8g}\n")
                f.write(f"  vertex {v1.x:.8g} {v1.y:.8g} {v1.z:.8g}\n")
                f.write(f"  vertex {v2.x:.8g} {v2.y:.8g} {v2.z:.8g}\n")
                f.write(" endloop\n")
                f.write("endfacet\n")
            f.write(f"endsolid {reg_name}\n")


def report_bounding_box(wing_obj: bpy.types.Object) -> None:
    """Print exact bounding box and derived aerodynamic reference quantities."""
    coords = [wing_obj.matrix_world @ v.co for v in wing_obj.data.vertices]
    xs = [c.x for c in coords]
    ys = [c.y for c in coords]
    zs = [c.z for c in coords]

    taper = TIP_CHORD / ROOT_CHORD
    mean_geom_chord = 0.5 * (ROOT_CHORD + TIP_CHORD)
    mac = (2.0 / 3.0) * ROOT_CHORD * (1.0 + taper + taper ** 2) / (1.0 + taper)
    s_half = mean_geom_chord * SEMI_SPAN
    aspect_ratio = ((2.0 * SEMI_SPAN) ** 2) / (2.0 * s_half)

    print("=== Geometry Summary ===")
    print(f"X range (streamwise): [{min(xs):.6f}, {max(xs):.6f}] m (dx = {max(xs) - min(xs):.6f} m)")
    print(f"Y range (spanwise)  : [{min(ys):.6f}, {max(ys):.6f}] m (dy = {max(ys) - min(ys):.6f} m)")
    print(f"Z range (lift/up)   : [{min(zs):.6f}, {max(zs):.6f}] m (dz = {max(zs) - min(zs):.6f} m)")
    print(f"Taper ratio lambda  : {taper:.4f}")
    print(f"Half-wing area S/2  : {s_half:.4f} m^2 (full S = {2.0 * s_half:.4f} m^2)")
    print(f"Mean geom. chord c  : {mean_geom_chord:.4f} m (MAC = {mac:.4f} m)")
    print(f"Aspect ratio AR     : {aspect_ratio:.4f}")


def main() -> None:
    clear_scene()
    wing_obj = build_wing_mesh()
    add_scene_lighting_and_camera()
    report_bounding_box(wing_obj)

    # Save Blender scene
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUTPUT_PATH)
    print(f"Saved Blender file: {BLEND_OUTPUT_PATH}")

    # Export ASCII STL for snappyHexMesh
    export_ascii_stl(wing_obj, STL_OUTPUT_PATH)
    print(f"Exported ASCII STL: {STL_OUTPUT_PATH}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
