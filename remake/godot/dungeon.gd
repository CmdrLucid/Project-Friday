extends "res://hands.gd"
# The rooms of the swamp shrine (0..30) and of the waterfall shrine (174..182) from inside (2026-12-23). Everything comes from the user's ROM: tools/dungeon_room.py (rooms/dun<N>.json: cells, exits,
# entities with their stats and the BEHAVIOUR PROGRAM of the original, story rules) and recipes/dungeon_rooms.py (dungeon_rooms/Dun<N>_Floor / _WallN / W / S / E.glb).
# Gates, switches, platforms, balls, crates and chests run the original programs (_run below, one command after the other as RunSpriteBehaviour does), so every puzzle works as in the ROM.
# Fighters (orcs, mushrooms, slimes) keep the remake's own fight; for the programs they only count ('all enemies fallen').
# Nigel walks 1.5 units per pass here and 2.0 in the original: TEMPO slows everything that moves or waits by the same share, so gaps, timers and balls are as hard as there.
# Key doors as in our classic build (Auto Key Doors, patch_autokey.py): walk against the door for 20 passes with a key in the bag.
const PUSH := 20                      # passes against the door
const GATES := [103, 104, 108]
var fighters := {27: "monsters/Lizard_Red.glb", 28: "monsters/Lizard_Blue.glb", 4: "orc", 5: "orc", 54: "monsters/Mushroom_Green.glb", 60: "slime", 61: "slime"}
var forms := {53: "nole_things/Raft", 144: "game/near/monsters/Bone_Heap", 145: "game/near/monsters/Bone_Heap", 100: "massan_angel/Angel_Statue", 103: "shrine_movers/Iron_Gate", 104: "shrine_movers/Iron_Gate", 108: "shrine_movers/Door_Locked", 19: "shrine_movers/Ball_Small", 20: "shrine_movers/Ball_Large", 21: "shrine_movers/Platform_Drip", 22: "shrine_movers/Crate_Iron",
	73: "shrine_movers/Spike_Ball_Small", 74: "shrine_movers/Spike_Ball_Large", 76: "shrine_movers/Platform_Wood", 83: "shrine_movers/Block_Great", 84: "shrine_movers/Switch_Square", 85: "shrine_movers/Switch_Round", 89: "shrine_movers/Platform_Earth", 90: "shrine_movers/Platform_Stone", 93: "shrine_movers/Platform_Stone_Large"}
var key_door := "shrine_movers/Door_Shrine.glb"      # drawn in the wall; an area may have its own
var walls := {}
const Cavern := preload("res://cavern.gd")
var cave = null                       # the great cave round the room (cavern.gd), null = walls as before
var push_n := 0
var to_fall := false
var into_pit := false
func _leave_sound() -> String:        # the original plays $54 only when nothing carries him (HandleFloorPit: SpriteUnderneath)
	if not into_pit and not to_fall: return super()
	return "" if things.any(func(d): return d.on and _rides(d)) else "fall"

var box := []                         # x0, y0, x1, y1 of the room inside, units
var floor_kind := {}
var hint_no_key := false

func _path(n: int) -> String:
	return _out_path(n).get_base_dir().path_join("dun%d.json" % n)

func _start_room() -> int:
	name = "Dungeon"
	if get_tree().root.has_meta("journey"):
		return int(get_tree().root.get_meta("journey").get("dun", 5))
	var r := OS.get_environment("LANDSTALKER_GODOT_DUN")       # test aid: room of a shrine to start in
	return int(r) if r != "" else 5

func _music_piece() -> String:
	return _piece_of(int(data.get("music", 1)))      # music byte of the room, acts.gd PIECES

var shut: Array = []                   # ways out the story has not opened yet
func _told(k: String) -> bool:          # a story flag while the room is read: the journey is handed over only afterwards (place.gd _build_ui), so it is looked up where the last room left it
	if not journey.is_empty(): return _flag(k)
	var root := get_tree().root
	if root.has_meta("journey"): return root.get_meta("journey").get("flags", {}).has(k)
	return OS.get_environment("LANDSTALKER_GODOT_FLAGS").split(",").has(k)
func _read_room() -> void:
	super()
	Slime.sunny = false
	var b: Array = data.box
	box = [b[0] * 16.0, b[1] * 16.0, (b[0] + b[2]) * 16.0, (b[1] + b[3]) * 16.0]
	data.as_made = data.things                # before the changes of the Build Mode
	data.things = preload("res://hand.gd").things_of(number, data.things)
	shut = data.exits.filter(func(e): return e.has("later") and not _told(str(e.later)))      # the stair down in 177 opens when Fara has been carried off, as in the original (RoomGfxSwapFlags; user 2027-01-01)
	data.exits = data.exits.filter(func(e): return not shut.has(e))
	for c in data.cells:
		var k := Vector2i(int(c[0]), int(c[1]))
		floor_kind[k] = int(c[4])
		if number == 15 and int(c[2]) == 0:     # the hall below the walkway is room 5: who jumps down lands there
			floor_kind[k] = 7
			data.fall = 5
		cells[k] = [c[2] * 16.0 if floor_kind[k] != 7 else -72.0, int(c[3]) != 0]
	for e in shut:
		for c in e.cells:
			cells[Vector2i(int(c[0]), int(c[1]))] = [float(e.z) + 16.0, false]
			floor_kind[Vector2i(int(c[0]), int(c[1]))] = 0
	var opened := {}
	for q in Cavern.walk(number, _out_path(1).get_base_dir().get_base_dir()):      # drawn floor that was shut in the original
		opened[Vector2i(int(q[0]), int(q[1]))] = true
		cells[Vector2i(int(q[0]), int(q[1]))] = [float(q[2]) * 16.0, false]
		floor_kind[Vector2i(int(q[0]), int(q[1]))] = 0
	var ours := {}                          # stairs and slabs of our own behind a door (cavern.py slabs)
	for q in Cavern.slabs(number, _out_path(1).get_base_dir().get_base_dir()): ours[Vector2i(int(q[0]), int(q[1]))] = true
	var out := []
	for e in data.exits:
		var q: Array = e.cells
		var r := Rect2(q[0][0] * 16.0, q[0][1] * 16.0, (q[-1][0] - q[0][0] + 1) * 16.0, (q[-1][1] - q[0][1] + 1) * 16.0)
		var to: Vector2 = {"N": Vector2(0, 1), "S": Vector2(0, -1), "W": Vector2(1, 0), "E": Vector2(-1, 0)}[e.side]
		var passes := 34
		if int(e.stairs) != 0:
			passes = 16 if int(e.stairs) < 0 else 12
		else:
			if e.side == "N": r.position.y -= 32.0      # the drawn doors: the cell of the map is the one before the wall
			if e.side == "W": r.position.x -= 32.0
			for k in 4:                       # the floor of the way through the wall and beyond it, for the last steps in the dark
				for c in q:
					var at := Vector2i(int(c[0]), int(c[1])) + Vector2i(-to) * (k + 1 if e.side in ["N", "W"] else k)
					if ours.has(at): continue
					if not cells.has(at) or cells[at][1] or opened.has(at) and cells[at][0] > float(e.z) + 8.0:      # the way through a door goes before a wall opened by the cave (338 north)
						cells[at] = [float(e.z), false]
						passage[at] = float(e.z)
		var zone := r.grow_individual(-2.0 if to.x != 0 else 0.0, -2.0 if to.y != 0 else 0.0, -2.0 if to.x != 0 else 0.0, -2.0 if to.y != 0 else 0.0)
		var m := r.get_center()
		out.append({"to": int(e.to), "at": [m.x, m.y], "dir": [to.x, to.y], "cells": q, "zone": [zone.position.x, zone.position.y, zone.size.x, zone.size.y], "z": float(e.z), "stairs": int(e.stairs), "passes": passes, "key": e.key, "side": e.side, "low": minf(float(e.z), q.map(func(c): return cells.get(Vector2i(int(c[0]), int(c[1])), [float(e.z)])[0]).min())})
	data.exits = out
	data["houses"] = []

# ---- light: dark stone, torches and candles (lamp.gd), a soft warm light from above as in the original's picture ----------------------------------------------------
func _open_sky() -> bool:                  # a room of an area that lies outside (thieves 226): light and sky of the outdoor rooms
	return false

func _build_environment() -> void:
	if _open_sky():
		super()
		return
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.008, 0.007, 0.010)
	if data.style == "nole":                   # the rock below the edges of the floor goes down into the dark
		var low := 1e9
		for c in data.cells: low = minf(low, float(c[2]) * 16.0)
		env.fog_enabled = true
		env.fog_light_color = env.background_color
		env.fog_density = 0.0
		env.fog_height = _at(0, 0, low - 34.0).y / CELL
		env.fog_height_density = 0.30
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.66, 0.66, 0.78) if data.style == "swamp" else Color(0.74, 0.70, 0.68) if data.style == "nole" else Color(0.60, 0.70, 0.82)
	env.ambient_light_energy = 0.42
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_white = 6.0
	env.ssao_enabled = true
	env.ssao_radius = 0.6
	env.ssao_intensity = 2.0
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_bloom = 0.04
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.10
	env.adjustment_saturation = _colour() * 0.98
	var we := WorldEnvironment.new()
	we.environment = env
	var attr := CameraAttributesPractical.new()
	attr.dof_blur_far_enabled = true
	attr.dof_blur_amount = 0.05
	we.camera_attributes = attr
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.light_color = Color(1.0, 0.93, 0.82) if data.style == "swamp" else Color(1.0, 0.93, 0.80) if data.style == "nole" else Color(0.88, 0.94, 1.0)
	sun.light_energy = 0.95
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 44.0
	sun.shadow_blur = 2.5
	sun.shadow_bias = 0.03
	sun.shadow_normal_bias = 1.0
	sun.rotation_degrees = Vector3(-58, 24, 0)
	add_child(sun)
	if Cavern.covers(number, _out_path(1).get_base_dir().get_base_dir()): Cavern.light(env, sun, Cavern.file_of(number, _out_path(1).get_base_dir().get_base_dir()))

func _build_sky() -> void:
	if _open_sky(): super()

func _meshes(n: Node) -> Array:
	var l := n.find_children("*", "MeshInstance3D", true, false)
	if n is MeshInstance3D: l.append(n)
	return l

# the sides of the blocks of the mines: olive and dark green as drawn (72,72,36 / 0,72,36 / 0,36,36), they were brown grey (2026-12-31); the hot rooms have their own red
const BLOCK_GREEN := Color(0.62, 0.74, 0.46)
# As with terrain_paint.gd, keep the shared colours alive while Godot retires
# the previous floor. Otherwise its surfaces lose their materials (257 to 262).
static var mine_colours := {}
func _green_blocks(n: Node3D) -> void:
	for m in _meshes(n):
		for i in m.mesh.get_surface_count():
			var was: Material = m.mesh.surface_get_material(i)
			if was == null or not was.resource_name in ["cave_crag_dry", "cave_bare_4_dry", "cave_bare_5_dry"]: continue
			var now: Material = m.get_active_material(i)
			if not now is BaseMaterial3D: continue
			var key := [assets_base, was.resource_name, now.albedo_color, now.normal_scale, now.uv1_scale, now.uv1_offset, now.uv1_triplanar, now.cull_mode]
			if not mine_colours.has(key):
				var own: BaseMaterial3D = now.duplicate()
				own.albedo_color = now.albedo_color * (BLOCK_GREEN if was.resource_name == "cave_crag_dry" else BLOCK_GREEN.lerp(Color(1.0, 1.0, 0.85), 0.55))
				mine_colours[key] = own
			m.set_surface_override_material(i, mine_colours[key])
