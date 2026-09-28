# SPDX-License-Identifier: MPL-2.0
"""Run with Blender's Python and the repository package on PYTHONPATH.

blender --background --python-exit-code 1 --python examples/engines/blender_smoke.py
Missing bpy is a failure, not a skipped/passing engine qualification.
"""
import bpy

from geodesic_testbed.blender_view import create_polyline
from geodesic_testbed.numpy_api import sample_geodesic
from geodesic_testbed.polyline_view import to_polyline_view

view = to_polyline_view(sample_geodesic(1, [0.0, 0.5, 1.0]))
obj = create_polyline(view, name="CSR native smoke")
assert len(obj.data.vertices) == 3
assert len(obj.data.edges) == 2
assert len(obj.data.polygons) == 0
assert obj["csr_role"] == "visualization-only"
assert "csr_source_result_id" not in obj
mesh = obj.data
bpy.data.objects.remove(obj, do_unlink=True)
bpy.data.meshes.remove(mesh)
print("CSR Blender native smoke passed")
