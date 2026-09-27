# Curved Surface Runtime

**A Notation Systems project.**

**Geodesic path sensitivity, uncertainty propagation, and replayable inspection
planning for curved-surface engineering.**

[notations.io](https://notations.io) · [Notations Engineering Terminal](https://github.com/giasonpooni/Notations-Engineering-Terminal) · [Numerical reference](NUMERICAL_REFERENCE.md) · [Component interfaces](docs/STACK_ROLE.md)

**Curved Surface Runtime** is developed as a **Notation Systems project**.
Notation Systems builds scientific and industrial tooling that connects models,
measurements, computation, and inspectable results. This project supplies a
focused geometry instrument: how an error in a path's starting position or
heading propagates along a curved surface, with explicit numerical and
first-order-validity limits. It is not a general-purpose physics engine.

The project remains independently usable. **Notations Engineering Terminal** organizes
investigations and exposes supported tools; this repository owns the geodesic/Jacobi
calculation and its versioned transfer-record boundary. Clients and adapters consume
those records rather than replacing the solver or its verification rules.

## Engineering use cases

| Use case | Computational contribution | What remains separate |
|---|---|---|
| Curved-surface manufacturing | Propagate starting-pose tolerances into lateral and heading envelopes. | Servo dynamics, material response, and process qualification. |
| Robotic or scanner-path planning | Compare declared candidate paths against explicit sampled limits. | Robot kinematics, collision checking, calibrated sensing, and motion authorization. |
| Surface-model comparison | Diagnose curvature, integration-resolution, and first-order approximation effects. | Upstream surface reconstruction and physical validation. |
| BIM-linked inspection | Supply retained, replayable path assessments to State Estimator for BIM. | IFC identity, building-state belief, and acceptance policy. |

## Computational path

```mermaid
flowchart TD
  S["Declared surface/chart or path-geometry-v1"] --> N["Geodesic/Jacobi calculation"]
  N --> T["Transfer record: grid, units, frame, Phi, provenance"]
  N --> D["Chart, convergence and invariant diagnostics"]
  T --> B["Deterministic tolerance envelopes"]
  T --> C["Declared covariance propagation"]
  T --> I["Sampled inspection-plan comparison"]
  I --> R["Retained report and explicit postprocessing replay"]
```

The transfer map carries **lateral offset and heading error**, not two
interchangeable numbers. For the transverse Jacobi equation,

```text
j''(s) + K(gamma(s)) j(s) = 0

Phi(s) = [[a(s), b(s)], [a'(s), b'(s)]]
z(s) = Phi(s) z(0)
```

The exact equation has `det Phi = 1`; observed drift is a numerical diagnostic,
not a correction imposed on the solver. Deterministic tolerance boxes and
covariance propagation remain distinct operations. Frames, observation modes,
calibration references, resolution, and validity limits are explicit.

![Curvature-aware path sensitivity on parametric surfaces](figures/surfaces-testbed-v1.png)

## Install and try

Python 3.11+; NumPy is the core dependency.

```bash
git clone https://github.com/giasonpooni/Curved-Surface-Runtime.git
cd Curved-Surface-Runtime
python -m pip install -e ".[dev]"
python -m pytest -m "not numerical"
python -m pytest -m numerical
```

```python
import numpy as np
from geodesic_testbed import Units, constant_curvature_trace

trace = constant_curvature_trace(np.linspace(0.0, 2.0, 21), curvature=0.0)
record = trace.as_transfer_record(units=Units("m", "radian"))
print(record.cross_track_error(max_lateral=0.001, max_heading=0.001)[-1])
```

This plane fixture gives a first-order cross-track bound of 0.003 m at 2 m.
It is a computational example, not a calibrated measurement.

## Replayable inspection exchange

[The inspection extension](src/geodesic_testbed/inspection.py) consumes an explicit
`surface-inspection-request-v1` and complete serialized transfer records. It reuses
`assess_route`; it neither traces a new mesh path nor imports a BIM engine.

The narrow metre/radian profile supports 1–16 candidates and 2–4096 samples per
record. A request commits full record contents, starting-pose tolerance, and positive
limits for cross-track error, heading error, path length, and Wronskian drift.
Candidate transfer frames and observation modes must agree. Failed candidates
remain visible, with normalized utilization and a separately reported validity status.

```bash
python -m geodesic_testbed.inspection request.json records.json --output study.json
```

`verify(report, expected_request)` performs **fresh record-postprocessing replay**
and creates a separate verification occurrence. It requires the expected request
independently and compares the full recomputed report. It does not rerun the
originating surface integration, authenticate a producer, or create an SP1 proof.

[State Estimator for BIM](https://github.com/giasonpooni/State-Estimator-for-BIM)
binds this planning result to a current world and IFC element. A mapping digest
records an explicit association; it does not prove spatial registration. This
extension has dedicated tests and a paired integration gate, not a qualified
physical deployment or automatic registration of a terminal operation.

See [the inspection guide](docs/INSPECTION_EXCHANGE.md).

## Numerical verification

The retained reference reports contain **345 declared checks across two stages,
0 failed**. The existing CI regenerates and compares numerical evidence; the
inspection extension's tests are additional, not part of that reference count.

| Retained numerical result | Reported bound or result |
|---|---|
| Imported-path constant-curvature anchors | Error at most 4.4e-13. |
| Imported-path transfer determinant | Drift at most 2.5e-14. |
| Declared curvature interpolation | Piecewise-linear order 1.9997; the monotone-cubic comparison differs by a factor of 580 at the coarsest tested grid. |
| Validity-envelope comparison with the available closed form | Agreement within 0.72%. |
| Re-probing the fitted validity bound | Declared tolerance reproduced within 1.3% in the reported cases. |
| Declared correlated-noise example | 6.8% of the information of the independent-noise comparison. |

These figures describe the committed experiments, not universal performance
bounds. The exact previous technical exposition, commands, interpretation,
and numerical limitations are preserved in [Numerical reference](NUMERICAL_REFERENCE.md)
with historical naming retained. See also [the boundary](docs/BOUNDARY.md),
[measurement contracts](docs/MEASUREMENT.md), and [contributor invariants](CONTRIBUTING.md).

## Scientific and operational boundaries

A Jacobi field is first order; sampled limit satisfaction is not a continuous-path
guarantee. A geodesic need not remain globally shortest. Chart truncation and
unknown validity must not silently become success. No triangle-mesh solver,
collision checker, sensor driver, material model, or physical validation is supplied.

Covariance validation remains strict: finite nonnegative variances, compatible
zero rows/columns, dimensionless symmetry/PSD checks, and output revalidation.
No clipping, jitter, averaging, or invented uncertainty repairs an invalid input.
The new deterministic planning envelope does not replace the joint uncertainty
or residual-analysis machinery.

A replay is scoped to the computation it actually repeats. A digest is not a
publisher signature or a proof of physical truth. Numerical results do not
admit evidence, authorize construction, or command equipment. The project has
no SP1 guest; external proof integration must qualify a separately specified claim.

## Project identity and license

Current repository: **Curved-Surface-Runtime**. The Python package
`curved-surface-geodesic-sensitivity`, import `geodesic_testbed`, existing CLI,
and historical record identities remain unchanged. The shorter name does not
broaden the verified physics. The predecessor repository name is
`Curved-Surface-Geodesic-Sensitivity-Runtime`.

## License

**Mozilla Public License 2.0** — see [LICENSE](LICENSE).

**Project stewardship: Notation Systems.** Existing license and contributor
notices remain unchanged. This positioning update does not relicense the
runtime or any other component of the Notations ecosystem.