# Rooms, neighbouring floors and the short ways out must sample the same materials.
func _room_part(room: int, part: String) -> Node3D:
	var n := _model(assets_base, {"file": "%s/Dun%d_%s.glb" % [Areas.folder(room), Areas.form(room), part + ("Shut" if part == "Floor" and room == number and not shut.is_empty() else "")]})
	if n != null and part == "Floor":
		var area := Areas.area(room)
		preload("res://terrain_paint.gd").dress(_meshes(n), assets_base, preload("res://terrain_paint.gd").own_area(room, area))
		if area == "mine": _green_blocks(n)
	return n

func _as_drawn() -> bool:                 # caves and dungeons built as in the original (2026-12-30): also Tibor and the tunnels of Helga, which have no cave round them
	if data.get("area", "") == "tibor": return not data.has("tree")
	if data.get("area", "") == "ost": return data.has("drawn")      # the tunnels under the Greenmaze and 645: built after the drawing (recipes/areas/ost.py, 2026-12-31)
	return cave != null and not cave.keeps(number, assets_base) and int(Cavern._book(Cavern.file_of(number, assets_base)).get("dark", 0)) == 1
func _build_training() -> Array:
	if Cavern.covers(number, assets_base): cave = Cavern.new()
	var own := ["Floor", "WallN", "WallW", "WallS", "WallE"]
	for k in range(2, 9):                 # rooms with corners have several walls to a side
		for side in "NWSE": own.append("Wall%s%d" % [side, k])
	for part in own:
		if (part.length() > 5 or part != "Floor" and (cave != null or data.has("drawn"))) and not FileAccess.file_exists(assets_base.path_join("%s/Dun%d_%s.glb" % [Areas.folder(number), Areas.form(number), part])):
			continue
		var n := _room_part(number, part)
		if n == null:
			continue
		n.position = _at(0, 0, 0)
		world.add_child(n)
		if part == "Floor" and data.get("area", "") == "tibor" and data.style == "cave": preload("res://holes.gd").tongues(self, n)
		if part == "Floor":
			if cave != null and not cave.keeps(number, assets_base):
				Cavern.cut_floor(n, number, assets_base, cave.own_cuts(self))
				if int(Cavern._book(Cavern.file_of(number, assets_base)).get("dark", 0)) == 1: preload("res://holes.gd").no_ring(n, number)
				cave.hang(n)
			if cave != null and cave.keeps(number, assets_base):
				cave.prepare(self)
				for m in _meshes(n):
					for i in m.mesh.get_surface_count():
						if m.mesh.surface_get_material(i) != null and m.mesh.surface_get_material(i).resource_name in ["crypt_body", "crypt_void", "mir_dark"]: m.set_surface_override_material(i, cave.plinth())
			elif cave != null:                # its water gives way to the lake
				var gone: Array = under_floor(number)      # or the black sides below a floor: rock and masonry of the cave stand there
				for m in _meshes(n):
					for i in m.mesh.get_surface_count():
						if m.mesh.surface_get_material(i) != null and gone.any(func(t): return m.mesh.surface_get_material(i).resource_name.begins_with(t)): m.set_surface_override_material(i, _nothing())
			continue
		if cave != null and cave.keeps(number, assets_base):      # the dark between the drawn arches of the tower: masonry as well
			cave.prepare(self)
			for m in _meshes(n):
				for i in m.mesh.get_surface_count():
					if m.mesh.surface_get_material(i) != null and m.mesh.surface_get_material(i).resource_name == "mir_vault": m.set_surface_override_material(i, cave.plinth())
		if part[4] in ["N", "W"] and _as_drawn():
			preload("res://holes.gd").lower(n, number, part, data.cells, data.exits)
			preload("res://holes.gd").smooth(n, number, part, data.exits, data.cells)      # round smooth openings as drawn
			for m in _meshes(n):             # and nothing but black in them
				for i in m.mesh.get_surface_count():
					if m.mesh.surface_get_material(i) != null and m.mesh.surface_get_material(i).resource_name in ["nole_dark", "cave_void"]: m.set_surface_override_material(i, _nothing())
		# Cutting a door adds a surface for the inner edge. Paint it with the wall.
		preload("res://terrain_paint.gd").dress(_meshes(n), assets_base, preload("res://terrain_paint.gd").own_area(number, Areas.area(number)))
		var s: String = part[4]
		if s in ["N", "W"] and (data.get("area", "") in ["thieves", "klein", "see"] or number >= 174 and number <= 182): preload("res://terrain_paint.gd").boulders(_meshes(n), Vector3(0, 0, 1) if s == "N" else Vector3(1, 0, 0), "%d/%s" % [number, part])
		walls[part.substr(4)] = {"parts": [], "seen": 1.0, "to": {"N": Vector3(0, 0, 1), "S": Vector3(0, 0, -1), "W": Vector3(1, 0, 0), "E": Vector3(-1, 0, 0)}[s], "at": (_at(box[0], box[1], 0) if s in ["N", "W"] else _at(box[2], box[3], 0)) / CELL}
		for m in _meshes(n):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF      # the light must not change with the camera
			walls[part.substr(4)].parts.append(m)
		if (number == 175 or data.style == "mir" or not data.get("runs", []).is_empty()) and not _meshes(n).is_empty():      # bent: every wall has its own place
			var bb: AABB = _meshes(n)[0].get_aabb()
			walls[part.substr(4)].at = (_at(0, 0, 0) + bb.position + bb.size / 2.0) / CELL
	if cave != null and data.get("area", "") in ["mine", "klein", "labyrinth", "kazalt"]:      # built without walls: only their sides, for the gates (marks.gd)
		for s in _door_sides().filter(func(k): return not walls.has(k)): walls[s] = {"parts": [], "seen": 1.0, "to": Vector3.ZERO, "at": Vector3.ZERO}
	if cave != null:
		var dark_: bool = int(Cavern._book(Cavern.file_of(number, assets_base)).get("dark", 0)) == 1
		for k in walls.keys() if dark_ or not cave.keeps(number, assets_base) else []:      # the cave takes their place, their doors stay (marks.gd); as in the original (cavern "dark", user 2026-12-30: 'Dungeon- und Hoehlenaufbau wie im Original') the drawn walls in the north and west stay, none in the south and east (their dark doorways stood free, 155), built rooms too
			var w: Dictionary = walls[k]
			if dark_ and str(k)[0] in ["N", "W"]: continue
			for m in w.parts: m.queue_free()
			w.parts = []
		cave.build(self)
		cave.settings(true)
	var items := []
	for p in data.get("props", []):       # statues, bowls of fire
		items.append({"file": p[0], "at": Vector2(p[1], p[2]), "low": float(p[3]), "yaw": float(p[4]), "size": float(p[5]) if p.size() > 5 else 1.0})
	return items

func _exit_tree() -> void:
	super()
	if cave != null: cave.settings(false)

func under_floor(n: int) -> Array:         # stuff of a floor model that gives way to the cave
	return ["flow_"] if Cavern.own_water(n, assets_base) else [] if Cavern.keeps(n, assets_base) else ["dark", "nole_dark", "crypt_void", "crypt_body", "cave_void", "mir_dark"]

func _nothing() -> Material:
	var m := ShaderMaterial.new()
	m.shader = Shader.new()
	m.shader.code = "shader_type spatial; void fragment() { discard; }"
	return m

func _drawn_walls() -> Array:              # massan.gd _blade_wall: also those of the rooms beside this one that are to be seen
	var out: Array = walls.values()
	for n in rooms_here: out.append_array(rooms_here[n].walls.values())
	return out
func _show_walls(dt: float) -> void:
	if cave != null:
		cave.follow()
		if cave.look.get("keep", 0) == 0:
			for w in walls.values():
				for m in w.get("frames", []):
					m.visible = true
					if hero == null: continue
					if not m.has_meta("mid"):
						m.set_meta("mid", m.global_position + Vector3(0, 1.8, 0) if not m is MeshInstance3D else m.global_transform * m.get_aabb().get_center())
						m.set_meta("meshes", _meshes(m))
					var thin := snappedf(0.9 * (1.0 - smoothstep(4.0, 7.0, cam.global_position.distance_to(m.get_meta("mid")))), 0.02)      # an arch right before the lens (340)
					if thin == m.get_meta("thin", 0.0): continue
					m.set_meta("thin", thin)
					for q in m.get_meta("meshes"): q.transparency = thin
			return
	_fade_walls(walls, dt, rooms_here.is_empty() or cave == null or cave.info.get("apart", 0) == 0)      # in a doorway the wall of his own room stands before him too
	for n in rooms_here:                    # the rooms beside this one have walls of their own
		if not rooms_here[n].has("cave") or rooms_here[n].cave == null or rooms_here[n].cave == cave: continue
		rooms_here[n].cave.follow()
		_fade_walls(rooms_here[n].walls, dt, false)

func _before_him(w: Dictionary, beside: float) -> bool:   # does this wall of a room beside his stand between the lens and him?
	if hero == null: return false
	if not w.has("low"):
		var b = null
		for m in w.parts:
			var q: AABB = m.global_transform * m.get_aabb()
			b = q if b == null else b.merge(q)
		w.low = b.position if b != null else Vector3.ZERO
		w.high = b.end if b != null else Vector3.ZERO
	var him: Vector3 = hero.global_position
	var a: float = (cam.global_position - w.at).dot(w.to)
	var b_: float = (him - w.at).dot(w.to)
	if a <= 0.0 or b_ > (-0.2 if beside < 2.0 else 0.3): return false
	var p: Vector3 = cam.global_position.lerp(him, a / (a - b_))
	return p.x > w.low.x - beside and p.x < w.high.x + beside and p.z > w.low.z - beside and p.z < w.high.z + beside

