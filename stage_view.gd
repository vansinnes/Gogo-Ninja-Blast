class_name StageView
extends Node2D

# Draws a stage in layers: a parallax backdrop, lit scenery and fighters, water, volumetric light,
# particles, bloom and colour grading, and then the HUD. Everything is 2D. Depth, normals and
# materials are worked out from the pixel art by the shaders.
enum { CLASSIC, LIGHT, FULL }
const QUALITY_NAMES: Array[String] = ["GRAPHICS: CLASSIC", "GRAPHICS: LIGHT", "GRAPHICS: FULL"]
const SETTINGS := "user://graphics.cfg"
const SIZE := Vector2(640, 360)
const STRIDE := 12
# Sprite-sheet tiles the lighting treats specially. They match native/Sprites.h.
const GLOW := Vector2(503, 119)
const ARC := Vector2(712, 185)
# The ninja's texture, and how wide the tiles of his slash are. They match native/HeroFrames.h.
const HERO_SHEET := 6.0
const TRAIL := 300.0
# The same for a guard's cut. They match native/Foes.h.
const FOE_SHEET := 4.0
const FOE_TRAIL := 228.0
const WALLS := Rect2(1100, 185, 390, 160)
const MOSS := Rect2(1198, 185, 96, 160)
# How wide the glow behind the boss is, in native/Paint.h. No other glow has this size.
const AURA := 220.0
const FONT := Vector2(6, 0)
const FONT_END := Vector2(678, 9)
const WINDOWS: Array[float] = [21.0, 74.0]
const NAVY := 0x060921
# Ledge types from native/Run.h that can carry grass.
const PLANTED: Array[int] = [0, 1, 2, 4]
const ROOFS := 0
const TEMPLE := 1
# Ledge types with spikes on them, and how far the spikes reach from the left edge.
const SPIKED: Array[int] = [1, 4]
const SPIKES_END := 84.0
# Rows of art/Flakes.png, in the order that drift.gdshader knows.
enum { PETAL, MAPLE, LEAF, ASH, EMBER, SPARK, SPRAY }
# Tufts in art/Grass.png, 16 by 16 each, by where they stand in a clump.
const TUFT := 16.0
const LOW_TUFTS: Array[int] = [0, 1, 5, 7]
const TALL_TUFTS: Array[int] = [2, 3, 2, 4, 6]
# Regions of art/Decals.png. Each burn and crack has a second picture, which glows while it is fresh.
const DECALS := preload("res://art/Decals.png")
const BURNS: Array[Rect2] = [Rect2(224, 0, 48, 48), Rect2(224, 48, 48, 48), Rect2(0, 0, 112, 112), Rect2(112, 0, 112, 112)]
const CRACKS: Array[Rect2] = [Rect2(0, 112, 148, 58), Rect2(0, 172, 148, 58), Rect2(150, 112, 148, 58), Rect2(150, 172, 148, 58)]
const CRESTS: Array[Rect2] = [Rect2(272, 0, 24, 24), Rect2(272, 24, 24, 24)]
const CREST := Color(0.95, 0.78, 0.55, 0.55)
# The wall art repeats after this many pixels, with bare wall in the middle.
const WALLS_STEP := 96.0
# High walls repeat the row with the windows, this far down the art. It matches native/Paint.h.
const WINDOW_ROW := 46.0
const TALISMANS: Array[Rect2] = [Rect2(272, 50, 10, 23), Rect2(284, 50, 10, 23)]

