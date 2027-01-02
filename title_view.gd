class_name TitleView
extends Node2D

# Draws the title screen with its menu, the controls screen, and the cut that opens the first stage.
# The rules of the menu are in native/Run.h. Everything here is drawn at the window's own resolution.
enum { PLAY, SCORES, CONTROLS, GRAPHICS, QUIT, ROWS }
const SIZE := Vector2(640, 360)
# The title picture is measured in pixels of tools/title/Title.png. The layers made from it are twice as large.
const ART := 640.0 / 1672.0
# The layers are a little larger than the screen, so their edges stay out of sight when they move.
const OVERSCAN := 1.035
# Where the rows are. These match titleX, titleY, titleW and titlePitch in native/Run.h.
const ROW := Rect2(34, 212, 226, 24)
# The two corner buttons, as in Run::menu.
const SOUND_BUTTON := Rect2(564, 10, 29, 25)
const SCREEN_BUTTON := Rect2(599, 10, 29, 25)
const HEAVY := preload("res://fonts/ChakraPetch-BoldItalic.ttf")
const PLAIN := preload("res://fonts/ChakraPetch-SemiBold.ttf")
const NAVY := Color(0.012, 0.024, 0.11)
const IVORY := Color(1.0, 0.995, 0.96)
const PALE := Color(0.66, 0.78, 0.98)
const CYAN := Color(0.42, 0.95, 1.0)
const SCARLET := Color(0.96, 0.1, 0.22)
const AMBER := Color(1.0, 0.8, 0.28)
# Each cloud: its place in art/TitleClouds.png, where it starts in the title picture, its speed and how near it is.
const CLOUDS: Array[Array] = [
	[Rect2(0, 0, 730, 116), Vector2(735, 28), 5.0, 0.35],
	[Rect2(0, 120, 820, 144), Vector2(560, 160), 8.0, 0.5],
	[Rect2(0, 268, 674, 108), Vector2(660, 322), 6.5, 0.45],
	[Rect2(0, 380, 572, 92), Vector2(1250, 66), 4.0, 0.3],
	[Rect2(0, 476, 312, 68), Vector2(1476, 38), 3.0, 0.25],
]
# Each word of the logo: picture, middle on the screen, and when it lands.
const WORDS: Array[Array] = [
	[preload("res://art/LogoGogo.png"), Vector2(135, 43), 0.35],
	[preload("res://art/LogoNinja.png"), Vector2(162, 101), 0.5],
	[preload("res://art/LogoBlast.png"), Vector2(172, 166), 0.65],
]
const WORD_SCALE := 0.215
const LANDED := 0.9
const CUT_TIME := 0.62
# The cut runs from the top right to the bottom left.
const CUT_FROM := Vector2(470, -10)
const CUT_TO := Vector2(170, 370)
# What each kind of controller prints on its buttons, by the order in main.gd. Without one, Xbox names show.
const PAD_NAMES: Array[Array] = [
	["A", "LB", "X", "RT", "B", "LT", "MENU", "Y"],
	["A", "LB", "X", "RT", "B", "LT", "MENU", "Y"],
	["CROSS", "L1", "SQUARE", "R2", "CIRCLE", "L2", "OPTIONS", "TRIANGLE"],
	["B", "L", "Y", "ZR", "A", "ZL", "+", "X"],
]
const TIPS: Array[String] = [
	"One hit is fatal. Lanterns mark checkpoints.", "Crouch under throwing stars and rockets.",
	"Cut stars. A cut rocket explodes wide.", "Crows come from both sides. Watch the edges.",
	"Be in the air when the Oni King lands.", "Jump over his waist-high cut, or crouch.",
	"Kills fill the ultimate. Nothing hurts you in it.", "You can walk in the tornado, but not jump.",
	"Push into a wall to grab it, then jump off.", "Go from wall to wall. Stay clear of thorns.",
]

