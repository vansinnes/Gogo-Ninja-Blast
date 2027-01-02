class_name StoryView
extends Node2D

# The opening story, which plays the first time a game is started. It has one clock, the time in the score, and
# draws every picture from that alone, so each shot is a function of it. Only the scarf has a memory.
# Everything here is measured in pixels of the art, 1280 by 720 to a screen. The times of the shots are in SHOTS and
# those of the sounds in SOUNDS. The art and where its frames are come from the scripts in tools/story.
const SETTINGS := "user://story.cfg"
const SCREEN := Vector2(1280, 720)
const MIDDLE := Vector2(640, 360)
const END := 68.6
const HOLD_TO_SKIP := 0.7
const HEAVY := preload("res://fonts/ChakraPetch-BoldItalic.ttf")
const PLAIN := preload("res://fonts/ChakraPetch-SemiBold.ttf")
const SCORE := "res://audio/StoryScore.ogg"
const SCORE_LEVEL := 0.36
const IVORY := Color(1.0, 0.985, 0.94)
const INK := Color(0.012, 0.01, 0.05)
const SCARLET := Color(0.96, 0.08, 0.2)
const CYAN := Color(0.45, 0.93, 1.0)
const AMBER := Color(1.0, 0.66, 0.3)
const MOONLIGHT := Color(0.42, 0.66, 1.0)
const SKIP_NAMES: Array[String] = ["SPACE", "A", "CROSS", "B"]
# What is drawn, from back to front. The finishing shader comes before TOP.
enum { BACK, BACK_LIGHT, CAST, LIGHT, NEAR, TOP, LAYERS }
# When each shot starts.
const SHOTS := [
	[0.0, "lore_moon"], [3.6, "lore_army"], [7.0, "corridor"], [11.9, "kick"], [13.0, "doorway"], [16.0, "reveal"],
	[21.0, "grip"], [24.0, "fight"], [31.6, "too_late"], [34.0, "stab"], [36.0, "scream"], [40.0, "pierced"],
	[44.6, "leaving"], [48.4, "shut"], [50.4, "night"], [54.0, "eye"], [56.0, "rise"], [58.0, "farewell"],
	[61.5, "vow"], [66.4, "revenge"],
]
# When, which, how loud, and how high.
const SOUNDS := [
	[1.05, "Cloth", 0.5, 1.2], [2.55, "Cloth", 0.5, 1.1], [11.15, "Slash1", 0.25, 0.7], [12.3, "Leap", 0.8, 1.0], [13.0, "Door", 0.75, 1.0],
	[13.78, "Knees", 0.35, 1.2], [18.3, "Eye", 0.4, 0.75], [24.84, "Slash1", 0.7, 1.0], [24.9, "HitBody", 0.7, 1.0],
	[25.64, "Slash2", 0.7, 1.0], [25.7, "HitBody", 0.7, 1.1], [26.44, "Slash3", 0.75, 1.0], [26.5, "HitBody", 0.7, 0.95],
	[27.02, "Leap", 0.6, 1.1], [27.54, "Slash1", 0.8, 0.9], [27.6, "HitBody", 0.8, 0.9], [28.75, "Clash", 0.75, 1.0],
	[28.95, "Lock", 0.7, 1.0], [29.98, "HitBody", 0.9, 0.85], [32.2, "Cloth", 0.7, 0.6], [34.0, "Stab", 0.7, 1.0],
	[36.4, "Cloth", 0.5, 0.8], [37.8, "Cry", 0.3, 1.0], [40.11, "Pierce", 0.8, 1.0], [40.41, "Pierce", 0.8, 0.94],
	[40.81, "Pierce", 0.9, 0.86], [42.3, "Knees", 0.8, 1.0], [43.6, "Fall", 0.8, 1.0], [48.5, "DoorsShut", 0.65, 1.0],
	[51.0, "Heart", 0.3, 1.0], [52.2, "Heart", 0.35, 1.0], [53.2, "Heart", 0.4, 1.0], [54.0, "Heart", 0.45, 1.0],
	[54.3, "Eye", 0.85, 1.0], [57.1, "Cloth", 0.7, 0.9], [61.6, "Cloth", 0.8, 0.8], [65.0, "Lock", 0.3, 1.25], [66.4, "Slam", 0.65, 1.0],
]
# From when to when, who speaks, and the words. A name of "" tells the story.
const WORDS := [
	[0.5, 3.4, "", "He found me in the snow. He gave me a name, and a blade."],
	[4.1, 6.8, "", "Then the Oni King marched on our temple."],
	[8.2, 10.9, "YOU", "Master... hold on!"],
	[18.75, 20.9, "ONI KING", "You are late, little shadow."],
	[21.5, 23.8, "MASTER", "Run... my child..."],
	[45.3, 48.2, "ONI KING", "Leave him. The dead do not follow."],
	[59.0, 61.3, "YOU", "Rest now, Master."],
	[62.2, 63.8, "YOU", "Oni King..."],
	[64.0, 66.2, "YOU", "I am coming for you."],
]
# Flashes of light: when, how long, and the colour.
const FLASHES := [
	[3.6, 0.35, Color(1.0, 0.3, 0.2)], [13.05, 0.7, Color(0.9, 0.97, 1.0)], [18.6, 0.3, Color(1.0, 0.15, 0.2, 0.6)],
	[24.9, 0.12, Color(1, 1, 1, 0.3)], [25.7, 0.12, Color(1, 1, 1, 0.3)], [26.5, 0.14, Color(1, 1, 1, 0.35)],
	[27.6, 0.16, Color(1, 1, 1, 0.5)], [28.8, 0.15, Color(1, 0.9, 0.7, 0.7)], [30.0, 0.15, Color(1, 1, 1, 0.4)],
	[34.09, 0.25, Color(1, 1, 1)], [36.4, 0.15, Color(1, 1, 1, 0.5)], [37.8, 0.2, Color(1, 1, 1, 0.5)],
	[54.95, 0.4, Color(0.6, 0.95, 1.0)], [61.5, 0.5, Color(0.75, 0.95, 1.0)], [66.4, 0.45, Color(1, 1, 1)],
]
# Blows that shake the picture: when, how far, and how long.
const QUAKES := [
	[3.6, 10, 0.5], [13.0, 46, 1.0], [14.05, 8, 0.3], [18.6, 8, 0.5], [24.9, 14, 0.25], [25.7, 14, 0.25], [26.5, 18, 0.3],
	[27.6, 24, 0.35], [28.8, 16, 0.3], [30.0, 22, 0.35], [34.0, 44, 0.8], [36.4, 26, 0.5], [37.8, 40, 1.6], [40.2, 26, 0.35],
	[40.5, 26, 0.35], [40.9, 34, 0.5], [42.3, 10, 0.3], [43.6, 16, 0.4], [49.6, 22, 0.5], [54.95, 14, 0.5], [66.4, 46, 0.9],
]
# Times when the picture turns into two hard tones for a moment: from, to, the dark one and the bright one.
const IMPACTS := [
	[12.93, 13.0, Color(0.02, 0.01, 0.06), Color(1, 1, 1)], [13.0, 13.05, Color(1, 1, 1), Color(0.7, 0.02, 0.12)],
	[27.58, 27.63, Color(0.02, 0.01, 0.06), Color(1, 1, 1)], [34.0, 34.05, Color(1, 1, 1), Color(0.02, 0.0, 0.03)],
	# Never more than three great flashes in a second, for those whom they could harm.
	[40.17, 40.23, Color(0.05, 0.0, 0.02), Color(0.95, 0.06, 0.16)],
	[40.87, 40.96, Color(0.05, 0.0, 0.02), Color(1, 1, 1)],
]

static var art := {}

var running := false
var skipped := false
var now := 0.0
var held_for := 0.0
var hint := 4.0
var pad := 0
var audible := true
var shot := ""
var since := 0.0
# The camera of the shot, and what the finishing shader does to it.
var centre := MIDDLE
var zoom := 1.0
var roll := 0.0
var jolt := Vector2.ZERO
var mood := {}
var queues: Array[Array] = []
var sheets: Array[Node2D] = []
var finish: ShaderMaterial
var score: AudioStreamPlayer
var sounds := {}
var scarf: Array[PackedVector2Array] = [PackedVector2Array(), PackedVector2Array()]
var scarf_was: Array[PackedVector2Array] = [PackedVector2Array(), PackedVector2Array()]
var scarf_shot := ""
var step_time := 0.0

class Sheet extends Node2D:
	var queue: Array
	func _draw() -> void:
		for c: Array in queue:
			match c[0]:
				0:
					draw_set_transform_matrix(c[4])
					draw_texture_rect_region(c[1], c[2], c[3], c[5])
				1:
					draw_set_transform_matrix(Transform2D.IDENTITY)
					draw_polygon(c[1], c[2], c[3], c[4])
				2:
					draw_set_transform_matrix(c[6])
					if c[7] > 0:
						draw_string_outline(c[1], Vector2.ZERO, c[2], HORIZONTAL_ALIGNMENT_LEFT, -1, c[3], c[7], c[5])
					else:
						draw_string(c[1], Vector2.ZERO, c[2], HORIZONTAL_ALIGNMENT_LEFT, -1, c[3], c[5])
				3:
					draw_set_transform_matrix(Transform2D.IDENTITY)
					draw_arc(c[1], c[2], c[3], c[4], 40, c[5], c[6], true)

# --- Loading. The pictures take a moment, so the title screen asks for them early. ---

static func files() -> Array[String]:
	var all: Array[String] = [StoryFighterArt.HERO_SHEET, StoryFighterArt.SOLDIER_SHEET, StoryFighterArt.FACE_SHEET, SCORE,
		"res://art/Entrance.png"]
	all.append_array(StoryKingArt.SHEETS)
	all.append_array(StorySetArt.SHEETS)
	for cue: Array in SOUNDS:
		var path: String = "res://audio/Story%s.ogg" % cue[1]
		if path not in all:
			all.append(path)
	for extra in ["Step", "Blip"]:
		all.append("res://audio/Story%s.ogg" % extra)
	return all

static func prepare() -> void:
	if art.is_empty():
		for path in files():
			art[path] = null
			ResourceLoader.load_threaded_request(path)

static func was_seen() -> bool:
	var settings := ConfigFile.new()
	return settings.load(SETTINGS) == OK and settings.get_value("story", "seen", false)

static func remember() -> void:
	var settings := ConfigFile.new()
	settings.set_value("story", "seen", true)
	settings.save(SETTINGS)

