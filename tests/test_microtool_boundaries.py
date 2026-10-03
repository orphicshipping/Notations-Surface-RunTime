# SPDX-License-Identifier: MPL-2.0
"""Keep array geometry below display consumers without bypassing layer checks."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from geodesic_testbed.boundary import CONSUMERS, CONTRACT, SUBSTRATE

ROOT = Path(__file__).resolve().parents[1] / "src"
DISPLAY = {"geodesic_testbed.polyline_view", "geodesic_testbed.blender_view", "csr_polyline_view"}


def _imports(source: str, module: str) -> set[str]:
    package = module.rsplit(".", 1)[0].split(".")
    found = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                parts = package[:len(package) - node.level + 1]
                base = ".".join([*parts, node.module] if node.module else parts)
            else:
                base = node.module or ""
            found.add(base)
            found.update(f"{base}.{alias.name}" for alias in node.names)
    return found


def test_microtool_layer_roles_remain_explicit():
    assert "geodesic_testbed.numpy_api" in SUBSTRATE
    assert set(CONSUMERS) >= DISPLAY
    assert not DISPLAY & set(CONTRACT)


@pytest.mark.parametrize("module", [*CONTRACT, *SUBSTRATE])
def test_numerics_and_contracts_do_not_import_display_consumers(module):
    source = (ROOT / (module.replace(".", "/") + ".py")).read_text(encoding="utf-8")
    imported = _imports(source, module)
    assert not imported & DISPLAY, f"{module} reaches display consumers"
    assert not any(name == "bpy" or name.startswith("bpy.") for name in imported)


@pytest.mark.parametrize("statement", [
    "from ..blender_view import create_polyline",
    "from .. import blender_view",
    "import geodesic_testbed.blender_view",
    "from csr_polyline_view import loads_view",
])
def test_display_dependency_detector_catches_relative_and_absolute_imports(statement):
    assert _imports(statement, "geodesic_testbed.engine.spaceforms") & DISPLAY