# One look for each stage. sun is the main light's place in the art, as a fraction of it, and span is
# how wide that art is on screen. water is the height of the water line, or 0 for none.
const LOOKS: Array[Dictionary] = [
	{
		"region": Rect2(3, 3, 830, 464), "sheet": 2, "span": 700.0, "sun": Vector2(0.734, 0.231),
		"glow": Color(0.38, 0.76, 1.0), "haze": Color(0.2, 0.3, 0.54), "ambient": Color(0.95, 0.96, 1.02),
		"shaft": 0.36, "water": 0.0, "falls": 0.0, "window": Color(1.0, 0.56, 0.2),
		"lift": Color(0.008, 0.008, 0.03), "gain": Color(1.03, 1.0, 1.0),
		"grass": Color(0.26, 0.52, 0.5), "density": 0.6, "bloom": Color(0.86, 0.76, 0.9),
		"mote": PETAL, "spark": PETAL, "wind": Vector2(-26, 16),
	}, {
		"region": Rect2(0, 0, 791, 405), "sheet": 3, "span": 700.0, "sun": Vector2(0.852, 0.184),
		"glow": Color(0.45, 0.84, 1.0), "haze": Color(0.14, 0.27, 0.46), "ambient": Color(0.96, 0.97, 1.02),
		"shaft": 0.38, "water": 326.0, "falls": 0.0, "window": Color(1.0, 0.56, 0.2),
		"lift": Color(0.0, 0.012, 0.024), "gain": Color(1.0, 1.02, 1.02),
		"grass": Color(0.27, 0.6, 0.42), "density": 1.1, "bloom": Color(0.95, 0.9, 0.98),
		"mote": MAPLE, "spark": MAPLE, "wind": Vector2(-20, 14),
	}, {
		"region": Rect2(839, 3, 830, 464), "sheet": 2, "span": 700.0, "sun": Vector2(0.33, -0.1),
		"glow": Color(0.78, 1.0, 0.66), "haze": Color(0.22, 0.5, 0.45), "ambient": Color(0.95, 1.0, 0.96),
		"shaft": 0.36, "water": 332.0, "falls": 1.0, "window": Color(0.45, 1.0, 0.6),
		"lift": Color(0.0, 0.016, 0.016), "gain": Color(1.03, 1.02, 0.94),
		"grass": Color(0.42, 0.82, 0.36), "density": 1.5, "bloom": Color(1.0, 0.95, 0.62),
		"mote": LEAF, "spark": SPRAY, "wind": Vector2(-14, 12),
	}, {
		"region": Rect2(3, 474, 830, 464), "sheet": 2, "span": 700.0, "sun": Vector2(0.35, 0.638),
		"glow": Color(1.0, 0.5, 0.17), "haze": Color(0.52, 0.2, 0.2), "ambient": Color(1.03, 0.97, 0.92),
		"shaft": 0.5, "water": 0.0, "falls": 0.0, "window": Color(1.0, 0.56, 0.2),
		"lift": Color(0.02, 0.0, 0.02), "gain": Color(1.04, 0.97, 0.92),
		"grass": Color(0.72, 0.34, 0.16), "density": 0.9, "bloom": Color(1.0, 0.78, 0.4),
		"mote": ASH, "spark": EMBER, "wind": Vector2(-34, -8),
	}, {
		"region": Rect2(839, 474, 830, 464), "sheet": 2, "span": 640.0, "sun": Vector2(0.508, 0.28),
		"glow": Color(1.0, 0.3, 0.6), "haze": Color(0.34, 0.19, 0.52), "ambient": Color(0.99, 0.95, 1.01),
		"shaft": 0.3, "water": 0.0, "falls": 0.0, "window": Color(1.0, 0.56, 0.2),
		"lift": Color(0.012, 0.0, 0.026), "gain": Color(1.03, 0.97, 1.02),
		"grass": Color(0.5, 0.33, 0.68), "density": 0.8, "bloom": Color(0.95, 0.24, 0.42),
		"mote": SPARK, "spark": SPARK, "wind": Vector2(-16, -12),
	},
]

# What the colours of the last stage turn into when the Oni King rises from the dead.
const HAUNTED := {
	"glow": Color(0.3, 1.0, 0.46), "haze": Color(0.09, 0.27, 0.2), "ambient": Color(0.94, 1.02, 0.98),
	"lift": Color(0.0, 0.016, 0.012), "gain": Color(0.98, 1.03, 0.98),
}

class Layer extends Node2D:
	var painter: Callable
	func _draw() -> void:
		painter.call(self)

var quality := FULL
var sheets: Array[Texture2D]
var commands := PackedFloat32Array()
var marks := PackedFloat32Array()
var ledges := PackedFloat32Array()
# The parts of roofs that can fall in. Nothing may grow or hang there.
var weak := PackedFloat32Array()
var world_start := 0
var actor_start := 0
var hud_start := 0
var stage := -1
var camera := 0.0
var drop := 0.0
var clock := 0.0
var haunt := 0.0
var chosen := false
var slow := 0.0
var settle := 0.0
var longest_frame := 0.0
var toast := 0.0
var toast_text := ""
var layers: Array[Layer] = []
var views: Array[SubViewport] = []
var scenery_view: SubViewport
var actor_view: SubViewport
var light_view: SubViewport
var mark_view: SubViewport
var shaft_view: SubViewport
var backdrop: ShaderMaterial
var scenery: ShaderMaterial
var actors: ShaderMaterial
var water: ShaderMaterial
var mist: ShaderMaterial
var shafts: ShaderMaterial
var finish: ShaderMaterial
var shaft_sheet: CanvasItem
var halo: GradientTexture2D
var panel: StyleBoxFlat
var grass: MultiMeshInstance2D
var far_drift: GPUParticles2D
var near_drift: GPUParticles2D