func _ready() -> void:
	scale = Vector2(0.5, 0.5)
	visible = false
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	for i in LAYERS:
		if i == TOP:
			var copy := BackBufferCopy.new()
			copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
			add_child(copy)
			finish = ShaderMaterial.new()
			finish.shader = load("res://shaders/story_finish.gdshader")
			var pane := ColorRect.new()
			pane.size = SCREEN
			pane.mouse_filter = Control.MOUSE_FILTER_IGNORE
			pane.material = finish
			add_child(pane)
		var sheet := Sheet.new()
		if i == BACK_LIGHT or i == LIGHT:
			sheet.material = CanvasItemMaterial.new()
			sheet.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		add_child(sheet)
		sheets.append(sheet)
		queues.append([])

func begin() -> void:
	prepare()
	for path: String in art:
		if art[path] == null:
			art[path] = ResourceLoader.load_threaded_get(path)
	if score == null:
		score = AudioStreamPlayer.new()
		add_child(score)
		for path: String in art:
			if path.ends_with(".ogg") and path != SCORE:
				var player := AudioStreamPlayer.new()
				player.stream = art[path]
				player.max_polyphony = 3
				add_child(player)
				sounds[path.get_file().trim_prefix("Story").trim_suffix(".ogg")] = player
	score.stream = art[SCORE]
	now = 0.0
	held_for = 0.0
	hint = 5.0
	skipped = false
	running = true
	visible = true
	scarf_shot = ""
	score.play()

# Lets go of everything, which is a lot of memory that the game itself does not need.
func finish_up() -> void:
	running = false
	visible = false
	remember()
	for queue in queues:
		queue.clear()
	for sheet in sheets:
		sheet.queue = []
		sheet.queue_redraw()
	score.queue_free()
	score = null
	for player: AudioStreamPlayer in sounds.values():
		player.queue_free()
	sounds.clear()
	art.clear()

# Returns whether the story goes on. any_key is whether one of the keys that skip it is held.
func advance(delta: float, any_key: bool, in_front: bool) -> bool:
	score.stream_paused = not in_front
	for player: AudioStreamPlayer in sounds.values():
		player.stream_paused = not in_front
	if not in_front:
		return true
	# The score leads. A computer that falls behind jumps ahead, rather than losing the beat.
	var before := now
	now += minf(delta, 0.25)
	if score.playing:
		var heard := score.get_playback_position() + AudioServer.get_time_since_last_mix()
		if absf(heard - now) > 0.12 and heard > 0.3:
			# It never stands still, even if the sound does.
			now = heard if heard > now else before + (now - before) * 0.5
	score.volume_db = linear_to_db(SCORE_LEVEL if audible else 0.0001)
	held_for = held_for + delta if any_key else maxf(held_for - delta * 3.0, 0.0)
	hint = 2.5 if any_key else hint - delta
	if held_for > HOLD_TO_SKIP:
		skipped = true
	if skipped or now >= END:
		return false
	for cue: Array in SOUNDS:
		if cue[0] > before and cue[0] <= now:
			play(cue[1], cue[2], cue[3])
	show_at(now, now - before)
	return true

func play(cue: String, loud: float, pitch := 1.0) -> void:
	if audible:
		sounds[cue].volume_db = linear_to_db(loud)
		sounds[cue].pitch_scale = pitch
		sounds[cue].play()

func show_at(time: float, delta: float) -> void:
	now = time
	step_time = clampf(delta, 0.0, 0.05)
	for queue in queues:
		queue.clear()
	centre = MIDDLE
	zoom = 1.0
	roll = 0.0
	mood = {"bloom": 0.5, "saturation": 1.0, "tint": Color(1, 1, 1), "vignette": 0.55, "rush": 0.0, "focus": Vector2(0.5, 0.5), "split": 0.0}
	var i := SHOTS.size() - 1
	while SHOTS[i][0] > now:
		i -= 1
	shot = SHOTS[i][1]
	since = now - SHOTS[i][0]
	jolt = Vector2.ZERO
	for q: Array in QUAKES:
		if now >= q[0] and now < q[0] + q[2]:
			var left: float = pow(1.0 - (now - q[0]) / q[2], 2.0) * q[1]
			jolt += Vector2(sin(now * 83.0), sin(now * 71.0 + 1.3)) * left
			mood.split = maxf(mood.split, left * 0.0004)
	call(shot)
	words()
	polish()
	for n in LAYERS:
		sheets[n].queue = queues[n]
		sheets[n].queue_redraw()

# --- Small tools ---

static func smooth(t: float) -> float:
	t = clampf(t, 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)

static func out(t: float) -> float:
	return 1.0 - pow(1.0 - clampf(t, 0.0, 1.0), 3.0)

# How far the clock is between two times, from 0 to 1.
func part(from: float, to: float) -> float:
	return clampf((now - from) / (to - from), 0.0, 1.0)

static func chance(n: float) -> float:
	return fposmod(sin(n * 127.1 + 11.7) * 43758.5453, 1.0)

# The view of a layer that moves with the camera by a share of its way. 1 is where the actors are.
func view(near := 1.0) -> Transform2D:
	var at := MIDDLE + (centre - MIDDLE) * near
	var big := 1.0 + (zoom - 1.0) * clampf(near, 0.0, 1.4)
	return Transform2D(roll, Vector2(big, big), 0.0, MIDDLE + jolt * clampf(near, 0.3, 1.3)) * Transform2D(0.0, -at)

func frame_of(name: String) -> Array:
	# Each entry: picture, first frame, number of frames, pivot.
	if StorySetArt.REELS.has(name):
		var reel: Array = StorySetArt.REELS[name]
		return [art[StorySetArt.SHEETS[reel[0]]], reel[1], reel[2], reel[3]]
	if StoryFighterArt.FACE.has(name):
		var reel: Array = StoryFighterArt.FACE[name]
		return [art[StoryFighterArt.FACE_SHEET], reel[0], reel[1], reel[2]]
	if name.begins_with("Hero"):
		var reel: Array = StoryFighterArt.HERO[name.substr(4)]
		return [art[StoryFighterArt.HERO_SHEET], reel[0], reel[1], reel[2]]
	if name.begins_with("Foot"):
		var reel: Array = StoryFighterArt.SOLDIER[name.substr(4)]
		return [art[StoryFighterArt.SOLDIER_SHEET], reel[0], reel[1], reel[2]]
	var reel: Array = StoryKingArt.REELS[name]
	return [art[StoryKingArt.SHEETS[reel[0]]], reel[1], reel[2], reel[3]]

# Puts a frame with its pivot at a place. size may be a Vector2, and a negative one mirrors it.
func put(layer: int, name: String, at: Vector2, frame := 0, size: Variant = 1.0, tint := Color.WHITE, turn := 0.0, near := 1.0) -> void:
	if tint.a <= 0.0:
		return
	var reel := frame_of(name)
	var region: Rect2 = reel[1]
	region.position.x += region.size.x * clampi(frame, 0, reel[2] - 1)
	var big: Vector2 = size if size is Vector2 else Vector2(size, size)
	queues[layer].append([0, reel[0], Rect2(-reel[3], region.size), region, view(near) * Transform2D(turn, big, 0.0, at), tint])

func poly(layer: int, points: PackedVector2Array, color: Color, near := -1.0) -> void:
	if near >= 0.0:
		points = view(near) * points
	queues[layer].append([1, points, PackedColorArray([color]), PackedVector2Array(), null])

func wash(layer: int, color: Color, rect := Rect2(0, 0, 1280, 720)) -> void:
	if color.a > 0.0:
		poly(layer, PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)]), color)

func fade(layer: int, rect: Rect2, top: Color, low: Color) -> void:
	queues[layer].append([1, PackedVector2Array([rect.position, Vector2(rect.end.x, rect.position.y), rect.end, Vector2(rect.position.x, rect.end.y)]),
		PackedColorArray([top, top, low, low]), PackedVector2Array(), null])

func glow(at: Vector2, size: float, color: Color, layer := LIGHT, near := 1.0) -> void:
	put(layer, "Glow", at, 0, size / 256.0, color, 0.0, near)

func shadow(at: Vector2, wide: float, dark := 0.55) -> void:
	put(CAST, "Glow", at, 0, Vector2(wide / 200.0, wide / 1100.0), Color(0, 0, 0.03, dark))
	put(CAST, "Glow", at, 0, Vector2(wide / 260.0, wide / 1500.0), Color(0, 0, 0.03, dark))

# A figure on a glossy floor: its mirror image, its shadow and itself.
func actor(name: String, at: Vector2, frame := 0, tint := Color.WHITE, flip := false, size := 1.0, ground := 610.0, gloss := 0.16) -> void:
	var way := -size if flip else size
	if gloss > 0.0:
		put(CAST, name, Vector2(at.x, ground * 2.0 - at.y + 4.0), frame, Vector2(way, -size), Color(tint.r * 0.7, tint.g * 0.7, tint.b * 0.9, gloss * tint.a))
	shadow(Vector2(at.x, ground + 2.0), 300.0 * size, 0.5 * tint.a)
	put(CAST, name, at, frame, Vector2(way, size), tint)

# The hero, with his scarf in the wind.
func hero(reel: String, at: Vector2, frame := 0, wind := Vector2(-500, 0), tint := Color.WHITE, flip := false, size := 1.0, ground := 610.0, gloss := 0.16, turn := 0.0) -> void:
	var way := -size if flip else size
	if ground > 0.0:
		if gloss > 0.0:
			put(CAST, "Hero" + reel, Vector2(at.x, ground * 2.0 - at.y + 4.0), frame, Vector2(way, -size), Color(tint.r * 0.7, tint.g * 0.7, tint.b * 0.9, gloss))
		var up := clampf((ground - at.y) / 260.0, 0.0, 0.8)
		shadow(Vector2(at.x, ground + 2.0), 280.0 * size * (1.0 - up * 0.5), 0.55 * (1.0 - up))
	var knots: Array = StoryFighterArt.HERO_KNOT[reel]
	var knot: Vector2 = knots[mini(frame, knots.size() - 1)]
	move_scarf(at + (knot * Vector2(way, size)).rotated(turn), wind, size, ground if ground > 0.0 else 9999.0)
	paint_scarf(size, tint)
	put(CAST, "Hero" + reel, at, frame, Vector2(way, size), tint, turn)

