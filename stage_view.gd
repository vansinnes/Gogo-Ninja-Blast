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

# One look for each stage. sun is the main light's place in the art, as a fraction of it, and span is
# how wide that art is on screen. water is the height of the water line, or 0 for none.
const LOOKS: Array[Dictionary] = [
	{
		"region": Rect2(3, 3, 830, 464), "sheet": 2, "span": 700.0, "sun": Vector2(0.731, 0.231),
		"glow": Color(0.25, 0.75, 1.0), "haze": Color(0.17, 0.29, 0.6), "ambient": Color(0.95, 0.96, 1.02),
		"shaft": 0.5, "water": 0.0, "falls": 0.0, "window": Color(1.0, 0.56, 0.2),
		"lift": Color(0.0, 0.004, 0.02), "gain": Color(1.0, 1.0, 1.04),
		"grass": Color(0.16, 0.34, 0.36), "density": 0.35,
		"mote": Color(1.0, 0.66, 0.9), "spark": Color(1.0, 0.8, 0.45), "wind": Vector2(-26, 16),
	}, {
		"region": Rect2(0, 0, 791, 405), "sheet": 3, "span": 700.0, "sun": Vector2(0.851, 0.183),
		"glow": Color(0.35, 0.8, 1.0), "haze": Color(0.13, 0.24, 0.52), "ambient": Color(0.96, 0.97, 1.02),
		"shaft": 0.5, "water": 326.0, "falls": 0.0, "window": Color(1.0, 0.56, 0.2),
		"lift": Color(0.0, 0.004, 0.02), "gain": Color(1.02, 1.0, 1.02),
		"grass": Color(0.2, 0.5, 0.36), "density": 0.9,
		"mote": Color(1.0, 0.25, 0.3), "spark": Color(1.0, 0.85, 0.4), "wind": Vector2(-20, 14),
	}, {
		"region": Rect2(839, 3, 830, 464), "sheet": 2, "span": 700.0, "sun": Vector2(0.33, -0.1),
		"glow": Color(0.7, 1.0, 0.72), "haze": Color(0.2, 0.52, 0.46), "ambient": Color(0.95, 1.0, 0.96),
		"shaft": 0.55, "water": 338.0, "falls": 1.0, "window": Color(0.45, 1.0, 0.6),
		"lift": Color(0.0, 0.012, 0.01), "gain": Color(1.0, 1.02, 0.98),
		"grass": Color(0.3, 0.68, 0.34), "density": 1.0,
		"mote": Color(0.55, 0.9, 0.5), "spark": Color(0.5, 1.0, 0.95), "wind": Vector2(-12, 12),
	}, {
		"region": Rect2(3, 474, 830, 464), "sheet": 2, "span": 700.0, "sun": Vector2(0.353, 0.625),
		"glow": Color(1.0, 0.6, 0.22), "haze": Color(0.5, 0.2, 0.2), "ambient": Color(1.03, 0.97, 0.92),
		"shaft": 0.42, "water": 0.0, "falls": 0.0, "window": Color(1.0, 0.56, 0.2),
		"lift": Color(0.016, 0.0, 0.008), "gain": Color(1.03, 0.99, 0.94),
		"grass": Color(0.62, 0.24, 0.16), "density": 0.6,
		"mote": Color(1.0, 0.3, 0.16), "spark": Color(1.0, 0.62, 0.22), "wind": Vector2(-34, -8),
	}, {
		"region": Rect2(839, 474, 830, 464), "sheet": 2, "span": 640.0, "sun": Vector2(0.51, 0.285),
		"glow": Color(1.0, 0.3, 0.62), "haze": Color(0.36, 0.2, 0.55), "ambient": Color(0.99, 0.95, 1.01),
		"shaft": 0.45, "water": 0.0, "falls": 0.0, "window": Color(1.0, 0.56, 0.2),
		"lift": Color(0.01, 0.0, 0.02), "gain": Color(1.02, 0.98, 1.02),
		"grass": Color(0.42, 0.26, 0.56), "density": 0.45,
		"mote": Color(0.85, 0.5, 1.0), "spark": Color(1.0, 0.45, 0.75), "wind": Vector2(-16, -12),
	},
]

class Layer extends Node2D:
	var painter: Callable
	func _draw() -> void:
		painter.call(self)

