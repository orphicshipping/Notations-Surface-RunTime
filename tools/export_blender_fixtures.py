# SPDX-License-Identifier: MPL-2.0
"""Export scientific fixtures in their own environment; never import Blender."""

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

    import geodesic_testbed.numpy_api as geometry
    from geodesic_testbed.polyline_view import dumps_view, to_polyline_view

    args.output.mkdir(parents=True, exist_ok=False)
    digests = {}
    for name, curvature in (("plane", 0), ("sphere", 1), ("hyperbolic", -1)):
        samples = geometry.sample_geodesic(curvature, np.linspace(0.0, 2.0, 101))
        view = to_polyline_view(samples, source_result_id=f"caller-result-{curvature}")
        data = (dumps_view(view) + "\n").encode("utf-8")
        filename = f"{name}.json"
        with (args.output / filename).open("xb") as stream:
            stream.write(data)
        digests[filename] = hashlib.sha256(data).hexdigest()
    report = {
        "scope": "scientific reference generation; not engine qualification",
        "python": platform.python_version(), "numpy": np.__version__,
        "csr_version": importlib.metadata.version("curved-surface-geodesic-sensitivity"),
        "geometry_module_sha256": hashlib.sha256(Path(geometry.__file__).read_bytes()).hexdigest(),
        "fixtures_sha256": digests,
    }
    with (args.output / "manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
