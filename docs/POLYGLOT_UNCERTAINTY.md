# Shared heading uncertainty across path samples

`geodesic_testbed.polyglot_uncertainty.heading_uncertainty_inputs` exports one
initial heading perturbation shared by one to eight selected samples of an
existing TransferRecord. The original heading-column adapter checks each sample,
explicit units, index and deterministic mean perturbation validity.

```python
from geodesic_testbed.polyglot_uncertainty import heading_uncertainty_inputs

export = heading_uncertainty_inputs(record, samples=[4, 10],
    delta_heading=0.0001, heading_variance=1e-8,
    heading_scale=0.001, displacement_scale=0.01)
```

The response vector is b*delta_heading; its covariance is b*variance*b.T.
Samples are correlated through the same initial heading, not assigned
independent marginal uncertainties. Zero headings and valid singular covariance
remain supported. The record is not mutated or reintegrated.

The exported variance alone does not establish distributional support inside a
deterministic perturbation envelope. No lateral, surface, calibration or
measurement-noise contribution is inferred. This bounded interface is not the
complete uncertainty-budget machinery already owned by this repository.

The returned notation.domain-uncertainty-inputs.v1 is plain data. The
[Terminal covariance adapter](https://github.com/giasonpooni/Notations-Engineering-Terminal/blob/8782bee2a83087cf66d325e0b4b42a4fe5b04cdb/src/ciw/polyglot_uncertainty.py)
uses the existing covariance-artifact validator and composes approved native
affine operations through SCR/Rust with explicit C++ or Julia selection. Its
[contract](https://github.com/giasonpooni/Notations-Engineering-Terminal/blob/8782bee2a83087cf66d325e0b4b42a4fe5b04cdb/docs/POLYGLOT_UNCERTAINTY.md)
separates exact rational reference checking, retained inspection and fresh replay.
No new solver, provider dependency, covariance repair or proof claim is added.

Run `pytest -q tests/test_polyglot.py tests/test_polyglot_uncertainty.py` for the
producer tests. The new module is explicitly instrument-facing in the existing
layer registry; no substrate module may depend on it. Native qualification
remains the separately executed Terminal/SCR gate, not a consequence of passing
these Python tests. GSC consumes the retained full covariance as an inspection
view and cannot admit it as state or turn it into physical validation.