var quality := FULL
var sheets: Array[Texture2D]
var commands := PackedFloat32Array()
var marks := PackedFloat32Array()
var ledges := PackedFloat32Array()
var world_start := 0
var actor_start := 0
var hud_start := 0
var stage := -1
var camera := 0.0
var drop := 0.0
var clock := 0.0
var chosen := false
var slow := 0.0
var settle := 0.0
var longest_frame := 0.0
var toast := 0.0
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
var leaves: GPUParticles2D
var embers: GPUParticles2D
var bokeh: GPUParticles2D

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
	grass.texture = tuft()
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
	leaves = add_particles(70, 3.0, 10.0)
	add_layer(self, paint_halos, true)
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
	embers = add_particles(46, 2.0, 7.0)
	embers.material = CanvasItemMaterial.new()
	embers.material.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	bokeh = add_particles(7, 46.0, 14.0)
	bokeh.material = embers.material
	bokeh.texture = radial([0.0, 0.7, 0.86, 1.0], [0.55, 0.7, 0.9, 0.0])
	bokeh.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	finish = shader_material("finish")
	add_screen(self, finish)
	add_layer(self, paint_hud)

	for material: ShaderMaterial in [scenery, shafts]:
		material.set_shader_parameter("actors", actor_view.get_texture())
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

# A tuft of grass in grey, which each stage tints.
func tuft() -> ImageTexture:
	var rows: Array[String] = [
		"....2.......", ".2..2...3...", ".2..22..3..1", "..2.12.33.1.", "1.22122321.1",
		".1212132211.", "..122122111.", "..111211111.",
	]
	var image := Image.create(12, 8, false, Image.FORMAT_RGBA8)
	for y in rows.size():
		for x in 12:
			var shade := rows[y][x]
			if shade != ".":
				image.set_pixel(x, y, Color(1, 1, 1).darkened([0.0, 0.62, 0.36, 0.05][int(shade)]))
	return ImageTexture.create_from_image(image)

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

# Particles simulated on the graphics card. They drift around the camera, wrapped in a wide box.
func add_particles(amount: int, size: float, life: float) -> GPUParticles2D:
	var particles := GPUParticles2D.new()
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(520, 230, 0)
	process.gravity = Vector3.ZERO
	process.spread = 25.0
	process.angle_min = -180.0
	process.angle_max = 180.0
	process.angular_velocity_min = -90.0
	process.angular_velocity_max = 90.0
	process.scale_min = 0.5
	process.scale_max = 1.3
	process.turbulence_enabled = true
	process.turbulence_noise_strength = 1.2
	process.turbulence_noise_scale = 3.0
	process.turbulence_influence_min = 0.02
	process.turbulence_influence_max = 0.07
	var fade := CurveTexture.new()
	fade.curve = Curve.new()
	for point: Vector2 in [Vector2(0, 0), Vector2(0.15, 1), Vector2(0.8, 1), Vector2(1, 0)]:
		fade.curve.add_point(point)
	process.alpha_curve = fade
	particles.process_material = process
	var dot := Image.create(1, 1, false, Image.FORMAT_RGBA8)
	dot.fill(Color.WHITE)
	dot.resize(int(size), int(size))
	particles.texture = ImageTexture.create_from_image(dot)
	if size > 20.0:
		process.scale_min = size / 128.0 * 0.5
		process.scale_max = size / 128.0
	particles.amount = amount
	particles.lifetime = life
	particles.preprocess = life
	particles.local_coords = true
	particles.visibility_rect = Rect2(-2000, -2000, 4000, 4000)
	add_child(particles)
	return particles

func next_quality() -> void:
	set_quality(CLASSIC if quality == FULL else quality + 1)
	chosen = true
	var settings := ConfigFile.new()
	settings.set_value("graphics", "quality", quality)
	settings.save(SETTINGS)

func set_quality(level: int) -> void:
	quality = level
	toast = 2.0
	watch_again()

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