func _ready() -> void:
	var settings := ConfigFile.new()
	# Only a choice made with G is saved, so the file is there once the player has chosen.
	chosen = settings.load(SETTINGS) == OK
	if chosen:
		quality = clampi(int(settings.get_value("graphics", "quality", FULL)), CLASSIC, FULL)
	halo = radial([0.0, 0.18, 0.45, 0.75, 1.0], [1.0, 0.62, 0.24, 0.06, 0.0])
	panel = StyleBoxFlat.new()
	panel.bg_color = Color(0.03, 0.05, 0.16, 0.74)
	panel.border_color = Color(0.5, 0.72, 1.0, 0.38)
	panel.set_border_width_all(1)
	panel.set_corner_radius_all(4)
	panel.corner_detail = 4
	panel.anti_aliasing_size = 0.5

	# Off-screen pictures that the shaders combine.
	light_view = add_view(false)
	add_layer(light_view, paint_lights, true)
	mark_view = add_view(true)
	add_layer(mark_view, paint_marks)
	scenery_view = add_view(true)
	add_layer(scenery_view, paint_scenery)
	grass = MultiMeshInstance2D.new()
	grass.texture = preload("res://art/Grass.png")
	grass.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	grass.material = shader_material("grass")
	scenery_view.add_child(grass)
	actor_view = add_view(true)
	add_layer(actor_view, paint_actors)
	shaft_view = add_view(false)
	shafts = shader_material("shafts")
	add_screen(shaft_view, shafts)

	# What is seen, from back to front.
	backdrop = shader_material("backdrop")
	add_screen(self, backdrop)
	backdrop.set_shader_parameter("mid_art", preload("res://art/RoofsMid.png"))
	backdrop.set_shader_parameter("near_art", preload("res://art/RoofsNear.png"))
	backdrop.set_shader_parameter("trees_art", preload("res://art/Temple.png"))
	far_drift = add_particles(64, 0.5, 0.85)
	add_layer(self, paint_halos)
	scenery = shader_material("surface")
	add_screen(self, scenery)
	actors = shader_material("surface")
	add_screen(self, actors)
	water = shader_material("water")
	add_screen(self, water)
	mist = shader_material("mist")
	add_screen(self, mist)
	shaft_sheet = add_screen(self, shader_material("add"))
	shaft_sheet.material.set_shader_parameter("picture", shaft_view.get_texture())
	near_drift = add_particles(20, 1.0, 1.0)
	# Godot copies the screen only once by itself, for the water. This copies it again with all the rest.
	var copy := BackBufferCopy.new()
	copy.copy_mode = BackBufferCopy.COPY_MODE_VIEWPORT
	add_child(copy)
	finish = shader_material("finish")
	add_screen(self, finish)
	add_layer(self, paint_hud)

	for material: ShaderMaterial in [scenery, shafts]:
		material.set_shader_parameter("actors", actor_view.get_texture())
	water.set_shader_parameter("scenery", scenery_view.get_texture())
	shafts.set_shader_parameter("scenery", scenery_view.get_texture())
	scenery.set_shader_parameter("world", scenery_view.get_texture())
	scenery.set_shader_parameter("marks", mark_view.get_texture())
	scenery.set_shader_parameter("is_scenery", true)
	actors.set_shader_parameter("world", actor_view.get_texture())
	for material: ShaderMaterial in [scenery, actors, mist]:
		material.set_shader_parameter("light", light_view.get_texture())

func radial(stops: Array, alphas: Array) -> GradientTexture2D:
	var texture := GradientTexture2D.new()
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = 128
	texture.height = 128
	texture.gradient = Gradient.new()
	texture.gradient.offsets = PackedFloat32Array(stops)
	var colors := PackedColorArray()
	for alpha in alphas:
		colors.append(Color(1, 1, 1, alpha))
	texture.gradient.colors = colors
	return texture

func shader_material(shader: String) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = load("res://shaders/%s.gdshader" % shader)
	return material

