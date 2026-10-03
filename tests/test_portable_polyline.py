# SPDX-License-Identifier: MPL-2.0
"""Standalone consumer tests do not require or import the scientific provider."""

import ast
import copy
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import csr_polyline_view as portable


def fixture():
    return {
        "format": portable.FORMAT, "role": "visualization-only",
        "coordinates": "csr-ambient-x0-x1-x2", "units": "model-unit",
        "geometry": "euclidean-plane", "curvature": 0.0,
        "source_result_id": None, "arc_lengths": [0.0, 1.0],
        "positions": [[0.0, 0.0, 1.0], [1.0, 0.0, 1.0]],
    }


def test_standalone_import_and_json_read_with_site_packages_disabled(tmp_path):
    module = Path(portable.__file__)
    code = (
        "import sys; sys.path.insert(0, sys.argv[1]); "
        "import csr_polyline_view as p; "
        "v=p.loads_view(sys.argv[2]); "
        "assert len(v['positions'])==2; "
        "assert not {'numpy','bpy','geodesic_testbed','sensitivity'} & set(sys.modules)"
    )
    subprocess.run([sys.executable, "-I", "-S", "-c", code, str(module.parent),
                    json.dumps(fixture())], cwd=tmp_path, check=True)


def test_independent_plain_positions_and_roundtrip():
    view = fixture()
    before = copy.deepcopy(view)
    result = portable.validate_view(view)
    result[0][0] = 99
    assert view == before
    assert portable.loads_view(portable.dumps_view(view)) == view


@pytest.mark.parametrize("bad", [True, "1", None, float("nan"), float("inf"), 10**400])
@pytest.mark.parametrize("location", ["curvature", "position", "arclength"])
def test_mixed_numeric_bad_values_refused(bad, location):
    view = fixture()
    if location == "curvature":
        view["curvature"] = bad
    elif location == "position":
        view["positions"][1][0] = bad
    else:
        view["arc_lengths"][1] = bad
    with pytest.raises(ValueError):
        portable.validate_view(view)


@pytest.mark.parametrize("field,value", [
    ("format", "other"), ("role", "verified"), ("coordinates", "world"),
    ("units", "m"), ("geometry", "sphere"), ("curvature", 2),
    ("source_result_id", " "), ("source_result_id", "x" * 513),
    ("source_result_id", 1), ("positions", []),
    ("positions", [[0, 0, 1]]), ("positions", [[0, 0], [1, 1]]),
    ("positions", [[0, 0, 1], [1e39, 0, 1]]),
    ("arc_lengths", [0, 0]), ("arc_lengths", [1, 0]),
    ("arc_lengths", [-1, 0]), ("arc_lengths", [0]),
])
def test_contract_refusals(field, value):
    view = fixture()
    view[field] = value
    with pytest.raises(ValueError):
        portable.validate_view(view)


@pytest.mark.parametrize("text", [
    '[]', '{"a":1,"a":2}', '{"x":NaN}', '{"x":Infinity}',
    '[' * 2000 + ']' * 2000,
])
def test_ambiguous_or_deep_json_refused(text):
    with pytest.raises(ValueError):
        portable.loads_view(text)


def test_bounds_are_applied_before_engine_loading():
    view = fixture()
    view["positions"] = [[0, 0, 1]] * (portable.MAX_POINTS + 1)
    with pytest.raises(ValueError, match="100000"):
        portable.validate_view(view)
    with pytest.raises(ValueError, match="16 MiB"):
        portable.loads_view(" " * (portable.MAX_JSON_BYTES + 1))


def test_unknown_and_missing_fields_refused():
    view = fixture()
    view["execute"] = "not a script"
    with pytest.raises(ValueError):
        portable.validate_view(view)
    view = fixture()
    del view["source_result_id"]
    with pytest.raises(ValueError):
        portable.validate_view(view)


def test_optional_blender_missing_is_explicit(monkeypatch):
    monkeypatch.setitem(sys.modules, "bpy", None)
    with pytest.raises(RuntimeError, match="inside Blender"):
        portable.create_blender_polyline(fixture())


def test_blender_allocation_and_cleanup_with_mocked_boundary(monkeypatch):
    mesh, target = Mock(), Mock()
    obj = {}
    api = SimpleNamespace(data=SimpleNamespace(meshes=Mock(), objects=Mock()),
                          context=SimpleNamespace(collection=target))
    api.data.meshes.new.return_value = mesh
    api.data.objects.new.return_value = obj
    monkeypatch.setitem(sys.modules, "bpy", api)
    assert portable.create_blender_polyline(fixture()) is obj
    assert "csr_source_result_id" not in obj
    mesh.from_pydata.assert_called_once_with(fixture()["positions"], [(0, 1)], [])
    target.objects.link.side_effect = RuntimeError("failed")
    with pytest.raises(RuntimeError, match="failed"):
        portable.create_blender_polyline(fixture())
    api.data.objects.remove.assert_called_once_with(obj, do_unlink=True)
    api.data.meshes.remove.assert_called_once_with(mesh)


def test_module_has_no_scientific_imports():
    tree = ast.parse(Path(portable.__file__).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            names = [node.module or ""]
        else:
            continue
        assert not any(name.startswith(("numpy", "sensitivity", "geodesic_testbed"))
                       for name in names)
