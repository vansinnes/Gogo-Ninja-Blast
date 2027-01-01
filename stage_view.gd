class_name StageView
extends Node2D

# Draws a stage in layers: a parallax backdrop with mist, lit sprites, glows, bloom and then the HUD.
const SIZE := Vector2(640, 360)
const STRIDE := 12
# Sprite-sheet tiles the lighting treats specially. They match native/Sprites.h.
const GLOW := Vector2(503, 119)
const LEAF := Vector2(487, 119)
const ROOF := Rect2(1100, 185, 96, 160)
const ARC := Vector2(712, 185)
const FONT_END := Vector2(678, 9)
const WINDOWS: Array[float] = [21.0, 74.0]
const WINDOW_LIGHT := Color(1.0, 0.56, 0.2)
const PETAL := Color(1.0, 0.66, 0.9)
const NAVY := 0x060921
const ROOFS := 0
# The moon's place in the far art, as a fraction of it, and how large that art is on screen.
const MOON := Vector2(607.0 / 830.0, 107.0 / 464.0)
const FAR_WIDTH := 700.0

class Layer extends Node2D:
	var painter: Callable
	func _draw() -> void:
		painter.call(self)

var sheets: Array[Texture2D]
var commands := PackedFloat32Array()
var world_start := 0
var hud_start := 0
var layers: Array[Layer] = []
var world_view: SubViewport
var light_view: SubViewport
var backdrop: ShaderMaterial
var surface: ShaderMaterial
var mist: ShaderMaterial
var halo: GradientTexture2D
var panel: StyleBoxFlat

func _ready() -> void:
	halo = GradientTexture2D.new()
	halo.fill = GradientTexture2D.FILL_RADIAL
	halo.fill_from = Vector2(0.5, 0.5)
	halo.fill_to = Vector2(1.0, 0.5)
	halo.width = 128
	halo.height = 128
	halo.gradient = Gradient.new()
	halo.gradient.offsets = PackedFloat32Array([0.0, 0.18, 0.45, 0.75, 1.0])
	halo.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.62), Color(1, 1, 1, 0.24),
		Color(1, 1, 1, 0.06), Color(1, 1, 1, 0)])
	panel = StyleBoxFlat.new()
	panel.bg_color = Color(0.03, 0.05, 0.16, 0.74)
	panel.border_color = Color(0.5, 0.72, 1.0, 0.38)
	panel.set_border_width_all(1)
	panel.set_corner_radius_all(4)
	panel.corner_detail = 4
	panel.anti_aliasing_size = 0.5

	backdrop = add_screen("res://shaders/backdrop.gdshader")
	backdrop.set_shader_parameter("far_art", preload("res://art/RoofsFar.png"))
	backdrop.set_shader_parameter("mid_art", preload("res://art/RoofsMid.png"))
	backdrop.set_shader_parameter("near_art", preload("res://art/RoofsNear.png"))
	add_layer(self, paint_motes)
	light_view = add_view(false)
	add_layer(light_view, paint_lights, CanvasItemMaterial.BLEND_MODE_ADD)
	world_view = add_view(true)
	add_layer(world_view, paint_world)
	add_layer(self, paint_halos, CanvasItemMaterial.BLEND_MODE_ADD)
	surface = add_screen("res://shaders/surface.gdshader")
	surface.set_shader_parameter("world", world_view.get_texture())
	surface.set_shader_parameter("light", light_view.get_texture())
	mist = add_screen("res://shaders/mist.gdshader")
	mist.set_shader_parameter("light", light_view.get_texture())
	add_screen("res://shaders/finish.gdshader")
	add_layer(self, paint_hud)

func add_screen(path: String) -> ShaderMaterial:
	var rect := ColorRect.new()
	rect.size = SIZE
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.material = ShaderMaterial.new()
	rect.material.shader = load(path)
	add_child(rect)
	return rect.material

func add_layer(parent: Node, painter: Callable, blend := CanvasItemMaterial.BLEND_MODE_MIX) -> void:
	var layer := Layer.new()
	layer.painter = painter
	layer.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	if blend != CanvasItemMaterial.BLEND_MODE_MIX:
		layer.material = CanvasItemMaterial.new()
		layer.material.blend_mode = blend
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
	return view

