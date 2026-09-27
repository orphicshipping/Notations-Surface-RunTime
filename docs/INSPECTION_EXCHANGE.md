# Record-based inspection exchange

Curved Surface Runtime is a **Notation Systems project**. This extension makes its
existing path-tolerance calculations usable in retained, multi-instrument studies,
including the optional BIM inspection adapter. It does not depend on a BIM package.

## Concrete use

The harness `geodesic_testbed.inspection` receives a complete request and a map of
candidate IDs to complete producer-serialized `path-transfer-record-v2` records.
The new `surface-inspection-request-v1` and `surface-inspection-study-v1` envelopes
extend, rather than change, existing transfer schemas and native source digests.

The request commits:

- Opaque world, entity, quantity, spatial-frame, and mapping-declaration references.
- Full serialized candidate records, not only the shared geometry identity.
- Metre/radian units, starting-pose tolerance, and all sampled comparison limits.

The producer reuses `assess_route`. For each sample, its deterministic lateral
bound is `abs(a) * lateral + abs(b) * heading`; the heading bound uses the two
rate coefficients. Wronskian drift is reported and compared with an explicit
caller limit. Normalized utilization compares like quantities. Missing, extra,
or inconsistent candidates are refused; candidates that exceed limits are retained.
A truncated chart is a negative result, not a completed path.

Ranking uses sampled-limit satisfaction, native dimensionless amplification, then
candidate ID as a stable tie-breaker. The record's declared validity is a separate
output; ranking does not assert that a first-order approximation is experimentally
valid. No covariance has been replaced by a deterministic tolerance box: those
remain separate existing operations.

## Boundary checks

The profile accepts 1–16 candidates, 2–4096 samples each, and up to 4 MiB of serialized
data per bounded document. The combined request/record or report/request envelope
is also subject to that byte bound. It requires complete native serialization,
consistent resolution metadata, an identity initial transfer map, and an explicit
geodesic declaration. It refuses automatic unit conversion, numeric string/boolean
coercion, duplicate JSON keys, nonfinite values, exponent overflow, and unrepresentable
calculations. Native transfer frames and observation modes must agree across candidates.

```sh
python -m geodesic_testbed.inspection request.json records.json --output study.json
```

The output is created exclusively; an existing file is not overwritten. A failed
write may leave a partial file. Consumers must validate the complete report before
using it; this command is not an atomic multi-file storage service.

## What verification means here

`verify(report, expected_request)` takes the expected request separately, captures
both inputs, recomputes the report, and compares their full canonical representations.
The retained report's versions must match this replay, so a changed runtime is not
silently treated as the same execution. The installed implementation still needs
normal source/build qualification; version strings and self-digests are not signatures.

The returned receipt has a fresh verification occurrence ID and identifies the same
report. Its kind is `native-record-postprocessing-replay`. This means replaying
calculation **over retained transfer records**, not recomputing the original geodesic
integration, verifying physical measurements, or invoking SP1. The request's world and
IFC identities are opaque here; the BIM consumer checks that they identify its current
world. A mapping digest does not itself validate spatial registration.

`may_authorize` stays false. Physical and cryptographic verification are explicitly
`not_performed`. Sampled limit satisfaction is not continuous-path certification,
complete scan coverage, collision clearance, or a motion permission.

## Tests and extension path

`tests/test_inspection_exchange.py` checks the plane, sphere, and hyperbolic reference
families against an independently calculated corner enumeration of the tolerance box.
It also checks deterministic ties, preserved negative candidates, strict JSON,
inconsistent native metadata, chart truncation, changed request bindings, consistently
rehashed numerical lies, exclusive CLI output, and separate replay identities.

The harness is declared in the existing layer map. The geodesic and covariance
kernels do not import it. The paired BIM gate must run with a real reviewed companion;
no success on this seam counts as genuine SP1 verification or field validation.
Future mesh-derived inputs, calibrated scan comparisons, or proof-producing checkers
must establish their own model, representation, and verification requirements.
