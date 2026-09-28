# SPDX-License-Identifier: MPL-2.0
# Buffer-consumer template for Godot 4. Native qualification is still required.
# Callers adapt validated view.positions to PackedVector3Array explicitly.
class_name CsrPolylineView
extends RefCounted


static func build(points: PackedVector3Array, source_result_id: String = "") -> MeshInstance3D:
	# No scene writes until all input checks pass. The caller owns add_child().
	if points.size() < 2 or points.size() > 100000:
		push_error("Polyline requires 2..100000 points")
		return null
	if source_result_id.length() > 512 or (not source_result_id.is_empty() and source_result_id.strip_edges().is_empty()):
		push_error("Result reference must be absent or nonblank and at most 512 characters")
		return null
	for point in points:
		if not point.is_finite():
			push_error("Polyline contains a non-finite display position")
			return null
	var wire := ImmediateMesh.new()
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	wire.surface_begin(Mesh.PRIMITIVE_LINE_STRIP, material)
	for point in points:
		wire.surface_add_vertex(point)
	wire.surface_end()
	var node := MeshInstance3D.new()
	node.mesh = wire
	node.set_meta("csr_role", "visualization-only")
	node.set_meta("csr_coordinates", "caller-supplied; no implicit conversion")
	if not source_result_id.is_empty():
		node.set_meta("csr_source_result_id", source_result_id)
	return node