func _least_seen(_w: Dictionary) -> float: return 0.0      # areas/kerker.gd: a wall that must not go
func _fade_walls(those: Dictionary, dt: float, own: bool) -> void:
	var gone := []                          # a wall in several pieces goes as one
	if not own:
		for w in those.values(): if _before_him(w, 1.0 if is_same(those, walls) else 6.0): gone.append(w)
	for w in those.values():
		var seen: bool = (cam.global_position - w.at).dot(w.to) > 0.0 and not gone.any(func(q): return q.to == w.to and absf((q.at - w.at).dot(w.to)) < 1.5)
		w.seen = move_toward(w.seen, 1.0 if seen else _least_seen(w), dt * 5.0)
		var state: Array = [w.seen, w.parts.size()]
		if w.get("state") != state:          # only when something changes: finding and setting all of it in every picture cost half of the processor's time (647, 2026-12-26)
			w.state = state
			for m in w.parts:
				m.visible = w.seen > 0.01
				m.transparency = 1.0 - smoothstep(0.0, 1.0, w.seen)
		for m in w.get("frames", []):       # its gates stay when it is gone
			var on: bool = w.seen < 0.6
			if m.visible != on: m.visible = on
			if not on or hero == null: continue      # it never hides him: near it, it is half to be seen through
			if not m.has_meta("mid"):
				m.set_meta("mid", m.global_position if not m is MeshInstance3D else m.global_transform * m.get_aabb().get_center())
				m.set_meta("meshes", _meshes(m))
			var c: Vector3 = m.get_meta("mid")
			var by := Vector2(c.x - hero.global_position.x, c.z - hero.global_position.z).length() * CELL
			var thin := snappedf(0.55 * (1.0 - smoothstep(34.0, 60.0, by)), 0.01)
			if thin == m.get_meta("thin", -1.0): continue
			m.set_meta("thin", thin)
			for q in m.get_meta("meshes"): q.transparency = thin

const Marks := preload("res://marks.gd")
var marks: Node3D
var came_by = null                    # the door he came in by
# A way down in the floor of a cave shows steps that lead into the dark (as drawn: a shaft with lit steps and an arrow down); before it was a flat hole, no stair to be seen (181, user 2026-12-29)
const TREADS := 5
const STAIR_STONE := {"labyrinth": Color(0.42, 0.58, 0.95), "cataract": Color(0.42, 0.58, 0.95), "ember": Color(0.95, 0.55, 0.32), "mir": Color(0.55, 0.68, 0.95), "well": Color(0.42, 0.55, 0.85), "mine": Color(0.80, 0.70, 0.52)}
func _steps_down() -> void:              # they run along the shaft, down towards the lens (south or east), so treads and risers are seen, each darker than the one before
	if cave == null or number <= 30 or number == 93: return      # the swamp shrine and the castle have stairs of their own
	var stone := []
	for e in data.exits:
		if int(e.stairs) >= 0 or e.cells.size() < 2: continue
		if stone.is_empty(): stone = cave._stone_of_floor()
		var c: Array = e.cells
		var r := Rect2(c[0][0] * 16.0, c[0][1] * 16.0, (c[-1][0] - c[0][0] + 1) * 16.0, (c[-1][1] - c[0][1] + 1) * 16.0).grow(-0.3)
		var along := Vector2(1, 0) if r.size.x >= r.size.y else Vector2(0, 1)
		var beside := Vector2(along.y, along.x)
		var long: float = r.size.dot(along)
		var wide: float = r.size.dot(beside)
		var top := float(e.z) + 16.0
		var at := func(a: float, b: float, z: float) -> Vector3:
			var p: Vector2 = r.position + along * a + beside * b
			return Vector3(p.x, p.y, z)
		var tread := long / TREADS
		for k in TREADS:
			var z := maxf(top - 1.6 - k * 3.5, float(e.z) + 0.4)
			var low := maxf(z - 3.5, float(e.z) + 0.2)
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			var edge := SurfaceTool.new()       # its pale edge
			edge.begin(Mesh.PRIMITIVE_TRIANGLES)
			var nose := [at.call((k + 1) * tread - 1.1, 0, z + 0.12), at.call((k + 1) * tread - 1.1, wide, z + 0.12), at.call((k + 1) * tread + 0.05, wide, z + 0.12), at.call((k + 1) * tread + 0.05, 0, z + 0.12)]
			for o in [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2]:
				edge.set_normal(Vector3.UP)
				edge.add_vertex(_at(nose[o].x, nose[o].y, nose[o].z))
			for f in [[[at.call(k * tread, 0, z), at.call(k * tread, wide, z), at.call((k + 1) * tread, wide, z), at.call((k + 1) * tread, 0, z)], Vector3.UP], [[at.call((k + 1) * tread, 0, z), at.call((k + 1) * tread, wide, z), at.call((k + 1) * tread, wide, low), at.call((k + 1) * tread, 0, low)], Vector3(along.x, 0, along.y)]]:
				for o in [0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2]:
					var v: Vector3 = f[0][o]
					st.set_normal(f[1])
					st.set_uv((Vector2(v.x, v.y) if f[1] == Vector3.UP else Vector2(v.x + v.y, -v.z)) / 90.0)
					st.add_vertex(_at(v.x, v.y, v.z))
			st.generate_tangents()
			var m := MeshInstance3D.new()
			m.mesh = st.commit()
			var mat := StandardMaterial3D.new()
			mat.albedo_color = STAIR_STONE.get(str(cave.info.get("name", "")), Color(0.56, 0.68, 0.62)) * lerpf(1.0, 0.04, pow(float(k) / (TREADS - 1), 0.8))
			mat.albedo_color.a = 1.0
			mat.roughness = 0.9
			if stone[1] is BaseMaterial3D:
				mat.normal_enabled = stone[1].normal_enabled
				mat.normal_texture = stone[1].normal_texture
			m.material_override = mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			world.add_child(m)
			if k < TREADS - 1:
				var n := MeshInstance3D.new()
				n.mesh = edge.commit()
				var pale := StandardMaterial3D.new()
				pale.albedo_color = Color(0.95, 0.97, 0.92) * lerpf(1.0, 0.25, float(k) / (TREADS - 1))
				pale.albedo_color.a = 1.0
				n.material_override = pale
				n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				world.add_child(n)

# The arrow of the original over every stair (user 2026-12-29: 'mit den Pfeilen uebernehmen bei Treppen', then 'eher schwebend nach unten zeigen lassen wie im Original'): it hovers there, points down or up and always turns its face
# to the lens.  Not to be seen as long as a plate covers the stair.
const Arrow := preload("res://stair_arrow.gd")
var arrows: Array = []                 # [node, exit, place of the stair]
var arrow_n := 0
func _stair_arrows() -> void:
	arrows.clear()
	if data.has("tree"): return            # the warp trees and the way into Tibor: one walks into the trunk (user 2026-12-30)
	for e in data.exits:
		if int(e.stairs) == 0 or e.get("pad", false): continue
		var c: Array = e.cells
		var r := Rect2(c[0][0] * 16.0, c[0][1] * 16.0, (c[-1][0] - c[0][0] + 1) * 16.0, (c[-1][1] - c[0][1] + 1) * 16.0)
		var at := r.get_center()
		arrows.append([Arrow.put(world, _at(at.x, at.y, float(e.z) + (Arrow.DOWN if int(e.stairs) < 0 else Arrow.UP)), int(e.stairs) > 0), e, r])
	_show_arrows()
func _show_arrows() -> void:
	for a in arrows:
		var z := float(a[1].z)
		if is_instance_valid(a[0]): a[0].visible = not things.any(func(q): return q.on and not q.gone and a[2].grow(2.0).has_point(Vector2(q.pos.x, q.pos.y)) and q.pos.z < z + 15.0 and q.pos.z + q.tall > z + 4.0)
func _show_marks() -> void:
	if marks == null:
		_steps_down()
		_stair_arrows()
		for d in things:                    # chests stand 8 units from the wall, the boulders of the caves reach over them (user 2026-12-24: 'Kiste zum Teil in der Wand')
			if d.type == 18 and not d.has("shift"):
				var o := _off_wall(d.pos, 16.0 if data.style != "swamp" else 12.0)
				if o != Vector2.ZERO: d.shift = Vector3(o.x, o.y, 0)
		marks = Marks.new()
		world.add_child(marks)
		marks.start(self)

# Friday shows where he came in: when there is nothing to fight she waits beside that door (user 2026-12-24).  Y calls her home and sends her out again.
var she_stays := false                # he has called her home
var calm_n := 0
var waits_at := Vector3.INF
func _friday_button() -> void:
	if came_by == null or fly_mode not in ["", "hover"]:
		super()
		return
	she_stays = fly_mode == "hover"
	if she_stays: hover_at = Vector3.INF
	super()

func _doors_here() -> int:                  # doors of this room (one per way out, stairs and pits not counted twice)
	var seen := {}
	for e in data.exits: seen[[int(e.to), str(e.get("side", ""))]] = true
	return seen.size()

func _marks_the_way() -> bool: return true      # areas: false in rooms that are no dungeon (kerker.gd: the castle of Mercator, user 2026-12-25)

func _friday_waits() -> void:
	if came_by == null or flyer == null or without_her or not _raft().is_empty(): return
	if _doors_here() < 3 or not _marks_the_way(): return              # only where it is easy to lose the way (room 0 of the swamp shrine looks the same from every side): not in a corridor with two doors (user 2026-12-25)
	var scene: bool = held or talk_mode != "" or friday_out or walk_to != Vector2.INF
	var danger := false
	for f in _fighters():
		if not _out(f) and not f.get("calm", false) and Vector2(f.pos.x - pos.x, f.pos.y - pos.y).length() < 170.0: danger = true
	calm_n = 0 if danger or scene or not lock.is_empty() or walk_left > 0 or leaving != "" else calm_n + 1
	if not lock.is_empty() or scene:
		hover_at = Vector3.INF
		fly_look = NAN
		return
	if danger:                              # back to him, into the pack
		hover_at = Vector3.INF
		fly_look = NAN
		if fly_mode == "hover" and not lock_called and lock_since > 75: _call_friday()
		return
	if she_stays or calm_n < 50: return
	lock_called = false                     # lock.gd does not send her home now
	if fly_mode == "":
		_call_friday()
	elif fly_mode == "hover":
		if waits_at == Vector3.INF: waits_at = _beside_door()
		hover_at = waits_at
		fly_look = atan2(pos.x - waits_at.x, pos.y - waits_at.y)

func _beside_door() -> Vector3:            # on the side where there is more floor, never over a pit or in a wall
	var at := Marks.edge(self, came_by)
	var to := Vector2(came_by.dir[0], came_by.dir[1])
	var best := Vector3(at.x + to.x * 14.0, at.y + to.y * 14.0, float(came_by.z) + 40.0)      # no floor beside it: before the door, higher
	for s in [44.0, -44.0, 30.0, -30.0]:      # beyond the torches
		var p: Vector2 = at + to * 13.0 + Vector2(-to.y, to.x) * s
		var c = _cell_top(p.x, p.y)
		if c != null and absf(c - float(came_by.z)) < 17.0: return Vector3(p.x, p.y, maxf(c, float(came_by.z)) + 24.0)
	return best

# ---- coming in ---------------------------------------------------------------------------------------------------------
func _physics_process(dt: float) -> void:
	_stop_walk_in()
	_physics_process_ahead()
	super(dt)
	_out_of_the_void()
	arrow_n += 1
	if arrow_n % 12 == 0: _show_arrows()

