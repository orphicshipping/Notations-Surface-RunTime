# SPDX-License-Identifier: MPL-2.0
import copy
import json
import sys
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest
from numpy.testing import assert_allclose, assert_array_equal

from geodesic_testbed.blender_view import create_polyline
from geodesic_testbed.engine.spaceforms import SpaceForm
from geodesic_testbed.numpy_api import sample_geodesic
from geodesic_testbed.polyline_view import dumps_view, loads_view, to_polyline_view, validate_view


@pytest.mark.parametrize("k", [0, 1, -1])
def test_exact_parity_with_existing_spaceform(k):
    s = np.linspace(0, 2, 31)
    surface = SpaceForm(k)
    expected = surface.exp(surface.base_point(), surface.base_frame()[0], s)
    actual = sample_geodesic(k, s)
    assert_array_equal(actual.positions, expected[0])
    assert_array_equal(actual.tangents, expected[1])
    assert actual.geometry == surface.name
    for array in (actual.arc_lengths, actual.positions, actual.tangents):
        assert not array.flags.writeable
        assert not np.shares_memory(array, s)


def test_analytical_reference_values():
    s = np.array([0.0, np.pi / 2])
    assert_allclose(sample_geodesic(1, s).positions, [[0, 0, 1], [1, 0, 0]], atol=1e-15)
    assert_allclose(sample_geodesic(0, [0, 2]).positions, [[0, 0, 1], [2, 0, 1]])
    assert_allclose(sample_geodesic(-1, [0, 1]).positions[-1], [np.sinh(1), 0, np.cosh(1)])


def test_custom_unit_tangent_and_origin():
    path = sample_geodesic(1, [0, np.pi / 2], origin=[1, 0, 0], direction=[0, 1, 0])
    assert_allclose(path.positions[-1], [0, 1, 0], atol=1e-15)


@pytest.mark.parametrize("k,s,kwargs", [
    (2, [0, 1], {}), (True, [0, 1], {}), (1, [], {}), (1, [0, 0], {}),
    (1, [1, 0], {}), (1, [-1, 0], {}), (1, [0, np.nan], {}), (1, [0, 1j], {}),
    (1, [0, 1], {"origin": [0, 0, 1]}),
    (1, [0, 1], {"direction": [2, 0, 0]}),
    (1, [0, 1], {"direction": [0, 0, 1]}),
    (1, [0, 1], {"origin": [0, 0, 2], "direction": [1, 0, 0]}),
    (0, [0, 1], {"origin": [0, 0, 0], "direction": [1, 0, 0]}),
    (-1, [0, 1], {"origin": [0, 0, -1], "direction": [1, 0, 0]}),
    (-1, [0, 1000], {}),
])
def test_invalid_geodesic_inputs_are_not_projected_or_normalized(k, s, kwargs):
    with pytest.raises(ValueError):
        sample_geodesic(k, s, **kwargs)


def make_view():
    return to_polyline_view(sample_geodesic(1, [0, 0.5, 1]), source_result_id="caller-result-7")


def test_view_roundtrip_and_no_alias():
    view = make_view()
    assert loads_view(dumps_view(view)) == view
    points = validate_view(view)
    points[:] = 99
    assert view["positions"][0] == [0.0, 0.0, 1.0]
    assert view["source_result_id"] == "caller-result-7"
    standalone = to_polyline_view(sample_geodesic(0, [0, 1]))
    assert standalone["source_result_id"] is None


@pytest.mark.parametrize("key,value", [
    ("format", "path-geometry.v1"), ("role", "verified"), ("coordinates", "world"),
    ("units", "m"), ("geometry", "hyperbolic-plane"), ("curvature", True),
    ("source_result_id", ""), ("source_result_id", 1), ("source_result_id", "x" * 513),
    ("positions", [[0, 0, 1]]), ("positions", [[0, 0], [1, 1]]),
    ("positions", [[0, 0, 1], [np.inf, 0, 1], [0, 0, 1]]),
    ("positions", [[0, 0, 1], [1e39, 0, 1], [0, 0, 1]]),
    ("arc_lengths", [0, 1]), ("arc_lengths", [0, 0, 1]),
])
def test_view_refusals(key, value):
    view = make_view()
    view[key] = value
    with pytest.raises(ValueError):
        validate_view(view)


def test_missing_and_unknown_fields_refused():
    for change in ("remove", "add"):
        view = make_view()
        if change == "remove":
            del view["role"]
        else:
            view["script"] = "do not execute"
        with pytest.raises(ValueError):
            validate_view(view)


@pytest.mark.parametrize("text", ['{"format":1,"format":2}', '{"x":NaN}', '{"x":Infinity}', '[]'])
def test_invalid_json_refused(text):
    with pytest.raises(ValueError):
        loads_view(text)


def test_single_numeric_sample_is_not_a_polyline():
    path = sample_geodesic(0, [0])
    assert path.positions.shape == (1, 3)
    with pytest.raises(ValueError):
        to_polyline_view(path)


def test_transport_and_point_limits():
    from geodesic_testbed.polyline_view import MAX_JSON_BYTES, MAX_POINTS

    with pytest.raises(ValueError, match="16 MiB"):
        loads_view(" " * (MAX_JSON_BYTES + 1))
    view = make_view()
    view["positions"] = [[0, 0, 1]] * (MAX_POINTS + 1)
    with pytest.raises(ValueError, match="100000"):
        validate_view(view)


def fake_bpy(monkeypatch):
    mesh = Mock()
    obj = {}
    target = Mock()
    api = SimpleNamespace(
        data=SimpleNamespace(meshes=Mock(), objects=Mock()),
        context=SimpleNamespace(collection=target),
    )
    api.data.meshes.new.return_value = mesh
    api.data.objects.new.return_value = obj
    monkeypatch.setitem(sys.modules, "bpy", api)
    return api, mesh, obj, target


def test_blender_boundary_builds_only_a_new_wire_object(monkeypatch):
    api, mesh, obj, target = fake_bpy(monkeypatch)
    view = make_view()
    before = copy.deepcopy(view)
    assert create_polyline(view, name="test") is obj
    mesh.from_pydata.assert_called_once_with(view["positions"], [(0, 1), (1, 2)], [])
    target.objects.link.assert_called_once_with(obj)
    assert obj["csr_source_result_id"] == "caller-result-7"
    assert view == before
    api.data.objects.remove.assert_not_called()


def test_blender_bad_input_has_no_scene_side_effect(monkeypatch):
    api, _, _, _ = fake_bpy(monkeypatch)
    view = make_view()
    view["role"] = "verified"
    with pytest.raises(ValueError):
        create_polyline(view)
    api.data.meshes.new.assert_not_called()


def test_blender_failure_cleans_up_only_created_objects(monkeypatch):
    api, mesh, obj, target = fake_bpy(monkeypatch)
    target.objects.link.side_effect = RuntimeError("link failed")
    with pytest.raises(RuntimeError, match="link failed"):
        create_polyline(make_view())
    api.data.objects.remove.assert_called_once_with(obj, do_unlink=True)
    api.data.meshes.remove.assert_called_once_with(mesh)


def test_blender_unavailable_is_not_counted_as_success(monkeypatch):
    monkeypatch.setitem(sys.modules, "bpy", None)
    with pytest.raises(RuntimeError, match="inside Blender"):
        create_polyline(make_view())


def test_payload_is_plain_json_not_an_executable_scene():
    view = make_view()
    assert json.loads(dumps_view(view))["role"] == "visualization-only"
    assert "verification_id" not in view and "operation_id" not in view
