# SPDX-License-Identifier: MPL-2.0
"""Check actual installed CSR/JSPT composition without NET or an engine runtime."""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    import numpy as np
    import sensitivity.numpy_api as uncertainty

    import geodesic_testbed.numpy_api as geometry

    cases = []
    variance = 1e-4
    for curvature, gain in ((0, 1.0), (1, np.sin(1.0)), (-1, np.sinh(1.0))):
        def endpoint(theta, k=curvature):
            direction = [np.cos(theta[0]), np.sin(theta[0]), 0.0]
            return geometry.sample_geodesic(k, [0.0, 1.0], direction=direction).positions[-1]

        local = uncertainty.linearize(endpoint, [0.0])
        actual = local.propagate_covariance([[variance]])
        expected_j = np.array([[0.0], [gain], [0.0]])
        expected_p = variance * expected_j @ expected_j.T
        np.testing.assert_allclose(local.value, endpoint([0.0]), rtol=0, atol=0)
        np.testing.assert_allclose(local.jacobian, expected_j, rtol=1e-10, atol=1e-12)
        np.testing.assert_allclose(actual, expected_p, rtol=1e-10, atol=1e-12)
        if local.source != "central":
            raise AssertionError("Unexpected derivative method in this qualification profile")
        cases.append({
            "curvature": curvature, "mean": local.value.tolist(),
            "jacobian": local.jacobian.tolist(), "covariance": actual.tolist(),
            "max_jacobian_error": float(np.max(np.abs(local.jacobian - expected_j))),
            "max_covariance_error": float(np.max(np.abs(actual - expected_p))),
        })
    report = {
        "status": "passed", "scope": "installed-provider local first-order composition",
        "python": platform.python_version(), "numpy": np.__version__,
        "platform": platform.platform(), "heading_variance_rad2": variance,
        "arc_length_model_units": 1.0, "rtol": 1e-10, "atol": 1e-12,
        "csr_package_version": importlib.metadata.version("curved-surface-geodesic-sensitivity"),
        "jspt_package_version": importlib.metadata.version(
            "jacobian-sensitivity-propagation-testbed",
        ),
        "provider_files_sha256": {
            module.__name__: hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()
            for module in (geometry, uncertainty)
        },
        "cases": cases,
        "limitations": [
            "No NET session, engine render, or physical validation was performed.",
            "The propagated covariance is first-order, not an exact nonlinear distribution.",
            "No evidence, execution, operation, or verification identity is minted by this check.",
        ],
    }
    text = json.dumps(report, indent=2, allow_nan=False) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(text)
    print(text)


if __name__ == "__main__":
    main()
