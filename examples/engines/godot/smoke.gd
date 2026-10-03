# SPDX-License-Identifier: MPL-2.0
# A real rendering backend is required for native ArrayMesh buffer readback.
extends SceneTree

const Consumer = preload("res://CsrPolylineView.gd")
var checks: Array = []
var samples: Array = []


func record(label: String, passed: bool) -> void:
	checks.append({"id": label, "passed": passed})
	if not passed:
		printerr("FAILED: " + label)


func _initialize() -> void:
	call_deferred("run_checks")


func run_checks() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		printerr("requires prepared fixture JSON and a fresh output path")
		quit(2)
		return
	if FileAccess.file_exists(args[1]):
		printerr("refusing to overwrite native report")
		quit(2)
		return
	var input := FileAccess.open(args[0], FileAccess.READ)
	if input == null or input.get_length() > 16 * 1024 * 1024:
		printerr("missing or oversized prepared fixture")
		quit(2)
		return
	# Only the strict Python preparer's output is accepted by this test host.
	# Do not reuse this JSON parse as an untrusted-file reader in an application.
	var parser := JSON.new()
	if parser.parse(input.get_as_text()) != OK:
		printerr("invalid prepared fixture JSON")
		quit(2)
		return
	input.close()
	var payload: Dictionary = parser.data
	var parent := Node3D.new()
	root.add_child(parent)
	parent.position = Vector3(10, 20, 30)
	var existing := Node3D.new()
	existing.name = "SurfacePath"
	parent.add_child(existing)
	existing.position = Vector3(7, 8, 9)

	for case in payload["cases"]:
		var before: String = JSON.stringify(case["view"], "", true, true)
		var result := Consumer.build_view(case["view"])
		record(case["id"] + "/accepted", result["ok"])
		if not result["ok"]:
			continue
		var node: MeshInstance3D = result["node"]
		record(case["id"] + "/unattached", node.get_parent() == null)
		record(case["id"] + "/identity-transform", node.transform == Transform3D.IDENTITY)
		var mesh: ArrayMesh = node.mesh
		record(case["id"] + "/surface", mesh.get_surface_count() == 1)
		record(case["id"] + "/primitive", mesh.surface_get_primitive_type(0) == Mesh.PRIMITIVE_LINES)
		var arrays: Array = mesh.surface_get_arrays(0)
		if arrays.size() != Mesh.ARRAY_MAX:
			record(case["id"] + "/readback-available", false)
			node.free()
			continue
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		var vertices_hex := vertices.to_byte_array().hex_encode()
		var indices_hex := indices.to_byte_array().hex_encode()
		record(case["id"] + "/vertices", vertices_hex == case["vertices_f32le_hex"])
		record(case["id"] + "/indices", indices_hex == case["indices_i32le_hex"])
		var expected_meta: Dictionary = case["metadata"]
		for key in expected_meta:
			record(case["id"] + "/metadata/" + key, node.get_meta(key, null) == expected_meta[key])
		record(case["id"] + "/no-verification-id", not node.has_meta("verification_id"))
		record(case["id"] + "/result-reference-presence", node.has_meta("csr_source_result_id") == (case["view"]["source_result_id"] != null))
		parent.add_child(node)
		record(case["id"] + "/caller-transform", node.global_position == parent.global_position)
		record(case["id"] + "/collision-preserved", existing.get_parent() == parent and existing.name == "SurfacePath" and existing.position == Vector3(7, 8, 9))
		record(case["id"] + "/input-unchanged", JSON.stringify(case["view"], "", true, true) == before)
		samples.append({"id": case["id"], "vertex_count": vertices.size(), "edge_count": indices.size() / 2, "vertices_f32le_hex": vertices_hex, "indices_i32le_hex": indices_hex})
		node.free()
		record(case["id"] + "/caller-cleanup", parent.get_child_count() == 1)

	for case in payload["invalid_views"]:
		var child_count := parent.get_child_count()
		var result := Consumer.build_view(case["view"])
		record("refusal/" + case["id"], not result["ok"] and not result.has("node"))
		record("no-scene-write/" + case["id"], parent.get_child_count() == child_count)
		if result.has("node"):
			result["node"].free()

	# Invalid native buffers cannot be represented in strict JSON.
	var bad_buffers := {
		"empty": PackedVector3Array(),
		"singleton": PackedVector3Array([Vector3.ZERO]),
		"infinity": PackedVector3Array([Vector3.ZERO, Vector3(INF, 0, 0)]),
		"nan": PackedVector3Array([Vector3.ZERO, Vector3(NAN, 0, 0)]),
	}
	for label in bad_buffers:
		var result := Consumer.try_build(bad_buffers[label])
		record("native-buffer/" + label, not result["ok"] and not result.has("node"))
		if result.has("node"):
			result["node"].free()
	var large := PackedVector3Array()
	large.resize(Consumer.MAX_POINTS + 1)
	var oversized := Consumer.try_build(large)
	record("native-buffer/oversized", not oversized["ok"])
	if oversized.has("node"):
		oversized["node"].free()
	large.resize(Consumer.MAX_POINTS)
	for i in range(large.size()):
		large[i] = Vector3(i * 0.01, 0, 0)
	var maximal := Consumer.try_build(large)
	record("max-buffer/accepted", maximal["ok"])
	if maximal["ok"]:
		var max_node: MeshInstance3D = maximal["node"]
		var max_arrays: Array = max_node.mesh.surface_get_arrays(0)
		var max_vertices: PackedVector3Array = max_arrays[Mesh.ARRAY_VERTEX]
		var max_indices: PackedInt32Array = max_arrays[Mesh.ARRAY_INDEX]
		record("max-buffer/vertices", max_vertices.to_byte_array() == large.to_byte_array())
		record("max-buffer/indices", max_indices.size() == 2 * (Consumer.MAX_POINTS - 1) and max_indices[-2] == Consumer.MAX_POINTS - 2 and max_indices[-1] == Consumer.MAX_POINTS - 1)
		max_node.free()
	var points := PackedVector3Array([Vector3.ZERO, Vector3.ONE])
	var legacy: MeshInstance3D = Consumer.build(points)
	record("legacy-buffer/accepted", legacy != null)
	if legacy != null:
		record("legacy-buffer/no-result-id", not legacy.has_meta("csr_source_result_id"))
		points[0] = Vector3(99, 99, 99)
		var saved: PackedVector3Array = legacy.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
		record("legacy-buffer/no-alias", saved[0] == Vector3.ZERO)
		legacy.free()
	parent.free()
	var passed := true
	for check in checks:
		passed = passed and check["passed"]
	var report := {
		"scope": "Godot native display resources; not physical or pixel validation",
		"engine": Engine.get_version_info(), "os": OS.get_name(),
		"rendering_method": RenderingServer.get_current_rendering_method(),
		"adapter_sha256": FileAccess.get_sha256("res://CsrPolylineView.gd"),
		"input_sha256": FileAccess.get_sha256(args[0]),
		"checks": checks, "samples": samples, "passed": passed,
	}
	var output := FileAccess.open(args[1], FileAccess.WRITE)
	if output == null:
		printerr("cannot write native report")
		quit(2)
		return
	output.store_string(JSON.stringify(report, "\t", true, true) + "\n")
	output.close()
	print("CSR Godot checks: ", checks.size(), " passed=", passed)
	quit(0 if passed else 1)
