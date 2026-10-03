# SPDX-License-Identifier: MPL-2.0
# Portable Godot 4 display consumer; no Python, solver, file I/O or scene owner.
# Raw JSON must pass csr_polyline_view.loads_view before reaching build_view().
class_name CsrPolylineView
extends RefCounted

const MAX_POINTS := 100000
const MAX_FLOAT32 := 3.4028234663852886e38
const HEADERS := {
	"format": "csr-polyline-view.v1",
	"role": "visualization-only",
	"coordinates": "csr-ambient-x0-x1-x2",
	"units": "model-unit",
}
const KEYS := [
	"format", "role", "coordinates", "units", "geometry", "curvature",
	"source_result_id", "arc_lengths", "positions",
]
const GEOMETRIES := {0: "euclidean-plane", 1: "unit-sphere", -1: "hyperbolic-plane"}


static func _refuse(message: String) -> Dictionary:
	return {"ok": false, "error": message}


static func _number(value: Variant) -> bool:
	return (typeof(value) == TYPE_INT or typeof(value) == TYPE_FLOAT) and is_finite(float(value))


static func _reference(value: Variant) -> bool:
	return value == null or (typeof(value) == TYPE_STRING and value.length() <= 512 and not value.strip_edges().is_empty())


static func validate_view(view: Variant) -> Dictionary:
	# This checks a Dictionary, not JSON syntax or authenticity of a result ID.
	if typeof(view) != TYPE_DICTIONARY or view.size() != KEYS.size():
		return _refuse("view must have exactly the display fields")
	for key in KEYS:
		if not view.has(key):
			return _refuse("missing display field: " + key)
	for key in HEADERS:
		if typeof(view[key]) != TYPE_STRING or view[key] != HEADERS[key]:
			return _refuse("unsupported display declaration: " + key)
	var k: Variant = view["curvature"]
	if not _number(k) or (k != -1 and k != 0 and k != 1):
		return _refuse("unsupported curvature")
	if typeof(view["geometry"]) != TYPE_STRING or view["geometry"] != GEOMETRIES[int(k)]:
		return _refuse("geometry and curvature disagree")
	if not _reference(view["source_result_id"]):
		return _refuse("invalid result reference")
	var raw: Variant = view["positions"]
	if typeof(raw) != TYPE_ARRAY or raw.size() < 2 or raw.size() > MAX_POINTS:
		return _refuse("positions must be an array of 2..100000 triples")
	var raw_s: Variant = view["arc_lengths"]
	if typeof(raw_s) != TYPE_ARRAY or raw_s.size() != raw.size():
		return _refuse("arc_lengths must correspond to positions")
	var previous := -1.0
	for value in raw_s:
		if not _number(value) or value < 0 or value <= previous:
			return _refuse("arc_lengths must be finite, nonnegative and increasing")
		previous = float(value)
	var points := PackedVector3Array()
	points.resize(raw.size())
	for i in range(raw.size()):
		var row: Variant = raw[i]
		if typeof(row) != TYPE_ARRAY or row.size() != 3:
			return _refuse("each position must be an array of three numbers")
		for value in row:
			if not _number(value) or absf(float(value)) > MAX_FLOAT32:
				return _refuse("position must fit finite float32 display range")
		points[i] = Vector3(float(row[0]), float(row[1]), float(row[2]))
	return {"ok": true, "points": points}


static func try_build(points: PackedVector3Array, source_result_id: Variant = null) -> Dictionary:
	# Caller owns attaching/freeing the returned node. No scene writes occur.
	if points.size() < 2 or points.size() > MAX_POINTS:
		return _refuse("polyline requires 2..100000 points")
	if not _reference(source_result_id):
		return _refuse("invalid result reference")
	for point in points:
		if not point.is_finite():
			return _refuse("non-finite display position")
	var indices := PackedInt32Array()
	indices.resize(2 * (points.size() - 1))
	for i in range(points.size() - 1):
		indices[2 * i] = i
		indices[2 * i + 1] = i + 1
	var arrays: Array = []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = points.duplicate()
	arrays[Mesh.ARRAY_INDEX] = indices
	var wire := ArrayMesh.new()
	wire.add_surface_from_arrays(Mesh.PRIMITIVE_LINES, arrays)
	if wire.get_surface_count() != 1:
		return _refuse("engine did not construct the requested surface")
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	wire.surface_set_material(0, material)
	var node := MeshInstance3D.new()
	node.name = "SurfacePath"
	node.mesh = wire
	node.set_meta("csr_role", "visualization-only")
	node.set_meta("csr_coordinates", "caller-supplied; no implicit conversion")
	if source_result_id != null:
		node.set_meta("csr_source_result_id", source_result_id)
	return {"ok": true, "node": node}


static func build_view(view: Variant) -> Dictionary:
	var checked := validate_view(view)
	if not checked["ok"]:
		return checked
	var result := try_build(checked["points"], view["source_result_id"])
	if result["ok"]:
		var node: MeshInstance3D = result["node"]
		for key in HEADERS:
			node.set_meta("csr_" + ("view_format" if key == "format" else key), view[key])
		node.set_meta("csr_geometry", view["geometry"])
	return result


static func build(points: PackedVector3Array, source_result_id: String = "") -> MeshInstance3D:
	# Keep the original buffer API; use try_build() for structured refusals.
	var result := try_build(points, null if source_result_id.is_empty() else source_result_id)
	if not result["ok"]:
		push_error(result["error"])
		return null
	return result["node"]
