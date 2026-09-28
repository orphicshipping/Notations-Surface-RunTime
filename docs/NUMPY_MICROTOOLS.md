# Surface-path microtools: arrays first, engines optional

This increment exposes the existing CSR constant-curvature reference kernel
through a small NumPy API. It adds a display-only interchange and a Blender
consumer without creating another solver, state store, or NET runtime.
Existing `geodesic_testbed` imports, numerical kernels, path artefacts, CIW
operations, provider pins, and MPL-2.0 terms are unchanged. This is not a
NumPy/SciPy upstream feature or a new package-index release.

## Ordinary arrays

Install this repository from its feature branch with `python -m pip install -e .`.
NumPy is required; SciPy and engines are not required for these operations.

```python
import numpy as np
from geodesic_testbed.numpy_api import sample_geodesic

path = sample_geodesic(1, np.linspace(0.0, 2.0, 101))
assert path.positions.shape == (101, 3)
assert path.tangents.shape == (101, 3)
assert path.geometry == "unit-sphere"
```

`sample_geodesic(K, s, origin=None, direction=None)` delegates to the existing
`SpaceForm.exp`, for `K` in `{0, +1, -1}`. It returns independent, read-only
float64 samples. The optional origin and unit tangent are explicit ambient
3-vectors. A custom origin requires an explicit tangent; invalid points,
nonunit/nontangent directions, wrong hyperboloid sheet, nonfinite values,
and nonincreasing/nonnegative-domain violations are refused, not projected
or normalized. Input/output tangent-bundle residuals must remain within the
wrapper's declared absolute tolerance `1e-10`. Floating-point overflow or
loss of that constraint fidelity is refused.

These are closed-form reference samples, not a newly qualified numerical
integrator, arbitrary mesh-geodesic solver, navmesh, or shortest-path service.
Arc length is **not time**; tangents are derivatives with respect to arc length,
not automatically velocity. Coordinates use CSR's existing ambient chart:
the reference plane lies at x2=1, the sphere has unit radius, and the
hyperboloid uses the existing indefinite ambient metric. An ordinary Euclidean
rendering of the hyperboloid does not preserve intrinsic hyperbolic distance.

## Explicit display projection

```python
from geodesic_testbed.polyline_view import dumps_view, loads_view, to_polyline_view

view = to_polyline_view(path)  # source_result_id stays None
text = dumps_view(view)
assert loads_view(text) == view
```

`csr-polyline-view.v1` is a **visualization-only** derived format, not a
replacement for any canonical path/state/evidence contract. It carries only
the explicit model/coordinate/unit declaration, arc-length samples, positions,
and an optional caller-supplied `source_result_id`. That reference is not
created, authenticated, or treated as evidence by this adapter. No operation,
execution, verification, or admission identity is invented. Format validation
is not a claim of scientific correctness.

The strict reader refuses unknown/missing fields, duplicate JSON keys,
NaN/Infinity, inconsistent lengths/model metadata, nonfinite positions, and
positions outside float32 display range. Transport is bounded to 16 MiB and
2..100000 vertices. A one-point numerical sample is allowed by the numerical
API but cannot be exported as a polyline. No code or scene instructions are
executed while reading. No implicit metre conversion, axis swap, or frame
registration is performed. The original float64 numerical result is not
replaced by an engine's display buffer.

Generate a sample without overwriting an existing output:

```bash
python examples/engines/export_reference.py reference-view.json --curvature 1
```

## Blender consumer

Run in Blender's Python with this checkout's `src` on `PYTHONPATH` and its
NumPy dependency available. `bpy` is imported only when the operation is
explicitly called, not on ordinary package import.

```python
from geodesic_testbed.blender_view import create_polyline
obj = create_polyline(view, name="Reference path")
```

This creates a new wire-mesh object in the supplied or current collection.
It does not overwrite existing objects, clear the scene, change application
state authority, create collision geometry, or install a Geometry Nodes node.
Call it on Blender's main thread; display transforms belong to the caller.
Failed creation cleans up only newly created objects/data.

The real-engine smoke gate is supplied but **not qualified in this increment**:

```bash
PYTHONPATH=src blender --background --python-exit-code 1 --python examples/engines/blender_smoke.py
```

Missing Blender/bpy is failure, not a passing or skipped native qualification.
The exit-code flag ensures a Python assertion failure fails the process.

## Godot and Bevy buffer consumers

`examples/engines/CsrPolylineView.gd` is a Godot 4 buffer-consumer template. It
validates a caller-supplied `PackedVector3Array`, constructs an unattached
`MeshInstance3D` line strip, and leaves `add_child`/live state to the application.
`examples/engines/bevy_polyline.rs` provides a validated component constructor
and gizmo draw system for the application's existing world and pinned Bevy
version. Its Rust tests are supplied, not reported as executed.

Both templates are **native-unqualified**: neither Godot nor a Bevy/Rust
build ran here. They do not include JSON parsers, language bindings, a new
Cargo workspace, a new physics world, or a second simulation owner. Consumers
must explicitly adapt validated positions and declare units/frame transforms.
A native integration claim requires the consuming project's pinned version,
real execution, invalid-input checks, and retained buffer-comparison evidence.

## Validation and boundaries

48 focused tests passed locally on Python 3.13.5 / NumPy 2.3.5. They cover
all three existing kernels, reference values, constraint/overflow refusals,
array ownership, display validation, JSON round trips, limits, and a **mocked**
Blender API boundary with creation/cleanup checks. The export example produced
101 display vertices. No real-engine smoke test is included in that count.

The local run used a partial source checkout, with the unchanged
`engine/spaceforms.py` verified against Git blob
`58172b3f70480c6dfbf1b4c37399efd6e2836b80`. It did not exercise the full package
initializer, packaging, legacy suite, or lint. Existing PR CI is the complete
checkout gate; its result must be inspected separately.

```bash
python -m pytest tests/test_numpy_microtools.py -q
python -m pytest -q
ruff check .
```

NET remains the workbench; CSR remains the scientific provider. ESM, SCR,
measurement-chain, clock, covariance, and verification responsibilities are
not absorbed by these microtools. Native C++/Rust/Julia implementations should
use the existing execution foundation when justified by measured workloads,
not force this reference kernel into an unnecessary four-language rewrite.