func _stop_walk_in() -> void:              # the steps into the room stop before spikes, a pit, a ledge or a wall (195, 216: he walked into the spikes / fell, user 2026-12-25)
	if walk_left <= 0 or leaving != "" or not grounded:
		return
	var cur := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	var ahead := Vector2(pos.x, pos.y) + walk_dir.normalized() * (HALF + 4.0)
	var c := Vector2i(floori(ahead.x / 16.0), floori(ahead.y / 16.0))
	if c == cur or not cells.has(cur):
		return
	if not cells.has(c) or cells[c][1] or floor_kind.get(c, 0) in [7, 0x10] or absf(float(cells[c][0]) - float(cells[cur][0])) > 20.0:
		walk_left = 0

func _arrive_here() -> void:
	if _board():
		return
	if journey.has("fall"):               # through the floor of the room above: the same place on the map
		var f: Array = journey.fall
		_arrive(_free_place(Vector2(f[0], f[1])), Vector2(0, 1), 0)
		pos.z = float(data.box[4]) + 24.0
		prev_pos = pos
		grounded = false
		for d in things:                    # whoever comes from above finds the gates down
			_gates_shut(d)
		return
	if OS.get_environment("LANDSTALKER_GODOT_FROM") != "" and not journey.has("from"): journey.from = OS.get_environment("LANDSTALKER_GODOT_FROM")      # test aid: dun3 = he comes from there
	var from := int(str(journey.get("from", "out0")).trim_prefix("out").trim_prefix("dun"))
	var k := int(journey.get("which", 0))
	var found = null
	for e in data.exits:
		if int(e.to) == from:
			found = e
			k -= 1
			if k < 0: break
	if found == null:
		found = data.exits[0] if not data.exits.is_empty() else null
		if found == null:
			pos = Vector3((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0, 0)
			return
	_arrive(Vector2(found.at[0], found.at[1]), Vector2(found.dir[0], found.dir[1]), found.passes)
	pos.z = found.z
	if found.has("sill"):                 # out of a door high in the wall: he drops to the floor
		var c0: Array = found.cells[0]
		var c1: Array = found.cells[-1]
		pos = Vector3((c0[0] + c1[0]) * 8.0 + 8.0, (c0[1] + c1[1]) * 8.0 + 8.0, found.sill)
		prev_pos = pos
		walk_left = 0
		grounded = false
	came_by = found if journey.has("from") else null
	for d in things:                        # through a key door from behind: it is open from now on
		if journey.has("from") and d.get("lock", "") != "" and absf(d.pos.x - pos.x) < 30.0 and absf(d.pos.y - pos.y) < 30.0 and not d.gone:
			_set_flag(d.lock)
			_vanish(d, true)

# ---- King Nole's cave (the start of the game): the ride on the raft from the waterfall (163) down the river, through the halls, over the last fall and down to Massan ----------
const RIDE := {163: [165, Vector2(0, -1), 15.4], 165: [167, Vector2(0, -1), 6.4], 167: [168, Vector2(1, 0), 36.6], 168: [169, Vector2(1, 0), 47.6], 169: [-426, Vector2(1, 0), 47.6]}      # next room (minus = outdoors), way, cell where the dark begins
func _quake() -> void:
	_play("rumble")
	shake = 0.05
	shake_t = 0.0

func _raft() -> Dictionary:
	return slot[0] if RIDE.has(number) and slot.has(0) and slot[0].type == 53 else {}

func _board() -> bool:                    # he comes on the raft, or falls onto it
	var r := _raft()
	if r.is_empty() or not (journey.get("ride", false) or journey.has("fall")):
		return false
	pos = Vector3(r.pos.x, r.pos.y, r.pos.z + r.tall)
	facing = atan2(RIDE[number][1].x, RIDE[number][1].y)
	if journey.has("fall"):
		pos.z += 150.0
		grounded = false
	else:
		if number == 167: facing = PI
		held = true
	prev_pos = pos
	walk_left = 0
	return true

func _update_ride() -> void:
	var r := _raft()
	if OS.get_environment("LANDSTALKER_GODOT_RIDE") != "" and not r.is_empty() and Engine.get_physics_frames() % 60 == 0:      # test aid: where raft and rider are
		print("ride: %d raft %s step %d, he %s held %s" % [number, r.pos, r.pc, pos, held])
	if r.is_empty() or leaving != "" or not _rides(r):
		return
	r.shift = Vector3(0, 0, 0.35 * sin(Engine.get_physics_frames() * 0.05))
	var d: Vector2 = DIRS[r.dir]
	if held: facing = lerp_angle(facing, atan2(d.x, d.y), 0.04)
	var way: Vector2 = RIDE[number][1]
	var line: float = RIDE[number][2] * 16.0
	if (Vector2(r.pos.x, r.pos.y).dot(way) - line * (way.x + way.y)) > 0.0:
		var to: int = RIDE[number][0]
		to_ride = true
		if to < 0: to_out = -to
		else: to_dun = to
		_leave("res://route.tscn" if to < 0 else Areas.scene(to), way)
		walk_left = 0

var to_ride := false

func _sign_ahead() -> bool:               # a tablet in the wall is read from the cell before it (floor types $11 .. $18)
	var k: int = floor_kind.get(Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0)), 0)
	if not grounded or k < 0x11 or k > 0x18 or not talk_table.has((k - 1) & 3):
		return false
	return sin(facing) < -0.6 if k > 0x14 else cos(facing) < -0.6

func _person_ahead() -> bool:
	return _sign_ahead() or _friday_near() or super()      # without her X drew the sword beside her (user 2026-12-25)

# A blocked cell of the map is shut at every height, also in a jump: the original compares his height with the byte that still has the blocked bit in it (CheckCollisionX $0031A0, mask $4F).
# In Massan he may land on bushes (user), here he jumped over the pit behind the rolling ball to the chest (159, user 2026-12-24).
var passage := {}                       # cells of the ways through the walls: height of their floor
const DOOR_HIGH := 46.0                  # so far above its floor he still fits through a door (his jump is 28 high); above is wall: from the ledge over the door of 186 he walked through it into 187 (user 2026-12-25)
func _over_door(x: float, y: float, z: float) -> bool:
	for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
		var c := Vector2i(floori((x + d.x) / 16.0), floori((y + d.y) / 16.0))
		if passage.has(c) and z > passage[c] + DOOR_HIGH and not next_cells.has(c): return true
	return false

# Open borders (cavern.py borders, user 2026-12-27: no arches and walls where two rooms go into each other, 'nur darf Nigel dann auch nirgends blockiert sein'): the floor of the next room carries him wherever the two touch.
# Its cells near the border, in the count of this room: cell -> [its room, its own cell].  Not while he carries something: that stays in its room, and in a scene.
var next_cells := {}
func _read_borders() -> void:
	next_cells = {}
	if cave == null: return
	for q in cave.free_cells(number): next_cells[Vector2i(int(q[0]), int(q[1]))] = int(q[2])
func _may_cross() -> bool: return not rooms_here.is_empty() and carry_act == "" and not held
func _floor_of(k: Vector2i):
	if next_cells.has(k) and _may_cross():
		var n: int = next_cells[k]
		if rooms_here.has(n):
			var by: Vector3 = lies_at[n] - lies_at[number]
			var c = rooms_here[n].cells.get(k - Vector2i(roundi(by.x / 16.0), roundi(by.y / 16.0)))
			if c != null: return [c[0] + by.z, c[1]]
	return cells.get(k)
func _next_room(x: float, y: float) -> int:
	var k := Vector2i(floori(x / 16.0), floori(y / 16.0))
	return next_cells[k] if next_cells.has(k) and rooms_here.has(next_cells[k]) and _may_cross() else -1
func _npc_at(x: float, y: float, z: float, me: Dictionary):      # what stands right behind the border is in his way before he is over it
	var who = super(x, y, z, me)
	if who != null or not me.is_empty() or next_cells.is_empty(): return who
	var n := -1
	for o in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]: n = maxi(n, _next_room(x + o.x, y + o.y))
	if n < 0: return null
	var by: Vector3 = lies_at[n] - lies_at[number]
	for d in rooms_here[n].things:
		var r: float = d.half + HALF
		if d.on and d.act == "" and absf(x - by.x - d.pos.x) < r and absf(y - by.y - d.pos.y) < r and z - by.z < d.pos.z + d.tall - d.get("step", 4.0) and z - by.z + 32.0 > d.pos.z + 0.01:
			if absf(pos.x - by.x - d.pos.x) < r and absf(pos.y - by.y - d.pos.y) < r: continue      # he stands in it already: out of it he may
			return d
	return null

func _ground_at(x: float, y: float, z: float, _airborne: bool):
	if not passage.is_empty() and _over_door(x, y, z) and not _over_door(pos.x, pos.y, pos.z): return null
	var g = super(x, y, z, false)
	if g == null and super(pos.x, pos.y, pos.z, false) == null:      # he is on such a cell already (never by walking): out of it as before, else he would hang in the air
		return super(x, y, z, true)
	return g

func _look_from() -> float: return -9999.0 if came_by != null and came_by.has("sill") else pos.z + 24.0 if came_by != null else super()      # through a door: the ground of the door, not the block that hangs over it (763 > 761: he stood on it and fell, user 2026-12-30)

