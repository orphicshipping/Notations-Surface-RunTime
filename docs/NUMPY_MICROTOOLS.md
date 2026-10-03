# Surface-path microtools: arrays first, engines optional

Small NumPy APIs expose the existing CSR reference kernel without creating
another solver, state store or NET runtime. Scientific imports, mathematical
kernels, canonical path artefacts, CIW operations and provider pins retain their
identities. MPL-2.0 terms remain unchanged. This is not an upstream NumPy/SciPy
feature or a new package-index release.

## Ordinary arrays in the scientific environment

Install the feature-branch checkout with `python -m pip install -e .`.
NumPy >=2 is required by CSR; SciPy and engines are not required for sampling.

```python
import numpy as np
from geodesic_testbed.numpy_api import sample_geodesic

path = sample_geodesic(1, np.linspace(0.0, 2.0, 101))
assert path.positions.shape == (101, 3)
assert path.tangents.shape == (101, 3)
assert path.geometry == "unit-sphere"
```

`sample_geodesic(K, s, origin=None, direction=None)` delegates to `SpaceForm.exp`
for K in {0,+1,-1}. Returned float64 snapshots are independent and read-only.
Optional origin/direction are explicit ambient 3-vectors; a custom origin
requires an explicit unit tangent. Invalid points, wrong hyperboloid sheet,
nonunit/nontangent directions and invalid sample grids are refused, not
projected or normalized. The wrapper checks input/output tangent-bundle
residuals against an absolute tolerance of 1e-10 and refuses overflow.

This is reference sampling, not arbitrary-mesh navigation or a newly qualified
numerical integrator. Arc length is not time and tangents are not automatically
physical velocities. The plane lies at x2=1; the sphere is unit-radius; the
hyperboloid uses CSR's existing indefinite ambient metric. Euclidean display
distance on a hyperboloid is not its intrinsic hyperbolic distance.

## Explicit display projection

```python
from geodesic_testbed.polyline_view import dumps_view, loads_view, to_polyline_view

view = to_polyline_view(path)  # source_result_id stays None
text = dumps_view(view)
assert loads_view(text) == view
```

`csr-polyline-view.v1` is visualization-only, not a canonical state/evidence
contract. It carries model, coordinate and unit declarations, arc-length
samples, positions, and an optional unauthenticated caller result reference.
No operation, execution, verification or admission identity is invented.
Validation establishes format consistency, not scientific correctness.

The shared standard-library reader in `csr_polyline_view` requires JSON-native
lists and finite builtin numbers. It refuses mixed booleans/strings, unknown
fields, duplicate keys, NaN/Infinity, model/length disagreement, excessive
nesting, and positions outside float32 range. Limits are 16 MiB and 2..100000
vertices. A single scientific sample is not a drawable polyline. There is no
implicit axis/unit/frame conversion, code execution or engine import on read.
The scientific facade's `validate_view` still returns an independent ndarray;
the portable reader returns independent lists. Both use one validation body.

```bash
python examples/engines/export_reference.py reference-view.json --curvature 1
```

The exporter refuses to overwrite an existing output.

## Blender: independent consumer environment

**Do not install CSR into Blender's Python merely to draw a path.** The tested
installation profile exposed a real dependency conflict: bpy 4.5.3 uses NumPy
1.x while CSR requires NumPy 2.x. Keep scientific execution outside Blender.
Copy the single `src/csr_polyline_view.py` file, retaining its MPL notice, into
Blender's script search path. The same file is included in CSR's normal wheel.
It has no scientific-package or NumPy dependency and lazily imports bpy only
when creating a new object.

Inside Blender, read the separately exported JSON:

```python
from pathlib import Path
from csr_polyline_view import create_blender_polyline, loads_view

view = loads_view(Path("reference-view.json").read_text(encoding="utf-8"))
obj = create_blender_polyline(view, name="Reference path")
```

Call on Blender's main thread. The consumer creates a new wire object, does not
overwrite named objects or clear a scene, and cleans only its newly created
objects/data after a failure. Caller-owned display transforms and original
float64 scientific samples remain separate. No collision geometry or Geometry
Nodes node is claimed. Existing scientific clients may still import
`geodesic_testbed.blender_view.create_polyline`; it delegates to the same body.

The executable smoke script accepts a JSON file after `--`:

```bash
blender --background --python-exit-code 1 --python examples/engines/blender_smoke.py -- reference-view.json
```

The independent native CI profile and its limits are described in
[MICROTOOLS_QUALIFICATION.md](MICROTOOLS_QUALIFICATION.md). A passing native
bpy/datablock check is not an interactive UI or rendered-image qualification.
Consult exact CI outcomes rather than inferring success from a supplied script.

## Godot and Bevy

`examples/engines/CsrPolylineView.gd` accepts a `PackedVector3Array` and returns
an unattached line-strip mesh node. `examples/engines/bevy_polyline.rs` supplies
a validated component and gizmo system for the application's existing world.
They are native-unqualified templates: no Godot execution or Bevy compilation
is claimed here. The application owns JSON/buffer conversion, transforms,
scene insertion, runtime versions and live-state authority.

## Validation

The original increment had 48 focused partial-checkout tests, including a
mocked Blender API boundary; those did not qualify a real engine or the whole
package. The portable consumer adds 47 standalone tests, including site-packages
isolation, type/coercion refusals, JSON limits and mocked allocation cleanup.
Full regression, actual installed CSR/JSPT composition, and native Blender
readback are separate CI gates, not combined into a misleading single count.

```bash
python -m pytest tests/test_numpy_microtools.py tests/test_portable_polyline.py -q
python -m pytest -q
ruff check .
```

NET remains the workbench and CSR retains its mathematics. This increment does
not absorb SCR, ESM, measurement-chain, clock, covariance or verification
responsibilities. Native languages should extend the existing substrate when
a measured workload justifies them, not force a four-language rewrite.