# Two ribbons of points that hang from his neck. They keep their distance from each other and lag behind him.
func move_scarf(knot: Vector2, wind: Vector2, size: float, ground: float) -> void:
	var fresh := scarf_shot != shot or scarf[0].is_empty() or scarf[0][0].distance_to(knot) > 260.0 * size
	var steps := maxi(1, roundi(step_time * 120.0))
	if fresh:
		scarf_shot = shot
		steps = 150
		for k in 2:
			scarf[k] = PackedVector2Array()
			for i in 13:
				scarf[k].append(knot + wind.normalized() * i * 17.0 * size)
			scarf_was[k] = scarf[k].duplicate()
	var from: Vector2 = scarf[0][0]
	for s in steps:
		var root := knot if fresh else from.lerp(knot, float(s + 1) / steps)
		var clock := now + (s - steps) / 120.0
		for k in 2:
			var long := (21.0 if k == 0 else 16.0) * size
			var line := scarf[k]
			var was := scarf_was[k]
			for i in range(1, line.size()):
				# Gusts run along the cloth.
				var gust := sin(clock * 9.0 - i * 0.75 + k * 1.9) * 0.55 + sin(clock * 5.3 - i * 0.4 + k) * 0.4
				var push := wind + Vector2(-wind.y, wind.x) * gust + Vector2(0, 620)
				var keep := line[i]
				line[i] += (line[i] - was[i]) * 0.965 + push * size / 14400.0 * 2.0
				line[i].y = minf(line[i].y, ground - 3.0)
				was[i] = keep
			line[0] = root + Vector2(0, k * 7.0 * size)
			for pull in 5:
				for i in range(1, line.size()):
					var gap := line[i] - line[i - 1]
					var far := maxf(gap.length(), 0.01)
					var fix := gap * (1.0 - long / far)
					if i == 1:
						line[i] -= fix
					else:
						line[i - 1] += fix * 0.5
						line[i] -= fix * 0.5
			scarf[k] = line
			scarf_was[k] = was

func paint_scarf(size: float, tint: Color) -> void:
	for k in [1, 0]:
		var line: PackedVector2Array = scarf[k]
		var n := line.size()
		for coat in 3:
			var left := PackedVector2Array()
			var right := PackedVector2Array()
			for i in n:
				var along := (line[mini(i + 1, n - 1)] - line[maxi(i - 1, 0)]).normalized()
				var side := Vector2(-along.y, along.x)
				var u := float(i) / (n - 1)
				var wide: float = (7.0 + 15.0 * u) * (1.0 - 0.25 * k) * size
				# It turns in the wind, and so looks narrower here and there.
				wide *= 0.72 + 0.28 * sin(now * 7.0 - i * 0.9 + k * 2.0)
				var high: float = wide + 3.0 * size if coat == 0 else wide
				var low: float = wide + 3.0 * size if coat == 0 else (wide if coat == 1 else wide * (-0.15 + 0.5 * sin(now * 6.0 - i * 0.8)))
				left.append(line[i] - side * high)
				right.append(line[i] + side * low)
			var tail := (line[n - 1] - line[n - 2]).normalized() * 20.0 * size
			left[n - 1] += tail
			right[n - 1] += tail * 0.3
			var color: Color = [Color(0.02, 0.02, 0.09), Color(0.56, 0.03, 0.16), Color(0.93, 0.09, 0.2)][coat]
			color = Color(color.r * tint.r, color.g * tint.g, color.b * tint.b, tint.a)
			# In short pieces, because a ribbon may cross itself.
			var to := view()
			for i in n - 1:
				for three: Array in [[left[i], left[i + 1], right[i]], [right[i], left[i + 1], right[i + 1]]]:
					queues[CAST].append([1, to * PackedVector2Array(three), PackedColorArray([color]), PackedVector2Array(), null])

func arc(at: Vector2, frame: int, size: Variant = 1.0, turn := 0.0, tint := Color.WHITE) -> void:
	put(LIGHT, "HeroArc", at, frame, size, Color(tint, 0.35), turn)
	put(NEAR, "HeroArc", at, frame, size, tint, turn)

# Leaves that tumble across the picture on the wind.
func leaves(amount: int, wind: Vector2, small := 0.3, large := 0.8, layer := NEAR, seed_at := 0.0, tint := Color.WHITE) -> void:
	for i in amount:
		var n := i + seed_at
		var near := lerpf(0.6, 1.4, chance(n + 0.3))
		var at := Vector2(chance(n) * 1480.0, chance(n + 0.5) * 860.0) + wind * now * near
		at = Vector2(fposmod(at.x, 1480.0) - 100.0, fposmod(at.y + sin(now * 1.7 + n) * 30.0, 860.0) - 70.0)
		var spin := now * lerpf(-3.0, 3.0, chance(n + 0.7)) + n
		var size := lerpf(small, large, chance(n + 0.9))
		queue_screen(layer, "Leaf", at, i % 3, Vector2(size * (0.35 + 0.65 * absf(sin(now * 2.3 + n))), size), tint, spin)

# As put(), but on the screen itself, whatever the camera does.
func queue_screen(layer: int, name: String, at: Vector2, frame := 0, size: Variant = 1.0, tint := Color.WHITE, turn := 0.0) -> void:
	var reel := frame_of(name)
	var region: Rect2 = reel[1]
	region.position.x += region.size.x * frame
	var big: Vector2 = size if size is Vector2 else Vector2(size, size)
	queues[layer].append([0, reel[0], Rect2(-reel[3], region.size), region, Transform2D(turn, big, 0.0, at), tint])

# Leaves that burst from one spot, in place of blood.
func burst(from: Vector2, when: float, amount: int, toward: Vector2, spread := 1.0, size := 0.7, layer := NEAR, slow := 1.0) -> void:
	var t := (now - when) * slow
	if t < 0.0 or t > 4.0:
		return
	for i in amount:
		var n := i + when * 3.0
		var way := toward.rotated((chance(n) - 0.5) * spread * 2.0) * lerpf(0.25, 1.25, chance(n + 0.2))
		var at := from + way * (1.0 - exp(-t * 2.6)) / 2.6 + Vector2(sin(t * 3.0 + n) * 18.0 * t, 130.0 * t * t * chance(n + 0.6))
		put(layer, "Leaf", at, i % 3, Vector2(size * (0.3 + 0.7 * absf(sin(t * 5.0 + n))), size) * lerpf(0.5, 1.1, chance(n + 0.4)),
			Color(1, 1, 1, clampf(3.0 - t, 0.0, 1.0)), t * lerpf(-7.0, 7.0, chance(n + 0.8)) + n)

func sparks(from: Vector2, when: float, amount: int, color: Color, far := 420.0, life := 0.45) -> void:
	var t := (now - when) / life
	if t < 0.0 or t > 1.0:
		return
	for i in amount:
		var n := i * 1.7 + when
		var way := Vector2.from_angle(chance(n) * TAU) * lerpf(0.3, 1.0, chance(n + 0.4))
		put(LIGHT, "Streak", from + way * far * out(t) + Vector2(0, 90) * t * t, 0, Vector2(0.22 * (1.0 - t), 0.7), Color(color, 1.0 - t), way.angle())
	put(LIGHT, "Spark", from, 0, 4.5 * (1.0 - t), color, when)
	glow(from, 620.0 * (1.0 - t * 0.5), Color(color, 0.8 * (1.0 - t)))

func embers(amount: int, color := Color(1, 1, 1), speed := 60.0) -> void:
	for i in amount:
		var at := Vector2(chance(i) * 1280.0 + sin(now * 0.9 + i) * 50.0, 740.0 - fposmod(chance(i + 0.5) * 800.0 + now * speed * lerpf(0.5, 1.6, chance(i + 0.2)), 800.0))
		queue_screen(LIGHT, "Ember", at, 0, lerpf(0.12, 0.42, chance(i + 0.7)), Color(color, 0.5 + 0.5 * sin(now * 5.0 + i * 2.0)))

func dust(at: Vector2, when: float, size: float, tint: Color, way := Vector2.ZERO, life := 0.9) -> void:
	var t := (now - when) / life
	if t >= 0.0 and t < 1.0:
		put(NEAR, "Dust", at + way * out(t), int(t * 4.0), size * (0.7 + 0.6 * out(t)), Color(tint, tint.a * (1.0 - t * t)), when * 9.0)

# Lines that run past, or out from a point, as in a comic.
func rush(amount: int, color: Color, speed: float, layer := LIGHT, top := 0.0, low := 720.0) -> void:
	for i in amount:
		var x := fposmod(chance(i) * 2000.0 - now * speed * lerpf(0.7, 1.4, chance(i + 0.4)), 2000.0) - 360.0
		queue_screen(layer, "Streak", Vector2(x, lerpf(top, low, chance(i + 0.2))), 0, Vector2(-lerpf(0.5, 1.6, chance(i + 0.6)), lerpf(0.2, 0.7, chance(i + 0.9))), color)

func focus_lines(at: Vector2, amount: int, color: Color, inner: float, layer := NEAR) -> void:
	var beat := floorf(now * 14.0)
	for i in amount:
		var turn := (i + chance(i + beat)) * TAU / amount
		var way := Vector2.from_angle(turn)
		var side := Vector2(-way.y, way.x) * lerpf(3.0, 17.0, chance(i * 1.3 + beat))
		poly(layer, PackedVector2Array([at + way * inner * lerpf(0.85, 1.35, chance(i + beat * 0.7)), at + way * 1100.0 + side, at + way * 1100.0 - side]), color)

# --- The shots ---

func lore_moon() -> void:
	zoom = 1.12 + since * 0.03
	centre = Vector2(655 + since * 12, 372 - since * 4)
	put(BACK, "LoreMoon", Vector2.ZERO, 0, 1.0, Color.WHITE, 0.0, 0.9)
	glow(Vector2(760, 285), 900, Color(0.35, 0.75, 1.0, 0.25), BACK_LIGHT, 0.9)
	var night := Color(0.72, 0.8, 1.0)
	shadow(Vector2(1000, 600), 190, 0.5)
	shadow(Vector2(820, 600), 170, 0.5)
	put(CAST, "Teach", Vector2(1000, 600), 0, Vector2(-1, 1), night)
	# The boy strikes twice, and lifts his sword again.
	var swing := 1 if (now > 1.1 and now < 1.75) or now > 2.6 else 0
	put(CAST, "Boy", Vector2(820 + 12 * swing, 600), swing, 1.0, night)
	leaves(16, Vector2(-70, 42), 0.25, 0.6)
	mood.bloom = 0.7