func _free_place(p: Vector2) -> Vector2:
	var best := Vector2((box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0)
	var near := 1e9
	for c in cells:
		var m := Vector2(c.x * 16.0 + 8.0, c.y * 16.0 + 8.0)
		if not cells[c][1] and Rect2(box[0], box[1], box[2] - box[0], box[3] - box[1]).has_point(m) and m.distance_to(p) < near:
			near = m.distance_to(p)
			best = m
	return p if near < 6.0 else best

func _gates_shut(d: Dictionary) -> void:
	if d.door and not d.gone and not d.prog.is_empty() and d.prog[0][0] == "ShowWhenClear":
		d.on = true
		d.show = 1.0
		d.pc = 1

func _pack() -> Dictionary:
	var j := super()
	j.from = "dun%d" % int(data.get("base", number))      # a room in another version keeps the number its neighbours know
	j.erase("out")
	j.erase("dun")
	if to_room != 0:                      # a house knows him by the room he comes from
		j.room = to_room
		return j
	if to_out > 0: j.out = to_out
	if to_dun >= 0: j.dun = _variant(to_dun)
	elif leaving == scene_file_path and to_out <= 0:      # he fell: again through the door he came in by
		j.dun = number
		j.from = journey.get("from", "")
		j.which = int(journey.get("which", 0))
	j.erase("ride")
	if to_ride: j.ride = true
	if to_fall: j.fall = [pos.x - 16.0, pos.y - 16.0] if number == 15 else [pos.x, pos.y]
	return j

func _down_in(e: Dictionary) -> bool:      # is he on this stair?  Down in it, or right over it with nothing under his feet that covers it (a stair one cell deep he ran over at full speed: 275 775 779; not when he jumped over it and only comes down near it: 72 76 90 765 788-796, 2026-12-30)
	if pos.z < float(e.z) + 7.0: return true
	return pos.z < float(e.z) + _stair_reach() and not leapt and Rect2(e.hole[0], e.hole[1], e.hole[2], e.hole[3]).has_point(Vector2(pos.x, pos.y)) and not _covered_stair(e)
func _stair_reach() -> float: return 24.0      # labyrinth.gd: 40
func _covered_stair(e: Dictionary) -> bool:      # does a plate lie on it?
	var r := Rect2(e.hole[0], e.hole[1], e.hole[2], e.hole[3])
	return things.any(func(q): return q.on and not q.gone and q.act == "" and (_rides(q) or r.grow(2.0).has_point(Vector2(q.pos.x, q.pos.y)) and absf(q.pos.x - pos.x) < q.half + 6.0 and absf(q.pos.y - pos.y) < q.half + 6.0 and q.pos.z < pos.z + 1.0 and q.pos.z + q.tall > float(e.z) + 4.0))

func _exits() -> void:
	if _step_over(): return
	if held and not _raft().is_empty():
		return
	for e in data.exits:                    # no way through a door that is still locked: it stands BEHIND the cell that leads on, he was in the next room without using his key (228 > 230, user 2027-01-01)
		var shut: bool = things.any(func(d): return d.get("lock", "") != "" and d.on and not d.gone and absf(d.pos.x - e.at[0]) < 44.0 and absf(d.pos.y - e.at[1]) < 44.0 and absf(d.pos.z - float(e.z)) < 24.0)
		if shut and not e.has("open_zone"):
			e.open_zone = e.zone
			e.zone = [-9999.0, -9999.0, 1.0, 1.0]
		elif not shut and e.has("open_zone"):
			e.zone = e.open_zone
			e.erase("open_zone")
	for e in data.exits:                    # a way down in the floor is shut as long as a plate lies on it (181: he ran through it with all enemies alive, user 2026-12-29); before, only Mir's tower, the lakes and the labyrinth knew that
		if int(e.stairs) >= 0 or e.get("pad", false) or e.get("oneway", false): continue
		if not e.has("hole"): e.hole = e.zone
		if e.hole[0] > -9000.0: e.zone = e.hole if _down_in(e) else [-9999.0, -9999.0, 1.0, 1.0]
	for e in data.exits:                    # above the door is not in the door
		if int(e.stairs) == 0 and pos.z > e.z + DOOR_HIGH and Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).has_point(Vector2(pos.x, pos.y)): return
		if int(e.stairs) == 0 and pos.z < float(e.get("low", e.z)) - 24.0 and Rect2(e.zone[0], e.zone[1], e.zone[2], e.zone[3]).has_point(Vector2(pos.x, pos.y)): return      # nor a floor below it (401: under the door to 400 high in the wall, 2026-12-30)
	super()
	if leaving != "":
		return
	var c := Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))
	if floor_kind.get(c, 0) == 7 and pos.z < (60.0 if number == 15 else -20.0) and int(data.fall) >= 0:
		to_fall = true
		into_pit = true
		if _built(int(data.fall)):            # out into the open (the tower of the castle)
			to_out = int(data.fall)
			_leave("res://route.tscn", Vector2.ZERO)
			return
		if not _dun_built(int(data.fall)):    # the room below is not there yet: again through the door he came in by
			print("route: room %d is not built yet" % int(data.fall))
			to_fall = false
			_leave(scene_file_path, Vector2.ZERO)
			return
		to_dun = int(data.fall)
		_leave(Areas.scene(to_dun), Vector2.ZERO)
	elif floor_kind.get(c, 0) == 0x10 and journey.get("boots", "") != "iron_boots" and grounded and pos.z < cells[c][0] + 1.0:      # HandleFloorSpikes $006456: strength $0100
		_hurt({"pos": pos + Vector3(sin(facing), cos(facing), 0) * 4.0, "type": -16, "kind": "thing", "stats": [0, 1, 0]})

# ---- what the ROM puts into the room ----------------------------------------------------------------------------------
func _spawn_foes(base: String) -> void:
	talk_table = {}
	for k in data.get("talk", {}):
		talk_table[int(k)] = data.talk[k]
	_story_talk(number)                       # Prospero and the caves: what they say now
	for n in ["gate", "secret", "switch", "bump", "fall", "drop", "throw", "lift", "rumble", "smash"]:
		var w := base.path_join("sounds/%s.wav" % n)
		if not sfx.has(n) and FileAccess.file_exists(w):
			var pl := AudioStreamPlayer.new()
			pl.stream = _wav(w)
			pl.volume_db = 3.0
			add_child(pl)
			sfx[n] = pl
	var gone := {}
	var locks := {}
	for h in data.hide:
		var all := true
		for f in h[1]:
			all = all and _flag("%d.%d" % [f[0], f[1]]) == (int(f[2]) != 0)
		if not h[2]: locks[int(h[0])] = "%d.%d" % [h[1][0][0], h[1][0][1]]
		if all:
			for t in data.things:
				if int(t.i) == int(h[0]) or (h[2] and int(t.i) > int(h[0]) and int(t.i) < 300):
					gone[int(t.i)] = true
	for e in data.things:
		var i := int(e.i)
		if gone.has(i) and int(e.type) != 18 or e.x < -40.0:
			continue
		if number == 28 and _flag("2.5") and int(e.type) != 18:      # the prisoner is free
			continue
		if fighters.has(int(e.type)):
			_add_fighter(base, e)
		elif PEOPLE.has(int(e.type)) and int(e.type) != 53:      # 53 = the raft: outdoors one of the people of the duke (488 525), here a thing one stands on (647: he sank through it, user 2026-12-27)
			if number == 175 and int(e.type) == 119:
				# The pair slide apart on the landing. The next row is already one step lower.
				_add_person(base, e.merged({"y": 200.0}, true))
			else:
				_add_person(base, e)
		else:
			_add_thing(base, e)
			if int(e.type) == 108 and locks.has(i): slot[i].lock = locks[i]
			if int(e.type) == 18 and (gone.has(i) or number == 28 and _flag("2.5")):      # its enemies fell long ago: it stands on the floor
				_settle(slot[i])
	for d in people: _parked(d)              # also who came in by the list of the fighters (the duke of 111)
	for k in data.exits.size():             # key doors in the drawn walls (floor type $1A, flags of the table $50B8)
		var e: Dictionary = data.exits[k]
		if e.key and number == 159:      # the door to the lizards' caves: shut until much later in the game
			_add_thing(base, {"i": 100 + k, "type": 108, "x": e.at[0], "y": e.at[1], "z": e.z, "dir": 0 if e.side == "N" else 3, "speed": 0, "half": 16, "tall": 56, "foe": false, "lift": false, "fly": true, "hidden": false, "prog": [["Pause", 0]]})
		if e.key and not data.unlock.is_empty():
			var f := "%d.%d" % [data.unlock[0][0], data.unlock[0][1]]
			if not _flag(f):
				var at := Vector2(e.at[0], box[1] - 16.0) if e.side == "N" else Vector2(box[0] - 16.0, e.at[1])
				_add_thing(base, {"i": 100 + k, "type": 108, "x": at.x, "y": at.y, "z": e.z, "dir": 0 if e.side == "N" else 3, "speed": 0, "half": 16, "tall": 56, "foe": false, "lift": false, "fly": true, "hidden": false, "prog": [["Pause", 0]]})
				slot[100 + k].lock = f
	for h in data.held:                     # switches that were pressed once and for all
		if _flag("%d.%d" % [h[1], h[2]]) and slot.has(int(h[0])):
			_press(slot[int(h[0])], true)
			slot[int(h[0])].pc = 999

func _add_thing(base: String, e: Dictionary) -> void:
	var t := int(e.type)
	var p := Vector3(e.x, e.y, e.z)
	var d := {"kind": "thing", "i": int(e.i), "type": t, "pos": p, "prev": p, "home": p, "half": float(e.half), "tall": float(e.tall), "height": float(e.tall), "dir": int(e.dir), "face": 0.0, "speed": float(e.speed), "prog": e.prog, "pc": 0, "left": -1.0,
		"on": not e.hidden, "show": 0.0 if e.hidden else 1.0, "gone": false, "foe": e.foe, "stats": e.get("stats", [0, 1, 0]), "grav": not e.fly and t in [18, 19, 20, 22], "fall": 0, "act": "", "lift": t == 22, "door": t in GATES, "lock": "", "spin": 0.0,
		"start": p, "was_hidden": e.hidden, "pressed": false, "shift": Vector3.ZERO, "flash": 0, "talk": -1, "talking": false, "mode": "thing"}
	if t == 20: d["step"] = 0.0             # the great ball is 32 high, his jump 28: without the help of 4 units he does not get over it (user 2026-12-27, as in the original)
	if number == 15 and t == 19: d.shift = Vector3(-16, -16, -16)      # they run on the floor of the hall below: seen on the slanted picture that is the same place
	things.append(d)
	slot[d.i] = d
	if t == 18:
		_add_chest(d, int(e.chest[0]), int(e.chest[1]))
		d.face = PI / 2 if d.dir % 2 else 0.0
		return
	if t == 81:                             # only a program without a body
		return
	if not forms.has(t):
		print("dungeon: type %d has no model yet" % t)
		return
	var n := _model(base, {"file": key_door if d.i >= 100 and d.i < 300 else forms[t] + ".glb"})      # 100 on = a door that is drawn in the wall
	if n == null:
		push_warning("dungeon: missing " + forms[t])
		return
	var holder := Node3D.new()
	world.add_child(holder)
	holder.add_child(n)
	d.node = holder
	if t in [19, 20, 74]:                   # rolls and turns about its middle
		n.position.y = -BALL_R.get(t, d.tall / 2.0)
	if t in [21, 76, 89, 90, 93, 113, 114]:           # the zero of these models is where he stands
		n.position.y = d.tall
	if t in [84, 85]:
		var on := _model(base, {"file": forms[t] + "_On.glb"})
		if on:
			on.visible = false
			holder.add_child(on)
	if d.door:                              # a gate hangs in the opening of the wall, near the room; it belongs to that wall when the camera looks from behind
		d.face = PI / 2 if d.dir % 2 else 0.0
		var side := "N" if p.y < box[1] else "S" if p.y > box[3] else "W" if p.x < box[0] else "E" if p.x > box[2] else ""
		if side != "":
			var to: Vector2 = {"N": Vector2(0, 1), "S": Vector2(0, -1), "W": Vector2(1, 0), "E": Vector2(-1, 0)}[side]
			d.shift = Vector3(to.x, to.y, 0) * 9.0
			if walls.has(side): d.side = side
	else:
		d.face = 0.0
		if t == 100: d.face = atan2(-DIRS[int(d.dir)].x, -DIRS[int(d.dir)].y)      # the goddess (219 / 220): she glides BACK along her direction, so she looks the other way, into the room (user 2026-12-25)