var showing := false
var reading := false
# Whether the high scores are open in front of it.
var covered := false
var choice := 0
var muted := false
var pad := 0
var graphics := ""
var clock := 0.0
var age := 0.0
var page := 0.0
var bar := 0.0
var lit: Array[float] = [1.0, 0.0, 0.0, 0.0, 0.0]
var lean := Vector2.ZERO
var mouse := Vector2(-99, -99)
var commands := PackedFloat32Array()
var sheets: Array[Texture2D]
var toast: Callable

var picture: Node2D
var sky: ColorRect
var moon: Sprite2D
var city: Sprite2D
var ninja: Sprite2D
var clouds: Array[Sprite2D] = []
var words: Array[Sprite2D] = []
var leaves: GPUParticles2D
var near_leaves: GPUParticles2D
var menu: StageView.Layer
var over: StageView.Layer
var shade: GradientTexture2D
# The last picture of the title, cut in two, while the first stage begins behind it.
var halves: ImageTexture
var cut := 0.0
var story_button := Rect2()

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	picture = Node2D.new()
	add_child(picture)
	sky = ColorRect.new()
	sky.size = SIZE
	sky.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sky.material = shader_material("title_sky")
	picture.add_child(sky)
	moon = add_art(preload("res://art/TitleMoon.png"))
	for cloud in CLOUDS:
		var sprite := add_art(preload("res://art/TitleClouds.png"))
		sprite.region_enabled = true
		sprite.region_rect = cloud[0]
		clouds.append(sprite)
	city = add_art(preload("res://art/TitleCity.png"), "title_city")
	city.material.set_shader_parameter("soft", city.texture)
	leaves = make_leaves(16, 0.03, 0.1)
	ninja = add_art(preload("res://art/TitleNinja.png"), "title_ninja")
	near_leaves = make_leaves(4, 0.06, 0.085)
	shade = GradientTexture2D.new()
	shade.gradient = Gradient.new()
	shade.gradient.colors = PackedColorArray([Color(NAVY, 0.86), Color(NAVY, 0.6), Color(NAVY, 0.0)])
	shade.gradient.offsets = PackedFloat32Array([0.0, 0.5, 1.0])
	menu = add_layer(paint_menu)
	for word in WORDS:
		var sprite := Sprite2D.new()
		sprite.texture = word[0]
		sprite.material = shader_material("title_logo")
		add_child(sprite)
		words.append(sprite)
	over = add_layer(paint_over)

func shader_material(shader: String) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = load("res://shaders/%s.gdshader" % shader)
	return material

func add_art(texture: Texture2D, shader := "") -> Sprite2D:
	var sprite := Sprite2D.new()
	sprite.texture = texture
	sprite.centered = false
	if shader != "":
		sprite.material = shader_material(shader)
	picture.add_child(sprite)
	return sprite

func add_layer(painter: Callable) -> StageView.Layer:
	var layer := StageView.Layer.new()
	layer.painter = painter
	add_child(layer)
	return layer

# Maple leaves that tumble past on the wind, most of them behind the ninja.
func make_leaves(amount: int, small: float, large: float) -> GPUParticles2D:
	var rules := ParticleProcessMaterial.new()
	rules.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	rules.emission_box_extents = Vector3(330, 130, 0)
	rules.direction = Vector3(-1, 0.42, 0)
	rules.spread = 9.0
	rules.initial_velocity_min = 42.0
	rules.initial_velocity_max = 92.0
	rules.gravity = Vector3(-3, 5, 0)
	rules.angle_min = 0.0
	rules.angle_max = 360.0
	rules.angular_velocity_min = -110.0
	rules.angular_velocity_max = 110.0
	rules.scale_min = small
	rules.scale_max = large
	rules.particle_flag_disable_z = true
	rules.turbulence_enabled = true
	rules.turbulence_noise_strength = 1.2
	rules.turbulence_noise_scale = 3.0
	rules.turbulence_influence_min = 0.03
	rules.turbulence_influence_max = 0.08
	var particles := GPUParticles2D.new()
	particles.process_material = rules
	particles.texture = preload("res://art/TitleLeaf.png")
	particles.amount = amount
	particles.lifetime = 9.0
	particles.preprocess = 9.0
	particles.position = Vector2(620, 30)
	particles.visibility_rect = Rect2(-700, -100, 800, 500)
	picture.add_child(particles)
	return particles

