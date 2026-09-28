# Microtool regression repair and native qualification

This increment extends PR #8, without replacing the companion Surface Path
operation work in CSR PR #7 or NET PR #62. The latter is a separate,
explicitly pinned controller integration. No NET provider pin is changed here.

## Full-checkout regressions found

The original PR #8 run `36476577847` passed its scientific numerical suite,
artefact regeneration, determinism, and wheel checks, but failed the contract
jobs. The failures were not numerical-kernel failures:

* Three new modules were missing from the existing mandatory layer inventory.
  `numpy_api` now belongs to the substrate; `polyline_view` and `blender_view`
  are consumers. Completeness checks remain mandatory. Additional AST checks
  forbid canonical contracts and substrate modules from importing display code
  or `bpy`, including relative import forms.
* The simplified README moved seven quoted bounds to `TECHNICAL_REFERENCE.md`.
  The bound tests now read that document; every bound, comparison direction,
  report/check family, and slack test is unchanged. Both root documents are
  scanned for report counts/schema claims, with a new coverage assertion.
* The README now states the actual Mozilla Public License 2.0 name. The licence
  file and source licences are unchanged; no licensing test is removed.

## New executable qualifications

`.github/workflows/microtools-native.yml` installs real packages, not stub
initializers or mocked numerical kernels. Original full-suite CI is unchanged.
Its actions are pinned by commit. Dependency versions/environment and checkout
SHAs are recorded with the reports. This is not a fully locked OS environment.

**Blender:** Python 3.11, `bpy==4.5.3`, NumPy 2.3.5, Ubuntu 24.04. The native
Blender wheel is verified against its PyPI SHA-256 before installation. The
Blender Foundation distributes this real Blender Python module; it is not the
mock used by the ordinary unit tests. `tools/check_blender_microtools.py`
checks all three surfaces, actual float32 mesh vertices, wire edges, metadata,
name collisions, unchanged inputs, invalid-input refusal, allocation-failure
cleanup, and preservation of pre-existing scene datablocks. The supplied link
failure is deliberate fault injection; the Blender allocations being cleaned
up are real. The script fails when Blender is missing or the declared version
differs. Output is written only after the checks pass.

This qualifies the **native datablock API**, not interactive UI behavior,
rendered pixels, GPU drivers, throughput, or physical accuracy. Godot and Bevy
remain separately unqualified in this increment.

**Cross-provider composition:** Python 3.13 / NumPy 2.3.5 on Linux and Windows.
CSR is built from this PR checkout. JSPT is pinned to
`ca2bb547188f019e853290819e71d821405e268c` in
`giasonpooni/Jacobian-Sensitivity-Testbed`. Both packages are installed normally,
without editable source overrides. The example compares endpoint means,
heading Jacobians, and first-order covariances against independent analytical
references on all three surfaces. No scientific implementation is copied
between providers. Missing providers fail instead of skipping or substituting
fixtures. These runs do not exercise NET and do not mint evidence, operation,
execution, or verification identities.

With the declared packages available:

```bash
python tools/check_blender_microtools.py blender-native.json
python examples/engines/compose_heading_uncertainty.py composition.json
```

Both writers use create-only output files. CI retains JSON reports, dependency
installation reports, exact checkouts, and environment lists for 30 days.
Native and full-suite results must be inspected at the exact PR revision;
the existence of this workflow or guide is not a passing result. At commit
creation these jobs have not yet run; observed outcomes belong in the PR log.

External installation reference: https://pypi.org/project/bpy/4.5.3/