func add_screen(parent: Node, material: ShaderMaterial) -> CanvasItem:
	var rect := ColorRect.new()
	rect.size = SIZE
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.material = material
	parent.add_child(rect)
	return rect

func add_layer(parent: Node, painter: Callable, additive := false) -> void:
	var layer := Layer.new()
	layer.painter = painter
	layer.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if additive:
		layer.material = CanvasItemMaterial.new()
		layer.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
		layer.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	parent.add_child(layer)
	layers.append(layer)

func add_view(transparent: bool) -> SubViewport:
	var view := SubViewport.new()
	view.size = Vector2i(SIZE)
	view.size_2d_override = Vector2i(SIZE)
	view.size_2d_override_stretch = true
	view.transparent_bg = transparent
	view.disable_3d = true
	view.gui_disable_input = true
	add_child(view)
	views.append(view)
	return view

# Particles simulated on the graphics card. Depth is how fast they slide past as the camera moves.
func add_particles(amount: int, depth: float, strength: float) -> GPUParticles2D:
	var particles := GPUParticles2D.new()
	var process := ShaderMaterial.new()
	process.shader = preload("res://shaders/drift.gdshader")
	process.set_shader_parameter("depth", depth)
	process.set_shader_parameter("strength", strength)
	particles.process_material = process
	particles.material = shader_material("flake")
	particles.texture = preload("res://art/Flakes.png")
	particles.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	particles.amount = amount
	# All of them exist from the start, and the shader places them anew each frame.
	particles.explosiveness = 1.0
	particles.fixed_fps = 0
	particles.visibility_rect = Rect2(Vector2.ZERO, SIZE)
	add_child(particles)
	return particles

func next_quality(step := 1) -> void:
	set_quality(posmod(quality + step, FULL + 1))
	chosen = true
	var settings := ConfigFile.new()
	settings.set_value("graphics", "quality", quality)
	settings.save(SETTINGS)

func set_quality(level: int) -> void:
	quality = level
	say(QUALITY_NAMES[level])
	watch_again()

func say(text: String) -> void:
	toast_text = text
	toast = 2.0

# The first seconds of a stage or setting are not judged, because its shaders are still being prepared.
# A monitor that shows fewer than 50 pictures a second lowers the bar.
func watch_again() -> void:
	slow = 0.0
	settle = 3.0
	var rate := DisplayServer.screen_get_refresh_rate()
	longest_frame = 1.0 / (minf(40.0, rate * 0.8) if rate > 0.0 else 40.0)

# Steps down when the computer cannot hold 40 frames a second for a few seconds of play. That lasts until
# the game closes, and never changes what the player chose. A long hitch counts as a short one.
func watch_speed(delta: float) -> void:
	delta = minf(delta, 0.1)
	settle -= delta
	if chosen or settle > 0.0:
		return
	slow = maxf(0.0, slow + (delta if delta > longest_frame else -delta * 2.0))
	if slow > 4.0:
		set_quality(quality - 1)

# Stops all drawing while the opening story is on, which has the whole window to itself.
func rest() -> void:
	visible = false
	for view in views:
		view.render_target_update_mode = SubViewport.UPDATE_DISABLED
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_CANVAS_ITEMS