func show_frame(canvas: Object, next: PackedFloat32Array, delta: float) -> void:
	toast -= delta
	var info: PackedFloat32Array = canvas.scene_info()
	visible = info[0] >= 0.0 and quality > CLASSIC and info[3] == 1.0
	for view in views:
		view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if visible else SubViewport.UPDATE_DISABLED
	# Light draws a stage at its own 640 by 360 and then enlarges it, which is far less work.
	var sizing := Window.CONTENT_SCALE_MODE_VIEWPORT if visible and quality == LIGHT else Window.CONTENT_SCALE_MODE_CANVAS_ITEMS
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
	if int(info[0]) != stage:
		enter(int(info[0]))
		watch_again()
	if moving:
		watch_speed(delta)

	# Full draws sprites at the window's own resolution, so their pixels stay sharp. Godot rounds the part
	# between its black bars down to whole pixels.
	var pixels := Vector2i(SIZE)
	if quality == FULL:
		var window := Vector2(get_window().size)
		pixels = Vector2i((SIZE * minf(window.x / SIZE.x, window.y / SIZE.y) + Vector2(0.01, 0.01)).floor())
	for view: SubViewport in [scenery_view, actor_view]:
		if view.size != pixels:
			view.size = pixels
	shaft_sheet.visible = quality == FULL
	bokeh.visible = quality == FULL
	if quality < FULL:
		shaft_view.render_target_update_mode = SubViewport.UPDATE_DISABLED

	var look := LOOKS[stage]
	# The first command is the painted backdrop, which already carries the slow scroll.
	var sun := Vector2(commands[0] + look.sun.x * look.span, look.sun.y * SIZE.y)
	for material: ShaderMaterial in [backdrop, scenery, actors, water, mist, shafts, finish]:
		material.set_shader_parameter("cam", camera)
		material.set_shader_parameter("clock", clock)
		material.set_shader_parameter("sun", sun)
		material.set_shader_parameter("full", quality == FULL)
		material.set_shader_parameter("water_line", look.water + drop if look.water > 0.0 else 0.0)
	backdrop.set_shader_parameter("far_x", commands[0])
	grass.position = Vector2(-camera, drop)
	grass.material.set_shader_parameter("clock", clock)
	# Each kind of particle has its own depth, so it slides past at its own speed.
	for pair: Array in [[leaves, 0.5], [embers, 0.85], [bokeh, 1.5]]:
		var particles: GPUParticles2D = pair[0]
		var slide: float = camera * pair[1]
		particles.position = Vector2(320.0 - slide, 180.0)
		particles.process_material.emission_shape_offset = Vector3(slide, 0, 0)
		particles.speed_scale = 1.0 if moving else 0.0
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
		for key: String in ["glow", "haze", "ambient", "lift", "gain"]:
			var color: Color = look[key]
			material.set_shader_parameter(key, Vector3(color.r, color.g, color.b))
		material.set_shader_parameter("shaft", look.shaft)
		material.set_shader_parameter("falls", look.falls)
	dress(leaves, look.mote, look.wind, 1.0)
	dress(embers, look.spark, look.wind * 0.6, 0.85)
	dress(bokeh, look.spark.lerp(look.glow, 0.5), look.wind * 0.5, 0.16)
	plant(look)

func dress(particles: GPUParticles2D, color: Color, wind: Vector2, alpha: float) -> void:
	var process: ParticleProcessMaterial = particles.process_material
	process.color = Color(color, alpha)
	process.direction = Vector3(wind.x, wind.y, 0).normalized()
	process.initial_velocity_min = wind.length() * 0.6
	process.initial_velocity_max = wind.length() * 1.5
	particles.restart()

# One draw call for all the grass of a stage.
func plant(look: Dictionary) -> void:
	var random := RandomNumberGenerator.new()
	random.seed = 7 + stage
	var spots: Array[Vector3] = []
	for i in range(0, ledges.size(), 4):
		if not PLANTED.has(int(ledges[i + 3])):
			continue
		var at := ledges[i] + 4.0
		while at < ledges[i] + ledges[i + 2] - 8.0:
			if random.randf() < look.density:
				spots.append(Vector3(at, ledges[i + 1] + 1.0, random.randf_range(0.6, 1.15)))
			at += random.randf_range(5.0, 17.0)
	var mesh := QuadMesh.new()
	mesh.size = Vector2(12, 8)
	# The bottom edge sits on the ledge. The mesh's own y axis points up.
	mesh.center_offset = Vector3(0, 4, 0)
	var many := MultiMesh.new()
	many.mesh = mesh
	many.use_colors = true
	many.instance_count = spots.size()
	for i in spots.size():
		var size := spots[i].z
		var flip := -1.0 if random.randf() < 0.5 else 1.0
		many.set_instance_transform_2d(i, Transform2D(Vector2(size * flip, 0), Vector2(0, -size), Vector2(spots[i].x, spots[i].y)))
		many.set_instance_color(i, Color(look.grass).lightened(random.randf() * 0.22))
	grass.multimesh = many

static func tint_of(list: PackedFloat32Array, i: int) -> Color:
	return Color.hex((int(list[i + 10]) << 8) | clampi(roundi(list[i + 5] * 255.0), 0, 255))

static func paint_one(item: CanvasItem, art: Array[Texture2D], list: PackedFloat32Array, i: int, tint: Color) -> void:
	var size := Vector2(absf(list[i + 2]), list[i + 3])
	var flip := -1.0 if list[i + 2] < 0.0 else 1.0
	item.draw_set_transform(Vector2(list[i], list[i + 1]) + size * 0.5, list[i + 4], Vector2(flip, 1.0))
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
		elif tile == ARC:
			paint_light(item, area(i), 1.1, slash_light(i), 0.22)
		elif WALLS.has_point(tile) and tile.y == WALLS.position.y and commands[i + 3] > 89.0:
			var tint: Color = LOOKS[stage].window
			for at in WINDOWS:
				if at + 10.0 < commands[i + 2]:
					paint_light(item, Rect2(commands[i] + at - 24, commands[i + 1] + 41, 48, 56), 2.4, tint, 0.6)

