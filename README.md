# Notations Surface Runtime

**Surface Path: explore paths on curved surfaces and how small changes alter their trajectories.**

[Notation Systems](#notation-systems) · [Technical reference](TECHNICAL_REFERENCE.md) ·
[Documentation](docs) · [Contribution guide](CONTRIBUTING.md) ·
[Copyright and licence](#copyright-and-attribution)

## NET micro-tool

| Identity | Value |
| --- | --- |
| User-facing capability | **Surface Path** |
| Proposed NET operation | `geometry.surface_path` |
| Current repository | `Notations-Surface-RunTime` |
| Existing runtime | Curved Surface Runtime / CSR; `geodesic_testbed` |
| Current scope | Numerical trajectories, first-order variation and uncertainty experiments on supported surface models |

The friendly name describes the geometry capability to expose through
[Notations Systems Terminal (NET)](https://github.com/giasonpooni/Notations-Systems-Terminal).
The operation name is an interface target, **not a newly implemented command or
proof of an installed adapter**. Existing documented interfaces remain the
runnable entry points. Surface Path handles the declared curved-surface models;
**Mesh Path** is the separate tool name for intrinsic paths on supported meshes.

How does a small change in a path's initial position or heading propagate as
the path moves along a curved surface? CSR studies that question using declared
surface models, numerical trajectories and first-order variation.

![Surface Path: Curved Surface Runtime parametric-surface testbed](figures/surfaces-testbed-v1.png)

*Repository experiment figure; not gameplay footage or a physical measurement.*

## Notation Systems

**Notation Systems develops evidence-backed industrial intelligence, computational instrumentation and tooling for physical systems.** Its purpose is to connect domain expertise, observations and declared models to inspectable computation, justified decisions and bounded production work.

The industrial domains remain **PAYLOAD** (organizations, facilities, materials, shipments and networks, including Caravan), **LANDSHARK** (land/site, ownership/use and spatial constraints), and **TRADEWIND** (contracts, prices and exposure). PayloadOS/ESM retain governed industrial evidence/state responsibilities; Dossier Services packages scoped service outputs. NET is the shared workbench/control plane, not a replacement for those authorities or specialist mathematics.

**Cartesian Graphics** is the firm's games, graphics, physics and simulation studio/label: 1792 primary, Garibaldi secondary, Geronimo on hold. Manufacturing, robotics, materials/chemistry, GIS/remote sensing, DSP and analytics are engineering workload families, not additional public product rooms or completed-adapter claims. Shared primitives do not merge industrial evidence with game state, clocks or release authority.

Work by **[Giason Pooni](https://github.com/giasonpooni)** retains contributor and upstream attribution. Each repository keeps its own implementation, status and licence. The organizational relationship does not assert a separately incorporated subsidiary; project links do not imply hosted services or released games.

## Role, contribution and status

| Field | This project |
| --- | --- |
| Role | Specialist geometry and path-sensitivity tool; portfolio categories: **Research** and **Simulation**. |
| Author's work | Mathematical formulation, computational implementation, transfer-map and covariance experiments, reference comparisons and diagnostics. |
| Runtime identity | Existing **`geodesic_testbed`** package and interfaces; repository branding does not rename them. |
| Status | Research software with bounded supported surface models and explicitly documented numerical limits; NET alias registration is separate implementation work. |

## What this contributes

The project connects a supported surface and initial conditions to a path,
its sensitivity, and inspectable numerical checks. Its reference comparisons,
convergence studies and covariance assumptions remain part of the instrument's
scientific scope—not conclusions inferred from an attractive rendering.

In the intended **expert input → reviewed specification → typed work → observed execution → verification → authorized integration/release** workflow, this repository supplies declared geometry operations. NET coordinates supported operations while Godot or Bevy owns interactive state and Blender authors assets. These are integration applications, not a claim that CSR accepts any Blender mesh or supplies a universal game-navigation solver.

Typed composition must respect the metric, coordinates, frames, units, uncertainty and supported model. It is not automatic cross-language translation or a proved universal category-theoretic framework. Optional C++–Rust–Python–Julia bindings do not require every project to run four runtimes. NET / `net` / `ciw`, CSR and historical operation identities remain intact.

Evidence, operation specifications, execution attempts and verification records remain distinct. General expertise capture, dependency-aware rebuilding and secured agent workers remain development targets; logical containers and MCP interfaces are not OS isolation. Measure accepted, integrated useful work against human effort, cost, rework and domain-specific validation. A successful 1792 workload does not establish physical validity for another domain.

## Quickstart and technical reference

The complete existing installation instructions, experiments, equations,
validation scope and implementation notes are preserved **verbatim** in
[TECHNICAL_REFERENCE.md](TECHNICAL_REFERENCE.md), unchanged by this update. Relative documentation and
figure links keep their original root base. Use the documented setup/profile
for the experiment being run; a recorded numerical check is not physical
validation or a cross-platform performance guarantee.

[NET](https://github.com/giasonpooni/Notations-Systems-Terminal) remains the
workbench. This repository, formerly `Curved-Surface-Runtime`, retains its own mathematics, tests and implementation.

## Copyright and attribution

**© 2026 Giason Pooni, for original contributions.** The Notation Systems and
Cartesian Graphics relationship does not claim ownership over third-party tools
or inherited code. Contributor and upstream copyright notices remain in force.

The existing [LICENSE](LICENSE), source notices and third-party terms continue
to govern the code and included materials. This documentation update does not
relicense the project, add a blanket “all rights reserved” restriction, or
change the rights already granted by those terms.
