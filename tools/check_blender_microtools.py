# SPDX-License-Identifier: MPL-2.0
"""Exercise real Blender datablocks; fail rather than skip when bpy is absent."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path
from types import SimpleNamespace


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    import bpy
    import numpy as np

    import geodesic_testbed.blender_view as consumer
    import geodesic_testbed.numpy_api as geometry
    import geodesic_testbed.polyline_view as transport

    if bpy.app.version != (4, 5, 3):
        raise RuntimeError("This qualification profile requires Blender 4.5.3")
    checks = []

    def require(condition, name):
        if not condition:
            raise AssertionError(name)
        checks.append(name)

    def counts():
        return len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.collections)

    before = counts()
    collection = bpy.data.collections.new("CSR qualification collection")
    bpy.context.scene.collection.children.link(collection)
    sentinel_mesh = bpy.data.meshes.new("CSR sentinel")
    sentinel = bpy.data.objects.new("CSR sentinel", sentinel_mesh)
    collection.objects.link(sentinel)
    baseline = counts()
    created = []
    results = []

    def remove(obj):
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(mesh)

    try:
        for curvature in (0, 1, -1):
            path = geometry.sample_geodesic(curvature, np.linspace(0.0, 2.0, 101))
            source = path.positions.copy()
            reference = f"caller-result-{curvature}"
            view = transport.loads_view(transport.dumps_view(
                transport.to_polyline_view(path, source_result_id=reference),
            ))
            retained = copy.deepcopy(view)
            obj = consumer.create_polyline(view, name=sentinel.name, collection=collection)
            created.append(obj)
            actual = np.empty(path.positions.size, dtype=np.float64)
            obj.data.vertices.foreach_get("co", actual)
            actual = actual.reshape((-1, 3))
            expected = source.astype(np.float32).astype(np.float64)
            np.testing.assert_array_equal(actual, expected)
            checks.append(f"{curvature}:real-vertex-readback")
            require(len(obj.data.edges) == 100 and len(obj.data.polygons) == 0,
                    f"{curvature}:wire-topology")
            edges = [tuple(edge.vertices) for edge in obj.data.edges]
            require(edges == [(i, i + 1) for i in range(100)], f"{curvature}:edge-order")
            require(obj.name != sentinel.name and collection.objects.get(sentinel.name) == sentinel,
                    f"{curvature}:name-collision-does-not-replace")
            require(obj["csr_source_result_id"] == reference
                    and obj["csr_role"] == "visualization-only"
                    and obj["csr_coordinates"] == view["coordinates"]
                    and obj["csr_units"] == view["units"], f"{curvature}:metadata")
            np.testing.assert_array_equal(path.positions, source)
            require(view == retained, f"{curvature}:input-unchanged")
            results.append({
                "curvature": curvature, "vertices": len(actual), "edges": len(edges),
                "max_float32_display_error": float(np.max(np.abs(actual - source))),
            })
            remove(created.pop())
            require(counts() == baseline, f"{curvature}:scoped-cleanup")

        view = transport.to_polyline_view(geometry.sample_geodesic(0, [0.0, 1.0]))
        obj = consumer.create_polyline(view, collection=collection)
        created.append(obj)
        require("csr_source_result_id" not in obj, "missing-reference-not-invented")
        remove(created.pop())

        invalid = copy.deepcopy(view)
        invalid["role"] = "verified"
        try:
            consumer.create_polyline(invalid, collection=collection)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid view was accepted")
        require(counts() == baseline, "invalid-view-no-datablock-side-effects")

        def fail_link(_obj):
            raise RuntimeError("intentional link failure")

        try:
            consumer.create_polyline(view, collection=SimpleNamespace(
                objects=SimpleNamespace(link=fail_link),
            ))
        except RuntimeError as exc:
            require(str(exc) == "intentional link failure", "real-allocation-link-refusal")
        else:
            raise AssertionError("link failure was hidden")
        require(counts() == baseline, "real-allocation-failure-cleanup")
    finally:
        for obj in created:
            remove(obj)
        remove(sentinel)
        bpy.data.collections.remove(collection)
    require(counts() == before, "original-scene-datablocks-preserved")
    report = {
        "scope": "native-blender-datablocks; no rendered-image or physical validation",
        "status": "passed", "blender": bpy.app.version_string,
        "python": platform.python_version(), "platform": platform.platform(),
        "numpy": np.__version__,
        "csr_package_version": importlib.metadata.version("curved-surface-geodesic-sensitivity"),
        "provider_files_sha256": {
            module.__name__: hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
            for module in (consumer, geometry, transport)
        },
        "checks": checks, "results": results,
    }
    text = json.dumps(report, indent=2, allow_nan=False) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(text)
    print(text)


if __name__ == "__main__":
    main()
