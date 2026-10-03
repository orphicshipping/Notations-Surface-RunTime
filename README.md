# Surface Path

**Explore paths on curved surfaces and how small changes alter their trajectories.**

[Portfolio](https://notation.systems) · [Technical reference](TECHNICAL_REFERENCE.md) ·
[Documentation](docs) · [Contribution guide](CONTRIBUTING.md) ·
[Copyright and licence](#copyright-and-attribution)

## NET micro-tool

| Identity | Value |
| --- | --- |
| User-facing name | **Surface Path** |
| Proposed NET operation | `geometry.surface_path` |
| Implementation repository | `Curved-Surface-Runtime` |
| Existing runtime | Curved Surface Runtime / CSR; `geodesic_testbed` |
| Current scope | Numerical trajectories, first-order variation and uncertainty experiments on supported surface models |

The friendly name describes the geometry capability to expose through
[Notations Engineering Terminal (NET)](https://github.com/atomtrapping/Notations-Systems-Terminal).
The operation name is an interface target, **not a newly implemented command or
proof of an installed adapter**. Existing documented interfaces remain the
runnable entry points. Surface Path handles the declared curved-surface models;
**Mesh Path** is the separate tool name for intrinsic paths on supported meshes.

How does a small change in a path's initial position or heading propagate as
the path moves along a curved surface? CSR studies that question using declared
surface models, numerical trajectories and first-order variation.

![Surface Path: Curved Surface Runtime parametric-surface testbed](figures/surfaces-testbed-v1.png)

*Repository experiment figure; not gameplay footage or a physical measurement.*

## Organization

**Notation Systems Inc** is the parent organization: a scientific computing and systems engineering company developing computational instruments, software and interactive environments for understanding and building physical and virtual systems.

The company's development direction connects measurement, state estimation and sensor fusion, scientific modelling, simulation and execution, from materials and machines to interactive worlds.

| Division | Focus |
| --- | --- |
| **Notations Gaming** | Games, graphics, world building, interactive environments and gameplay simulation. |
| **Notations Manufacturing** | Design, machinery integration, process development, fabrication and production systems. |
| **Notations Laboratories** | Research and experimental validation in scientific computing, measurement, physics and chemistry modelling, materials and simulation. |

**Repository role:** Surface Path contributes declared curved surface trajectories, first order variation and uncertainty experiments to **Notations Laboratories**. It can inform simulation development across **Notations Manufacturing** and **Notations Gaming**, subject to its supported models. Scientific validation and gameplay state retain separate authority.

## Role, contribution and status

| Field | This project |
| --- | --- |
| Role | Specialist geometry and path-sensitivity tool; portfolio categories: **Research** and **Simulation**. |
| Author's work | Mathematical formulation, computational implementation, transfer-map and covariance experiments, reference comparisons and diagnostics. |
| Runtime identity | Existing **`geodesic_testbed`** package and interfaces; the micro-tool name does not rename them. |
| Status | Research software with bounded supported surface models and explicitly documented numerical limits; NET alias registration is separate implementation work. |

## What this contributes

The project connects a supported surface and initial conditions to a path,
its sensitivity, and inspectable numerical checks. Its reference comparisons,
convergence studies and covariance assumptions remain part of the instrument's
scientific scope—not conclusions inferred from an attractive rendering.

In the wider workflow, NET can compose supported geometry operations while a
Godot or Bevy project owns its interactive state and Blender owns authored assets.
These are integration applications, not a claim that CSR already accepts any
Blender mesh or provides a universal game-navigation solver.

Evidence, operation specifications, execution attempts and verification records
remain distinct. This naming update changes no numerical contract, integration
availability, evidence-admission rule or release authority.

## Quickstart and technical reference

For direct array use, see [NumPy microtools](docs/NUMPY_MICROTOOLS.md):
`sample_geodesic`, explicit display export, and optional engine consumers.
These reference-path tools do not replace the existing retained-operation contracts.

The complete existing installation instructions, experiments, equations,
validation scope and implementation notes are preserved **verbatim** in
[TECHNICAL_REFERENCE.md](TECHNICAL_REFERENCE.md). Relative documentation and
figure links keep their original root base. Use the documented setup/profile
for the experiment being run; a recorded numerical check is not physical
validation or a cross-platform performance guarantee.

[NET](https://github.com/atomtrapping/Notations-Systems-Terminal) remains the
workbench. This repository retains its own mathematics, tests and implementation.

## Copyright and attribution

**© 2026 Giason Pooni, for original contributions.** Notation Systems Inc is the
parent organization, not a claim of ownership over third-party tools
or inherited code. Contributor and upstream copyright notices remain in force.

The code is distributed under the **Mozilla Public License 2.0 (MPL-2.0)**.
The existing [LICENSE](LICENSE), source notices and third-party terms continue
to govern the code and included materials. This documentation update does not
relicense the project, add a blanket “all rights reserved” restriction, or
change the rights already granted by those terms.

## Instrument role

[Notations Systems Terminal](https://github.com/atomtrapping/Notations-Systems-Terminal) composes supported work. This repository retains its own mathematical implementation. The firm's operational domains and Notations Gaming's interactive worlds, simulation and digital-IP programme remain distinct applications. Shared geometry does not merge industrial evidence with game state or creative release decisions. [Current organization](#organization).

## Research profile

**Question:** which geometric and uncertainty properties survive a supported transformation, and where does a local approximation fail?

Use closed-form references where available, convergence studies, perturbation sweeps and invariant diagnostics. Compare error against step size, initial perturbation and chart/regime boundaries; retain refusals and counterexamples. An empirical error envelope is not a global theorem or a claim that a rendering validates the physical model.

The broader programme studies composition and representation using bounded specimens like this one. Performance work should separate numerical accuracy from runtime, memory and transfer cost, with exact provider/hardware identities. [Historical research protocol](https://github.com/atomtrapping/Notations-Systems-Terminal/blob/b41b84922d4963a9206202029afd1e78b9451f9c/RESEARCH_PROGRAMME.md).

## Inspection interoperability

The [bounded inspection interface](docs/INSPECTION_EXCHANGE.md) exposes existing
report and retained-result fields for portable consumers. Read-only inspection
does not change the numerical solver, execute instruments or admit evidence.
