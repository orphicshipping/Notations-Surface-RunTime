# SPDX-License-Identifier: MPL-2.0
"""Host logic tests use labelled fixtures, not native Godot execution evidence."""
from __future__ import annotations

import copy
import importlib.util
import json
import struct
import subprocess
from pathlib import Path

import pytest

from csr_polyline_view import dumps_view

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "godot_microtools", ROOT / "tools/godot_microtools.py",
)
assert SPEC is not None and SPEC.loader is not None
HOST = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(HOST)


def sample():
    return {"format": "csr-polyline-view.v1", "role": "visualization-only",
            "coordinates": "csr-ambient-x0-x1-x2", "units": "model-unit",
            "curvature": 0, "geometry": "euclidean-plane", "source_result_id": "fixture",
            "positions": [[0, 0, 1], [1, 0, 1]], "arc_lengths": [0, 1]}


@pytest.fixture
def fixtures(tmp_path):
    path = tmp_path / "fixtures"
    path.mkdir()
    for name in HOST.NAMES:
        (path / f"{name}.json").write_text(dumps_view(sample()), encoding="utf-8")
    return path


def simulated_report(payload):
    # Deliberately synthetic, used only to exercise the report auditor.
    return {"passed": True, "adapter_sha256": "adapter", "input_sha256": "input",
            "engine": {"major": 4, "minor": 5, "patch": 1},
            "rendering_method": "gl_compatibility",
            "checks": [
                {"id": key, "passed": True} for key in sorted(HOST.required_checks(payload))
            ],
            "samples": [{"id": c["id"], "vertex_count": len(c["view"]["positions"]),
                         "edge_count": len(c["view"]["positions"]) - 1,
                         "vertices_f32le_hex": c["vertices_f32le_hex"],
                         "indices_i32le_hex": c["indices_i32le_hex"]} for c in payload["cases"]]}


def test_expected_buffers_are_explicit_little_endian_float32():
    view = sample()
    before = copy.deepcopy(view)
    result = HOST.expected_buffers(view)
    assert result["vertices_f32le_hex"] == struct.pack("<6f", 0, 0, 1, 1, 0, 1).hex()
    assert result["indices_i32le_hex"] == struct.pack("<2i", 0, 1).hex()
    assert view == before


def test_preparation_never_executes_engine(fixtures, monkeypatch):
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: pytest.fail("unexpected engine"))
    payload = HOST.prepare(fixtures)
    assert len(payload["cases"]) == 4
    assert payload["cases"][-1]["view"]["source_result_id"] is None
    assert "csr_source_result_id" not in payload["cases"][-1]["metadata"]
    assert len(payload["invalid_views"]) == 28
    assert len(payload["source_sha256"]) == 3


@pytest.mark.parametrize("text", ['{"x":1,"x":2}', '{"x":NaN}', '{}', '[]', 'null'])
def test_bad_files_refused_before_engine_or_output(fixtures, tmp_path, monkeypatch, text):
    (fixtures / "plane.json").write_text(text, encoding="utf-8")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: pytest.fail("unexpected engine"))
    output = tmp_path / "output"
    with pytest.raises(ValueError):
        HOST.qualify(tmp_path / "absent-godot", fixtures, output)
    assert not output.exists()


def test_missing_engine_is_failure_not_skip(fixtures, tmp_path):
    with pytest.raises(FileNotFoundError):
        HOST.qualify(tmp_path / "missing-godot", fixtures, tmp_path / "result")
    assert not (tmp_path / "result").exists()


def test_complete_synthetic_report_exercises_auditor(fixtures):
    payload = HOST.prepare(fixtures)
    result = HOST.verify_report(simulated_report(payload), payload, "adapter", "input")
    assert result == {"passed": True, "checks": len(HOST.required_checks(payload)), "paths": 4}


