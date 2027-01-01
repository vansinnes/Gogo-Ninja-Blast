extends Node2D

# These bit values are shared with the simulation's Key enum.
const SLASH := 8
const PAUSE := 64
const RUNNING := 2
const MUTE_FLAG := 65536
const DEV_MENU := 8192
const QUIET_FLAG := 131072
const COMMAND_SIZE := 12
const ART: Array[Texture2D] = [
	preload("res://art/Sprites.png"),
	preload("res://art/Title.png"),
	preload("res://art/Worlds.png"),
	preload("res://art/Temple.png"),
	preload("res://art/Enemies.png"),
	preload("res://art/Boss.png"),
	preload("res://art/Ninja.png"),
]
const KEYS := {
	KEY_A: 1, KEY_LEFT: 1,
	KEY_D: 2, KEY_RIGHT: 2,
	KEY_SPACE: 4, KEY_W: 4, KEY_UP: 2052,
	KEY_SHIFT: 16,
	KEY_ENTER: 32, KEY_KP_ENTER: 32,
	KEY_P: PAUSE, KEY_ESCAPE: PAUSE,
	KEY_M: 128, KEY_H: 256, KEY_R: 512,
	KEY_F: 1024, KEY_F11: 1024,
	KEY_DOWN: 4096, KEY_S: 4096,
}

var canvas
var commands := PackedFloat32Array()
var down := {}
var pressed := 0
var mode := 0
var focused := true
var music: AudioStreamPlayer
var effects: Array[AudioStreamPlayer] = []

func _ready() -> void:
	if not ClassDB.class_exists("BlastCanvas"):
		push_error("GoGo Ninja Blast needs the bundled GDExtension for a 64-bit Windows or Linux editor.")
		return
	var extension = ClassDB.instantiate("BlastCanvas")
	if extension == null or not extension.has_method("frame_commands"):
		if is_instance_valid(extension):
			extension.free()
		push_error("GoGo Ninja Blast could not initialize its game library. Open the complete updated project folder.")
		return
	canvas = extension
	add_child(canvas)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST

	var track := preload("res://audio/Chase.wav").duplicate() as AudioStreamWAV
	track.loop_mode = AudioStreamWAV.LOOP_FORWARD
	track.loop_begin = 0
	track.loop_end = roundi(track.get_length() * track.mix_rate)
	music = make_player(track, linear_to_db(0.38))
	for i in range(12):
		effects.append(make_player(load("res://audio/Cue%02d.wav" % i)))

func make_player(stream: AudioStream, volume := 0.0) -> AudioStreamPlayer:
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.volume_db = volume
	add_child(player)
	return player

# The § key sits left of 1. Its keycode depends on the system and layout, so also check its position.
func is_dev_key(event: InputEventKey) -> bool:
	return event.unicode == KEY_SECTION or event.keycode == KEY_SECTION \
		or event.physical_keycode in [KEY_SECTION, KEY_QUOTELEFT]

func _input(event: InputEvent) -> void:
	if event is InputEventKey and is_dev_key(event):
		if event.pressed and not event.echo:
			pressed |= DEV_MENU
	elif event is InputEventKey and not event.echo and KEYS.has(event.keycode):
		record_input(event.keycode, KEYS[event.keycode], event.pressed)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		record_input(-1, SLASH, event.pressed)

func record_input(id: int, action: int, is_pressed: bool) -> void:
	if is_pressed:
		down[id] = action
		pressed |= action
	else:
		down.erase(id)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		focused = false
		down.clear()
		pressed = PAUSE if mode == RUNNING else 0
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		focused = true

func _process(delta: float) -> void:
	if canvas == null:
		return
	var held := 0
	for action in down.values():
		held |= int(action)
	mode = canvas.advance(delta, held, pressed, get_local_mouse_position())
	commands = canvas.frame_commands()
	queue_redraw()
	pressed = 0
	Input.mouse_mode = Input.MOUSE_MODE_HIDDEN if mode == RUNNING and focused else Input.MOUSE_MODE_VISIBLE
	if canvas.wants_fullscreen():
		if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		else:
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)

	var flags: int = canvas.sound_flags()
	var audible := focused and (flags & MUTE_FLAG) == 0
	if not music.playing and mode == RUNNING:
		music.play()
	music.stream_paused = not focused
	music.volume_db = linear_to_db(0.38) if audible and (flags & QUIET_FLAG) == 0 else -80.0
	for i in range(effects.size()):
		effects[i].volume_db = 0.0 if audible else -80.0
		if audible and (flags & (1 << i)) != 0:
			effects[i].play()

func _draw() -> void:
	for i in range(0, commands.size(), COMMAND_SIZE):
		var texture := ART[int(commands[i + 11])]
		var width := absf(commands[i + 2])
		var height := commands[i + 3]
		var size := Vector2(width, height)
		var center := Vector2(commands[i], commands[i + 1]) + size * 0.5
		var flip := -1.0 if commands[i + 2] < 0.0 else 1.0
		var source := Rect2(commands[i + 6], commands[i + 7], commands[i + 8], commands[i + 9])
		var alpha := clampi(roundi(commands[i + 5] * 255.0), 0, 255)
		var tint := Color.hex((int(commands[i + 10]) << 8) | alpha)
		draw_set_transform(center, commands[i + 4], Vector2(flip, 1.0))
		draw_texture_rect_region(texture, Rect2(-size * 0.5, size), source, tint)
	draw_set_transform(Vector2.ZERO)