func _add_fighter(base: String, e: Dictionary) -> void:
	var t := int(e.type)
	var at := Vector3(e.x, e.y, 0)
	var before := foes.size()
	var face := atan2(DIRS[int(e.dir)].x, DIRS[int(e.dir)].y)
	match fighters[t]:
		"orc": _new_orc(base, t, at)
		"slime": _new_foe(base, t, at)
		_: _new_other(base, [fighters[t], t, e.x, e.y, e.z, face, e.stats[0], e.stats[1], e.stats[2]], at)
	if foes.size() == before:
		return
	var d: Dictionary = foes[-1]
	var g = _cell_top(e.x, e.y)
	d.floor = g if g != null and g <= e.z else float(e.z)
	d.i = int(e.i)
	d.dir_nr = int(e.dir)
	d.pos.z = float(e.z)
	d.prev = d.pos
	d.rel = 0.0
	d.face = face
	d.drop = d.pos.z - d.floor              # some hang under the ceiling and come down at once
	d.fall_n = 0
	d.half = 8.0
	d.calm = not e.foe                      # never fights (sleeping mushrooms, guards)
	d.rooted = float(e.speed) == 0.0 and not e.foe      # those that stand still wake up too when he comes near (EnemyAI_Orc1_A: 96 units)
	if d.calm and fighters[t] == "orc": _to_stone(d)
	d.script = e.prog if not e.prog.is_empty() and e.prog[0][0] == "MakeNonHostile" else []      # waits for its scene (28)
	d.pc = 1
	d.left = -1.0
	d.speed = float(e.speed)
	if d.has("cloud"): d.cloud.t = 999.0
	slot[d.i] = d
	if t == BREAKS and e.foe:
		d.look = {"pace": 0.0, "from": 0.0, "high": 36.0, "notice": 0.0}
		d.height = 36.0
		d.rooted = true
		d.chase = false
		d.floor = float(e.z)
		d.drop = 0.0
		d.statue = true

# A golem of stone that can be broken (type 139 with the sign of an enemy, one heart): it counts as an enemy, so gates and switches wait for it.  In 321 365 385 it stands out of reach of the sword behind a ball: the whirlwind
# of the Ice Sword gets there, over the ball when he jumps, or the Gaia effect.  Until 2027-01-02 it was scenery in the lake shrine and the labyrinth and these riddles were solved by themselves.
const BREAKS := 139
func _fell(d: Dictionary) -> void:
	super(d)
	if d.get("type", 0) != BREAKS or not d.has("node"): return
	_play("smash")
	var m := _model(assets_base, {"file": "game/near/monsters/Golem_Green_Shards.glb"})
	if m == null: return
	var c: Node3D = preload("res://crumble.gd").new()
	world.add_child(c)
	c.start(m, d.node, Vector3(sin(d.face), 0, cos(d.face)))
	d.broken = true

func _draw_foe(d: Dictionary, p: Vector3) -> void:
	super(d, p)
	if d.get("broken", false): d.node.visible = false

func _to_stone(d: Dictionary) -> void:     # room 5: two orcs beside the entrance that never move are statues (user 2026-12-24)
	var stone := StandardMaterial3D.new()
	stone.albedo_color = Color(0.56, 0.57, 0.53)
	stone.roughness = 0.95
	var noise := FastNoiseLite.new()
	noise.frequency = 0.035
	noise.fractal_octaves = 4
	var pic := NoiseTexture2D.new()
	pic.noise = noise
	pic.seamless = true
	var ramp := Gradient.new()
	ramp.set_color(0, Color(0.66, 0.70, 0.62))
	ramp.set_color(1, Color(1.0, 0.98, 0.93))
	pic.color_ramp = ramp
	stone.albedo_texture = pic
	stone.uv1_triplanar = true
	stone.uv1_scale = Vector3.ONE * 0.06
	for m in d.node.find_children("*", "MeshInstance3D", true, false):
		for i in m.mesh.get_surface_count() if m.mesh else 0: m.set_surface_override_material(i, stone)
	d.statue = true

func _show_foe(d: Dictionary, now: float) -> void:
	super(d, 0.0 if d.get("statue", false) else now)

func _settle(d: Dictionary) -> void:
	d.pos.z = _under(d, d.pos)
	d.prev = d.pos
	d.home = d.pos
	d.pc = 999

func _draw_things() -> void:
	var part := Engine.get_physics_interpolation_fraction()
	for d in things:
		if not d.has("node") or d.act == "held":
			continue
		var p: Vector3 = d.prev.lerp(d.pos, part) + d.shift if d.has("shift") else d.prev.lerp(d.pos, part)
		var n: Node3D = d.node
		var k := smoothstep(0.0, 1.0, d.show)
		n.visible = d.show > 0.01 and (d.flash == 0 or d.flash % 4 < 2) and p.z < float(data.box[4]) + 60.0
		var bare: bool = d.has("side") and walls[d.side].seen < 0.5      # its wall is not drawn
		if bare and not d.door:
			n.visible = false
		if d.door:                             # comes down out of the wall and goes up into it
			n.position = _at(p.x, p.y, p.z + (1.0 - k) * 60.0)
			n.rotation.y = d.face
			for m in _meshes(n):
				m.transparency = maxf(1.0 - smoothstep(0.0, 0.45, d.show), 0.38 if bare else 0.0)      # a shut gate shows from every side, else nobody knows why there is no way out (user 2026-12-24)
		elif d.type in [19, 20, 74]:
			n.position = _at(p.x, p.y, p.z + BALL_R.get(int(d.type), d.tall / 2.0))
		else:
			n.position = _at(p.x, p.y, p.z)
			n.rotation.y = d.face
			n.scale = Vector3.ONE * maxf(k, 0.01)

# ---- key doors ---------------------------------------------------------------------------------------------------------
func _push_doors() -> void:
	var front := Vector2(pos.x, pos.y) + Vector2(sin(facing), cos(facing)) * 12.0
	var door := {}
	for d in things:
		if d.lock != "" and d.on and not d.gone and absf(front.x - d.pos.x) < d.half + 3.0 and absf(front.y - d.pos.y) < d.half + 3.0 and absf(pos.z - d.pos.z) < 6.0:
			door = d
	if door.is_empty() or not grounded or leaving != "" or walk_left > 0 or clip not in ["Walk", "Run"] or (pos - prev_pos).length() > 0.4:
		push_n = 0
		return
	push_n += 1
	if push_n != PUSH:
		return
	if _bag("key") > 0:
		_bag("key", -1)
		_set_flag(door.lock)
		_play("gate")
		_vanish(door)
		print("dungeon: key used, %d left" % _bag("key"))
	else:
		_say("Locked. A key is missing.")

# ---- fighters ----------------------------------------------------------------------------------------------------------
func _power(d: Dictionary) -> int:
	return int(d.stats[1]) * 256 if d.kind == "thing" else super(d)

func _down(d: Dictionary) -> bool:
	return d.get("calm", false) or d.has("script") and not d.script.is_empty() or super(d)

func _move_foe(d: Dictionary, to: Vector2) -> void:
	if d.act == "Gone": d.f = minf(d.f, 200.0)              # nobody comes back while he is in the room
	if d.act == "Burst": d.f = minf(d.f, 200.0)
	if d.drop > 0.0:
		if absf(d.pos.x - pos.x) < 17.0 and absf(d.pos.y - pos.y) < 17.0 and d.pos.z > pos.z + 28.0 and d.pos.z < pos.z + 44.0:      # his head stops it, as in the original; else both stick in each other (772)
			d.fall_n = 0
			return
		var fast: float = FALL_DOWN[mini(d.fall_n, FALL_DOWN.size() - 1)]
		d.fall_n += 1
		d.drop = maxf(0.0, d.drop - fast)
		d.pos.z = d.floor + d.drop
		if d.drop == 0.0: _play("land")
		return
	if d.has("script") and not d.script.is_empty():
		_run(d)
		if d.get("hop", -1) >= 0:             # "Jump" of a fighter who still plays his scene: the golden knight comes down the hall of 242 in three leaps; he slid (2026-12-31)
			d.hop += TEMPO
			var on = _cell_top(d.pos.x, d.pos.y)
			d.pos.z = maxf(float(on) if on != null else -900.0, d.home.z + 24.0 * sin(PI * minf(d.hop / 26.0, 1.0)))
			if d.hop >= 26.0:
				d.hop = -1
				if on != null: d.pos.z = float(on)
		if not d.has("script"): d.script = []
		return
	if d.calm:
		return
	if d.rooted and d.act == "Walk":
		_act(d, "Stand")
	super(d, to)

func _slide(d: Dictionary, v: Vector2) -> bool:
	return false if d.get("rooted", false) and d.push.length() < 0.05 else super(d, v)

func _update_npcs() -> void:
	_update_carry()
	_update_chests()
	if talk_mode != "":                       # while somebody speaks everything stands, as in the original
		for d in things + people + foes:
			d.prev = d.pos
		return
	super()                                # moves the things (route.gd: _update_acts), the people and the enemies. Until 2026-12-24 the things were moved here as well: everything ran twice as fast
	_update_ride()
	_push_doors()
	_friday_waits()

func _liftables() -> Array:
	return things.filter(func(d): return d.lift and d.on)

func _lay_spot(p: Vector2, w: Dictionary) -> Variant:
	var z := -99.0
	var r: float = w.half - 1.5
	for o in [Vector2(-r, -r), Vector2(r, -r), Vector2(-r, r), Vector2(r, r)]:
		var c = cells.get(Vector2i(floori((p.x + o.x) / 16.0), floori((p.y + o.y) / 16.0)))
		if c == null or c[1]:
			return null
		z = maxf(z, c[0])
	for o in things:
		if o != w and o.on and o.act == "" and absf(p.x - o.pos.x) < o.half + w.half - 1.0 and absf(p.y - o.pos.y) < o.half + w.half - 1.0 and (o.pos.z < pos.z + 20.0 or o.pos.z + o.tall <= pos.z + 31.0):      # what he carries hangs 31 over his feet: the high plates of 127, laid from on top of the other vase
			z = maxf(z, o.pos.z + o.tall)
	return z

func _process(dt: float) -> void:
	super(dt)
	if hud: hud.show_keys(_bag("key"))
	_draw_things()
	_show_walls(dt)
	_show_marks()

func _update_label() -> void:
	if label != null:
		label.text = "" if shot.size() > 0 else "Schrein Raum %d  Feld %d, %d  Hoehe %d  %d fps" % [number, floori(pos.x / 16.0), floori(pos.y / 16.0), int(pos.z), Engine.get_frames_per_second()]


# ---- scenes ------------------------------------------------------------------------------------------------------------
func _friday_near() -> bool:               # she waits at the door and he means her: close by from every side, a little farther when he looks roughly her way (user 2026-12-25: X did nothing, he had to look at her exactly, but she hovers above and beside the door)
	if fly_mode != "hover" or waits_at == Vector3.INF or hover_at != waits_at or carry_act != "" or not grounded: return false
	var to := Vector2(waits_at.x - pos.x, waits_at.y - pos.y)
	if not _chest_ahead().is_empty() or absf(waits_at.z - pos.z) > 70.0: return false
	return to.length() < 44.0 or to.length() < 90.0 and to.normalized().dot(Vector2(sin(facing), cos(facing))) > 0.2