@pytest.mark.parametrize("field,value", [
    ("passed", False), ("passed", 1), ("adapter_sha256", "other"),
    ("input_sha256", "other"), ("checks", []), ("checks", None),
    ("samples", []), ("rendering_method", "dummy"),
    ("engine", {"major": 4, "minor": 5, "patch": 0}), ("engine", None),
    ("engine", {"major": 4, "minor": 5, "patch": True}),
])
def test_unqualified_reports_refused(fixtures, field, value):
    payload = HOST.prepare(fixtures)
    report = simulated_report(payload)
    report[field] = value
    with pytest.raises(ValueError):
        HOST.verify_report(report, payload, "adapter", "input")


@pytest.mark.parametrize("change", ["missing", "duplicate", "failed", "fake-bool", "extra"])
def test_inventory_is_not_just_a_success_flag(fixtures, change):
    payload = HOST.prepare(fixtures)
    report = simulated_report(payload)
    if change == "missing":
        report["checks"].pop()
    elif change == "duplicate":
        report["checks"].append(report["checks"][0])
    elif change == "extra":
        report["checks"].append({"id": "unrelated", "passed": True})
    else:
        report["checks"][0]["passed"] = False if change == "failed" else 1
    with pytest.raises(ValueError):
        HOST.verify_report(report, payload, "adapter", "input")


@pytest.mark.parametrize("key,value", [
    ("vertices_f32le_hex", "00"), ("indices_i32le_hex", "00"),
    ("vertex_count", 100), ("edge_count", True), ("id", "other"),
])
def test_native_buffer_and_topology_corruption_refused(fixtures, key, value):
    payload = HOST.prepare(fixtures)
    report = simulated_report(payload)
    report["samples"][0][key] = value
    with pytest.raises(ValueError):
        HOST.verify_report(report, payload, "adapter", "input")


def test_no_output_overwrite(fixtures, tmp_path, monkeypatch):
    exe = tmp_path / "engine"
    exe.write_text("labelled mock executable", encoding="utf-8")
    output = tmp_path / "output"
    output.mkdir()
    (output / "keep").write_text("original", encoding="utf-8")
    monkeypatch.setattr(subprocess, "run", lambda *a, **k: pytest.fail("unexpected engine"))
    with pytest.raises(FileExistsError):
        HOST.qualify(exe, fixtures, output)
    assert (output / "keep").read_text() == "original"


@pytest.mark.parametrize("failure", ["exit", "missing-report", "timeout"])
def test_engine_failures_never_publish_a_verdict(fixtures, tmp_path, monkeypatch, failure):
    exe = tmp_path / "engine"
    exe.write_text("labelled mock executable", encoding="utf-8")
    def fake_run(command, **kwargs):
        assert kwargs["timeout"] == 120
        assert "shell" not in kwargs
        if failure == "timeout":
            raise subprocess.TimeoutExpired(command, 120)
        return subprocess.CompletedProcess(command, 1 if failure == "exit" else 0)
    monkeypatch.setattr(subprocess, "run", fake_run)
    output = tmp_path / "output"
    with pytest.raises((RuntimeError, FileNotFoundError, subprocess.TimeoutExpired)):
        HOST.qualify(exe, fixtures, output)
    assert not (output / "verdict.json").exists()
    assert (output / "engine.log").is_file()


def test_prepared_data_is_json_not_executable_paths(fixtures):
    payload = HOST.prepare(fixtures)
    encoded = json.dumps(payload, allow_nan=False)
    assert json.loads(encoded) == payload
    assert "executable" not in payload and "script" not in payload


def test_audit_input_size_is_bounded_before_corpus_expansion(fixtures):
    view = sample()
    view["positions"] = [[0, 0, 1]] * (HOST.MAX_AUDIT_POINTS + 1)
    view["arc_lengths"] = list(range(HOST.MAX_AUDIT_POINTS + 1))
    (fixtures / "plane.json").write_text(dumps_view(view), encoding="utf-8")
    with pytest.raises(ValueError, match="1024"):
        HOST.prepare(fixtures)