func lore_army() -> void:
	centre = Vector2(640, 372 - since * 8)
	zoom = 1.03 + since * 0.025
	put(BACK, "LoreSky", Vector2.ZERO, 0, 1.0, Color.WHITE, 0.0, 0.5)
	glow(Vector2(640, 262), 900 + 40 * sin(now * 5.0), Color(1.0, 0.25, 0.1, 0.4), BACK_LIGHT, 0.5)
	var march := func(beat: float, high: float) -> Vector2: return Vector2(0, -absf(sin(now * PI * 1.6 + beat)) * high)
	put(BACK, "ArmyFar", march.call(0.0, 3.0), 0, 1.0, Color.WHITE, 0.0, 0.8)
	put(BACK, "ArmyMid", march.call(0.5, 6.0), 0, 1.0, Color.WHITE, 0.0, 1.0)
	# The king rises over his army, a shadow with burning eyes.
	var at := Vector2(700, 790 - 170 * out(since / 2.6))
	put(CAST, "Stand", at, 0, 1.15, Color(0.16, 0.06, 0.13))
	var lit := smooth(part(4.6, 5.1))
	for eye: Vector2 in [Vector2(-47, -367), Vector2(-25, -374)]:
		glow(at + eye * 1.15, 90, Color(1.0, 0.12, 0.15, lit))
		glow(at + eye * 1.15, 26, Color(1.0, 0.8, 0.7, lit))
	put(CAST, "ArmyNear", march.call(1.1, 10.0) + Vector2(0, 26), 0, 1.0, Color.WHITE, 0.0, 1.25)
	embers(34)
	mood.edge = Color(0.1, 0.0, 0.02)

func corridor() -> void:
	var speed := 1500.0
	var way := since * speed
	passage(way)
	roll = sin(now * 1.3) * 0.006
	var x := 420.0 + 210.0 * smooth(since / 4.0)
	var beat := now * 24.0
	hero("Run", Vector2(x, 600), int(beat) % 12, Vector2(-2600, -500), Color.WHITE, false, 1.0, 600)
	# Steps, and the dust they raise.
	for i in range(int(beat / 6.0) - 2, int(beat / 6.0) + 1):
		dust(Vector2(x - 20, 592), i / 4.0, 0.35, Color(0.7, 0.8, 1.0, 0.5), Vector2(-360, -30), 0.45)
	if int(beat / 6.0) != int((now - step_time) * 24.0 / 6.0) and step_time > 0.0:
		play("Step", 0.55, 0.94 + 0.12 * chance(floorf(beat / 6.0)))
	rush(16, Color(0.6, 0.85, 1.0, 0.22), 3300.0, LIGHT, 90, 680)
	leaves(12, Vector2(-1100, 90), 0.3, 0.75)
	mood.rush = 0.03
	mood.focus = Vector2(x / 1280.0, 0.6)
	# His eyes, in a band that cuts across the picture.
	if now > 11.05:
		var open := out(part(11.05, 11.2)) * (1.0 - smooth(part(11.82, 11.9)))
		var high := 190.0 * open
		var band := PackedVector2Array([Vector2(-10, 400 - high), Vector2(1290, 320 - high), Vector2(1290, 320 + high), Vector2(-10, 400 + high)])
		poly(TOP, PackedVector2Array([band[0] - Vector2(0, 9), band[1] - Vector2(0, 9), band[2] + Vector2(0, 9), band[3] + Vector2(0, 9)]), IVORY)
		poly(TOP, band, Color(0.03, 0.07, 0.25))
		for i in 26:
			var u := fposmod(chance(i) * 1900.0 - now * 4200.0 * lerpf(0.6, 1.2, chance(i + 0.1)), 1900.0) - 300.0
			var y := lerpf(-170.0, 170.0, chance(i + 0.3)) * open
			queue_screen(TOP, "Streak", Vector2(u, 360 + y - (u - 640) * 0.0615), 0, Vector2(-1.3, 0.8), Color(0.4, 0.8, 1.0, 0.5), -0.0615)
		# The same band is cut out of the picture of his face.
		var slide := Vector2(-20.0 + 60.0 * part(11.05, 11.9), 10.0)
		var uvs := PackedVector2Array()
		var big := 1.25
		for corner in band:
			uvs.append(((corner - MIDDLE - slide) / big + EYE_IN_FACE) / (art[StoryFighterArt.FACE_SHEET] as Texture2D).get_size())
		queues[TOP].append([1, clip_face(band, uvs, big, slide), PackedColorArray([Color.WHITE]), face_uvs, art[StoryFighterArt.FACE_SHEET]])

const EYE_IN_FACE := Vector2(800, 425)
var face_uvs := PackedVector2Array()
# Keeps the band on the face's own picture in the sheet, and notes where each corner is in it.
func clip_face(band: PackedVector2Array, _uvs: PackedVector2Array, big: float, slide: Vector2) -> PackedVector2Array:
	var region := Rect2(1, 1, 1278, 718)
	var to := func(p: Vector2) -> Vector2: return (p - EYE_IN_FACE) * big + MIDDLE + slide
	var a: Vector2 = to.call(region.position)
	var b: Vector2 = to.call(region.end)
	var inside := Geometry2D.intersect_polygons(band, PackedVector2Array([a, Vector2(b.x, a.y), b, Vector2(a.x, b.y)]))
	face_uvs = PackedVector2Array()
	if inside.is_empty():
		return band
	for p in inside[0]:
		face_uvs.append(((p - MIDDLE - slide) / big + EYE_IN_FACE) / (art[StoryFighterArt.FACE_SHEET] as Texture2D).get_size())
	return inside[0]

# The temple's open corridor, as far along as way says.
func passage(way: float, pillars := true, lit := 1.0) -> void:
	var far := fposmod(way * 0.1 + 620.0, 2560.0)
	for i in 2:
		put(BACK, "CorridorFar", Vector2(i * 2560.0 - far, 0), 0, 1.0, Color.WHITE, 0.0, 0.3)
	glow(Vector2(1500.0 - far, 200), 900, Color(0.35, 0.75, 1.0, 0.28 * lit), BACK_LIGHT, 0.3)
	var mid := fposmod(way, 1280.0)
	for i in range(-1, 3):
		put(CAST, "CorridorMid", Vector2(i * 1280.0 - mid, 0))
	for i in range(-1, 6):
		var x := i * 640.0 - fposmod(way, 640.0)
		glow(Vector2(x, 250), 420, Color(1.0, 0.62, 0.25, 0.5 * lit))
		glow(Vector2(x, 655), 340, Color(1.0, 0.5, 0.2, 0.16 * lit))
		# Moonlight falls in between the pillars.
		for k in 2:
			put(LIGHT, "Beam", Vector2(x + k * 320.0 + 90, 90), 0, Vector2(2.2, 1.75), Color(0.35, 0.6, 1.0, 0.2 * lit), 0.38)
	var near := fposmod(way * 1.7, 2560.0)
	for i in 2 if pillars else 0:
		put(NEAR, "CorridorNear", Vector2(i * 2560.0 - near, 0), 0, 1.0, Color.WHITE, 0.0, 1.3)

func kick() -> void:
	# The last steps, a leap, and time slows before his heel meets the crest.
	passage(7350.0 + 60.0 * since, false)
	put(CAST, "DoorSide", Vector2(560, 0))
	wash(CAST, Color(0.0, 0.0, 0.02), Rect2(1459, -60, 500, 840))
	var hit := Vector2(623, 612)
	var t := part(12.3, 13.0)
	t = 0.8 * out(t / 0.45) + 0.2 * clampf((t - 0.3) / 0.7, 0.0, 1.0) if t > 0.0 else 0.0
	zoom = 1.0 + 0.55 * smooth(part(12.3, 13.0))
	centre = MIDDLE.lerp(Vector2(740, 400), smooth(part(12.2, 12.9)))
	roll = -0.07 * smooth(part(12.3, 13.0))
	if now < 12.3:
		var x := lerpf(-60.0, 250.0, since / 0.4)
		hero("Run", Vector2(x, 600), int(now * 24.0) % 12, Vector2(-2600, -500), Color.WHITE, false, 1.0, 600)
		if int(now * 4.0) != int((now - step_time) * 4.0):
			play("Step", 0.55)
	else:
		var at := Vector2(lerpf(250.0, hit.x, t), lerpf(600.0, hit.y, t) - sin(t * PI) * 120.0)
		var late := now > 12.52
		hero("Kick" if late else "Leap", at, (1 if now > 12.72 else 0) if late else (1 if now > 12.4 else 0), Vector2(-2200, -300), Color.WHITE, false, 1.0, 600)
		rush(22, Color(0.75, 0.9, 1.0, 0.4 * smooth(part(12.4, 12.7))), 3600.0, LIGHT, 60, 700)
	mood.rush = 0.1 * smooth(part(12.6, 13.0))
	mood.focus = Vector2(0.62, 0.52)
	if now > 12.9:
		put(LIGHT, "Spark", Vector2(830, 390), 0, 9.0 * part(12.9, 13.0), Color.WHITE)

# The two halves of the door, turned on their hinges. 0 is shut, and 90 degrees points at us.
func door(turn: float, broken: bool) -> void:
	var gap := StorySetArt.DOOR_OPENING
	for side in 2:
		var name: String = ["DoorLeaf", "DoorLeafRight"][side] if not broken else ["DoorBroken", "DoorBrokenRight"][side]
		var reel := frame_of(name)
		var hinge := gap.position.x if side == 0 else gap.end.x
		var way := 1.0 if side == 0 else -1.0
		var whole: Vector2 = (reel[0] as Texture2D).get_size()
		var region: Rect2 = reel[1]
		var strips := 10
		for i in strips:
			var spots := PackedVector2Array()
			var uvs := PackedVector2Array()
			for corner: Array in [[i, 0.0], [i + 1, 0.0], [i + 1, 1.0], [i, 1.0]]:
				var u := float(corner[0]) / strips
				# What comes nearer looks larger, seen from the height of his chest.
				var big := 1.0 / (1.0 - 0.36 * u * sin(turn))
				spots.append(Vector2(640 + (hinge + way * u * 300.0 * cos(turn) - 640) * big, 420 + (gap.position.y + corner[1] * 490.0 - 420) * big))
				uvs.append((region.position + Vector2(region.size.x * (u if side == 0 else 1.0 - u), region.size.y * corner[1])) / whole)
			var shade := lerpf(1.0, 0.45, sin(turn)) * (0.62 if turn < 1.5 else 0.5)
			queues[NEAR].append([1, view() * spots, PackedColorArray([Color(shade, shade, shade * 1.15)]), uvs, reel[0]])