func _try_talk() -> void:                  # a tablet; Prospero (180): his story comes once, after it the bears mend the bridge and Fara is carried off (CSA_0008: scripts 11, 12)
	if _friday_near():      # she hovers beside the door
		# she waits at the door he came in by: a talk says why (user 2026-12-25: 'frecher Remark, dass er ohne sie lost waere'); our own lines
		facing = atan2(waits_at.x - pos.x, waits_at.y - pos.y)
		texts["FRI_DOOR1"] = {"t": "So many doors! This is the way we came in."}
		texts["FRI_DOOR2"] = {"t": "What would you do without me, Nigel? Walk in circles till your boots fall off, I bet!"}
		talk_npc = {}
		talk_entry = {"lines": ["FRI_DOOR1", "FRI_DOOR2"]}
		talk_queue = talk_entry.lines.duplicate()
		talk_asked = false
		_next_message()
		return
	if _sign_ahead() and carry_act == "":
		talk_npc = {}
		talk_entry = talk_table[(floor_kind[Vector2i(floori(pos.x / 16.0), floori(pos.y / 16.0))] - 1) & 3]
		talk_queue = talk_entry.lines.duplicate()
		talk_asked = false
		_next_message()
		return
	if number == 180 and _flag("2.1") and not _flag("0.0") and carry_act == "" and slot.has(0) and Vector2(slot[0].pos.x - pos.x, slot[0].pos.y - pos.y).length() < 30.0:
		talk_table[slot[0].talk] = {"lines": ["053C", "053D", "053E", "053F", "0540", "0541", "0542", "0543", "0544", "0545", "0546", "0547", "0548", "0549"]}
		super()
		if talk_mode != "":
			after_talk = "0.0"
			talk_table[slot[0].talk] = {"lines": ["01C3"]}
		return
	super()

func _scene(n: int, d: Dictionary) -> void:
	super(n, d)
	if n == 10 or n == 9:                     # the praying bears throw off their hoods: women of Gumi
		for q in people:
			if q.type == 67 and (q == d or n == 10):
				_change(q, "game/near/massan_contrast/massan_woman/Gumi.glb")
		talk_npc = d if talk_mode != "" else {}
	if n == 12 and d.type == 66:              # Fara is untied (CSA_000C $0124xx: sub_1587C swaps the looks of things 12 and 13, the child of Massan, type 47): the
		var st := _model(assets_base, {"file": "shrine_folk/Fara_Stake.glb"})      # empty stake stays where it stood (ours: in the original it leaves with thing 13), she runs off without it (user 2026-12-25)
		if st:
			world.add_child(st)
			st.position = d.node.position
			st.rotation = d.node.rotation
			_only_stake(st)
		_change(d, "game/near/massan_contrast/massan_child/Massan_Kind.glb", 47)
		d.pos.y += 12.0                       # beside the stake, not inside it: her way to the north west passes it
		talk_npc = d if talk_mode != "" else {}

func _only_stake(n: Node) -> void:
	for c in n.get_children():
		if c is MeshInstance3D:
			(c as MeshInstance3D).visible = c.name == "Stake"
		_only_stake(c)

func _change(q: Dictionary, file: String, type := 49) -> void:
	var n := _model(assets_base, {"file": file})
	if n == null:
		return
	world.add_child(n)
	n.position = q.node.position
	n.rotation = q.node.rotation
	q.node.queue_free()
	q.node = n
	q.type = type
	q.ap = _find_player(n)
	if q.ap:
		for c in q.ap.get_animation_list():
			q.ap.get_animation(c).loop_mode = Animation.LOOP_LINEAR
		q.ap.play("Stand")
	q.clip = "Stand"


# ---- rooms that share one cave (cavern.py GROUPS): no change of scene between them (user 2026-12-25: 'innerhalb der Dungeons weniger Laden') ------------------------------------------------
# All of them are set up when he comes in; each has its own set of the values that belong to a room, crossing the border only changes which set is alive.  Who stands in the other room waits there as he left him.
const OF_A_DUNGEON := ["number", "data", "cells", "floor_kind", "box", "passage", "things", "foes", "people", "npcs", "talk_table", "walls", "marks", "came_by", "she_stays", "calm_n", "waits_at", "push_n", "to_fall", "into_pit", "hint_no_key", "heaps", "cave"]
# He has just come in and turns round at once, still on the threshold (ledges one cell deep: 135, 138, 200, 205, 376): the door counts again as soon as he walks outwards over its middle, else he went through it into nothing (2026-12-29)
func _turns_back(e: Dictionary, at: Vector2) -> bool:      # only a walk back on the floor: a jump out of a stair he came up by is no way back (775 from 773, 755: jumped to the upper right and was in the room below again, user 2026-12-30)
	var dir := Vector2(e.dir[0], e.dir[1])
	return grounded and (at - Vector2(e.at[0], e.at[1])).dot(dir) < -2.0 and Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y).dot(dir) < -0.01 and absf(pos.z - float(e.z)) < 24.0
# No corner of him may stay where the room has no cell at all: the walk takes that for a floor at any height, and he jumped himself up into the sky (401, 400, 402: he slid down a step and stood a hair over the edge, 2026-12-29).
# He is set back by the few units that are missing (outdoors: route.gd _never_in_the_air).
var void_n := 0
func _out_of_the_void() -> void:
	if scape != null or leaving != "" or held or walk_left > 0 or cells.is_empty(): return
	var bare := func(p: Vector2) -> bool:
		for d in [Vector2(-HALF, -HALF), Vector2(HALF, -HALF), Vector2(-HALF, HALF), Vector2(HALF, HALF)]:
			if _floor_of(Vector2i(floori((p.x + d.x) / 16.0), floori((p.y + d.y) / 16.0))) == null: return true
		return false
	var at := Vector2(pos.x, pos.y)
	if not bare.call(at) or climb_way != "" or things.any(func(d): return d.on and _rides(d)):
		void_n = 0
		return
	void_n += 1
	if void_n < 8: return
	void_n = 0
	for r in [0.5, 1.0, 2.0, 4.0, 8.0, 12.0, 16.0]:
		for k in 8:
			var q: Vector2 = at + Vector2.from_angle(k * PI / 4.0) * r * (1.0 if k % 2 == 0 else 1.42)
			if bare.call(q) or _ground_at(q.x, q.y, 99999.0, true) == null: continue
			var g: float = _ground_at(q.x, q.y, 99999.0, true)
			if g > pos.z + 28.0: continue
			print("dungeon: back from the edge of the map in %d, (%.1f, %.1f, %.0f) by %.1f" % [number, pos.x, pos.y, pos.z, r])
			pos.x = q.x
			pos.y = q.y
			prev_pos = pos
			return
const JOIN := false                    # given up (user 2026-12-29): every room stands alone, doors change the room (tools/cavern.py JOIN, then no room has a "next"); all below sleeps
var rooms_here := {}                   # number -> its values while he is not in it
var arches_up: Array = []              # doors between rooms of one cave whose arch stands already: [room, room, place in the picture]
func arch_stands(e: Dictionary) -> bool:
	if cave != null and cave.arch_gone(e): return true      # a hole in the rock, no arch (cavern.gd _ways_out)
	if cave == null or not cave.info.has("next"): return false
	# where two rooms go into each other without a wall no arch stands about by itself (user 2026-12-27); with a wall (cavern.py screens) or a door leaf it has something to hold
	var c: Array = e.cells[0] if e.has("cells") and not e.cells.is_empty() else []
	for q in cave.open_ways(number):
		if int(q[0]) != int(e.to) or not c.is_empty() and (int(q[1]) != int(c[0]) or int(q[2]) != int(c[1])): continue
		if int(q[3]) == 1: return false      # a wall that is seen only from this room: with its own arch
		if int(q[3]) == 0 and not things.any(func(d): return d.door and Vector2(d.pos.x - e.at[0], d.pos.y - e.at[1]).length() < 44.0 and absf(d.pos.z - float(e.z)) < 24.0): return true
	var at := Vector3(e.at[0] - ORIGIN.x, float(e.z) + FLOOR, e.at[1] - ORIGIN.y)
	if arches_up.any(func(q): return q[0] == int(e.to) and q[1] == number and Vector2(q[2].x - at.x, q[2].z - at.z).length() < 52.0 and absf(q[2].y - at.y) < 20.0): return true
	arches_up.append([number, int(e.to), at])
	return false
var lies_at := {}                      # number -> where its zero lies in the room he came into (units)
func _room_vars() -> Array: return super() + OF_A_DUNGEON
func _joined(e: Dictionary) -> bool:      # does this door lead straight into a room that is set up?  Two rooms may have a second door between them that does not fit (196 - 200): that one stays a change of scene
	if rooms_here.is_empty() or int(e.stairs) != 0 or not rooms_here.has(int(e.to)): return false
	if not e.has("joined"):
		var way: Vector3 = lies_at[int(e.to)] - lies_at[number]
		e.joined = rooms_here[int(e.to)].data.exits.any(func(q): return int(q.to) == number and int(q.stairs) == 0 and Vector2(q.dir[0], q.dir[1]).dot(Vector2(e.dir[0], e.dir[1])) < -0.5 and Vector2(q.at[0] + way.x - e.at[0], q.at[1] + way.y - e.at[1]).length() < 52.0 + 16.0 * _own_way(e) and absf(float(q.z) + way.z - float(e.z)) < 20.0 + 16.0 * _own_way(e))
	return e.joined
func _version_beside(n: int) -> int: return n      # areas/nole.gd: which version of a room stands beside this one
func _own_way(e: Dictionary) -> float:     # cells of our own between this door and that of the next room (cavern.py "open")
	if cave == null or not e.has("cells") or e.cells.is_empty(): return 0.0
	for q in cave.open_ways(number): if int(q[0]) == int(e.to) and int(q[1]) == int(e.cells[0][0]) and int(q[2]) == int(e.cells[0][1]) and q.size() > 4: return float(q[4])
	return 0.0
func _door_deep(e: Dictionary) -> float: return (8.0 if e.dir[0] < 0 or e.dir[1] < 0 else -17.5) + 8.0 * _own_way(e)      # so far behind the middle of the door the next room begins; in the north and west that middle lies two cells out: he must land on the very cell of the other door: where the ledge is one or two cells wide he stood over its edge and could not move (134 -> 135, 273 -> 271, 2026-12-27)
func _set_up_beside() -> void: pass        # areas: what else a room needs when it is set up beside the one he is in
func _went_over(_from: int) -> void: pass

func _take_set() -> Dictionary:
	var out := {}
	for v in fresh: out[v] = get(v)
	return out
func _put_set(set_: Dictionary) -> void:
	for v in set_: set(v, set_[v])