# info is BlastCanvas.menu_info(). running is whether a stage has just begun or goes on.
func show_frame(info: PackedFloat32Array, next: PackedFloat32Array, pointer: Vector2, running: bool, delta: float) -> void:
	var was_showing := showing
	showing = info[0] > 0.0
	reading = info[1] > 0.0
	choice = int(info[2])
	muted = info[3] > 0.0
	commands = next
	mouse = pointer
	# The first frames can be slow while the shaders are prepared. The opening waits for them.
	delta = minf(delta, 0.05)
	if showing and not was_showing:
		age = 0.0
		cut = 0.0
		bar = float(choice)
		leaves.restart()
		near_leaves.restart()
	elif was_showing and not showing and running:
		slice()
	if cut > 0.0:
		cut -= delta
		if cut <= 0.0:
			halves = null
	page = move_toward(page, 1.0 if reading else 0.0, delta * 7.0) if showing or reading else 0.0
	visible = showing or reading or cut > 0.0
	picture.visible = showing
	menu.visible = showing and not covered
	for word in words:
		word.visible = showing and not covered
	if not visible:
		return
	clock += delta
	if showing:
		age += delta
		move_picture(delta)
	menu.queue_redraw()
	over.queue_redraw()

# Keeps the picture that is on screen, and cuts it apart over what comes next.
func slice() -> void:
	halves = ImageTexture.create_from_image(get_viewport().get_texture().get_image())
	cut = CUT_TIME

static func ease_out(t: float) -> float:
	return 1.0 - pow(1.0 - clampf(t, 0.0, 1.0), 4.0)

func move_picture(delta: float) -> void:
	var toward := Vector2.ZERO
	if pad == 0 and Rect2(Vector2.ZERO, SIZE).has_point(mouse):
		toward = (mouse / SIZE - Vector2(0.5, 0.5)) * 2.0
	toward += Vector2(sin(clock * 0.31), sin(clock * 0.23 + 1.0)) * 0.35
	lean = lean.lerp(toward, 1.0 - exp(-delta * 3.0))
	var coming := 1.0 - ease_out(age / 1.5)
	# The controls take the place of the logo and the menu.
	menu.modulate.a = 1.0 - page
	sky.material.set_shader_parameter("clock", clock)
	city.material.set_shader_parameter("clock", clock)
	ninja.material.set_shader_parameter("clock", clock)
	place(moon, Vector2(1194 - 276, 0), 0.25, Vector2(0, 46) * coming)
	sky.material.set_shader_parameter("moon_shift", (moon.position - Vector2(918, 0) * ART) / ART)
	for i in clouds.size():
		var cloud := CLOUDS[i]
		var wide: float = cloud[0].size.x * 0.5
		# They cross the whole sky and come back on the other side.
		var x := fposmod(cloud[1].x + clock * cloud[2] + wide, 1740.0 + wide) - wide
		place(clouds[i], Vector2(x, cloud[1].y), cloud[3], Vector2(-60, 0) * coming)
	place(city, Vector2(0, 570), 0.6, Vector2(0, 26) * coming)
	place(ninja, Vector2(632, 40), 1.5, Vector2(14, 12) * coming)
	for i in words.size():
		var t: float = (age - WORDS[i][2]) / 0.22
		var word := words[i]
		word.visible = t > 0.0 and not covered
		word.modulate.a = clampf(t * 2.0, 0.0, 1.0) * (1.0 - page)
		word.scale = Vector2.ONE * WORD_SCALE * (1.0 + 0.9 * pow(1.0 - clampf(t, 0.0, 1.0), 2.0))
		# Each word that lands shakes those before it a little.
		var shake := exp(-maxf(age - LANDED, 0.0) * 14.0) * sin(age * 90.0) * 1.5 if age > LANDED - 0.05 else 0.0
		word.position = WORDS[i][1] - lean * 0.9 + Vector2(shake, 0)
		word.material.set_shader_parameter("flash", clampf(1.0 - (t - 1.0) * 0.9, 0.0, 1.0))
		word.material.set_shader_parameter("clock", maxf(age - 2.2 - i * 0.07, 0.0))

