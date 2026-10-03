# SPDX-License-Identifier: MPL-2.0
"""Export one bounded reference path; never overwrite an existing file."""
import argparse
from pathlib import Path

import numpy as np

from geodesic_testbed.numpy_api import sample_geodesic
from geodesic_testbed.polyline_view import dumps_view, to_polyline_view


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--curvature", type=int, choices=[-1, 0, 1], default=1)
    args = parser.parse_args()
    view = to_polyline_view(sample_geodesic(args.curvature, np.linspace(0, 2, 101)))
    text = dumps_view(view)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(text + "\n")
    print(f"Wrote {len(view['positions'])} visualization-only positions to {args.output}")


if __name__ == "__main__":
    main()
