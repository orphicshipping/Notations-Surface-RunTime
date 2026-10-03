# Curved-surface responses in the Julia–Python–Rust–C++ system

The curved-surface runtime continues to own geodesic/Jacobi integration,
transfer records, declared validity envelopes and covariance mathematics.
`geodesic_testbed.polyglot.heading_response_case` adds a plain-data route to the
existing Rust-supervised C++ and Julia affine providers in CIW/SCR.

```text
Python TransferRecord, with explicit units and heading validity
  -> selected b(s) * delta_heading case
  -> Python CIW normalization and identity binding
  -> SCR / Rust -> C++ OR Julia affine evaluation
  -> retained numerical result -> GSC read-only quantities
```

This is evaluation of a column of an existing transfer map, **not a port of the
surface integrator**, a new trajectory or a general coordinate transform.

```python
import numpy as np
from geodesic_testbed import Units, constant_curvature_trace
from geodesic_testbed.polyglot import heading_response_case

record = constant_curvature_trace(np.linspace(0, 1, 11), 1.0).as_transfer_record(
    units=Units(length="m"),
)
case = heading_response_case(record, sample=10, delta_heading=0.0001,
                             heading_scale=0.001, displacement_scale=0.01)
```

The signed output is `b(s) delta_heading` at the exact selected sample. Required
units are `m`, `mm` or `normalized_length`, with `radian` for heading. A heading
bound supported by the record's closed-form or geodesic-flow comparison must be
present and the requested perturbation must lie within it. Undeclared units,
unknown validity, invalid indices and nonfinite/coerced values are refused.
A heading bound does not establish a lateral or joint-perturbation envelope.

The model identity is a full SHA-256 of the complete serialized transfer record,
domain-separated with `notation.transfer-snapshot.v1`. This new snapshot
identity is distinct from the existing abbreviated geometry/source identifier;
no historical record schema or digest is rewritten. Keep the original transfer
record alongside the case. CIW binds the entire case (including scales, unit,
frame and selected sample) to its native request.

The companion implementation is in
`Notations-Engineering-Terminal/src/ciw/polyglot_linear_map.py`; its
`docs/JULIA_PYTHON_RUST_CPP.md` describes execution, inspection and native
qualification. This package does not depend on CIW or duplicate SCR code.

## Checks and scope

```sh
pytest -q tests/test_polyglot.py
```

Tests use real plane, sphere and hyperbolic TransferRecords, compare the emitted
column with the existing signed-separation calculation, and exercise refusal
and identity boundaries. These are Python producer checks, not fresh native
C++/Julia execution. That requires the separate CIW live-native gate.

The case says `first-order-mean-response-only`, `covariance: not_propagated`,
and `may_authorize: false`. Existing covariance and validity records remain
unchanged. The output is not a chord, world coordinate, measurement, calibration,
new covariance, construction acceptance or hardware command. No SP1 claim is
introduced. GSC imports numerical quantity views; it does not run this solver.