# Puts a layer where it is in the title picture. Near layers lean further from the pointer than far ones.
func place(sprite: Sprite2D, at: Vector2, near: float, offset: Vector2) -> void:
	sprite.scale = Vector2.ONE * ART * 0.5 * OVERSCAN
	sprite.position = (at * ART - SIZE * 0.5) * OVERSCAN + SIZE * 0.5 - lean * near * 2.4 + offset

# --- Drawing ---

func edge_width() -> float:
	return 1.3 / maxf(get_viewport().get_screen_transform().get_scale().x, 1.0)

# A filled shape with smooth edges.
func shape(item: CanvasItem, points: PackedVector2Array, color: Color) -> void:
	item.draw_colored_polygon(points, color)
	points.append(points[0])
	item.draw_polyline(points, color, edge_width(), true)

func slab(item: CanvasItem, rect: Rect2, color: Color, slant := 0.24) -> void:
	var push := rect.size.y * slant
	shape(item, PackedVector2Array([rect.position + Vector2(push, 0), Vector2(rect.end.x + push, rect.position.y),
		rect.end, Vector2(rect.position.x, rect.end.y)]), color)

func words_at(item: CanvasItem, font: Font, text: String, at: Vector2, size: float, color: Color, align := 0.0) -> float:
	# Drawn large and shrunk, because font sizes are whole numbers.
	var wide := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 32).x * size / 32.0
	item.draw_set_transform(at - Vector2(wide * align, 0), 0.0, Vector2.ONE * size / 32.0)
	item.draw_string(font, Vector2.ZERO, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 32, color)
	item.draw_set_transform(Vector2.ZERO)
	return wide

# A name of a key or button in a small frame. Returns where the next one goes.
func keycap(item: CanvasItem, text: String, at: Vector2, color: Color) -> float:
	var wide := maxf(font_width(PLAIN, text, 7.5) + 8.0, 13.0)
	var box := StyleBoxFlat.new()
	box.bg_color = Color(color, 0.13 * color.a)
	box.border_color = Color(color, 0.75 * color.a)
	box.set_border_width_all(1)
	box.border_width_bottom = 2
	box.set_corner_radius_all(3)
	box.anti_aliasing_size = 0.5
	item.draw_style_box(box, Rect2(at - Vector2(0, 9.5), Vector2(wide, 13)))
	words_at(item, PLAIN, text, at + Vector2(wide * 0.5, -0.8), 7.5, color, 0.5)
	return at.x + wide + 3.0

func font_width(font: Font, text: String, size: float) -> float:
	return font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 32).x * size / 32.0

func arrow(item: CanvasItem, at: Vector2, way: float, color: Color) -> void:
	shape(item, PackedVector2Array([at + Vector2(way * 3.2, 0), at + Vector2(-way * 2.0, -4), at + Vector2(-way * 2.0, 4)]), color)