func show_frame(canvas: Object, next: PackedFloat32Array, delta: float, sharp := false) -> void:
	toast -= delta
	var info: PackedFloat32Array = canvas.scene_info()
	visible = info[0] >= 0.0 and quality > CLASSIC and info[3] == 1.0
	for view in views:
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if visible else SubViewport.UPDATE_DISABLED
	# Light draws a stage at its own 640 by 360 and then enlarges it, which is far less work.
	var sizing := Window.CONTENT_SCALE_MODE_VIEWPORT if visible and quality == LIGHT and not sharp else Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
	if get_window().content_scale_mode != sizing:
		get_window().content_scale_mode = sizing
	if not visible:
		return
	commands = next
	camera = info[1]
	var moving := info[7] > 0.0
	clock = info[2]
	world_start = int(info[3])
	actor_start = int(info[4])
	hud_start = int(info[5])
	drop = info[6]
	marks = canvas.marks()
	ledges = canvas.ledges()
	weak = canvas.weak_spots()
	if int(info[0]) != stage:
		enter(int(info[0]))
		watch_again()
	if info[13] != haunt:
		haunt = info[13]
		tint(LOOKS[stage])
	if moving:
		watch_speed(delta)

	# Full draws sprites at the window's own resolution, so their pixels stay sharp. Godot rounds the part
	# between its black bars down to whole pixels.
	var pixels := Vector2i(SIZE)
	if quality == FULL:
		var window := Vector2(get_window().size)
		pixels = Vector2i((SIZE * minf(window.x / SIZE.x, window.y / SIZE.y) + Vector2(0.01, 0.01)).floor())
	for view: SubViewport in [scenery_view, actor_view, mark_view]:
		if view.size != pixels:
			view.size = pixels
	shaft_sheet.visible = quality == FULL
	if quality < FULL:
		shaft_view.render_target_update_mode = SubViewport.UPDATE_DISABLED

	var look := LOOKS[stage]
	# The first command is the painted backdrop, which already carries the slow scroll.
	# When the camera rises the distance sinks a little, and less the further away it is.
	var rise := 1.0 - exp(-maxf(drop, 0.0) / 220.0)
	var sink := Vector3(14.0, 75.0, 150.0) * rise
	var sun := Vector2(commands[0] + look.sun.x * look.span, look.sun.y * SIZE.y + sink.x)
	for material: ShaderMaterial in [backdrop, scenery, actors, water, mist, shafts, finish]:
		material.set_shader_parameter("cam", camera)
		material.set_shader_parameter("clock", clock)
		material.set_shader_parameter("sun", sun)
		material.set_shader_parameter("full", quality == FULL)
		material.set_shader_parameter("water_line", look.water + drop if look.water > 0.0 else 0.0)
	backdrop.set_shader_parameter("far_x", commands[0])
	backdrop.set_shader_parameter("sink", sink)
	mist.set_shader_parameter("drop", drop)
	backdrop.set_shader_parameter("gloom", info[8])
	backdrop.set_shader_parameter("flash", info[11])
	backdrop.set_shader_parameter("flash_x", info[12])
	# The Oni King's great cut parts the picture along its line for a moment.
	finish.set_shader_parameter("cut_line", (info[9] + drop) / SIZE.y)
	finish.set_shader_parameter("cut_age", info[10])
	grass.position = Vector2(-camera, drop)
	grass.material.set_shader_parameter("clock", clock)
	for particles: GPUParticles2D in [far_drift, near_drift]:
		particles.process_material.set_shader_parameter("camera", Vector2(camera, -drop))
		particles.process_material.set_shader_parameter("clock", clock)
		particles.process_material.set_shader_parameter("water_line", look.water + drop)
	for layer in layers:
		layer.queue_redraw()

# Sets up the colours, particles and plants of a stage.
func enter(next: int) -> void:
	stage = next
	var look := LOOKS[stage]
	var art := sheets[look.sheet]
	var region: Rect2 = look.region
	backdrop.set_shader_parameter("far_art", preload("res://art/RoofsFar.png") if stage == ROOFS else art)
	backdrop.set_shader_parameter("far_from", Vector2.ZERO if stage == ROOFS else region.position / art.get_size())
	backdrop.set_shader_parameter("far_size", Vector2.ONE if stage == ROOFS else region.size / art.get_size())
	backdrop.set_shader_parameter("far_pixel", Vector2.ONE / (region.size if stage == ROOFS else art.get_size()))
	backdrop.set_shader_parameter("span", look.span)
	backdrop.set_shader_parameter("kind", stage)
	# The sky art shrunk to a few pixels tells the shaders how much light comes from each side.
	var sky := art.get_image().get_region(Rect2i(region))
	sky.decompress()
	sky.convert(Image.FORMAT_RGB8)
	sky.resize(64, 36, Image.INTERPOLATE_TRILINEAR)
	sky.resize(8, 5, Image.INTERPOLATE_LANCZOS)
	var total := Color(0, 0, 0)
	for y in 5:
		for x in 8:
			total += sky.get_pixel(x, y) / 40.0
	var environment := ImageTexture.create_from_image(sky)
	for material: ShaderMaterial in [backdrop, scenery, actors, water, mist, shafts, finish]:
		material.set_shader_parameter("environment", environment)
		material.set_shader_parameter("environment_mean", maxf(total.get_luminance(), 0.05))
		material.set_shader_parameter("shaft", look.shaft)
		material.set_shader_parameter("falls", look.falls)
	tint(look)
	dress(far_drift, look, 0.5 if look.spark == EMBER else 0.0)
	dress(near_drift, look, 0.7)
	# Few leaves pass in front of the fighters. Sparks and spray are small enough for more.
	near_drift.amount = 44 if look.spark > ASH else 20
	plant(look)