# info is stage, camera, stage clock, first world command and first HUD command.
func show_frame(next: PackedFloat32Array, info: PackedFloat32Array) -> void:
	visible = int(info[0]) == ROOFS
	var update := SubViewport.UPDATE_ALWAYS if visible else SubViewport.UPDATE_DISABLED
	world_view.render_target_update_mode = update
	light_view.render_target_update_mode = update
	if not visible:
		return
	commands = next
	world_start = int(info[3])
	hud_start = int(info[4])
	# Sprites are drawn at the window's own resolution, so their pixels stay sharp.
	var window := Vector2(get_window().size)
	var pixels := Vector2i((SIZE * minf(window.x / SIZE.x, window.y / SIZE.y)).round())
	if world_view.size != pixels:
		world_view.size = pixels
	# The first command is the painted backdrop, which already carries the slow scroll.
	var far := commands[0]
	backdrop.set_shader_parameter("far_x", far)
	for material: ShaderMaterial in [backdrop, mist]:
		material.set_shader_parameter("cam", info[1])
		material.set_shader_parameter("clock", info[2])
	var moon := Vector2(far + MOON.x * FAR_WIDTH, MOON.y * SIZE.y)
	backdrop.set_shader_parameter("moon", moon)
	surface.set_shader_parameter("moon", moon)
	for layer in layers:
		layer.queue_redraw()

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
	return tile.x >= 6.0 and tile.x < FONT_END.x and tile.y >= 0.0 and tile.y < FONT_END.y

func area(i: int) -> Rect2:
	return Rect2(commands[i], commands[i + 1], absf(commands[i + 2]), commands[i + 3])

# Drifting petals and fireflies. The backdrop art and its tint, the first two commands, are replaced.
func paint_motes(item: CanvasItem) -> void:
	for i in range(2 * STRIDE, world_start * STRIDE, STRIDE):
		var tint := tint_of(commands, i)
		if tile_at(i) == LEAF:
			paint_petal(item, Vector2(commands[i], commands[i + 1]), commands[i + 4], 1.0)
		else:
			item.draw_rect(area(i), tint)

func paint_petal(item: CanvasItem, at: Vector2, turn: float, size: float) -> void:
	item.draw_set_transform(at, turn, Vector2(size, size * (0.55 + 0.45 * absf(sin(turn * 1.7)))))
	item.draw_rect(Rect2(-3, -1, 5, 3), PETAL.darkened(0.2))
	item.draw_rect(Rect2(-2, -2, 4, 3), PETAL)
	item.draw_set_transform(Vector2.ZERO)

func paint_world(item: CanvasItem) -> void:
	for i in range(world_start * STRIDE, hud_start * STRIDE, STRIDE):
		var tile := tile_at(i)
		if tile != GLOW and not is_text(tile):
			paint_one(item, sheets, commands, i, tint_of(commands, i))

# What shines on the sprites. Half strength, because the surface shader doubles it.
func paint_lights(item: CanvasItem) -> void:
	item.draw_rect(Rect2(Vector2.ZERO, SIZE), Color(0.41, 0.42, 0.49))
	for i in range(world_start * STRIDE, hud_start * STRIDE, STRIDE):
		var tile := tile_at(i)
		if tile == GLOW:
			paint_light(item, area(i), 2.4, tint_of(commands, i), 0.85)
		elif tile == ARC:
			paint_light(item, area(i), 1.1, slash_light(i), 0.22)
		elif ROOF.has_point(tile) and tile.y == ROOF.position.y and commands[i + 3] > 89.0:
			for at in WINDOWS:
				if at + 10.0 < commands[i + 2]:
					paint_light(item, Rect2(commands[i] + at - 24, commands[i + 1] + 41, 48, 56), 2.2, WINDOW_LIGHT, 0.5)

# The ninja's slash is white in the art's own blue. Enemies tint theirs.
func slash_light(i: int) -> Color:
	var tint := tint_of(commands, i)
	return Color(0.3, 0.7, 1.0, tint.a) if int(commands[i + 10]) == 0xffffff else tint

func paint_halos(item: CanvasItem) -> void:
	for i in range(world_start * STRIDE, hud_start * STRIDE, STRIDE):
		var tile := tile_at(i)
		if tile == GLOW:
			paint_light(item, area(i), 1.6, tint_of(commands, i), 0.62)
		elif tile == ARC:
			paint_light(item, area(i), 1.1, slash_light(i), 0.25)

func paint_light(item: CanvasItem, rect: Rect2, grow: float, tint: Color, power: float) -> void:
	var size := rect.size * grow
	tint.a *= power
	item.draw_texture_rect(halo, Rect2(rect.get_center() - size * 0.5, size), false, tint)

func paint_hud(item: CanvasItem) -> void:
	# Words in the scene are drawn here too, so mist and bloom never blur them.
	for i in range(world_start * STRIDE, hud_start * STRIDE, STRIDE):
		if is_text(tile_at(i)):
			paint_one(item, sheets, commands, i, tint_of(commands, i))
	for i in range(hud_start * STRIDE, commands.size(), STRIDE):
		var rect := area(i)
		if int(commands[i + 10]) == NAVY and tile_at(i) == Vector2.ZERO and rect.size.x < 600.0 and rect.size.y > 20.0:
			item.draw_set_transform(Vector2.ZERO)
			item.draw_style_box(panel, rect)
		else:
			paint_one(item, sheets, commands, i, tint_of(commands, i))
	item.draw_set_transform(Vector2.ZERO)
