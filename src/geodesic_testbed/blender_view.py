# SPDX-License-Identifier: MPL-2.0
"""Optional Blender mesh consumer; importing this module never imports bpy."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from .polyline_view import validate_view


def create_polyline(view: Mapping[str, Any], *, name: str = "CSR reference path", collection=None):
    """Create a separate wire object; never overwrite an object or mutate samples.

    Must run on Blender's main thread. The object uses identity coordinates;
    display transforms belong to the caller. This is not a Geometry Nodes node,
    scene-state writer, collision shape, or shortest-path solver.
    """
    points = validate_view(view)
    if not isinstance(name, str) or not name.strip():
        raise ValueError("name must be a nonempty string")
    try:
        import bpy
    except ImportError as exc:
        raise RuntimeError("create_polyline must run inside Blender with bpy available") from exc
    target = bpy.context.collection if collection is None else collection
    mesh = bpy.data.meshes.new(name)
    obj = None
    try:
        mesh.from_pydata(points.tolist(), [(i, i + 1) for i in range(len(points) - 1)], [])
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        obj["csr_view_format"] = view["format"]
        obj["csr_role"] = view["role"]
        obj["csr_geometry"] = view["geometry"]
        obj["csr_coordinates"] = view["coordinates"]
        obj["csr_units"] = view["units"]
        if view["source_result_id"] is not None:
            obj["csr_source_result_id"] = view["source_result_id"]
        target.objects.link(obj)
        return obj
    except Exception:
        if obj is not None:
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(mesh)
        raise