# Sets the colours of a stage, or of a graveyard at night.
func tint(look: Dictionary) -> void:
	for material: ShaderMaterial in [backdrop, scenery, actors, water, mist, shafts, finish]:
		for key: String in HAUNTED:
			var color: Color = look[key].lerp(HAUNTED[key], haunt)
			material.set_shader_parameter(key, Vector3(color.r, color.g, color.b))
		material.set_shader_parameter("haunt", haunt)
	var air := Color.WHITE.lerp(Color(0.35, 1.5, 0.55), haunt)
	far_drift.modulate = air
	near_drift.modulate = air

# Fills the air with the leaves and sparks of a stage. share is the part that are sparks.
func dress(particles: GPUParticles2D, look: Dictionary, share: float) -> void:
	var process: ShaderMaterial = particles.process_material
	process.set_shader_parameter("kind", look.mote)
	process.set_shader_parameter("other", look.spark)
	process.set_shader_parameter("share", share)
	process.set_shader_parameter("wind", look.wind)

# One draw call for all the grass of a stage. It grows in clumps that are tallest in the middle.
func plant(look: Dictionary) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 7 + stage
	var places: Array[Vector2] = []
	var kinds: Array[int] = []
	for i in range(0, ledges.size(), 4):
		var type := int(ledges[i + 3])
		if not PLANTED.has(type):
			continue
		# Spikes must always stand clear.
		var at := ledges[i] + (SPIKES_END + TUFT * 0.5 if SPIKED.has(type) else 6.0)
		var end := ledges[i] + ledges[i + 2] - 6.0
		at += random.randf_range(0.0, 24.0)
		while at < end:
			var wide := random.randf_range(12.0, 64.0)
			var x := at
			while x < minf(at + wide, end):
				var middle := 1.0 - absf((x - at) / wide * 2.0 - 1.0)
				var group := TALL_TUFTS if random.randf() < middle * 0.8 else LOW_TUFTS
				var kind := group[random.randi() % group.size()]
				if not is_weak(x, 7.0):
					places.append(Vector2(roundf(x), ledges[i + 1] + 1.0))
					kinds.append(kind)
				x += random.randf_range(4.0, 9.0)
			at += wide + random.randf_range(10.0, 44.0) / look.density
	var mesh := QuadMesh.new()
	mesh.size = Vector2(TUFT, TUFT)
	# The bottom edge sits on the ledge. The mesh's own y axis points up. The cuts let stems curve.
	mesh.center_offset = Vector3(0, TUFT * 0.5, 0)
	mesh.subdivide_depth = 7
	var many := MultiMesh.new()
	many.mesh = mesh
	many.use_colors = true
	many.use_custom_data = true
	many.instance_count = places.size()
	for i in places.size():
		many.set_instance_transform_2d(i, Transform2D(Vector2.RIGHT, Vector2.UP, places[i]))
		many.set_instance_color(i, Color(look.grass).darkened(random.randf() * 0.35))
		many.set_instance_custom_data(i, Color(kinds[i], places[i].x, random.randi() % 2, 0))
	grass.multimesh = many
	grass.material.set_shader_parameter("wind", look.wind)
	grass.material.set_shader_parameter("bloom", Vector3(look.bloom.r, look.bloom.g, look.bloom.b))

# Whether a thing that reaches this far to both sides of x touches a part of a roof that can fall in.
func is_weak(x: float, reach: float) -> bool:
	for i in range(0, weak.size(), 3):
		if x + reach > weak[i] and x - reach < weak[i] + weak[i + 1]:
			return true
	return false

static func tint_of(list: PackedFloat32Array, i: int) -> Color:
	return Color.hex((int(list[i + 10]) << 8) | clampi(roundi(list[i + 5] * 255.0), 0, 255))

static func paint_one(item: CanvasItem, art: Array[Texture2D], list: PackedFloat32Array, i: int, tint: Color) -> void:
	var size := Vector2(absf(list[i + 2]), list[i + 3])
	var flip := -1.0 if list[i + 2] < 0.0 else 1.0
	# Turn the sprite, then mirror it. draw_set_transform does this in Godot 4.5 but the other way round
	# from 4.6 on, so the steps are written out here.
	var turn := Transform2D(list[i + 4], Vector2.ZERO)
	turn.x.x *= flip
	turn.y.x *= flip
	turn.origin = Vector2(list[i], list[i + 1]) + size * 0.5
	item.draw_set_transform_matrix(turn)
	item.draw_texture_rect_region(art[int(list[i + 11])], Rect2(-size * 0.5, size),
		Rect2(list[i + 6], list[i + 7], list[i + 8], list[i + 9]), tint)