func outside(light: float) -> void:
	put(BACK, "DoorView", Vector2.ZERO, 0, 1.0, Color(light, light, light), 0.0, 0.85)
	glow(Vector2(640, 300), 1100, Color(0.45, 0.8, 1.0, 0.5 * light), BACK_LIGHT, 0.85)
	put(BACK_LIGHT, "DoorLight", Vector2(0, 600), 0, 1.0, Color(0.75, 0.9, 1.0, 0.85 * light))

func doorway() -> void:
	zoom = 1.16 - 0.16 * out(since / 2.0) + 0.05 * smooth(since / 3.0)
	centre = Vector2(640, 390)
	outside(1.0)
	put(CAST, "DoorFrame", Vector2.ZERO)
	# The halves fly open, strike the walls and come back a little.
	var open := 2.05 * out(since / 0.22)
	if since > 0.22:
		open -= 0.3 * sin((since - 0.22) * 9.0) * exp(-(since - 0.22) * 3.2)
	# He lands in the light, with the moon behind him.
	var at := Vector2(640, 606 - 150.0 * (1.0 - pow(part(13.05, 13.8), 2.0)))
	for i in 5:
		put(LIGHT, "Beam", Vector2(640 + (i - 2) * 62, 130), 0, Vector2(1.6 + i % 2, 1.8), Color(0.4, 0.7, 1.0, 0.24 + 0.05 * sin(now * 2.0 + i)), (2 - i) * 0.16)
	var dark := Color(0.2, 0.24, 0.42)
	hero("StandBack", at, 0, Vector2(900, -260), dark, false, 1.0, 606, 0.3)
	var lit := smooth(part(14.9, 15.2))
	for eye: Vector2 in [Vector2(-11, -318), Vector2(15, -318)]:
		glow(at + eye, 26 + 110 * (1.0 - part(14.9, 15.5)), Color(0.5, 0.95, 1.0, lit))
	door(open, true)
	for i in 30:
		# Wood flies past us.
		var t := since * lerpf(0.9, 1.7, chance(i + 0.1))
		if t < 1.3:
			var way := Vector2.from_angle(chance(i) * TAU) * Vector2(1.0, 0.7)
			var deep := 1.0 / maxf(1.0 - t * 0.72, 0.09)
			var place := Vector2(640, 380) + way * (80.0 + 230.0 * t) * deep + Vector2(0, 260) * t * t
			queue_screen(NEAR, "Plank" if i % 3 == 0 else "Splinter", place, i % 3, 0.38 * deep, Color(0.75, 0.75, 0.9), i + t * lerpf(-9.0, 9.0, chance(i + 0.5)))
	for i in 12:
		var way := Vector2(lerpf(-620.0, 620.0, i / 11.0), -60.0 * chance(i))
		dust(Vector2(640, 560) + way * 0.35, 13.02 + 0.05 * chance(i), 1.7, Color(0.55, 0.65, 0.95, 0.75), way, 1.6 + chance(i + 0.3))
	dust(Vector2(600, 600), 13.8, 0.8, Color(0.7, 0.8, 1, 0.8), Vector2(-160, -10), 0.7)
	dust(Vector2(680, 600), 13.8, 0.8, Color(0.7, 0.8, 1, 0.8), Vector2(160, -10), 0.7)
	leaves(14, Vector2(160, 70), 0.3, 0.7)
	mood.bloom = 0.8
	mood.rush = 0.14 * (1.0 - part(13.05, 13.6))
	mood.vignette = 0.7

# The throne hall. cold is how much of its light has gone.
func hall(cold := 0.0) -> void:
	var tint := Color(1, 1, 1).lerp(Color(0.34, 0.3, 0.52), cold)
	put(BACK, "HallBack", Vector2.ZERO, 0, 1.0, tint)
	glow(StorySetArt.WINDOW, 760 + 20 * sin(now * 3.0), Color(1.0, 0.16, 0.14, 0.4 * (1.0 - cold * 0.6)), BACK_LIGHT)
	for i in StorySetArt.FLAMES.size():
		var at: Vector2 = StorySetArt.FLAMES[i]
		put(BACK, "Flame", at, int(now * 10.0 + i * 1.7) % 4, StorySetArt.FLAME_SCALE * Vector2(1, 1.0 + 0.1 * sin(now * 11 + i)), Color(1, 1, 1, 1.0 - cold * 0.5))
		glow(at - Vector2(0, 60), 520 + 40 * sin(now * 13.0 + i * 2), Color(1.0, 0.45, 0.14, 0.42 * (1.0 - cold * 0.7)), BACK_LIGHT)

func flare(at: Vector2, when: float) -> void:
	var t := now - when
	if t < 0.0:
		return
	var left := exp(-t * 3.0)
	for eye: Vector2 in [Vector2(-47, -367), Vector2(-25, -374)]:
		glow(at + eye, 60 + 160 * left, Color(1.0, 0.1, 0.16, 0.9))
		glow(at + eye, 18, Color(1.0, 0.85, 0.7, 0.9))
	put(LIGHT, "Spark", at + Vector2(-36, -370), 0, Vector2(9.0, 3.0) * left, Color(1.0, 0.25, 0.3, left))

# The king with the master in his fist.
func captor(at: Vector2, reel: String, frame: int, held: String, hold_frame: int, tint := Color.WHITE) -> void:
	var grip: Vector2 = at + StoryKingArt.GRIP[reel][frame]
	actor(reel, at, frame, tint)
	shadow(Vector2(grip.x, 612), 150, 0.35)
	var sway := sin(now * 2.2) * 0.045
	put(CAST, held, grip, hold_frame, 1.0, tint, sway)
	put(CAST, reel + "Hand", at, frame, 1.0, tint)
	put(CAST, held + "Beard", grip, hold_frame, 1.0, tint, sway)

func reveal() -> void:
	# From him, across the hall, to them.
	var go := smooth(part(16.5, 18.4))
	centre = Vector2(lerpf(560, 1800, go), lerpf(380, 352, go))
	zoom = 1.06 + 0.18 * smooth(part(18.5, 21.0)) + 0.1 * sin(go * PI)
	hall()
	hero("Stand", Vector2(390, 610), 0, Vector2(-620, -60))
	for i in 5:
		var x: float = [880, 1040, 1210, 1390, 1130][i]
		actor("FootIdle" if i < 3 else "FootReady", Vector2(x, 610 - (i % 2) * 8), int(now * 5.0 + i) % 4 if i < 3 else 0, Color.WHITE, true)
	captor(Vector2(1990, 612), "Hold", int(now * 1.6) % 2, "Held", int(now * 3.0) % 3)
	flare(Vector2(1990, 612), 18.6)
	embers(22)
	mood.rush = 0.05 * sin(go * PI)

func grip() -> void:
	zoom = 1.0 + since * 0.02
	centre = MIDDLE + Vector2(since * 6, sin(now * 1.7) * 5)
	# The hall behind them, far out of focus, is only colour.
	wash(BACK, Color(0.13, 0.02, 0.09))
	fade(BACK, Rect2(0, 0, 1280, 720), Color(0.34, 0.03, 0.1), Color(0.07, 0.01, 0.08))
	for i in 7:
		glow(Vector2(chance(i) * 1280, 120 + chance(i + 0.5) * 420), 260 + 240 * chance(i + 0.2), Color(1.0, 0.28, 0.12, 0.28 + 0.08 * sin(now * 4 + i)), BACK_LIGHT, 0.5)
	glow(Vector2(1000, 190), 900, Color(1.0, 0.12, 0.14, 0.5), BACK_LIGHT, 0.5)
	var speaks := now > 21.5 and now < 23.0 and sin(now * 15.0) > -0.2 and (now < 21.95 or now > 22.2)
	var shake := Vector2(sin(now * 47.0), sin(now * 39.0)) * (1.0 + 2.0 * part(22.8, 24.0))
	put(CAST, "MasterCloseSpeak" if speaks else "MasterClose", shake)
	embers(30)
	mood.bloom = 0.65
	mood.edge = Color(0.08, 0.0, 0.03)

# One soldier's part in the fight: until, pose, pictures a second, from x to x, and how high he jumps.
const SOLDIERS := [
	[1, [[24.9, "Run", 12, 1500, 1010, 0], [25.5, "Hit", 4, 1010, 1260, 90], [40.0, "Down", 1, 1260, 1260, 0]]],
	[1, [[24.9, "Run", 12, 1800, 1330, 0], [25.4, "Run", 12, 1330, 1180, 0], [25.7, "Strike", 7, 1180, 1120, 110], [26.3, "Hit", 4, 1120, 1390, 130], [40.0, "Down", 1, 1390, 1390, 0]]],
	[0, [[25.2, "Idle", 5, 330, 330, 0], [26.2, "Run", 12, 330, 800, 0], [26.5, "Strike", 7, 800, 830, 0], [27.1, "Hit", 4, 830, 570, 100], [40.0, "Down", 1, 570, 570, 0]]],
	[1, [[25.6, "Idle", 5, 1700, 1700, 0], [26.3, "Run", 12, 1700, 1290, 0], [26.5, "Strike", 7, 1290, 1250, 0], [27.1, "Hit", 4, 1250, 1510, 100], [40.0, "Down", 1, 1510, 1510, 0]]],
	[1, [[26.6, "Ready", 3, 1830, 1830, 0], [27.2, "Run", 12, 1830, 1480, 0], [27.6, "Lunge", 5, 1480, 1400, 0], [28.2, "Hit", 4, 1400, 1180, 60], [40.0, "Down", 1, 1180, 1180, 0]]],
	[1, [[27.9, "Ready", 3, 2050, 2050, 0], [28.65, "Run", 12, 2050, 1790, 0], [30.0, "Ready", 0, 1790, 1806, 0], [30.7, "Hit", 4, 1806, 2130, 120], [40.0, "Down", 1, 2130, 2130, 0]]],
]
# The same for the hero.
const HERO_PART := [
	[24.8, "Charge", 15, 420, 790, 0], [25.05, "Slash1", 11, 790, 860, 0], [25.5, "Charge", 15, 860, 920, 0], [25.95, "Slash2", 9, 920, 980, 0],
	[26.35, "Charge", 15, 980, 1020, 0], [27.0, "Slash3", 9, 1020, 1060, 0], [27.5, "Flip", 1, 1060, 1290, 260], [28.05, "Slash1", 9, 1290, 1370, 0],
	[28.7, "Charge", 15, 1370, 1560, 0], [29.85, "Lock", 2, 1560, 1576, 0], [30.25, "Slash3", 9, 1576, 1610, 0], [31.6, "Charge", 15, 1610, 1780, 0],
]