func paint_halos(item: CanvasItem) -> void:
	for i in range(world_start * STRIDE, hud_start * STRIDE, STRIDE):
		var tile := tile_at(i)
		if tile == GLOW:
			paint_light(item, area(i), 1.6, tint_of(commands, i), 0.75)
		elif tile == ARC:
			paint_light(item, area(i), 1.1, slash_light(i), 0.25)

# The ninja's slash is white in the art's own blue. Enemies tint theirs.
func slash_light(i: int) -> Color:
	var tint := tint_of(commands, i)
	return Color(0.3, 0.7, 1.0, tint.a) if int(commands[i + 10]) == 0xffffff else tint

func paint_light(item: CanvasItem, rect: Rect2, grow: float, tint: Color, power: float) -> void:
	var size := rect.size * grow
	# Squared, because adding a pale colour to a blue sky makes white. Amber then stays amber.
	tint = Color(tint.r * tint.r, tint.g * tint.g, tint.b * tint.b, tint.a * power)
	item.draw_texture_rect(halo, Rect2(rect.get_center() - size * 0.5, size), false, tint)

# Decals: painted crests on some walls, and the burns and cracks the fight leaves. The scenery shader
# keeps them on the walls.
func paint_marks(item: CanvasItem) -> void:
	item.draw_set_transform(Vector2(-camera, drop))
	for i in range(0, ledges.size(), 4):
		var x := ledges[i]
		var wide := ledges[i + 2]
		if int(ledges[i + 3]) in [3, 5, 6] or wide < 150.0 or x + wide < camera or x > camera + SIZE.x:
			continue
		if int(x) % 3 == 0:
			paint_crest(item, Vector2(x + wide * 0.5, ledges[i + 1] + 54.0), int(x))
	for i in range(0, marks.size(), 5):
		var at := Vector2(marks[i], marks[i + 1])
		var size := marks[i + 2]
		var age := marks[i + 3]
		var fade := clampf(1.0 - age / 14.0, 0.0, 1.0)
		if fade <= 0.0 or absf(at.x - camera - 320.0) > 460.0:
			continue
		var turn := RandomNumberGenerator.new()
		turn.seed = int(at.x * 7.0 + at.y)
		if marks[i + 4] == 0.0:
			for k in 9:
				var spot := at + Vector2.from_angle(turn.randf() * TAU) * size * turn.randf_range(0.0, 0.55)
				var wide_spot := size * turn.randf_range(0.5, 1.1)
				item.draw_texture_rect(halo, Rect2(spot - Vector2.ONE * wide_spot * 0.5, Vector2.ONE * wide_spot), false,
					Color(0.03, 0.02, 0.03, 0.75 * fade))
			item.draw_texture_rect(halo, Rect2(at - Vector2.ONE * size * 0.5, Vector2.ONE * size), false,
				Color(1.0, 0.35, 0.08, maxf(0.0, 0.9 - age * 0.6)))
		else:
			for k in 11:
				var point := at + Vector2(turn.randf_range(-size, size), 0)
				for step in 4:
					var end := point + Vector2(turn.randf_range(-9, 9), turn.randf_range(5, 13))
					item.draw_line(point, end, Color(0.02, 0.01, 0.04, 0.9 * fade), 2.0 - step * 0.4)
					point = end
	item.draw_set_transform(Vector2.ZERO)

# A brushed ring, thinner and drier towards its end.
func paint_crest(item: CanvasItem, at: Vector2, start: int) -> void:
	for k in 30:
		var t := k / 30.0
		var from := Vector2.from_angle(start + t * 5.6) * (17.0 - t * 1.5)
		var to := Vector2.from_angle(start + (t + 0.04) * 5.6) * (17.0 - t * 1.5)
		item.draw_line(at + from, at + to, Color(0.72, 0.1, 0.13, 0.8 - t * 0.5), 5.0 - t * 3.2)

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

# Names the graphics setting for a moment after it changes.
func paint_toast(item: CanvasItem) -> void:
	if toast <= 0.0:
		return
	var text := QUALITY_NAMES[quality]
	var left := 320.0 - text.length() * 3.0
	item.draw_rect(Rect2(left - 8, 334, text.length() * 6 + 15, 17), Color(0.03, 0.05, 0.16, 0.85))
	for i in text.length():
		if text[i] != " ":
			item.draw_texture_rect_region(sheets[0], Rect2(left + i * 6 - 1, 338, 7, 9),
				Rect2(FONT.x + (text.unicode_at(i) - 32) * 7, 0, 7, 9), Color(1.0, 0.81, 0.3))