func paint_menu(item: CanvasItem) -> void:
	var delta := get_process_delta_time()
	item.draw_texture_rect(shade, Rect2(0, 0, 350, 360), false, Color(1, 1, 1, ease_out(age / 0.8)))
	var labels: Array[String] = ["START GAME", "HIGH SCORES", "CONTROLS", "GRAPHICS", "QUIT"]
	bar = lerpf(bar, float(choice), 1.0 - exp(-delta * 22.0))
	var opening := ease_out((age - LANDED) / 0.35)
	if opening > 0.0:
		paint_blade(item, ROW.position.y + bar * ROW.size.y, opening)
	for i in ROWS:
		lit[i] = move_toward(lit[i], 1.0 if i == choice else 0.0, delta * 9.0)
		var t := ease_out((age - LANDED - i * 0.07) / 0.4)
		if t <= 0.0:
			continue
		var glow := lit[i]
		var at := Vector2(ROW.position.x + 18 + glow * 7 - (1.0 - t) * 50, ROW.position.y + i * ROW.size.y + 17.6)
		var size := 15.5 + glow * 1.5
		words_at(item, HEAVY, labels[i], at + Vector2(0.8, 1.2), size, Color(NAVY, 0.7 * t))
		words_at(item, HEAVY, labels[i], at, size, Color(PALE.lerp(IVORY, glow), t))
		if i == GRAPHICS:
			var right := ROW.end.x - 20 - (1.0 - t) * 50
			var color := Color(CYAN.lerp(IVORY, glow), t)
			words_at(item, HEAVY, graphics, Vector2(right - 32, at.y - 1), 11.5, color, 0.5)
			if glow > 0.0:
				arrow(item, Vector2(right - 65, at.y - 5), -1.0, Color(IVORY, glow * t))
				arrow(item, Vector2(right + 2, at.y - 5), 1.0, Color(IVORY, glow * t))
	var late := clampf((age - 1.5) * 2.0, 0.0, 1.0)
	if late > 0.0:
		var names: Array = PAD_NAMES[pad]
		var at := Vector2(52, 346)
		var hint := Color(PALE, late * 0.9)
		at.x = keycap(item, "D-PAD" if pad else "W / S", at, hint) + 2
		at.x += words_at(item, PLAIN, "Select", at, 8.5, hint) + 12
		at.x = keycap(item, names[0] if pad else "ENTER", at, hint) + 2
		at.x += words_at(item, PLAIN, "Confirm", at, 8.5, hint) + 12
		# The opening story can be watched again, by key or by mouse.
		story_button = Rect2(at.x - 3, 332, 52, 20)
		if pad == 0 and story_button.has_point(mouse):
			hint = Color(CYAN, late)
		at.x = keycap(item, names[7] if pad else "T", at, hint) + 2
		words_at(item, PLAIN, "Story", at, 8.5, hint)

# The mark of the chosen row: a red blade with a bright edge.
func paint_blade(item: CanvasItem, y: float, grown: float) -> void:
	var left := ROW.position.x
	var right := left + (ROW.size.x + 14) * grown
	var top := y + 1.5
	var low := y + 22.5
	shape(item, PackedVector2Array([Vector2(left + 7, top + 2.5), Vector2(right, top + 2.5), Vector2(right - 20, low + 2.5), Vector2(left + 1, low + 2.5)]), Color(0.27, 0.01, 0.12, 0.9))
	item.draw_polygon(PackedVector2Array([Vector2(left + 6, top), Vector2(right, top), Vector2(right - 20, low), Vector2(left, low)]),
		PackedColorArray([Color(1.0, 0.3, 0.2), Color(0.98, 0.16, 0.24), Color(0.8, 0.03, 0.18), Color(0.94, 0.06, 0.2)]))
	item.draw_polyline(PackedVector2Array([Vector2(left + 6, top), Vector2(right, top), Vector2(right - 20, low), Vector2(left, low), Vector2(left + 6, top)]), SCARLET, edge_width(), true)
	item.draw_line(Vector2(left + 6, top + 0.5), Vector2(right - 1, top + 0.5), Color(1.0, 0.78, 0.6), 1.0, true)
	# A cream spine in front of it, and a star that turns.
	slab(item, Rect2(left - 7, top, 4, low - top), IVORY)
	var star := PackedVector2Array()
	for i in 8:
		star.append(Vector2(left + 13, y + 12) + Vector2.from_angle(clock * 1.6 + i * PI / 4.0) * (6.0 if i % 2 == 0 else 2.1))
	shape(item, star, Color(IVORY, grown))

