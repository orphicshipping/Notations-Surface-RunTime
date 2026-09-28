# Curved Surface Runtime in the Notation Systems stack

Notation Systems develops computational instrumentation and evidence infrastructure for industrial and cyber-physical systems.
This component owns **curvature-dependent path sensitivity**.
[Notations Engineering Terminal (NET)](https://github.com/giasonpooni/Notations-Engineering-Terminal)
is the programmable scientific controller when this numerical instrument is
composed with other projects. Its existing Python runtime remains `ciw`.
The [stack map](https://github.com/giasonpooni/Notations-Engineering-Terminal/blob/main/docs/STACK.md)
locates components and distinguishes implemented paths from specifications.

## Relationship to NET

The [controller architecture decision](https://github.com/giasonpooni/Notations-Engineering-Terminal/blob/1f5d2e6a1e58ca40074598f889b53e149e03d83e/docs/NET_CONTROLLER_BOUNDARY.md)
defines the target hierarchy; this link pins the review revision. It does not
establish a completed NET -> BIM -> CSR -> GSC execution path.

| NET owns | This repository owns |
| --- | --- |
| Investigation context, operation selection, explicit dispatch and cross-project result dependencies. | Supported surface/path contracts, geodesic and Jacobi integration, transfer maps, tolerance and covariance propagation. |
| Binding the declared request, source/runtime identity, retained outcome and verification references. | Numerical eligibility, convergence, invariant drift, observation-mode meaning and the limits of sensitivity predictions. |
| Inspection/replay requests and forwarding permitted path/sensitivity representations to GSC. | Scientific computation and native diagnostics; a viewer does not supply or revise them. |

NET submits an operation-specific surface/path definition, initial data,
arclength interval, method, uncertainty assumptions and requested output.
A pinned adapter must preserve the receiving contract rather than filling
missing values or converting units/frames implicitly. Existing package
`geodesic_testbed`, boundary schema strings, source pins and numerical reports
retain their identities. Standalone numerical use remains possible.

The exact `det(Phi) = 1` invariant belongs to this runtime's normalized
transverse Jacobi system. Numerical drift, convergence and validity are
reported here; NET must not force the numerical determinant to one or infer
this property for arbitrary transformation Jacobians. Deterministic tolerance,
first-order covariance, integration error and physical model validity remain
separate. NET cannot repair a covariance refused by this runtime.

CSE/BIM world semantics stay outside CSR. A BIM-to-surface integration must name
a supported geometry producer, world/source bindings, units, frames and any
registration evidence; a mapping digest or entity-linked fixture is not
physical registration. A display mesh is not an authoritative surface input.
ESM admission/release and physical motion authority remain separate from both
NET orchestration and this numerical result.

This documentation update adds no solver, adapter, operation registration,
interface endpoint or native-language port. Its boundary requirements do not
qualify a new end-to-end integration. Release/protection gates remain in force;
no merge, tag or publication is authorized by this document.

## Current boundary

| Property | Scope |
| --- | --- |
| Implementation | Executable numerical engine and tolerance experiments |
| Workbench connection | Standalone and bounded companion/adaptor paths; composed NET workflows require explicit integration qualification. |
| Inputs | Declared surfaces, geodesic initial data, perturbations and numerical/tolerance settings. |
| Outputs | Geodesic and Jacobi-field diagnostics, transfer maps, sensitivity and bounded tolerance reports. |

Numerical reference checks support their stated computational scope. They do not establish scanner calibration, robot dynamics or production inspection accuracy.

## Sensitivity and observation uncertainty

```mermaid
flowchart TD
C0["Eligible starting-pose covariance C0"] --> P["Propagate Phi C0 Phi transpose"]
  PHI["Transfer map in offset-heading coordinates"] --> P
  PHI --> F["Geometric focus diagnostics"]
  P --> O["Observation signal covariance"]
  H["Declared observation map H"] --> O
  O --> Q{"Signal plus noise eligible?"}
  R["Declared noise covariance R"] --> Q
  Q -->|"no"| X["Numerical refusal"]
  Q -->|"yes"| RHO["Dimensionless resolvability"]
  O --> RHO
  R --> RHO
  RHO --> T["Tracking outcome and event times"]
  A["Declared acquisition protocol"] --> T
```

Solid arrows show implemented numerical modules, conditional on their declared inputs. H specifies the observation coordinates. Signal covariance and noise R remain separate for resolvability, while the reported observation covariance is their sum. Covariance eligibility and positive noise requirements do not establish calibration. Focus diagnostics belong to the geometry; resolvability and acquisition timing also depend on the observation model and protocol. No physical sensor, command path or verification authority is represented.

[Instrumentation diagram atlas](https://github.com/giasonpooni/Notations-Engineering-Terminal/blob/main/docs/DIAGRAMS.md).

## Interoperability

Integrations use the component's documented contract and an explicit adapter. They preserve source observations, ordered quantities, units, coordinate/frame meaning, time semantics, missingness and declared uncertainty where applicable. An unimplemented field or conversion must be reported as unsupported rather than silently inferred.

Evidence identity names the source record; operation identity names the versioned computation; execution identity names an invocation; result identity names its output; verification identity names a scoped check. These are integration requirements, not a claim that every standalone repository already implements all five record types.

Display names and repository locations do not rename packages, schemas, operation IDs, retained corpus keys or historical runtime pins. CIW integrations use the exact source revisions named in its runtime manifests and operating guides; a provider's current default branch is not a substitute for that binding. Published numerical records retain their original run scope.

## Technical references

- [Overview and runnable instructions](../README.md)
- [docs/INSTRUMENT.md](INSTRUMENT.md)
- [docs/METHODS.md](METHODS.md)
- [docs/SURFACES.md](SURFACES.md)

Private customer state, deployment configuration and calibration knowledge are outside this public component description. Applicable repository licenses and source-data rights remain controlling; a shared stack identity is not a license grant or a change of repository visibility.