func play_part(track: Array) -> Array:
	var from := 24.0
	for step: Array in track:
		if now < step[0]:
			var u: float = (now - from) / (step[0] - from)
			return [step[1], int((now - from) * step[2]), Vector2(lerpf(step[3], step[4], u), 610.0 - sin(u * PI) * step[5]), u, now - from]
		from = step[0]
	var last: Array = track[-1]
	return [last[1], 0, Vector2(last[4], 610), 1.0, now - from]

func fight() -> void:
	var mine := play_part(HERO_PART)
	var at: Vector2 = mine[2]
	# The camera follows him, and leans in when the blades lock.
	var lock := smooth(part(28.7, 29.1)) * (1.0 - smooth(part(29.9, 30.2)))
	centre = Vector2(clampf(at.x + 130.0 + 60.0 * lock, 600, 1930), 385 - 20 * lock)
	zoom = 1.1 + 0.55 * lock + 0.14 * exp(-maxf(now - 27.6, 0.0) * 4.0) * float(now > 27.6)
	roll = 0.05 * lock * sin(now * 1.1) - 0.05 * sin(part(27.1, 27.9) * PI)
	hall()
	captor(Vector2(2240, 600), "Hold", 0, "Held", int(now * 4.0) % 3, Color(0.8, 0.75, 0.85))
	flare(Vector2(2240, 600), 10.0)
	for one: Array in SOLDIERS:
		var his := play_part(one[1])
		# The fallen fade into the dark, so the floor stays clear.
		var left := 1.0 - smooth((his[4] - 0.4) / 0.8) if his[0] == "Down" else 1.0
		if left > 0.0:
			actor("Foot" + his[0], his[2], int(his[1]) % 8 if his[0] == "Run" else his[1], Color(0.5 + 0.5 * left, 0.5 + 0.5 * left, 0.6 + 0.4 * left, left), one[0] == 1)
	var tumble: float = TAU * 1.5 * mine[3] if mine[0] == "Flip" else 0.0
	var spot := at - Vector2(0, 150) if mine[0] == "Flip" else at
	hero(mine[0], spot, int(mine[1]) % 6 if mine[0] == "Charge" else mini(mine[1], 2), Vector2(-1500, -250), Color.WHITE, false, 1.0, 610, 0.16, tumble)
	# The cuts.
	for cut: Array in [[24.84, 820, 430, 1.0, 1.0, 0.0], [25.64, 950, 420, 1.0, -1.0, 0.15], [26.42, 1040, 460, 1.0, 0.55, 0.5], [26.5, 1040, 460, -1.0, 0.55, -0.5], [27.52, 1310, 420, 1.15, 1.15, 0.1], [29.98, 1590, 440, 1.05, 0.8, 0.3]]:
		var t: float = now - cut[0]
		if t >= 0.0 and t < 0.3:
			arc(Vector2(cut[1], cut[2]), int(t * 10.0), Vector2(cut[3], cut[4]), cut[5], Color(1, 1, 1, 1.0 - t * 2.0))
	for blow: Array in [[24.9, 1000, 420], [25.7, 1110, 380], [26.5, 1240, 420], [26.52, 840, 420], [27.6, 1400, 430], [30.0, 1790, 400]]:
		sparks(Vector2(blow[1], blow[2]), blow[0], 16, Color(0.7, 0.95, 1.0), 460, 0.4)
		burst(Vector2(blow[1], blow[2]), blow[0], 14, Vector2(900 if blow[1] > 900 else -900, -420), 0.5, 0.5)
	# Blade on blade.
	sparks(Vector2(1672, 300), 28.8, 24, AMBER, 520, 0.5)
	if now > 28.8 and now < 30.0:
		for i in 7:
			sparks(Vector2(1672, 300 + 8 * sin(now * 30.0)), 28.95 + i * 0.15, 9, AMBER, 300, 0.25)
		glow(Vector2(1672, 300), 360 + 60 * sin(now * 60.0), Color(1.0, 0.75, 0.4, 0.55))
	embers(26)
	if now > 30.25 or now < 24.8:
		rush(18, Color(1.0, 0.75, 0.7, 0.25), 3000.0, LIGHT, 80, 700)
	mood.rush = 0.05 * lock + 0.03 + 0.05 * part(30.3, 31.6)
	mood.focus = Vector2(0.55, 0.5)

func too_late() -> void:
	# Time crawls and the colour runs out of the world, all but the reds.
	mood.saturation = 1.0 - 0.6 * smooth(part(31.6, 33.0))
	mood.vignette = 0.6 + 0.4 * part(31.6, 34.0)
	if now < 32.8:
		centre = Vector2(1760 + since * 20, 330)
		zoom = 1.35 + since * 0.06
		hall(0.25)
		captor(Vector2(2000, 610), "DrawBack", 0 if now < 32.2 else 1, "Held", 1)
		flare(Vector2(2000, 610), 31.7)
		var shine := smooth(part(32.0, 32.5)) * (1.0 - smooth(part(32.5, 32.8)))
		put(LIGHT, "Spark", Vector2(2000, 610) + StoryKingArt.TIP.DrawBack[1] + Vector2(60, 6), 0, 5.0 * shine, IVORY, since)
	else:
		var t := part(32.8, 34.0)
		centre = Vector2(1180 + 90 * t, 400)
		zoom = 1.5 + 0.12 * t
		hall(0.25)
		for i in 3:
			actor("FootLunge", Vector2(660 + i * 90 + 70 * t, 612 + i * 3), 0, Color(0.42, 0.3, 0.42), false)
		hero("Reach", Vector2(1100 + 110 * t, 610), 0 if t < 0.5 else 1, Vector2(-900, -200))
		mood.rush = 0.07
		mood.focus = Vector2(0.75, 0.38)
		focus_lines(Vector2(860, 300), 26, Color(0.02, 0.01, 0.06, 0.55), 560)
	leaves(10, Vector2(-60, 24), 0.3, 0.7)

func stab() -> void:
	# Only shapes, against a red world.
	zoom = 1.32 - 0.24 * out(since / 0.5) + since * 0.015
	centre = Vector2(535, 350)
	fade(BACK, Rect2(0, 0, 1280, 720), Color(0.98, 0.1, 0.16), Color(0.62, 0.0, 0.12))
	glow(Vector2(560, 300), 1500, Color(1.0, 0.45, 0.3, 0.75), BACK_LIGHT)
	focus_lines(Vector2(430, 300), 40, Color(0.35, 0.0, 0.08, 0.75), 420, BACK)
	put(CAST, "KingBlack", Vector2.ZERO)
	put(CAST, "MasterBlack", Vector2(-6, 0) * out(since / 0.2))
	put(CAST, "FistBlack", Vector2.ZERO)
	var heart := Vector2(300, 300)
	sparks(heart, 34.0, 30, Color(1, 0.95, 0.9), 800, 0.6)
	burst(heart, 34.02, 60, Vector2(-1500, -260), 0.55, 0.95, NEAR, 0.75)
	# The string of his prayer beads breaks.
	for i in 14:
		var t := since - 0.15
		if t > 0.0:
			var way := Vector2(lerpf(-420, 160, chance(i)), lerpf(-520, -80, chance(i + 0.4)))
			put(NEAR, "Bead", heart + way * t + Vector2(0, 520) * t * t, 0, 0.8, Color(0.25, 0.03, 0.08))
	wash(TOP, Color(0, 0, 0, smooth(part(35.75, 36.0))))
	mood.bloom = 0.3
	mood.vignette = 0.35
	mood.edge = Color(0.2, 0.0, 0.05)

func scream() -> void:
	var loud := 0.35 + 0.65 * smooth(part(36.3, 36.5))
	if now > 37.8:
		loud = 1.5
	zoom = 1.02 + 0.04 * out(part(36.0, 36.5)) + 0.07 * smooth(part(37.7, 38.0)) + since * 0.008
	centre = Vector2(645, 372)
	fade(BACK, Rect2(0, 0, 1280, 720), Color(0.05, 0.1, 0.34), Color(0.25, 0.01, 0.14))
	if now > 37.8:
		fade(BACK, Rect2(0, 0, 1280, 720), Color(0.75, 0.03, 0.14), Color(0.16, 0.0, 0.1))
	focus_lines(MIDDLE, 54, Color(0.9, 0.96, 1.0, 0.75) if now > 37.8 else Color(0.5, 0.75, 1.0, 0.5), 560, BACK)
	var shake := Vector2(sin(now * 91.0), sin(now * 77.0 + 2.0)) * 5.0 * loud
	put(CAST, "FaceScream", MIDDLE + Vector2(0, 8) + shake)
	focus_lines(MIDDLE, 30, Color(0.02, 0.01, 0.07, 0.9), 690)
	leaves(12, Vector2(-500, 130), 0.5, 1.2)
	if now > 36.4 and now < 37.75:
		shout("MASTER!!", Vector2(640, 190), 190, 36.4, 0.045, -0.05)
	if now > 37.8:
		shout("NOOO!..", Vector2(640, 214), 250, 37.8, 0.07, -0.04)
	mood.rush = 0.04 * loud
	mood.split = maxf(mood.split, 0.004 * loud)
	wash(TOP, Color(0, 0, 0, smooth(part(39.75, 40.0))))