func paint_corner(item: CanvasItem) -> void:
	for button: Rect2 in [SOUND_BUTTON, SCREEN_BUTTON]:
		var hover := button.has_point(mouse)
		var box := StyleBoxFlat.new()
		box.bg_color = Color(0.1, 0.24, 0.5, 0.9) if hover else Color(NAVY, 0.62)
		box.border_color = CYAN if hover else Color(PALE, 0.45)
		box.set_border_width_all(1)
		box.set_corner_radius_all(4)
		box.anti_aliasing_size = 0.5
		item.draw_style_box(box, button)
	var at := SOUND_BUTTON.get_center()
	shape(item, PackedVector2Array([at + Vector2(-8, -2.5), at + Vector2(-5, -2.5), at + Vector2(-1, -6), at + Vector2(-1, 6), at + Vector2(-5, 2.5), at + Vector2(-8, 2.5)]), IVORY)
	if muted:
		item.draw_line(at + Vector2(2.5, -3), at + Vector2(8.5, 3), SCARLET, 1.6, true)
		item.draw_line(at + Vector2(8.5, -3), at + Vector2(2.5, 3), SCARLET, 1.6, true)
	else:
		item.draw_arc(at + Vector2(-0.5, 0), 4.5, -0.9, 0.9, 12, IVORY, 1.3, true)
		item.draw_arc(at + Vector2(-0.5, 0), 8.0, -0.9, 0.9, 16, IVORY, 1.3, true)
	at = SCREEN_BUTTON.get_center()
	for side: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(1, 1), Vector2(-1, 1)]:
		var corner := at + side * Vector2(7, 5.5)
		item.draw_polyline(PackedVector2Array([corner - Vector2(side.x * 4.5, 0), corner, corner - Vector2(0, side.y * 4)]), IVORY, 1.4, true)

func paint_controls(item: CanvasItem) -> void:
	var t := ease_out(page)
	item.draw_rect(Rect2(Vector2.ZERO, SIZE), Color(0.008, 0.016, 0.075, 0.9 * t))
	var slide := (1.0 - t) * 30.0
	# A slanted red mark and the heading.
	slab(item, Rect2(46 - slide, 30, 5, 26), Color(SCARLET, t))
	words_at(item, HEAVY, "CONTROLS", Vector2(62 - slide, 52), 27, Color(IVORY, t))
	var key_color := Color(PALE, 0.5 * t) if pad else Color(CYAN, t)
	var pad_color := Color(CYAN, t) if pad else Color(PALE, 0.5 * t)
	words_at(item, PLAIN, "KEYBOARD AND MOUSE", Vector2(258, 52), 8.5, key_color)
	words_at(item, PLAIN, "CONTROLLER", Vector2(430, 52), 8.5, pad_color)
	var names: Array = PAD_NAMES[pad]
	var rows: Array[Array] = [
		["Move", ["A", "D"], ["L STICK", "D-PAD"]],
		["Jump, twice for a double jump", ["SPACE", "W"], [names[0], names[1]]],
		["Aim the katana", ["MOUSE"], ["R STICK"]],
		["Slash, or hold to repeat", ["LEFT CLICK"], [names[2], names[3]]],
		["Tornado, when the gauge is full", ["RIGHT CLICK"], [names[7]]],
		["Crouch and sneak", ["S", "DOWN"], ["DOWN"]],
		["Dash through attacks", ["SHIFT"], [names[4], names[5]]],
		["Pause", ["ESC", "P"], [names[6]]],
		["Sound, full screen, graphics", ["M", "F", "G"], []],
	]
	for i in rows.size():
		var y := 77.0 + i * 19.3
		var show_row := ease_out(page * 1.6 - i * 0.07)
		if i % 2 == 0:
			slab(item, Rect2(46, y - 13, 540, 19.3), Color(0.3, 0.5, 1.0, 0.085 * t))
		words_at(item, PLAIN, rows[i][0], Vector2(62 - (1.0 - show_row) * 20, y), 11.0, Color(IVORY, show_row))
		for side in 2:
			var x := 258.0 if side == 0 else 430.0
			for text: String in rows[i][1 + side]:
				x = keycap(item, text, Vector2(x, y - 0.3), key_color if side == 0 else pad_color)
	slab(item, Rect2(46, 249, 538, 0.8), Color(PALE, 0.35 * t))
	for i in TIPS.size():
		var at := Vector2(68 if i % 2 == 0 else 330, 264 + (i / 2) * 12.5)
		var middle := at + Vector2(-7, -3.2)
		shape(item, PackedVector2Array([middle + Vector2(0, -2.6), middle + Vector2(2.6, 0), middle + Vector2(0, 2.6), middle + Vector2(-2.6, 0)]), Color(SCARLET, t))
		words_at(item, PLAIN, TIPS[i], at, 9.5, Color(AMBER.lerp(IVORY, 0.35), t))
	var at := Vector2(62, 332)
	at.x = keycap(item, names[4] if pad else "ESC", at, Color(IVORY, t)) + 2
	words_at(item, PLAIN, "Back", at, 9.5, Color(IVORY, t))