static func paint(item: CanvasItem, art: Array[Texture2D], list: PackedFloat32Array, from: int, to: int) -> void:
	for i in range(from * STRIDE, to * STRIDE, STRIDE):
		paint_one(item, art, list, i, tint_of(list, i))
	item.draw_set_transform(Vector2.ZERO)

func tile_at(i: int) -> Vector2:
	return Vector2(commands[i + 6], commands[i + 7]) if commands[i + 11] == 0.0 else Vector2(-1, -1)

func is_text(tile: Vector2) -> bool:
	return tile.x >= FONT.x and tile.x < FONT_END.x and tile.y >= 0.0 and tile.y < FONT_END.y

# The ninja's slash, or an enemy's.
func is_slash(i: int) -> bool:
	return tile_at(i) == ARC or (commands[i + 11] == HERO_SHEET and commands[i + 8] == TRAIL) or is_foe_slash(i)

func is_foe_slash(i: int) -> bool:
	return commands[i + 11] == FOE_SHEET and commands[i + 8] == FOE_TRAIL

func area(i: int) -> Rect2:
	return Rect2(commands[i], commands[i + 1], absf(commands[i + 2]), commands[i + 3])

func paint_scenery(item: CanvasItem) -> void:
	paint_sprites(item, world_start, actor_start)

func paint_actors(item: CanvasItem) -> void:
	paint_sprites(item, actor_start, hud_start)

func paint_sprites(item: CanvasItem, from: int, to: int) -> void:
	for i in range(from * STRIDE, to * STRIDE, STRIDE):
		var tile := tile_at(i)
		if tile != GLOW and not is_text(tile):
			paint_one(item, sheets, commands, i, tint_of(commands, i))

# What shines on the sprites, besides the sky. Half strength, because the shaders double it.
func paint_lights(item: CanvasItem) -> void:
	item.draw_rect(Rect2(Vector2.ZERO, SIZE), Color.BLACK)
	for i in range(world_start * STRIDE, hud_start * STRIDE, STRIDE):
		var tile := tile_at(i)
		if tile == GLOW:
			# The boss's wide aura hangs behind him. At full strength it would dye his armour.
			var aura := commands[i + 2] == AURA
			paint_light(item, area(i), 1.5 if aura else 2.4, tint_of(commands, i), 0.16 if aura else 0.85)
		elif is_slash(i):
			paint_light(item, area(i), 1.1, slash_light(i), 0.22)
		elif WALLS.has_point(tile) and (tile.y == WALLS.position.y and commands[i + 3] > 89.0 or tile.y == WALLS.position.y + WINDOW_ROW):
			var down := 41.0 - (tile.y - WALLS.position.y)
			var tint: Color = LOOKS[stage].window
			# A wall beside a hole can start partway through the art.
			var skip := fmod(tile.x - WALLS.position.x, WALLS_STEP + 2.0)
			for window in WINDOWS:
				var at := window - skip
				if at > -4.0 and at + 10.0 < commands[i + 2]:
					paint_light(item, Rect2(commands[i] + at - 24, commands[i + 1] + down, 48, 56), 2.4, tint, 0.6)

func paint_halos(item: CanvasItem) -> void:
	for i in range(world_start * STRIDE, hud_start * STRIDE, STRIDE):
		var tile := tile_at(i)
		if tile == GLOW:
			paint_light(item, area(i), 1.6, tint_of(commands, i), 0.75)
		elif is_slash(i):
			paint_light(item, area(i), 1.1, slash_light(i), 0.25)

# The slashes of the ninja and the guards carry their own colours. The Oni King tints his.
func slash_light(i: int) -> Color:
	var tint := tint_of(commands, i)
	if is_foe_slash(i):
		return Color(1.0, 0.53, 0.4, tint.a)
	return Color(0.3, 0.7, 1.0, tint.a) if int(commands[i + 10]) == 0xffffff else tint

func paint_light(item: CanvasItem, rect: Rect2, grow: float, tint: Color, power: float) -> void:
	var size := rect.size * grow
	# Squared, because adding a pale colour to a blue sky makes white. Amber then stays amber.
	tint = Color(tint.r * tint.r, tint.g * tint.g, tint.b * tint.b, tint.a * power)
	item.draw_texture_rect(halo, Rect2(rect.get_center() - size * 0.5, size), false, tint)

