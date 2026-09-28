# SPDX-License-Identifier: MPL-2.0
"""Display-only JSON projection; not a canonical path/state/evidence contract."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import Any

import numpy as np
from numpy.typing import NDArray

from .engine.spaceforms import SpaceForm
from .numpy_api import GeodesicSamples, _real

FORMAT = "csr-polyline-view.v1"
MAX_POINTS = 100_000
MAX_JSON_BYTES = 16 * 1024 * 1024
_HEADERS = {
    "format": FORMAT,
    "role": "visualization-only",
    "coordinates": "csr-ambient-x0-x1-x2",
    "units": "model-unit",
}
_KEYS = set(_HEADERS) | {"geometry", "curvature", "source_result_id", "arc_lengths", "positions"}


def validate_view(view: Mapping[str, Any]) -> NDArray[np.float64]:
    """Return independent positions after validating the bounded display format.

    Validation establishes format consistency, not geodesic correctness or
    authenticity of a caller-supplied result reference. Engines may use float32
    display buffers; source float64 samples remain authoritative for numerics.
    """
    if not isinstance(view, Mapping) or set(view) != _KEYS:
        raise ValueError("view has missing or unexpected fields")
    if any(view[key] != value for key, value in _HEADERS.items()):
        raise ValueError("unsupported display format, role, coordinates or units")
    k = _real(view["curvature"], "curvature", 0)
    if view["geometry"] != SpaceForm(float(k)).name:
        raise ValueError("geometry and curvature disagree")
    reference = view["source_result_id"]
    if reference is not None and (
        not isinstance(reference, str) or not reference.strip() or len(reference) > 512
    ):
        raise ValueError(
            "source_result_id must be null or a nonempty string of at most 512 characters"
        )
    points = _real(view["positions"], "positions", 2)
    if points.shape[1] != 3 or not 2 <= len(points) <= MAX_POINTS:
        raise ValueError("positions must have shape (N, 3) with 2 <= N <= 100000")
    if np.any(np.abs(points) > np.finfo(np.float32).max):
        raise ValueError("positions exceed float32 display range")
    s = _real(view["arc_lengths"], "arc_lengths", 1)
    if s.shape != (len(points),) or np.any(s < 0) or np.any(s[1:] <= s[:-1]):
        raise ValueError(
            "arc_lengths must correspond to positions and be nonnegative/strictly increasing"
        )
    return points


def to_polyline_view(
    samples: GeodesicSamples, *, source_result_id: str | None = None,
) -> dict[str, Any]:
    """Project sample positions and retain a caller reference without inventing IDs."""
    if not isinstance(samples, GeodesicSamples):
        raise TypeError("samples must be GeodesicSamples")
    view = {
        **_HEADERS,
        "geometry": samples.geometry,
        "curvature": samples.curvature,
        "source_result_id": source_result_id,
        "arc_lengths": samples.arc_lengths.tolist(),
        "positions": samples.positions.tolist(),
    }
    validate_view(view)
    return view


def dumps_view(view: Mapping[str, Any]) -> str:
    """Serialize a JSON-native view without non-standard NaN/Infinity literals."""
    validate_view(view)
    text = json.dumps(dict(view), allow_nan=False, sort_keys=True, separators=(",", ":"))
    if len(text.encode("utf-8")) > MAX_JSON_BYTES:
        raise ValueError("view exceeds the 16 MiB transport limit")
    return text


def loads_view(text: str) -> dict[str, Any]:
    """Parse bounded JSON; refuse duplicate fields and non-standard constants."""
    if not isinstance(text, str) or len(text.encode("utf-8")) > MAX_JSON_BYTES:
        raise ValueError("expected JSON text no larger than 16 MiB")

    def object_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON field: {key}")
            result[key] = value
        return result

    def invalid_constant(value):
        raise ValueError(f"non-standard JSON constant: {value}")

    view = json.loads(text, object_pairs_hook=object_pairs, parse_constant=invalid_constant)
    validate_view(view)
    return view
