# SPDX-License-Identifier: MPL-2.0
"""Numerical and adversarial tests of the inspection exchange, not physical proof."""

import os
import subprocess
import sys
from copy import deepcopy
from dataclasses import replace
from itertools import product
from pathlib import Path

import numpy as np
import pytest

from geodesic_testbed import Units, constant_curvature_trace
from geodesic_testbed.engine.contract import ChartValidity
from geodesic_testbed.inspection import (
    MAX_BYTES,
    REQUEST_SCHEMA,
    SCOPE,
    canonical,
    decode,
    digest,
    evaluate,
    verify,
)


def records():
    return {
        label: constant_curvature_trace(np.linspace(0, length, 21), 0)
        .as_transfer_record(units=Units("m", "radian"))
        .to_dict()
        for label, length in (("short", 2), ("long", 6))
    }


def request(source):
    document = {
        "schema": REQUEST_SCHEMA,
        "scope": SCOPE,
        "context": {
            "world_digest": "1" * 64,
            "ifc_class": "IfcOpeningElement",
            "global_id": "fixture-element",
            "quantity": "Width",
            "spatial_frame_id": "declared-fixture-frame",
            "mapping_digest": "2" * 64,
        },
        "units": {"length": "m", "angle": "radian"},
        "tolerance": {"lateral_m": 0.001, "heading_rad": 0.001},
        "limits": {
            "cross_track_m": 0.004,
            "heading_rad": 0.003,
            "path_length_m": 8.0,
            "wronskian_drift": 1e-8,
        },
        "candidates": {k: digest(v) for k, v in source.items()},
    }
    return seal(document, "request_digest")


def seal(document, field):
    document[field] = digest({k: v for k, v in document.items() if k != field})
    return document


def test_flat_reference_full_retention_and_no_mutation():
    source = records()
    declared = request(source)
    saved = canonical([source, declared])
    report = evaluate(declared, source)
    rows = {r["candidate_id"]: r for r in report["results"]}
    assert report["ranking"] == ["short", "long"]
    assert rows["short"]["values"]["cross_track_m"] == pytest.approx(0.003)
    assert rows["long"]["values"]["cross_track_m"] == pytest.approx(0.007)
    assert rows["short"]["within_sampled_limits"] is True
    assert rows["long"]["failed_limits"] == ["cross_track_m"]
    assert rows["long"]["utilization"]["cross_track_m"] == pytest.approx(1.75)
    assert report["records"] == source
    assert all(not r["validity_admits_tolerance"] for r in report["results"])
    assert report["may_authorize"] is False
    assert report["physical_validation"] == report["cryptographic_verification"] == "not_performed"
    assert canonical([source, declared]) == saved
    report["records"]["short"]["a"][0] = 2
    assert canonical([source, declared]) == saved


@pytest.mark.parametrize("curvature", [-1.0, 0.0, 1.0])
def test_bounds_equal_independent_corner_enumeration(curvature):
    grid = np.linspace(0, 1.5, 51)
    raw = (
        constant_curvature_trace(grid, curvature)
        .as_transfer_record(units=Units("m", "radian"))
        .to_dict()
    )
    source = {"candidate": raw}
    result = evaluate(request(source), source)["results"][0]
    if curvature < 0:
        a, b, ar, br = np.cosh(grid), np.sinh(grid), np.sinh(grid), np.cosh(grid)
    elif curvature > 0:
        a, b, ar, br = np.cos(grid), np.sin(grid), -np.sin(grid), np.cos(grid)
    else:
        a, b, ar, br = np.ones_like(grid), grid, np.zeros_like(grid), np.ones_like(grid)
    cross = max(float(np.max(np.abs(a * p + b * q))) for p, q in product((-0.001, 0.001), repeat=2))
    angle = max(
        float(np.max(np.abs(ar * p + br * q))) for p, q in product((-0.001, 0.001), repeat=2)
    )
    assert result["values"]["cross_track_m"] == pytest.approx(cross, rel=2e-14)
    assert result["values"]["heading_rad"] == pytest.approx(angle, rel=2e-14)
    assert result["values"]["wronskian_drift"] < 2e-14


def test_deterministic_order_ties_and_no_feasible_route():
    raw = records()["short"]
    source = {"z": raw, "a": deepcopy(raw)}
    one = evaluate(request(source), source)
    two = evaluate(request(dict(reversed(list(source.items())))), source)
    assert canonical(one) == canonical(two)
    assert one["ranking"] == ["a", "z"]
    declared = request(source)
    declared["limits"]["cross_track_m"] = 0.0001
    seal(declared, "request_digest")
    report = evaluate(declared, source)
    assert len(report["results"]) == 2
    assert not any(row["within_sampled_limits"] for row in report["results"])


@pytest.mark.parametrize(
    "bad",
    [True, "0.1", 0, -1, float("nan"), float("inf"), 10**400],
    ids=["bool", "string", "zero", "negative", "nan", "infinity", "huge-int"],
)
def test_invalid_limits_refused_even_when_rehashed(bad):
    source = records()
    declared = request(source)
    declared["limits"]["cross_track_m"] = bad
    with pytest.raises(ValueError):
        seal(declared, "request_digest")
        evaluate(declared, source)


@pytest.mark.parametrize(
    "raw",
    [
        b"[]",
        b"null",
        b'{"a":1,"a":2}',
        b'{"a":1e999}',
        b'{"a":NaN}',
        b"\xff",
        b" " * (MAX_BYTES + 1),
    ],
    ids=["array", "null", "duplicate", "overflow", "nan", "utf8", "oversize"],
)
def test_strict_json_boundary(raw):
    with pytest.raises(ValueError):
        decode(raw)


