# Godot Surface Path consumer

A portable GDScript microtool for displaying explicit path buffers in an existing
Godot 4 application. It does not own the scene, run a scientific solver, install
Python, or register a second NET controller. Copy
`examples/engines/CsrPolylineView.gd` into the application and retain its MPL-2.0
notice. The scientific producer and engine can be separate processes/machines.

## Ordinary buffers

```gdscript
const SurfacePath = preload("res://CsrPolylineView.gd")

func show_reference() -> void:
    var points := PackedVector3Array([
        Vector3(0, 0, 1), Vector3(1, 0, 1), Vector3(2, 0, 1),
    ])
    var result := SurfacePath.try_build(points)
    if not result["ok"]:
        push_error(result["error"])
        return
    var node: MeshInstance3D = result["node"]
    add_child(node)  # The application, not the microtool, owns attachment.
```

`try_build(points, source_result_id=null)` validates a finite 2..100000-point
buffer and optional reference, constructs an indexed-line `ArrayMesh`, and
returns `{ok: true, node: ...}` or `{ok: false, error: ...}`. It never attaches a
node or changes existing nodes. The caller owns `free()`/`queue_free()`, display
transforms and lifecycle. Positions are copied, with no implicit axis/unit
conversion. The original `build(points, source_result_id="")` API is preserved;
it logs a refusal and returns null rather than a structured refusal.

Use buffers already expressed in the intended display coordinates. This generic
buffer operation does not assert that the points came from CSR or lie on a
surface. Coincident consecutive points are permitted; it does not simplify or
repair geometry. A render buffer is not a metrological representation and can
lose float64 precision or very small components when converted to float32.

## Explicit CSR view dictionaries

`validate_view(view)` checks the existing `csr-polyline-view.v1` declarations,
real-number shapes, coordinate range, grid and optional result reference, without
creating an engine resource. `build_view(view)` additionally constructs the node
and preserves the model/frame/unit/result-reference metadata as node metadata.
Validation is format eligibility, not geodesic correctness or authentication.

Raw JSON **must first pass the existing strict** `csr_polyline_view.loads_view`.
Godot's JSON parser is permissive, including trailing commas; a decoded
Dictionary cannot reveal duplicate keys that a parser has already collapsed.
This consumer deliberately does not present `JSON.parse_string` as a strict
scientific reader or implement another JSON parser. The qualification runner
reads source files through the existing standard-library validator and generates
the only JSON passed to its fixed native test host. Applications must retain
an equivalent strict raw-data boundary before calling `build_view`.

The view is visualization-only: arc length is not time, model units are not
silently metres, and a Euclidean display of the hyperboloid does not preserve
intrinsic hyperbolic distance. No operation, execution or verification identity
is invented by the consumer. A result reference is supplied by the caller.

## Run the concrete native qualification

From an installed feature checkout with NumPy available:

```bash
python tools/export_blender_fixtures.py /tmp/surface-fixtures
# Prepare only. Does not discover or launch an executable.
python tools/godot_microtools.py /tmp/surface-fixtures /tmp/prepared.json
# Explicit execution on Linux with Xvfb and Godot 4.5.1 installed.
LIBGL_ALWAYS_SOFTWARE=1 xvfb-run -a python tools/godot_microtools.py \
  /tmp/surface-fixtures /tmp/godot-qualification --godot /absolute/path/to/godot
```

Audit fixtures are limited to 1024 points per path before corpus expansion;
the native buffer API separately permits 100000 points and tests that boundary.
Destinations must not exist. Input refusal happens before engine launch or output
creation. The runner launches only the explicitly selected executable against
fixed local scripts, never a script/executable named by saved data. Missing
engine, nonzero exit, timeout, missing report, stale input/adapter hash, missing
checks, buffer mismatch or a wrong rendering backend fails qualification.
A success flag without every required check and exact buffers is insufficient.

The native test host has an ordinary scene tree solely to exercise ownership;
it is not an application framework. It uses X11 plus OpenGL compatibility under
Xvfb/Mesa rather than treating a dummy renderer as resource-readback evidence.
For each path it compares actual `ArrayMesh.surface_get_arrays` vertices and
indices against independently packed little-endian float32/int32 expectations,
checks metadata and caller transforms, preserves a colliding existing node,
and frees only newly created nodes. It also exercises malformed dictionaries,
nonfinite/oversized native buffers and the original buffer entrypoint.

`.github/workflows/godot-microtools.yml` retains fixture hashes, package-install
metadata, environment, actual checkout, engine logs, native buffers and the
separate host audit verdict. Its Godot 4.5.1 Linux archive is SHA-256 pinned to
`02ec53d1cc7dbb9cc6355393c61b9ab43d1244751a124f10248a4802830788cd`, taken from the
upstream release asset metadata. The pin is a tested profile, not a latest-version
claim. Inspect this workflow's result for the exact revision used.

## Qualification scope

Host-side Python tests are not native execution. Native resources/readback are
not rendered-pixel, camera/UI, hardware-GPU, throughput, Windows/macOS, or physical
validation. The existing full CSR regression workflow and Blender/composition
workflow remain separate mandatory evidence; success here does not waive them.
Bevy native qualification remains separate. Numerical kernels, NET/SCR interfaces,
existing operation pins, licence and default branch are unchanged by this increment.

Primary engine references:
- https://docs.godotengine.org/en/4.5/classes/class_arraymesh.html
- https://docs.godotengine.org/en/4.5/classes/class_json.html
- https://docs.godotengine.org/en/4.5/tutorials/editor/command_line_tutorial.html
- https://github.com/godotengine/godot-builds/releases/tag/4.5.1-stable
