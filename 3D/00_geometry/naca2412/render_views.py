"""
Headless Blender script to render standard engineering views of wing.blend:
  - view_xy.png : Top orthographic view (X/Y plane, looking from +Z)
  - view_xz.png : Side orthographic view (X/Z plane, looking from -Y at root)
  - view_yz.png : Front orthographic view (Y/Z plane, looking from -X at leading edge)
  - view_3d.png : 3D perspective view looking from (-X, -Y, +Z) toward the wing

A color-coded RGB coordinate triad is temporarily placed at the origin (0, 0, 0)
for orientation reference (Red = +X, Green = +Y, Blue = +Z). wing.blend is not modified.

Usage:
  blender --background wing.blend --python render_views.py
"""

from __future__ import annotations

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

# =============================================================================
# Render Configuration
# =============================================================================
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(SCRIPT_DIR, "renders")
WING_OBJECT_NAME = "wing"

RESOLUTION_X = 2560
RESOLUTION_Y = 1440
AXIS_LENGTH = 0.25          # Length of RGB origin axis arrows [m]
AXIS_RADIUS = 0.004         # Shaft radius of RGB origin axis arrows [m]


def get_object_bounds(obj: bpy.types.Object) -> tuple[Vector, Vector, Vector, Vector]:
    """Return (min_co, max_co, center, size) of an object in world coordinates."""
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    min_co = Vector((
        min(c.x for c in corners),
        min(c.y for c in corners),
        min(c.z for c in corners),
    ))
    max_co = Vector((
        max(c.x for c in corners),
        max(c.y for c in corners),
        max(c.z for c in corners),
    ))
    center = 0.5 * (min_co + max_co)
    size = max_co - min_co
    return min_co, max_co, center, size


def add_axis_arrow(
    name: str,
    direction: Vector,
    color: tuple[float, float, float, float],
    length: float = AXIS_LENGTH,
    radius: float = AXIS_RADIUS,
) -> bpy.types.Object:
    """Create a simple cylinder+cone arrow along `direction` starting at the origin."""
    bm = bmesh.new()
    shaft_len = length * 0.80
    head_len = length * 0.20

    # Build arrow along +Z, then rotate to `direction`
    bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=16,
        radius1=radius,
        radius2=radius,
        depth=shaft_len,
    )
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0.0, 0.0, shaft_len * 0.5)))

    res = bmesh.ops.create_cone(
        bm,
        cap_ends=True,
        cap_tris=False,
        segments=16,
        radius1=radius * 2.6,
        radius2=0.0,
        depth=head_len,
    )
    bmesh.ops.translate(bm, verts=res["verts"], vec=Vector((0.0, 0.0, shaft_len + head_len * 0.5)))

    rot_quat = Vector((0.0, 0.0, 1.0)).rotation_difference(direction.normalized())
    bmesh.ops.rotate(bm, verts=bm.verts, matrix=rot_quat.to_matrix())

    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    obj.color = color
    bpy.context.collection.objects.link(obj)
    return obj


def setup_workbench_render() -> None:
    """Configure fast, crisp technical CAD-style Workbench rendering."""
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = RESOLUTION_X
    scene.render.resolution_y = RESOLUTION_Y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.film_transparent = False

    # Light background
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.96, 0.96, 0.97)

    # Technical shading with subtle cavity and silhouette outline
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "OBJECT"
    shading.show_cavity = True
    shading.show_object_outline = True
    shading.object_outline_color = (0.15, 0.18, 0.22)

    # Standard color management so background stays clean white/light-grey
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"


def create_or_get_camera() -> bpy.types.Object:
    """Create a dedicated render camera and make it active."""
    cam_data = bpy.data.cameras.new(name="RenderCamera")
    cam_data.clip_start = 0.01
    cam_data.clip_end = 100.0
    cam_obj = bpy.data.objects.new(name="RenderCamera", object_data=cam_data)
    bpy.context.collection.objects.link(cam_obj)
    bpy.context.scene.camera = cam_obj
    return cam_obj


