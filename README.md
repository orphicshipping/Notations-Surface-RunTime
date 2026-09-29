# Notations Surface Runtime

**Surface Path: compute paths on supported curved surfaces and examine how initial errors propagate.**

[Technical reference and setup](TECHNICAL_REFERENCE.md) · [Research profile](#research-profile) · [Documentation](docs) · [Contributing](CONTRIBUTING.md) · [Licence](LICENSE)

How does a small change in initial position or heading affect a path farther along a surface? CSR connects a declared surface and initial conditions to a numerical trajectory, first-order variation, uncertainty and inspectable checks.

![Surface Path: Curved Surface Runtime parametric-surface testbed](figures/surfaces-testbed-v1.png)

*Repository experiment figure—not gameplay footage or a physical measurement.*

## NET micro-tool

| Identity | Value |
| --- | --- |
| User-facing capability | **Surface Path** |
| Proposed NET operation | `geometry.surface_path` |
| Current repository | `Notations-Surface-RunTime` |
| Existing runtime | Curved Surface Runtime / CSR; `geodesic_testbed` |
| Current scope | Numerical trajectories, first-order variation and uncertainty experiments on supported surface models |

The operation name is an interface target, **not a newly installed command or adapter**. Use the documented runtime interfaces. Surface Path handles declared surface models; Mesh Path is a separate capability for intrinsic paths on supported meshes. This is not an arbitrary Blender-mesh importer or a universal navigation solver.

## Notation Systems

**Frontier Tooling and Instrumentation for Digital Futures.** Notation Systems develops computational instruments and operational tooling that connect scientific methods, specialized computation and human expertise.

[Notations Systems Terminal](https://github.com/giasonpooni/Notations-Systems-Terminal) composes supported work. This repository retains its own mathematical implementation. The firm's operational domains and Cartesian Graphics' interactive worlds, simulation and digital-IP programme remain distinct applications. Shared geometry does not merge industrial evidence with game state or creative release decisions. [Organization profile](https://github.com/giasonpooni/Notations-Systems-Terminal/blob/b41b84922d4963a9206202029afd1e78b9451f9c/PUBLIC_POSITIONING.md).

## Role, contribution and status

Research software for geometry and path sensitivity, with declared model and numerical limits. Original work includes mathematical formulation, implementation, transfer-map/covariance experiments, reference comparisons and diagnostics. Runtime identity **`geodesic_testbed`**, NET / `net` / `ciw`, recorded operations and historical pins are retained.

## What this contributes

The meaningful output is not just an attractive curve: it is a trajectory accompanied by the assumptions and checks needed to assess it. Numerical agreement, covariance validity and physical validation remain different claims.

NET can coordinate qualified geometry operations while Blender authors assets and Godot or Bevy owns application state. Python, Julia, Rust and C++ are possible specialist implementations, not four mandatory runtimes. No automatic language translation, proof guarantee or CUDA acceleration is introduced by this profile.

## Research profile

**Question:** which geometric and uncertainty properties survive a supported transformation, and where does a local approximation fail?

Use closed-form references where available, convergence studies, perturbation sweeps and invariant diagnostics. Compare error against step size, initial perturbation and chart/regime boundaries; retain refusals and counterexamples. An empirical error envelope is not a global theorem or a claim that a rendering validates the physical model.

The broader programme studies composition and representation using bounded specimens like this one. Performance work should separate numerical accuracy from runtime, memory and transfer cost, with exact provider/hardware identities. [Research protocol](https://github.com/giasonpooni/Notations-Systems-Terminal/blob/b41b84922d4963a9206202029afd1e78b9451f9c/RESEARCH_PROGRAMME.md).

## Quickstart and technical reference

[TECHNICAL_REFERENCE.md](TECHNICAL_REFERENCE.md) retains the complete existing setup, experiments, equations, validation scope and numerical limitations **unchanged**. Use the instructions for the selected experiment/profile. Its root-relative figures and documentation links retain their original base.

This update changes no source, tests, dependencies, operation contract or workflow and claims no new numerical, physical or performance qualification. Evidence, specifications, execution attempts and verification remain separate.

## Copyright and attribution

**© 2026 Giason Pooni, for original contributions.** Contributor and upstream notices remain in force. The [LICENSE](LICENSE), source notices and third-party terms continue to govern the materials. The organization/IP positioning transfers no rights, changes no legal status and does not relicense the project.