@pytest.mark.parametrize("mutation", ["extra", "missing", "digest", "units", "scope", "context"])
def test_request_set_commitment_and_semantics(mutation):
    source = records()
    declared = request(source)
    if mutation == "extra":
        source["third"] = source["short"]
    elif mutation == "missing":
        source.pop("long")
    elif mutation == "digest":
        source["short"]["b"][-1] += 1e-10
    elif mutation == "units":
        declared["units"]["length"] = "mm"
    elif mutation == "scope":
        declared["scope"] = "construction-approved"
    else:
        declared["context"]["world_digest"] = "short-hash"
    seal(declared, "request_digest")
    with pytest.raises(ValueError):
        evaluate(declared, source)


@pytest.mark.parametrize(
    "mutation",
    [
        "array-string",
        "array-bool",
        "unknown",
        "summary",
        "samples",
        "step",
        "uniform",
        "initial",
        "missing",
        "schema",
        "units",
    ],
)
def test_native_record_narrow_profile_refuses_inconsistent_metadata(mutation):
    raw = records()["short"]
    if mutation == "array-string":
        raw["a"][1] = "1.0"
    elif mutation == "array-bool":
        raw["a"][1] = True
    elif mutation == "unknown":
        raw["authorized"] = True
    elif mutation == "summary":
        raw["grid"]["end"] = 3.0
    elif mutation == "samples":
        raw["resolution"]["samples"] -= 1
    elif mutation == "step":
        raw["resolution"]["max_step"] *= 2
    elif mutation == "uniform":
        raw["resolution"]["uniform"] = False
    elif mutation == "initial":
        raw["a"][0] = 2.0
    elif mutation == "missing":
        raw.pop("validity")
    elif mutation == "schema":
        raw["schema"] = "path-transfer-record-v1"
    else:
        raw["units"]["length"] = "mm"
    source = {"x": raw}
    with pytest.raises(ValueError):
        evaluate(request(source), source)


def test_grid_resolution_changes_full_identity_not_native_source_id():
    a = constant_curvature_trace(np.linspace(0, 2, 21), 0).as_transfer_record(
        units=Units("m", "radian")
    )
    b = constant_curvature_trace(np.linspace(0, 2, 41), 0).as_transfer_record(
        units=Units("m", "radian")
    )
    # These genuinely represent the same geometry, but different retained records.
    assert a.source_digest == b.source_digest
    assert digest(a.to_dict()) != digest(b.to_dict())


def test_chart_truncation_kept_as_negative_result():
    native = constant_curvature_trace(np.linspace(0, 2, 21), 0).as_transfer_record(
        units=Units("m", "radian")
    )
    native = replace(
        native, chart=ChartValidity(21, 51, truncated=True, reason="fixture chart end")
    )
    source = {"x": native.to_dict()}
    row = evaluate(request(source), source)["results"][0]
    assert row["failed_limits"] == ["truncated_chart"]
    assert row["within_sampled_limits"] is False


@pytest.mark.parametrize("change", ["value", "ranking", "authority", "runtime", "request"])
def test_replay_rejects_consistently_rehashed_changes(change):
    source = records()
    declared = request(source)
    report = evaluate(declared, source)
    if change == "value":
        report["results"][0]["values"]["cross_track_m"] = 0
    elif change == "ranking":
        report["ranking"].reverse()
    elif change == "authority":
        report["may_authorize"] = True
    elif change == "runtime":
        report["runtime_version"] = "other"
    else:
        report["request"]["context"]["world_digest"] = "3" * 64
        seal(report["request"], "request_digest")
    seal(report, "report_digest")
    with pytest.raises(ValueError):
        verify(report, declared)


def test_replay_has_new_verification_identity_not_a_new_result():
    source = records()
    declared = request(source)
    report = evaluate(declared, source)
    first = verify(report, declared)
    second = verify(report, declared)
    assert first["verification_id"] != second["verification_id"]
    assert first["report_digest"] == second["report_digest"] == report["report_digest"]
    assert first["numerical_replay"] == "matched"
    assert first["cryptographic_verification"] == "not_performed"


def test_cli_roundtrip_and_exclusive_output(tmp_path):
    source = records()
    declared = request(source)
    (tmp_path / "request.json").write_bytes(canonical(declared))
    (tmp_path / "records.json").write_bytes(canonical(source))
    cmd = [
        sys.executable,
        "-m",
        "geodesic_testbed.inspection",
        str(tmp_path / "request.json"),
        str(tmp_path / "records.json"),
        "--output",
        str(tmp_path / "report.json"),
    ]
    env = dict(os.environ)
    root = Path(__file__).resolve().parents[1] / "src"
    if root.is_dir():
        env["PYTHONPATH"] = str(root) + os.pathsep + env.get("PYTHONPATH", "")
    run = subprocess.run(cmd, env=env, cwd=tmp_path, capture_output=True, timeout=30)
    assert run.returncode == 0, run.stderr
    raw = (tmp_path / "report.json").read_bytes()
    assert verify(decode(raw), declared)["numerical_replay"] == "matched"
    again = subprocess.run(cmd, env=env, cwd=tmp_path, capture_output=True, timeout=30)
    assert again.returncode == 2
    assert (tmp_path / "report.json").read_bytes() == raw