def point_camera(
    cam_obj: bpy.types.Object,
    location: Vector,
    target: Vector,
    up_vector: Vector,
) -> None:
    """Position and aim `cam_obj` at `target` with explicit world up direction."""
    cam_obj.location = location
    forward = (target - location).normalized()
    # Camera local axes: -Z = forward, +X = right, +Y = up
    right = forward.cross(up_vector).normalized()
    cam_up = right.cross(forward).normalized()

    rot_mat = cam_obj.matrix_world.to_3x3()
    rot_mat.col[0] = right
    rot_mat.col[1] = cam_up
    rot_mat.col[2] = -forward
    cam_obj.rotation_euler = rot_mat.to_euler()


def render_view(cam_obj: bpy.types.Object, filepath: str) -> None:
    """Render the active scene to `filepath`."""
    scene = bpy.context.scene
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {filepath}")


def main() -> None:
    wing_obj = bpy.data.objects.get(WING_OBJECT_NAME)
    if wing_obj is None:
        raise RuntimeError(f"Object {WING_OBJECT_NAME!r} not found in current .blend file.")

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    setup_workbench_render()

    # Give the wing a clean neutral steel-grey tone
    wing_obj.color = (0.70, 0.75, 0.82, 1.0)

    # Add temporary RGB origin triad (+X red, +Y green, +Z blue)
    add_axis_arrow("Axis_X", Vector((1.0, 0.0, 0.0)), (0.85, 0.15, 0.15, 1.0))
    add_axis_arrow("Axis_Y", Vector((0.0, 1.0, 0.0)), (0.15, 0.72, 0.22, 1.0))
    add_axis_arrow("Axis_Z", Vector((0.0, 0.0, 1.0)), (0.15, 0.38, 0.88, 1.0))

    min_co, max_co, center, size = get_object_bounds(wing_obj)
    cam_obj = create_or_get_camera()
    cam_data = cam_obj.data
    aspect = RESOLUTION_X / RESOLUTION_Y

    # Helper to compute ortho_scale so width & height both fit with margin
    def calc_ortho_scale(span_horizontal: float, span_vertical: float, margin: float = 1.25) -> float:
        return max(span_horizontal, span_vertical * aspect) * margin

    # 1. X/Y view (Top planform, looking from +Z toward -Z; +Y right, -X up so nose is at top)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = calc_ortho_scale(size.y, size.x, margin=1.22)
    point_camera(
        cam_obj,
        location=Vector((center.x, center.y, max_co.z + 5.0)),
        target=center,
        up_vector=Vector((-1.0, 0.0, 0.0)),
    )
    render_view(cam_obj, os.path.join(OUTPUT_DIR, "view_xy.png"))

    # 2. X/Z view (Side airfoil view, looking from -Y toward +Y; +X right, +Z up)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = calc_ortho_scale(size.x, max(size.z, AXIS_LENGTH), margin=1.30)
    xz_target = Vector((center.x, center.y, max(center.z, 0.05)))
    point_camera(
        cam_obj,
        location=Vector((xz_target.x, min_co.y - 5.0, xz_target.z)),
        target=xz_target,
        up_vector=Vector((0.0, 0.0, 1.0)),
    )
    render_view(cam_obj, os.path.join(OUTPUT_DIR, "view_xz.png"))

    # 3. Y/Z view (Front view, looking from -X toward +X; +Z up)
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = calc_ortho_scale(size.y, max(size.z, AXIS_LENGTH), margin=1.22)
    yz_target = Vector((center.x, center.y, max(center.z, 0.05)))
    point_camera(
        cam_obj,
        location=Vector((min_co.x - 5.0, yz_target.y, yz_target.z)),
        target=yz_target,
        up_vector=Vector((0.0, 0.0, 1.0)),
    )
    render_view(cam_obj, os.path.join(OUTPUT_DIR, "view_yz.png"))

    # 4. 3D perspective view looking from (-X, -Y, +Z) toward the wing
    cam_data.type = "PERSP"
    cam_data.lens = 50.0
    cam_loc_3d = Vector((-1.7, -1.5, 0.85))
    target_3d = Vector((center.x, center.y * 0.92, center.z))
    point_camera(
        cam_obj,
        location=cam_loc_3d,
        target=target_3d,
        up_vector=Vector((0.0, 0.0, 1.0)),
    )
    render_view(cam_obj, os.path.join(OUTPUT_DIR, "view_3d.png"))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(1)
