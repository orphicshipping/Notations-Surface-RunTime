# SPDX-License-Identifier: MPL-2.0
"""Blender executable smoke with the portable module on its script path.

blender --background --python-exit-code 1 --python examples/engines/blender_smoke.py -- view.json
The supplied JSON must be exported separately by the scientific provider.
"""

import sys
from pathlib import Path

import bpy

from csr_polyline_view import create_blender_polyline, loads_view

if "--" not in sys.argv or len(sys.argv[sys.argv.index("--") + 1:]) != 1:
    raise ValueError("Supply exactly one exported JSON file after --")
view = loads_view(Path(sys.argv[-1]).read_text(encoding="utf-8"))
obj = create_blender_polyline(view, name="CSR native smoke")
try:
    assert len(obj.data.vertices) == len(view["positions"])
    assert len(obj.data.edges) == len(view["positions"]) - 1
    assert len(obj.data.polygons) == 0
    assert obj["csr_role"] == "visualization-only"
finally:
    mesh = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.meshes.remove(mesh)
print("CSR Blender native smoke passed")
