# SPDX-License-Identifier: MPL-2.0
"""Exercise real Blender datablocks from separately exported scientific data."""

from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.metadata
import importlib.util
import json
import platform
import struct
from pathlib import Path
from types import SimpleNamespace


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    import bpy

    import csr_polyline_view as consumer

    if bpy.app.version != (4, 5, 3):
        raise RuntimeError("This qualification profile requires Blender 4.5.3")
    if any(importlib.util.find_spec(name) is not None
           for name in ("geodesic_testbed", "sensitivity")):
        raise RuntimeError("Native viewer environment must not contain scientific providers")
    checks = ["scientific-providers-absent"]

    def require(condition, name):
        if not condition:
            raise AssertionError(name)
        checks.append(name)

    def counts():
        return len(bpy.data.objects), len(bpy.data.meshes), len(bpy.data.collections)

    def float32(value):
        return struct.unpack("f", struct.pack("f", value))[0]

    before = counts()
    collection = bpy.data.collections.new("CSR qualification collection")
    bpy.context.scene.collection.children.link(collection)
    sentinel_mesh = bpy.data.meshes.new("CSR sentinel")
    sentinel = bpy.data.objects.new("CSR sentinel", sentinel_mesh)
    collection.objects.link(sentinel)
    baseline = counts()
    created = []
    results = []
    fixture_digests = {}

    def remove(obj):
        mesh = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(mesh)

    try:
        for filename, curvature in (("plane.json", 0), ("sphere.json", 1),
                                    ("hyperbolic.json", -1)):
            raw = (args.fixtures / filename).read_bytes()
            fixture_digests[filename] = hashlib.sha256(raw).hexdigest()
            view = consumer.loads_view(raw.decode("utf-8"))
            require(view["curvature"] == curvature and len(view["positions"]) == 101,
                    f"{curvature}:fixture-profile")
            source = copy.deepcopy(view["positions"])
            retained = copy.deepcopy(view)
            obj = consumer.create_blender_polyline(
                view, name=sentinel.name, collection=collection,
            )
            created.append(obj)
            actual = [list(vertex.co) for vertex in obj.data.vertices]
            expected = [[float32(value) for value in point] for point in source]
            require(actual == expected, f"{curvature}:real-vertex-readback")
            require(len(obj.data.edges) == 100 and len(obj.data.polygons) == 0,
                    f"{curvature}:wire-topology")
            edges = [tuple(edge.vertices) for edge in obj.data.edges]
            require(edges == [(i, i + 1) for i in range(100)], f"{curvature}:edge-order")
            require(obj.name != sentinel.name and collection.objects.get(sentinel.name) == sentinel,
                    f"{curvature}:name-collision-does-not-replace")
            require(obj["csr_source_result_id"] == f"caller-result-{curvature}"
                    and obj["csr_role"] == "visualization-only"
                    and obj["csr_coordinates"] == view["coordinates"]
                    and obj["csr_units"] == view["units"], f"{curvature}:metadata")
            require(view == retained, f"{curvature}:input-unchanged")
            results.append({
                "curvature": curvature, "vertices": len(actual), "edges": len(edges),
                "max_float32_display_error": max(
                    abs(a - b) for p, q in zip(actual, source, strict=True)
                    for a, b in zip(p, q, strict=True)
                ),
            })
            remove(created.pop())
            require(counts() == baseline, f"{curvature}:scoped-cleanup")

        view = consumer.loads_view((args.fixtures / "plane.json").read_text(encoding="utf-8"))
        view["source_result_id"] = None
        obj = consumer.create_blender_polyline(view, collection=collection)
        created.append(obj)
        require("csr_source_result_id" not in obj, "missing-reference-not-invented")
        remove(created.pop())

        invalid = copy.deepcopy(view)
        invalid["role"] = "verified"
        try:
            consumer.create_blender_polyline(invalid, collection=collection)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid view was accepted")
        require(counts() == baseline, "invalid-view-no-datablock-side-effects")

        def fail_link(_obj):
            raise RuntimeError("intentional link failure")

        try:
            consumer.create_blender_polyline(view, collection=SimpleNamespace(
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
        "engine_numpy": importlib.metadata.version("numpy"),
        "scientific_providers_installed": False,
        "consumer_sha256": hashlib.sha256(Path(consumer.__file__).read_bytes()).hexdigest(),
        "fixture_sha256": fixture_digests, "checks": checks, "results": results,
    }
    text = json.dumps(report, indent=2, allow_nan=False) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(text)
    print(text)


if __name__ == "__main__":
    main()