func paint_over(item: CanvasItem) -> void:
	if showing and age < 0.6:
		item.draw_rect(Rect2(Vector2.ZERO, SIZE), Color(NAVY, 1.0 - age / 0.6))
	if page > 0.0:
		paint_controls(item)
	if (showing or reading) and not covered:
		paint_corner(item)
	if showing:
		item.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		StageView.paint(item, sheets, commands, 0, commands.size() / StageView.STRIDE)
		toast.call(item)
	if cut > 0.0:
		paint_cut(item)

# A slash splits the title in two, and the halves slide apart to show the stage.
func paint_cut(item: CanvasItem) -> void:
	var t := 1.0 - cut / CUT_TIME
	var apart := pow(clampf((t - 0.22) / 0.78, 0.0, 1.0), 2.2)
	var along := (CUT_TO - CUT_FROM).normalized()
	var across := Vector2(along.y, -along.x)
	# Godot rounds the picture to whole pixels, which its texture coordinates do not notice.
	for side: float in [-1.0, 1.0]:
		var corners := PackedVector2Array([CUT_FROM, CUT_TO, Vector2(-40, 370), Vector2(-40, -10)]) if side < 0.0 \
			else PackedVector2Array([CUT_FROM, CUT_TO, Vector2(680, 370), Vector2(680, -10)])
		var middle := Vector2(0, 180) if side < 0.0 else Vector2(640, 180)
		var away := across * signf(across.dot(middle - CUT_FROM.lerp(CUT_TO, 0.5)))
		var push := away * apart * 470.0 + along * side * apart * 60.0
		var clip := Geometry2D.intersect_polygons(corners, PackedVector2Array([Vector2.ZERO, Vector2(640, 0), SIZE, Vector2(0, 360)]))
		for part in clip:
			var spots := PackedVector2Array()
			var uvs := PackedVector2Array()
			for point in part:
				spots.append(point + push)
				uvs.append(point / SIZE)
			item.draw_polygon(spots, PackedColorArray([Color.WHITE]), uvs, halves)
		if t > 0.1:
			item.draw_line(CUT_FROM + push, CUT_TO + push, Color(1.0, 0.25, 0.3), 3.0, true)
			item.draw_line(CUT_FROM + push, CUT_TO + push, IVORY, 1.2, true)
	# The slash itself: a thin lens of light that grows along the cut and fades.
	var reach := ease_out(t / 0.22)
	var fade := 1.0 - clampf((t - 0.16) / 0.26, 0.0, 1.0)
	if fade > 0.0:
		var end := CUT_FROM.lerp(CUT_TO, reach)
		var thick := across * (9.0 * fade)
		shape(item, PackedVector2Array([CUT_FROM, CUT_FROM.lerp(end, 0.6) + thick, end, CUT_FROM.lerp(end, 0.6) - thick]), Color(1, 1, 1, fade))
		item.draw_rect(Rect2(Vector2.ZERO, SIZE), Color(0.8, 0.95, 1.0, 0.3 * fade * fade * reach))