func pierced() -> void:
	# The sound is gone. Three blades find him from behind and in front.
	var at := Vector2(1210, 610)
	zoom = 1.25 + 0.12 * out(part(40.2, 41.0)) + 0.1 * smooth(part(41.0, 44.6))
	centre = Vector2(1215, lerpf(400, 440, smooth(part(42.0, 43.8))))
	roll = 0.035 * out(part(40.2, 41.0)) * (1.0 - smooth(part(42.2, 43.6)))
	hall(0.55)
	var away := smooth(part(41.6, 42.3))
	# Each comes in fast, stays, and draws back.
	for one: Array in [[40.2, 850, false, 0.0], [40.5, 1570, true, 0.0], [40.9, 905, false, 9.0]]:
		var come := out((now - one[0] + 0.24) / 0.24)
		var way := -1.0 if one[2] else 1.0
		var x: float = one[1] - way * (420.0 * (1.0 - come) + 190.0 * away)
		var pose := "FootLunge" if now > one[0] - 0.1 and away < 0.35 else ("FootIdle" if away > 0.5 else "FootRun")
		if now > one[0] - 0.3:
			actor(pose, Vector2(x, 604 + one[3]), (1 if now > one[0] else 0) if pose == "FootLunge" else int(now * 5.0) % 4, Color(0.62, 0.48, 0.6), one[2])
	var calm := Vector2(-260, 60)
	var pale := Color(0.95, 0.92, 1.0)
	if now < 42.1:
		hero("Pierced", at, 2 if now > 40.9 else (1 if now > 40.5 else 0), Vector2(-500, -260), pale)
	elif now < 43.35:
		hero("Knees", at + Vector2(0, -26.0 * (1.0 - smooth(part(42.1, 42.3)))), 0 if now < 42.9 else 1, calm, pale)
	elif now < 43.72:
		hero("Fall", at + Vector2(20, 0), 0 if now < 43.5 else 1, calm, pale)
	else:
		hero("Lie", at + Vector2(44, 0), 0, Vector2(-60, 20), pale)
	for hit: Array in [[40.2, 1, 1180, 400], [40.5, -1, 1250, 420], [40.9, 1, 1200, 380]]:
		sparks(Vector2(hit[2], hit[3]), hit[0], 18, Color(1.0, 0.5, 0.5), 480, 0.35)
		burst(Vector2(hit[2], hit[3]), hit[0], 22, Vector2(1000 * hit[1], -420), 0.6, 0.6, NEAR, 0.7)
	dust(at + Vector2(-60, 0), 42.3, 0.5, Color(0.6, 0.55, 0.8, 0.5), Vector2(-110, -10))
	dust(at + Vector2(120, 0), 43.6, 0.8, Color(0.6, 0.55, 0.8, 0.6), Vector2(150, -12))
	leaves(7, Vector2(-26, 34), 0.3, 0.6)
	mood.saturation = 0.55
	mood.vignette = 0.85

func leaving() -> void:
	centre = Vector2(1560 + 40 * since, 424)
	zoom = 1.09
	hall(0.55)
	var dim := Color(0.72, 0.62, 0.78)
	put(CAST, "Lie", Vector2(1720, 606), 0, 1.0, dim)
	var go := maxf(now - 46.3, 0.0)
	for i in 3:
		actor("FootWalk", Vector2(1180 + i * 185 + maxf(now - 45.2 - i * 0.2, 0.0) * 210, 600), int(now * 8.0 + i * 3) % 8, dim)
	if now < 45.9:
		actor("Drop", Vector2(2030, 604), 0, dim)
	else:
		actor("Leave", Vector2(1990 + go * 150, 604 - 5.0 * absf(sin(go * 4.5))), int(go * 3.0) % 4, dim)
	if now < 45.9:
		flare(Vector2(2030, 604), 44.0)
	# He lies nearest to us, and nobody looks back.
	hero("Lie", Vector2(1420, 668), 0, Vector2(-60, 20), Color(0.5, 0.48, 0.66), false, 1.3, 676, 0.1)
	leaves(6, Vector2(-22, 30), 0.3, 0.6)
	mood.saturation = 0.6
	mood.vignette = 0.9

func shut() -> void:
	# Out into the moonlight they go, and the light goes with them.
	centre = Vector2(640, 385)
	zoom = 1.08 - since * 0.02
	var dark := smooth(part(49.55, 50.1))
	outside(1.0 - 0.75 * smooth(part(48.8, 49.6)))
	var far := 0.52 - 0.07 * since
	var shade := Color(0.05, 0.05, 0.14)
	put(BACK, "Leave", Vector2(660 + since * 14, 604 - since * 12), int(now * 3.0) % 4, far, shade)
	for i in 3:
		put(BACK, "FootWalk", Vector2([395, 500, 800][i] + since * 20, 606 - since * 10), int(now * 8.0 + i * 3) % 8, far * 0.85, shade)
	put(CAST, "DoorFrame", Vector2.ZERO)
	door(1.9 * (1.0 - pow(part(48.5, 49.6), 2.0)), true)
	for i in 8:
		var way := Vector2(lerpf(-420.0, 420.0, i / 7.0), -20)
		dust(Vector2(640, 600) + way * 0.5, 49.6, 0.9, Color(0.4, 0.46, 0.75, 0.5), way, 0.8)
	wash(TOP, Color(0.0, 0.0, 0.015, dark))
	mood.saturation = 0.7

# The hall at night. The moon has found a hole in the roof.
func night_hall(light: float) -> void:
	put(BACK, "HallNight", Vector2.ZERO, 0, 1.0, Color(light, light, light))
	for i in 3:
		put(BACK_LIGHT, "Beam", Vector2(640 + (i - 1) * 50, 40), 0, Vector2(3.0 + i, 1.9), Color(MOONLIGHT, 0.2 * light * (0.8 + 0.2 * sin(now * 0.9 + i * 2))), (1 - i) * 0.1)
	# Dust in the moonlight.
	for i in 40:
		var at := Vector2(440 + 440 * chance(i) + 30 * sin(now * 0.4 + i), fposmod(chance(i + 0.5) * 560.0 + now * lerpf(6.0, 20.0, chance(i + 0.2)), 560.0) + 50)
		glow(at, lerpf(5.0, 13.0, chance(i + 0.8)), Color(0.7, 0.88, 1.0, 0.6 * light * (0.5 + 0.5 * sin(now * 1.5 + i))))

func beat_of_heart() -> float:
	var thud := 0.0
	for when: float in [51.0, 52.2, 53.2, 54.0]:
		for late: float in [0.0, 0.24]:
			var t := now - when - late
			if t > 0.0:
				thud = maxf(thud, exp(-t * 7.0) * (1.0 if late == 0.0 else 0.7))
	return thud

func night() -> void:
	var light := smooth(part(50.9, 53.4))
	var thud := beat_of_heart()
	if now > 52.35 and now < 53.45:
		# His hand.
		centre = Vector2(800, 590)
		zoom = 2.5 + 0.05 * since
	else:
		centre = Vector2(650, 430)
		zoom = 1.05 + 0.05 * since + 0.03 * thud
	night_hall(0.15 + 0.85 * light)
	var pale := Color(0.1, 0.1, 0.2).lerp(Color(0.8, 0.88, 1.0), light)
	shadow(Vector2(960, 612), 260, 0.4)
	put(CAST, "Lie", Vector2(985, 610), 0, 1.0, pale * Color(0.75, 0.75, 0.85))
	var twitch := (now > 52.6 and now < 52.72) or (now > 52.86 and now < 53.0) or now > 53.2
	hero("LieTwitch" if twitch else "Lie", Vector2(600, 628), 0, Vector2(-40, 20), pale, false, 1.0, 628, 0.12)
	leaves(5, Vector2(-14, 26), 0.25, 0.5)
	wash(TOP, Color(0.0, 0.0, 0.015, 1.0 - smooth(part(50.7, 52.0))))
	mood.edge = Color(0.02, 0.01, 0.05).lerp(Color(0.5, 0.0, 0.06), thud)
	mood.vignette = 0.75 + 0.25 * thud
	mood.saturation = 0.85

func eye() -> void:
	zoom = 1.06 + 0.05 * since + 0.1 * out(part(54.95, 55.1))
	var name := "EyeClosed"
	if now > 54.95:
		name = "EyeBurn"
	elif now > 54.66:
		name = "EyeOpen"
	elif now > 54.56:
		name = "EyeHalf"
	var dim := 0.25 + 0.75 * smooth(part(54.4, 54.7))
	put(BACK, name, MIDDLE, 0, 1.0, Color(dim, dim, dim * 1.1))
	if now > 54.95:
		var t := now - 54.95
		var at := Vector2(670, 426)
		glow(at, 1000 + 60 * sin(now * 30.0), Color(0.3, 0.85, 1.0, 0.5 + 0.5 * exp(-t * 4.0)))
		put(LIGHT, "Spark", at, 0, Vector2(13.0, 5.0) * (0.35 + exp(-t * 3.0)), Color(0.8, 0.98, 1.0), 0.0)
		focus_lines(at, 34, Color(0.01, 0.02, 0.1, 0.7), 620)
		mood.rush = 0.12 * exp(-t * 3.0)
		mood.focus = at / SCREEN
	wash(TOP, Color(0, 0, 0.015, maxf(1.0 - smooth(part(54.05, 54.4)), smooth(part(55.8, 56.0)))))
	mood.bloom = 0.7

func rise() -> void:
	centre = Vector2(640, 425)
	zoom = 1.24 - 0.06 * since
	night_hall(1.0)
	var pale := Color(0.85, 0.92, 1.0)
	shadow(Vector2(960, 612), 260, 0.4)
	put(CAST, "Lie", Vector2(985, 610), 0, 1.0, pale * Color(0.75, 0.75, 0.85))
	var wind := Vector2(-160, 30)
	var tremble := Vector2(sin(now * 60.0) * 1.5, 0)
	if now < 57.15:
		hero("PushUp", Vector2(600, 628) + tremble, 0 if now < 56.4 else (1 if now < 56.8 else 2), wind, pale, false, 1.0, 628)
	else:
		hero("Rise", Vector2(600, 628) + tremble * 0.5, 0 if now < 57.55 else 1, wind, pale, false, 1.0, 628)
	leaves(7, Vector2(-20, 28), 0.25, 0.5)
	mood.edge = Color(0.01, 0.01, 0.06)
	wash(TOP, Color(0, 0, 0.015, 1.0 - smooth(part(56.0, 56.25))))

func farewell() -> void:
	centre = Vector2(700 - since * 8, 496 - since * 6)
	zoom = 1.5 - since * 0.03
	night_hall(1.0)
	var pale := Color(0.88, 0.94, 1.0)
	shadow(Vector2(800, 634), 290, 0.45)
	put(CAST, "Lie", Vector2(800, 632), 0, Vector2(-1, 1), pale)
	hero("Kneel", Vector2(560, 628), 0, Vector2(-150, 20), pale, false, 1.0, 628)
	# A single leaf comes down beside them.
	for i in 3:
		var t := since - i * 0.8
		if t > 0.0:
			var at := Vector2(840 - i * 70 + 46 * sin(t * 1.9 + i), 130 + 165 * t)
			put(NEAR, "Leaf", Vector2(at.x, minf(at.y, 634.0)), i, Vector2(0.45 * (0.5 + 0.5 * absf(cos(t * 1.9))), 0.45) if at.y < 634.0 else Vector2(0.45, 0.2), pale, sin(t * 1.9) * 0.8)
	mood.bloom = 0.75
	wash(TOP, Color(0, 0, 0.015, maxf(1.0 - smooth(part(58.0, 58.5)), smooth(part(61.2, 61.5)))))

