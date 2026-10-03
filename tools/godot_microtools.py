# SPDX-License-Identifier: MPL-2.0
"""Explicit Godot qualification over strict display data, not a NET runtime.

Importing or preparing data never launches an engine. Only qualify() executes
an explicitly selected local executable against fixed checked-in test scripts.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import platform
import shutil
import struct
import subprocess
from pathlib import Path
from typing import Any

from csr_polyline_view import MAX_JSON_BYTES, loads_view, validate_view

ROOT = Path(__file__).resolve().parents[1]
ADAPTER = ROOT / "examples/engines/CsrPolylineView.gd"
HOST = ROOT / "examples/engines/godot"
NAMES = ("plane", "sphere", "hyperbolic")
MAX_AUDIT_POINTS = 1024


def read_bounded(path: Path) -> bytes:
    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_JSON_BYTES + 1)
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError("input exceeds the 16 MiB limit")
    return raw


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _write_new(path: Path, data: dict) -> None:
    text = json.dumps(data, indent=2, allow_nan=False) + "\n"
    with path.open("x", encoding="utf-8") as stream:
        stream.write(text)


def expected_buffers(view: dict) -> dict:
    points = validate_view(view)
    vertices = b"".join(struct.pack("<3f", *point) for point in points)
    indices = b"".join(struct.pack("<2i", i, i + 1) for i in range(len(points) - 1))
    metadata = {
        "csr_view_format": view["format"], "csr_role": view["role"],
        "csr_coordinates": view["coordinates"], "csr_units": view["units"],
        "csr_geometry": view["geometry"],
    }
    if view["source_result_id"] is not None:
        metadata["csr_source_result_id"] = view["source_result_id"]
    return {
        "vertices_f32le_hex": vertices.hex(), "indices_i32le_hex": indices.hex(),
        "metadata": metadata,
    }


def invalid_views(view: dict) -> list[dict]:
    changes = [
        ("format", "other.v1"), ("role", "verified"), ("coordinates", "world"),
        ("units", "m"), ("geometry", "unknown"), ("curvature", True),
        ("curvature", "1"), ("curvature", 2), ("source_result_id", ""),
        ("source_result_id", " \n\t"), ("source_result_id", 17),
        ("source_result_id", "x" * 513), ("positions", []),
        ("positions", [[0, 0, 0]]), ("positions", [[0, 0], [1, 1]]),
        ("positions", [[0, 0, True], [1, 1, 1]]),
        ("positions", [[0, 0, "1"], [1, 1, 1]]),
        ("positions", [[0, 0, 0], [1e39, 1, 1]]),
        ("arc_lengths", []), ("arc_lengths", "not-a-grid"),
        ("arc_lengths", [0] * len(view["positions"])),
    ]
    cases = []
    for index, (key, value) in enumerate(changes):
        bad = copy.deepcopy(view)
        bad[key] = value
        if key == "positions":
            bad["arc_lengths"] = list(range(len(value)))
        cases.append({"id": f"{index}-{key}", "view": bad})
    for key, value in (("boolean-grid", True), ("negative-grid", -1), ("string-grid", "0")):
        bad = copy.deepcopy(view)
        bad["arc_lengths"][0] = value
        cases.append({"id": key, "view": bad})
    bad = copy.deepcopy(view)
    bad["execute"] = "not permitted"
    cases.append({"id": "unknown-field", "view": bad})
    bad = copy.deepcopy(view)
    del bad["role"]
    cases.append({"id": "missing-field", "view": bad})
    cases.extend([{"id": "root-array", "view": []}, {"id": "root-null", "view": None}])
    for case in cases:
        try:
            validate_view(case["view"])
        except ValueError:
            continue
        raise AssertionError(f"invalid fixture was admitted by strict reader: {case['id']}")
    return cases


def prepare(fixtures: Path) -> dict:
    """Prepare the three actual scientific fixtures and a bounded refusal corpus."""
    cases, hashes = [], {}
    for name in NAMES:
        raw = read_bounded(fixtures / f"{name}.json")
        view = loads_view(raw.decode("utf-8"))
        if len(view["positions"]) > MAX_AUDIT_POINTS:
            raise ValueError("audit fixtures are limited to 1024 points per path")
        hashes[f"{name}.json"] = _sha(raw)
        cases.append({"id": name, "view": view, **expected_buffers(view)})
    unbound = copy.deepcopy(cases[1]["view"])
    unbound["source_result_id"] = None
    cases.append({"id": "unbound", "view": unbound, **expected_buffers(unbound)})
    return {
        "scope": "prepared display fixtures; no engine execution or scientific certificate",
        "source_sha256": hashes, "cases": cases,
        "invalid_views": invalid_views(cases[0]["view"]),
    }


def required_checks(payload: dict) -> set[str]:
    result = set()
    labels = (
        "accepted", "unattached", "identity-transform", "surface", "primitive",
        "vertices", "indices", "no-verification-id", "result-reference-presence",
        "caller-transform",
        "collision-preserved", "input-unchanged", "caller-cleanup",
    )
    for case in payload["cases"]:
        result.update(f"{case['id']}/{label}" for label in labels)
        result.update(f"{case['id']}/metadata/{key}" for key in case["metadata"])
    for case in payload["invalid_views"]:
        result.update(f"{prefix}/{case['id']}" for prefix in ("refusal", "no-scene-write"))
    result.update(f"native-buffer/{label}" for label in (
        "empty", "singleton", "infinity", "nan", "oversized",
    ))
    result.update(f"max-buffer/{label}" for label in ("accepted", "vertices", "indices"))
    result.update(f"legacy-buffer/{label}" for label in ("accepted", "no-result-id", "no-alias"))
    return result


def verify_report(report: Any, payload: dict, adapter_sha: str, input_sha: str) -> dict:
    """Independently compare actual returned buffers; never trust a success flag alone."""
    if not isinstance(report, dict) or report.get("passed") is not True:
        raise ValueError("native report did not pass")
    if report.get("adapter_sha256") != adapter_sha or report.get("input_sha256") != input_sha:
        raise ValueError("native report is not bound to the adapter and prepared input")
    engine = report.get("engine", {})
    version_keys = ("major", "minor", "patch")
    if not isinstance(engine, dict) or any(type(engine.get(k)) is not int for k in version_keys):
        raise ValueError("native report has no valid engine version")
    if [engine[k] for k in version_keys] != [4, 5, 1]:
        raise ValueError("this qualification profile requires Godot 4.5.1")
    if report.get("rendering_method") != "gl_compatibility":
        raise ValueError("native resource readback requires the compatibility backend")
    checks = report.get("checks")
    if not isinstance(checks, list) or any(
        not isinstance(c, dict) or not isinstance(c.get("id"), str) or c.get("passed") is not True
        for c in checks
    ):
        raise ValueError("missing or failed native checks")
    ids = [c["id"] for c in checks]
    if len(ids) != len(set(ids)) or set(ids) != required_checks(payload):
        raise ValueError("incomplete, duplicate or unexpected native check inventory")
    actual = report.get("samples")
    if not isinstance(actual, list) or any(not isinstance(item, dict) for item in actual):
        raise ValueError("missing native samples")
    sample_ids = [s.get("id") for s in actual]
    expected_ids = [s["id"] for s in payload["cases"]]
    if sample_ids != expected_ids:
        raise ValueError("native sample identity/order mismatch")
    for item, case in zip(actual, payload["cases"], strict=True):
        for key in ("vertices_f32le_hex", "indices_i32le_hex"):
            if item.get(key) != case[key]:
                raise ValueError(f"native buffer mismatch: {case['id']}/{key}")
        count = len(case["view"]["positions"])
        for key, value in (("vertex_count", count), ("edge_count", count - 1)):
            if type(item.get(key)) not in (int, float) or item[key] != value:
                raise ValueError(f"native topology mismatch: {case['id']}/{key}")
    return {"passed": True, "checks": len(checks), "paths": len(actual)}


def qualify(executable: Path, fixtures: Path, output: Path, *, timeout: float = 120) -> dict:
    """Launch the explicit engine once, in a fresh fixed-script project, then audit."""
    payload = prepare(Path(fixtures))  # Refusal happens before any engine or output write.
    executable = Path(executable).resolve(strict=True)
    if not executable.is_file():
        raise ValueError("Godot executable must be a file")
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    project = output / "project"
    project.mkdir()
    for name in ("project.godot", "smoke.gd"):
        shutil.copyfile(HOST / name, project / name)
    shutil.copyfile(ADAPTER, project / ADAPTER.name)
    _write_new(output / "prepared.json", payload)
    input_sha = _sha((output / "prepared.json").read_bytes())
    adapter_sha = _sha(ADAPTER.read_bytes())
    command = [str(executable), "--path", str(project), "--display-driver", "x11",
               "--rendering-method", "gl_compatibility", "--audio-driver", "Dummy",
               "--script", "res://smoke.gd", "--", str(output / "prepared.json"),
               str(output / "native.json")]
    with (output / "engine.log").open("x", encoding="utf-8") as log:
        process = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT,
                                 timeout=timeout, check=False)
    if process.returncode != 0:
        raise RuntimeError(f"Godot exited {process.returncode}; see {output / 'engine.log'}")
    raw_report = read_bounded(output / "native.json")
    report = json.loads(raw_report)
    verdict = {
        **verify_report(report, payload, adapter_sha, input_sha),
        "scope": "native Godot resource readback; not pixels, physical validation or NET execution",
        "python": platform.python_version(), "adapter_sha256": adapter_sha,
        "engine_executable_sha256": _sha(executable.read_bytes()),
        "input_sha256": input_sha, "native_report_sha256": _sha(raw_report),
        "fixture_sha256": payload["source_sha256"], "command": command,
    }
    _write_new(output / "verdict.json", verdict)
    return verdict


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixtures", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--godot", type=Path, help="explicit executable; omit to prepare only")
    args = parser.parse_args()
    if args.godot is None:
        _write_new(args.output, prepare(args.fixtures))
        print("Prepared strict display data; no engine was launched")
    else:
        print(json.dumps(qualify(args.godot, args.fixtures, args.output), indent=2))


if __name__ == "__main__":
    main()