func _shift_to(by: Vector3) -> void:       # the zero of the map moves, the picture stays
	ORIGIN -= Vector2(by.x, by.y)
	FLOOR += by.z

# The rooms behind the doors are read beside the game while he is still here, so the change is short (2026-12-26)
var ahead: Array = []                  # rooms still to look at, then files
var ahead_n := 0
func _physics_process_ahead() -> void:
	take_jobs()
	ahead_n += 1
	if ahead_n == 50:
		for e in data.exits: if not int(e.to) in ahead and not rooms_here.has(int(e.to)): ahead.append(int(e.to))
		if int(data.fall) >= 0: ahead.append(int(data.fall))
	if ahead_n < 50 or ahead_n % 4 != 0 or ahead.is_empty(): return
	var q = ahead.pop_front()
	if q is String:
		_warm(_near_file(q))
		return
	if not FileAccess.file_exists(_path(q)): return
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(_path(q)))
	var bare := Cavern.covers(q, assets_base) and not Cavern.keeps(q, assets_base)
	var files := {"%s/Dun%d_Floor.glb" % [Areas.folder(q), Areas.form(q)]: true}
	for side in "NWSE":
		if bare: break
		for k in ["", "2", "3", "4", "5", "6", "7", "8"]:
			var f := "%s/Dun%d_Wall%s%s.glb" % [Areas.folder(q), Areas.form(q), side, k]
			if not FileAccess.file_exists(assets_base.path_join(f)): break
			files[f] = true
	for t in d.things:
		if forms.has(int(t.type)): files[forms[int(t.type)] + ".glb"] = true
		elif str(fighters.get(int(t.type), "")).contains("/"): files["game/near/" + str(fighters[int(t.type)]) if not str(fighters[int(t.type)]).begins_with("game/") else fighters[int(t.type)]] = true
	ahead.append_array(files.keys())

func _ready() -> void:
	super()
	Kept.keep = true
	_read_borders()
	_set_up_rooms()
	_ready_walls()

func _set_up_rooms() -> void:            # those beside this one
	if cave == null or _rooms_beside().is_empty(): return
	lies_at[number] = Vector3.ZERO
	var kids := _kids()
	if _overlaps(): _hold(number, [])
	for q in _rooms_beside():
		kids = _kids()
		var mine := _take_set()
		var by := Vector3(q[1], q[2], q[3])
		for v in fresh:
			var w = fresh[v]
			set(v, w.duplicate() if w is Dictionary or w is Array else w)
		_shift_to(by)
		number = _version_beside(int(q[0]))
		_read_room()
		var apart: bool = mine.cave.info.get("apart", 0) != 0
		if apart:                            # a built room: its own walls and vaults and all that hangs on them
			for i in _build_training():
				var n := _model(assets_base, i)
				if n == null: continue
				world.add_child(n)
				n.position = _at(i.at.x, i.at.y, float(i.get("low", 0.0)))
				n.rotation_degrees.y = float(i.get("yaw", 0.0))
				n.scale = Vector3.ONE * float(i.get("size", 1.0))
		else:
			cave = mine.cave
			for side in "NWSE": if data.get("area", "") == "mine" and side in _door_sides() or FileAccess.file_exists(assets_base.path_join("%s/Dun%d_Wall%s.glb" % [Areas.folder(number), Areas.form(number), side])): walls[side] = {"parts": [], "seen": 1.0, "to": Vector3.ZERO, "at": Vector3.ZERO}
		_spawn_foes(assets_base)
		_show_marks()
		_draw_things()
		if not apart:
			for w in walls.values():
				for m in w.get("frames", []): m.visible = true
		for d in npcs: _place_npc(d, 1.0)
		for d in foes:                      # else they all hung in the zero of the picture until he came over
			d.node.position = Vector3(d.pos.x - ORIGIN.x, d.pos.z + FLOOR, d.pos.y - ORIGIN.y)
			d.node.rotation.y = d.face
			_show_foe(d, d.f)
			_draw_foe(d, d.pos)
		for p in data.get("props", []) if not apart else []:
			var n := _model(assets_base, {"file": p[0]})
			if n == null: continue
			world.add_child(n)
			n.position = _at(float(p[1]), float(p[2]), float(p[3]))
			n.rotation_degrees.y = float(p[4])
		if OS.get_environment("LANDSTALKER_GODOT_BESIDE") != "":
			for d in foes + people + npcs: if d.get("node") != null: print("beside %d: %s type %s pos %s node %s seen %s" % [number, d.get("i"), d.get("type"), d.pos, d.node.position, d.node.visible])
		_set_up_beside()
		if _overlaps(): _hold(number, kids)
		rooms_here[number] = _take_set()
		lies_at[number] = by
		_shift_to(-by)
		_put_set(mine)
	if cave.info.get("apart", 0) != 0:      # the dark below the floors begins under the lowest of them
		var low := 0.0
		for n in rooms_here: low = minf(low, lies_at[n].z + float(rooms_here[n].cave.info.get("low", 0.0)) - float(cave.info.get("low", 0.0)))
		for n in get_children(): if n is WorldEnvironment: n.environment.fog_height += low / CELL
	if not holders.is_empty(): _show_rooms()
	print("route: beside it: ", rooms_here.keys())

# Rooms that lie over each other in the common map (the chambers of the crypt, user 2026-12-27: no change of room there either): each hangs under a node of its own, and only those that do not stand in one another are shown
func _rooms_beside() -> Array: return [] if not JOIN else cave.info.get("next", [])      # [room, x, y, z of its zero seen from this one]
func _overlaps() -> bool: return cave != null and int(cave.info.get("veils", 0)) == 1     # areas/kerker.gd has its own
func _show_rooms() -> void:               # rooms that stand in or before this one wait unseen (cavern.py veil)
	if cave == null or not cave.info.has("veil"): return
	for n in holders:
		var on: bool = n == number or not cave.info.veil.any(func(q): return int(q) == n)
		for h in holders[n]: if is_instance_valid(h): h.visible = on
var holders := {}                         # room -> [nodes all its pictures hang under]
func _kids() -> Array: return world.get_children() + get_children().filter(func(n): return n is Node3D and n != world)
func _hold(n: int, had: Array) -> void:
	var out := []
	for parent in [world, self]:
		var h := Node3D.new()
		h.name = "Room%d" % n
		for k in parent.get_children():
			if not k is Node3D or k == world or k in had or k in [hero, flyer, friday, cam] or k is Camera3D or k is DirectionalLight3D or k.name.begins_with("Room"): continue
			if had.is_empty() and (k is OmniLight3D or k is CPUParticles3D or k.get_script() != null and k.get_script().resource_path.get_file() in ["impact.gd", "focus.gd", "fire.gd"]): continue      # what goes along with him
			k.reparent(h, false) if h.is_inside_tree() else _move_under(k, h)
		parent.add_child(h)
		out.append(h)
		if OS.get_environment("LANDSTALKER_GODOT_BESIDE") != "": print("holds %d under %s: %s" % [n, parent.name, h.get_children().map(func(k): return "%s/%s" % [k.name, k.get_script().resource_path.get_file() if k.get_script() else k.get_class()])])
	holders[n] = out
func _move_under(k: Node, h: Node3D) -> void:
	k.get_parent().remove_child(k)
	h.add_child(k)

func _door_sides() -> Array:
	var o := []
	for e in data.exits: if int(e.stairs) == 0 and not str(e.side) in o: o.append(str(e.side))
	return o

func _step_over() -> bool:
	if rooms_here.is_empty() or leaving != "" or walk_left > 0 or not grounded or talk_mode != "" or held or carry_act != "": return false      # nothing is carried into the next room: it could break puzzles (user 2026-12-26)
	var over := _next_room(pos.x, pos.y)
	if over >= 0: return _go_over(over, Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y).normalized(), true)
	for e in data.exits:
		var to := int(e.to)
		if not _joined(e) or _open_door(e): continue
		var by := Vector2(pos.x, pos.y) - Vector2(e.at[0], e.at[1])
		var dir := Vector2(e.dir[0], e.dir[1])
		if by.dot(dir) > -_door_deep(e) or absf(by.dot(Vector2(-dir.y, dir.x))) > 40.0: continue
		if absf(pos.z - float(e.z)) > 40.0 + 16.0 * _own_way(e): continue      # he walks over or under that door (the gallery of the crypt runs over the doors of 657 658 659: he fell into them, user 2026-12-27)
		if Vector2(pos.x - prev_pos.x, pos.y - prev_pos.y).dot(dir) > -0.01: continue      # only who walks out through the door goes over: where two doors lie a cell into each other the rooms changed in every pass (131, 138)
		return _go_over(to, -dir)
	return false
func _open_door(e: Dictionary) -> bool:      # its border is open: there the first step into the next room counts, not the middle of the door
	return range(1, 3 + int(_own_way(e))).any(func(k): return e.cells.all(func(c): return next_cells.get(Vector2i(int(c[0]) - int(e.dir[0]) * k, int(c[1]) - int(e.dir[1]) * k), -1) == int(e.to)))
func _go_over(to: int, out: Vector2, border := false) -> bool:      # border = somewhere along an open border, where no gate hangs
	var t := Time.get_ticks_usec()
	var from := number
	var way: Vector3 = lies_at[to] - lies_at[from]
	var song := _music_piece()
	rooms_here[from] = _take_set()
	_put_set(rooms_here[to])
	_read_borders()
	rooms_here.erase(to)
	_shift_to(way)
	pos -= way
	prev_pos -= way
	cam_z -= way.z
	lock_at -= way
	dodge_at -= way
	for g in bags: g.pos -= way
	journey.from = "dun%d" % from
	for k in ["ride", "bird", "at", "fall", "which"]: journey.erase(k)
	armed = true
	waits_at = Vector3.INF
	hover_at = Vector3.INF
	fly_look = NAN
	for q in data.exits: if int(q.to) == from: came_by = q
	var gates := false                  # gates come down behind him: open until he has taken the steps into the room, else one would stand in him (212, 190)
	for d in things:
		if not d.door or d.gone or d.prog.is_empty() or d.prog[0][0] != "ShowWhenClear": continue
		gates = not border
		if absf(d.pos.x - pos.x) < 44.0 and absf(d.pos.y - pos.y) < 44.0:
			d.on = false
			d.show = 0.0
			d.pc = 0
			d.left = -1.0
	for d in things:                    # through a key door from behind: it is open from now on (as in _arrive_here)
		if d.get("lock", "") != "" and not d.gone and absf(d.pos.x - pos.x) < 44.0 and absf(d.pos.y - pos.y) < 44.0 and absf(d.pos.z - pos.z) < 40.0:
			_set_flag(d.lock)
			_vanish(d, true)
	if gates:
		walk_dir = out
		walk_left = 34
	_went_over(from)
	if not holders.is_empty(): _show_rooms()
	if _music_piece() != song: _change_song(song)
	print("route: on into %d at (%.0f, %.0f, %.0f), %.1f ms" % [number, pos.x, pos.y, pos.z, (Time.get_ticks_usec() - t) / 1000.0])
	return true