func vow() -> void:
	zoom = 1.75 - 0.72 * out(since / 4.6)
	centre = Vector2(640, lerpf(330, 372, out(since / 4.0)))
	put(BACK, "VowBack", Vector2.ZERO, 0, 1.0, Color.WHITE, 0.0, 0.55)
	glow(Vector2(640, 330), 1500, Color(0.35, 0.8, 1.0, 0.25 + 0.03 * sin(now * 2.0)), BACK_LIGHT, 0.55)
	put(CAST, "VowRoof", Vector2(0, 380))
	hero("Vow", Vector2(650, 562), 0, Vector2(-1500, -260), Color(0.62, 0.68, 0.9), false, 1.0, 0.0)
	var lit := smooth(part(64.0, 64.3))
	var gaze := Vector2(650 + 25, 562 - 318)
	glow(gaze, 120 + 20 * sin(now * 18.0), Color(0.5, 0.95, 1.0, 0.8 * lit))
	put(LIGHT, "Spark", gaze, 0, Vector2(4.0, 2.0) * lit * (1.0 - part(64.1, 65.0)), Color(0.8, 1.0, 1.0))
	# Light runs along the blade as he makes up his mind.
	var run := part(65.0, 65.5)
	if run > 0.0 and run < 1.0:
		put(LIGHT, "Spark", Vector2(620, 440).lerp(Vector2(400, 566), run), 0, 4.0 * sin(run * PI), Color.WHITE, run * 2.0)
	leaves(26, Vector2(-430, 110), 0.3, 1.0)
	mood.bloom = 0.55
	mood.rush = 0.06 * smooth(part(65.7, 66.4))

func revenge() -> void:
	zoom = 1.0 + 0.3 * exp(-since * 9.0) + since * 0.02
	centre = MIDDLE
	fade(BACK, Rect2(0, 0, 1280, 720), Color(0.86, 0.04, 0.15), Color(0.24, 0.0, 0.1))
	focus_lines(Vector2(760, 300), 50, Color(0.12, 0.0, 0.07, 0.85), 430, BACK)
	put(CAST, "FaceCalm", Vector2(470 - since * 14, 205), 0, 1.06)
	var gaze := Vector2(470 - since * 14, 205) + Vector2(190, 68) * 1.06
	glow(gaze, 330, Color(0.5, 0.95, 1.0, 0.7))
	put(LIGHT, "Spark", gaze, 0, Vector2(8.0, 3.5) * (0.25 + exp(-since * 4.0)), Color(0.85, 1.0, 1.0))
	poly(NEAR, PackedVector2Array([Vector2(-10, 480), Vector2(1290, 400), Vector2(1290, 730), Vector2(-10, 730)]), Color(INK, 0.9))
	poly(NEAR, PackedVector2Array([Vector2(-10, 474), Vector2(1290, 392), Vector2(1290, 400), Vector2(-10, 482)]), IVORY)
	shout("REVENGE", Vector2(640, 640), 262, 66.4, 0.0, -0.055)
	leaves(20, Vector2(-900, 160), 0.5, 1.3)
	mood.vignette = 0.4
	mood.edge = Color(0.1, 0.0, 0.04)

# --- Words ---

func letters(font: Font, text: String, at: Transform2D, size: int, color: Color, outline := 0, layer := TOP) -> void:
	queues[layer].append([2, font, text, size, null, color, at, outline])

func wide(font: Font, text: String, size: int) -> float:
	return font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x

# Great letters that slam in one after the other and shake.
func shout(text: String, middle: Vector2, size: int, when: float, apart: float, slant: float) -> void:
	var total := wide(HEAVY, text, size)
	var fit := minf(1.0, 1180.0 / total)
	var base := Transform2D(slant, Vector2(fit, fit), 0.0, middle + jolt * 0.4)
	var spots: Array[Transform2D] = []
	var x := -total / 2.0
	for i in text.length():
		var w := wide(HEAVY, text[i], size)
		var t := (now - when - i * apart) / 0.11
		if t > 0.0:
			var big := 1.0 + 1.5 * pow(1.0 - clampf(t, 0.0, 1.0), 2.0)
			var shake := Vector2(sin(now * 70.0 + i * 2.1), cos(now * 63.0 + i * 1.3)) * 3.5
			spots.append(base * Transform2D(0.03 * sin(now * 40.0 + i), Vector2(big, big), 0.0, Vector2(x + w / 2.0, 0) + shake) * Transform2D(0.0, Vector2(-w / 2.0, 0)))
		else:
			spots.append(Transform2D(0.0, Vector2(9999, 9999)))
		x += w
	# Every outline goes under every letter.
	for coat: Array in [[INK, 62, Vector2(9, 12)], [SCARLET, 40, Vector2(5, 7)], [INK, 16, Vector2.ZERO], [IVORY, 0, Vector2.ZERO]]:
		for i in text.length():
			letters(HEAVY, text[i], spots[i].translated(coat[2]), size, coat[0], coat[1])

func words() -> void:
	for line: Array in WORDS:
		if now < line[0] or now > line[1]:
			continue
		var t: float = now - line[0]
		var text: String = line[3]
		var shown := mini(int(t * 34.0), text.length())
		# A soft tick for every other letter.
		if step_time > 0.0 and shown < text.length() and shown % 2 == 0 and int((t - step_time) * 34.0) != shown:
			play("Blip", 0.5, 0.8 if line[2] == "ONI KING" else 1.0)
		var seen := clampf(t * 6.0, 0.0, 1.0) * clampf((line[1] - now) * 6.0, 0.0, 1.0)
		if line[2] == "":
			var size := 34
			var at := Vector2(640 - wide(HEAVY, text, size) / 2.0, 652)
			letters(HEAVY, text.left(shown), Transform2D(0.0, at), size, Color(INK, 0.9 * seen), 12)
			letters(HEAVY, text.left(shown), Transform2D(0.0, at), size, Color(IVORY, seen))
			continue
		var tone: Color = {"ONI KING": SCARLET, "MASTER": Color(0.62, 0.78, 1.0), "YOU": CYAN}[line[2]]
		var size := 40
		var room := maxf(wide(HEAVY, text, size), 200.0) + 90.0
		var left := 640.0 - room / 2.0 - (1.0 - out(t * 5.0)) * 40.0
		# A slanted plate with the speaker's name on its edge.
		poly(TOP, PackedVector2Array([Vector2(left + 16, 596), Vector2(left + room + 16, 596), Vector2(left + room - 4, 664), Vector2(left - 4, 664)]), Color(INK, 0.84 * seen))
		poly(TOP, PackedVector2Array([Vector2(left + 6, 596), Vector2(left + 16, 596), Vector2(left - 4, 664), Vector2(left - 14, 664)]), Color(tone, seen))
		var tag := wide(HEAVY, line[2], 20) + 30.0
		poly(TOP, PackedVector2Array([Vector2(left + 22, 572), Vector2(left + 22 + tag, 572), Vector2(left + 14 + tag, 598), Vector2(left + 14, 598)]), Color(tone, seen))
		letters(HEAVY, line[2], Transform2D(0.0, Vector2(left + 32, 592)), 20, Color(INK, seen))
		var quiver := Vector2(sin(now * 50.0), cos(now * 43.0)) * (1.4 if line[2] == "MASTER" else 0.0)
		letters(HEAVY, text.left(shown), Transform2D(0.0, Vector2(left + 42, 644) + quiver), size, Color(IVORY, seen))

func polish() -> void:
	for flash: Array in FLASHES:
		var t: float = (now - flash[0]) / flash[1]
		if t >= 0.0 and t < 1.0:
			wash(TOP, Color(flash[2], flash[2].a * pow(1.0 - t, 1.6)))
	# Black bars, as at the cinema. They open up for the shouts.
	var bar := 44.0
	if shot == "scream" or shot == "revenge" or shot == "stab":
		bar = 0.0
	if bar > 0.0:
		# The words sit above the lower bar.
		queues[TOP].push_front([1, PackedVector2Array([Vector2(0, 720 - bar), Vector2(1280, 720 - bar), Vector2(1280, 720), Vector2(0, 720)]), PackedColorArray([Color.BLACK]), PackedVector2Array(), null])
		queues[TOP].push_front([1, PackedVector2Array([Vector2.ZERO, Vector2(1280, 0), Vector2(1280, bar), Vector2(0, bar)]), PackedColorArray([Color.BLACK]), PackedVector2Array(), null])
	finish.set_shader_parameter("clock", now)
	finish.set_shader_parameter("impact", 0.0)
	finish.set_shader_parameter("edge", mood.get("edge", Color(0.01, 0.01, 0.05)))
	for key: String in ["bloom", "saturation", "tint", "vignette", "rush", "focus", "split"]:
		finish.set_shader_parameter(key, mood[key])
	for hard: Array in IMPACTS:
		if now >= hard[0] and now < hard[1]:
			finish.set_shader_parameter("impact", 1.0)
			finish.set_shader_parameter("dark", hard[2])
			finish.set_shader_parameter("bright", hard[3])
	# How to skip it. The ring fills while a key is held.
	var seen := clampf(hint, 0.0, 1.0)
	if seen > 0.0:
		var text := "HOLD %s TO SKIP" % SKIP_NAMES[pad]
		var at := Vector2(1216 - wide(PLAIN, text, 19), 32)
		letters(PLAIN, text, Transform2D(0.0, at), 19, Color(0, 0, 0, seen), 8)
		letters(PLAIN, text, Transform2D(0.0, at), 19, Color(0.75, 0.82, 1.0, 0.85 * seen))
		queues[TOP].append([3, Vector2(1240, 25), 10.0, 0.0, TAU, Color(0.75, 0.82, 1.0, 0.3 * seen), 3.0])
		if held_for > 0.0:
			queues[TOP].append([3, Vector2(1240, 25), 10.0, -PI / 2, -PI / 2 + TAU * minf(held_for / HOLD_TO_SKIP, 1.0), Color(CYAN, seen), 4.5])