# Decals: old crests and paper charms on some walls, and the burns and cracks the fight leaves. The
# scenery shader keeps them on the walls.
func paint_marks(item: CanvasItem) -> void:
	item.draw_set_transform(Vector2(-camera, drop))
	for i in range(0, ledges.size(), 4):
		var wide := ledges[i + 2]
		if PLANTED.has(int(ledges[i + 3])) and wide >= 150.0 and ledges[i] + wide > camera and ledges[i] < camera + SIZE.x:
			paint_crest(item, Vector2(ledges[i], ledges[i + 1]), wide)
	for i in range(0, marks.size(), 5):
		var at := Vector2(marks[i], marks[i + 1]).round()
		var size := marks[i + 2]
		var age := marks[i + 3]
		var fade := clampf((14.0 - age) / 3.0, 0.0, 1.0)
		if fade <= 0.0 or absf(at.x - camera - 320.0) > 460.0:
			continue
		var burn := marks[i + 4] == 0.0
		var art := BURNS if burn else CRACKS
		var pick := 2 if (size > 50.0 if burn else int(at.x) % 2 == 1) else 0
		var spot := art[pick].size
		# Cracks run down from the edge that was hit.
		var place := Rect2(at - spot * Vector2(0.5, 0.5 if burn else 0.0), spot)
		item.draw_texture_rect_region(DECALS, place, art[pick], Color(1, 1, 1, fade))
		var heat := clampf(1.8 - age, 0.0, 1.0)
		if heat > 0.0:
			item.draw_texture_rect_region(DECALS, place, art[pick + 1], Color(1, 0.35 + heat * 0.65, heat, heat))
	item.draw_set_transform(Vector2.ZERO)

# Hangs a faded crest or a pair of paper charms on bare wall, midway between two windows. About half of
# the walls stay plain.
func paint_crest(item: CanvasItem, ledge: Vector2, wide: float) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = int(ledge.x) * 31 + stage
	var tiles := int(wide / WALLS_STEP)
	var at := ledge + Vector2((random.randi() % tiles + 0.5) * WALLS_STEP, 47.0 if stage == TEMPLE else 69.0)
	var kind := random.randi() % 6
	if is_weak(at.x, 14.0):
		return
	if kind < 2:
		item.draw_texture_rect_region(DECALS, Rect2(at - Vector2(12, 12), Vector2(24, 24)), CRESTS[kind], CREST)
	elif kind == 2:
		for k in 2:
			item.draw_texture_rect_region(DECALS, Rect2(at + Vector2(k * 12 - 11, k * 3 - 13), TALISMANS[k].size), TALISMANS[k])

func paint_hud(item: CanvasItem) -> void:
	# Words in the scene are drawn here too, so mist and bloom never blur them.
	for i in range(world_start * STRIDE, hud_start * STRIDE, STRIDE):
		if is_text(tile_at(i)):
			paint_one(item, sheets, commands, i, tint_of(commands, i))
	for i in range(hud_start * STRIDE, commands.size(), STRIDE):
		var rect := area(i)
		if int(commands[i + 10]) == NAVY and tile_at(i) == Vector2.ZERO and rect.size.x < 600.0 and rect.size.y > 15.0:
			item.draw_set_transform(Vector2.ZERO)
			# Menus are nearly solid, so nothing behind them gets in the way of their words.
			panel.bg_color.a = 0.95 if commands[i + 5] > 0.95 else 0.74
			item.draw_style_box(panel, rect)
		else:
			paint_one(item, sheets, commands, i, tint_of(commands, i))
	item.draw_set_transform(Vector2.ZERO)
	paint_toast(item)

# Shows a short message for a moment, such as the graphics setting after it changes.
func paint_toast(item: CanvasItem) -> void:
	if toast <= 0.0:
		return
	var text := toast_text
	var left := 320.0 - text.length() * 3.0
	item.draw_rect(Rect2(left - 8, 334, text.length() * 6 + 15, 17), Color(0.03, 0.05, 0.16, 0.85))
	for i in text.length():
		if text[i] != " ":
			item.draw_texture_rect_region(sheets[0], Rect2(left + i * 6 - 1, 338, 7, 9),
				Rect2(FONT.x + (text.unicode_at(i) - 32) * 7, 0, 7, 9), Color(1.0, 0.81, 0.3))
