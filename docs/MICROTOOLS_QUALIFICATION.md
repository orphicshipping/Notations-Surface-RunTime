# Microtool regression repair and native qualification

This increment extends PR #8, without replacing the companion Surface Path
operation work in CSR PR #7 or NET PR #62. The latter is a separate,
explicitly pinned controller integration. No NET provider pin is changed here.

## Full-checkout regressions found

Original PR #8 run `36476577847` passed numerical science, artefact generation,
determinism and wheel checks, but failed contract jobs. The repairs preserve
requirements rather than removing checks: register new modules in the existing
layer inventory; point seven unchanged numerical bound assertions at their new
home, `TECHNICAL_REFERENCE.md`; scan both root documents for claims; and name
the actual Mozilla Public License 2.0 in the README. No bound, comparison,
check family or slack requirement was relaxed. Additional AST checks prohibit
contracts and substrate from importing display code or bpy. A subsequently
observed Ruff SIM300 failure in the added role assertion was also corrected.

## Dependency conflict found by real installation

Run `36479254364` passed installed CSR/JSPT composition on Linux and Windows.
Its Blender installation failed: bpy 4.5.3 requires NumPy >=1.26,<2, whereas
CSR declares NumPy >=2. No native Blender assertion ran in that failed job.
The solution is not a forced incompatible installation or a weaker CSR pin.

`src/csr_polyline_view.py` now owns the display reader and Blender construction
operation, using only the standard library until an explicit bpy call. The
scientific `polyline_view` and `blender_view` modules delegate to it, preserving
their public functions and the NumPy return type of scientific `validate_view`.
The one-file consumer is included in the normal CSR wheel but may be copied,
with its MPL notice, into an independent engine script environment. It imports
no CSR package, NumPy, or JSPT. This is a display adapter, not another solver,
state store, public package-index project, or runtime controller.

The format is JSON-native: nested lists and builtin finite numbers. Mixed
booleans/strings are refused elementwise, as are duplicate keys and excessive
nesting. Numeric arrays remain accepted by the scientific sampling API, not
implicitly coerced by the display reader. Source/result identity remains a
caller reference, not a certificate or authenticity claim.

## Executable qualification profiles

`.github/workflows/microtools-native.yml` uses pinned actions, retained checkout
identities, dependency installation reports, environment lists and JSON results.
The OS and all transitive dependencies are not claimed to be fully locked.

**Blender:** Ubuntu 24.04 / Python 3.11, two isolated environments. The scientific
environment installs CSR normally with NumPy 2.3.5 and exports three 101-point
fixtures. The consumer is copied from the installed wheel and compared bytewise
with its source. The engine environment installs the SHA-256-checked bpy 4.5.3
wheel with NumPy 1.26.4 and no scientific provider. Its test asserts that CSR and
JSPT are absent. It reads the exported JSON and checks actual float32 vertices,
wire topology, metadata, collision preservation, invalid-input refusal, real
allocation cleanup after an injected link failure, and preservation of existing
scene datablocks. Fixture and consumer SHA-256 values accompany the report.

This qualifies native datablock behavior, not rendered pixels, UI behavior,
GPU drivers, frame-time throughput or physical accuracy. Missing engines,
providers, wrong versions or failed checks fail the job rather than skipping.
Godot and Bevy remain native-unqualified templates in this increment.

**Composition:** Python 3.13 / NumPy 2.3.5 on Linux and Windows. CSR is installed
from this PR checkout. JSPT is pinned to
`ca2bb547188f019e853290819e71d821405e268c` in
`giasonpooni/Jacobian-Sensitivity-Testbed`. No editable source overrides or stub
package initializers are used. Endpoint mean, heading Jacobian, and first-order
covariance are compared with analytical references on all three surfaces.
No mathematical implementation is copied between providers and no NET session
or scientific verification identity is invented by this check.

For the separated Blender profile, generate with the science interpreter, then
consume with the engine interpreter and only the portable file on PYTHONPATH:

```bash
python tools/export_blender_fixtures.py fixtures
# In the engine environment:
python tools/check_blender_microtools.py fixtures blender-native.json
```

Standalone/local tests: 47 portable-consumer tests passed on Python 3.13.5,
including an isolated `-I -S` process with site-packages disabled. This is not
native engine execution or the full scientific suite. Existing PR CI remains
the complete regression gate; inspect its exact revision and result. At this
commit's creation, the corrected two-environment native job has not yet run.
Observed later outcomes belong in the PR log, not inferred from this guide.

Reports use create-only paths; CI retains uploaded artifacts for 30 days.
External wheel reference: https://pypi.org/project/bpy/4.5.3/
