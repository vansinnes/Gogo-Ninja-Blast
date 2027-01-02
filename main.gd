extends Node2D

# These bit values are shared with the simulation's Key enum.
const SLASH := 8
const DODGE := 16
const CONFIRM := 32
const PAUSE := 64
const RUNNING := 2
const PAUSED := 3
const SCORES := 7
const ULTIMATE := 16384
const MUTE_FLAG := 1 << 42
const DEV_MENU := 8192
const QUIET_FLAG := 1 << 41
const ENTRANCE_FLAG := 1 << 40
const MUTE := 128
const FULLSCREEN := 1024
# Only this script uses this one. It is above the simulation's own bits.
const STORY := 1 << 20
# What skips the story when it is held: jump, slash, confirm or pause.
const SKIP := 4 | SLASH | CONFIRM | PAUSE
# The boss has risen from the dead, which has its own music.
const UNDEAD_FLAG := 1 << 43
# The long sounds of the boss's entrance and of his return from the dead, which stop when those are skipped.
const ENTRANCE_SOUNDS: Array[int] = [16, 17, 18, 19, 29, 30]
const COMMAND_SIZE := 12
# What the menus ask for, shared with the simulation's Request enum.
enum { NO_REQUEST, NEXT_GRAPHICS, PREVIOUS_GRAPHICS, QUIT_GAME }
const ART: Array[Texture2D] = [
	preload("res://art/Sprites.png"),
	null, # The title screen has its own pictures, in title_view.gd.
	preload("res://art/Worlds.png"),
	preload("res://art/Temple.png"),
	preload("res://art/Enemies.png"),
	preload("res://art/Boss.png"),
	preload("res://art/Ninja.png"),
	preload("res://art/Storm.png"),
	preload("res://art/Entrance.png"),
	preload("res://art/Living.png"),
	preload("res://art/Climb.png"),
	preload("res://art/Tornado.png"),
	preload("res://art/Undead.png"),
	preload("res://art/Haunt.png"),
	preload("res://art/Reborn.png"),
]
const KEYS := {
	KEY_A: 1, KEY_LEFT: 1,
	KEY_D: 2, KEY_RIGHT: 2,
	KEY_SPACE: 4, KEY_W: 2052, KEY_UP: 2052,
	KEY_SHIFT: 16,
	KEY_ENTER: 32, KEY_KP_ENTER: 32,
	KEY_P: PAUSE, KEY_ESCAPE: PAUSE,
	KEY_M: 128, KEY_H: 256, KEY_R: 512, KEY_T: STORY,
	KEY_F: 1024, KEY_F11: 1024,
	KEY_DOWN: 4096, KEY_S: 4096,
}
# Buttons are known by their place, so these fit every make of controller: A is the bottom one.
# A also confirms in menus. B and Start depend on what is on screen, in pad_action().
const PAD_BUTTONS := {
	JOY_BUTTON_A: 4 | CONFIRM, JOY_BUTTON_LEFT_SHOULDER: 4,
	JOY_BUTTON_X: SLASH, JOY_BUTTON_RIGHT_SHOULDER: SLASH,
	JOY_BUTTON_Y: ULTIMATE,
	JOY_BUTTON_BACK: 256,
	JOY_BUTTON_DPAD_LEFT: 1, JOY_BUTTON_DPAD_RIGHT: 2,
	JOY_BUTTON_DPAD_UP: 2048, JOY_BUTTON_DPAD_DOWN: 4096,
}
# Axis, direction, action, and how far it goes before it counts. Up and down need a clearer push than walking.
const PAD_AXES := [
	[JOY_AXIS_LEFT_X, -1, 1, 0.35], [JOY_AXIS_LEFT_X, 1, 2, 0.35],
	[JOY_AXIS_LEFT_Y, -1, 2048, 0.6], [JOY_AXIS_LEFT_Y, 1, 4096, 0.6],
	[JOY_AXIS_TRIGGER_LEFT, 1, DODGE, 0.4], [JOY_AXIS_TRIGGER_RIGHT, 1, SLASH, 0.4],
]
const AIM_DEADZONE := 0.35
# The kind of controller in use, shared with the simulation's Pad enum.
enum { NO_PAD, XBOX, PLAYSTATION, NINTENDO }

var canvas
var pad := NO_PAD
var pad_device := -1
var pad_aim := Vector2.ZERO
var stage_view: StageView
var title_view: TitleView
var score_view: ScoreView
# The opening story, and whether it was asked for on the title screen instead of by starting a game.
var story: StoryView
var retold := false
var commands := PackedFloat32Array()
var down := {}
var pressed := 0
var mode := 0
var in_entrance := false
var focused := true
var music: AudioStreamPlayer
var dirge: AudioStreamPlayer
var effects: Array[AudioStreamPlayer] = []

func _ready() -> void:
	if not ClassDB.class_exists("BlastCanvas"):
		push_error("GoGo Ninja Blast needs the bundled GDExtension for a 64-bit Windows or Linux editor.")
		return
	var extension = ClassDB.instantiate("BlastCanvas")
	if extension == null or not extension.has_method("run_info"):
		if is_instance_valid(extension):
			extension.free()
		push_error("GoGo Ninja Blast could not initialize its game library. Open the complete updated project folder.")
		return
	canvas = extension
	add_child(canvas)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	stage_view = StageView.new()
	stage_view.sheets = ART
	add_child(stage_view)
	story = StoryView.new()
	add_child(story)
	title_view = TitleView.new()
	title_view.sheets = ART
	title_view.toast = stage_view.paint_toast
	add_child(title_view)
	score_view = ScoreView.new()
	score_view.kit = title_view
	score_view.toast = stage_view.paint_toast
	add_child(score_view)

	music = make_player(make_loop(preload("res://audio/Chase.wav")), linear_to_db(0.38))
	dirge = make_player(make_loop(preload("res://audio/Dirge.wav")), linear_to_db(0.4))
	for i in range(40):
		effects.append(make_player(load("res://audio/Cue%02d.wav" % i)))
	Input.joy_connection_changed.connect(on_pad_connection)

func make_loop(source: AudioStreamWAV) -> AudioStreamWAV:
	var track := source.duplicate() as AudioStreamWAV
	track.loop_mode = AudioStreamWAV.LOOP_FORWARD
	track.loop_begin = 0
	track.loop_end = roundi(track.get_length() * track.mix_rate)
	return track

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
	if event is InputEventJoypadButton or event is InputEventJoypadMotion:
		# Controllers are heard even while another window is in front.
		if focused:
			pad_input(event)
		return
	# A nudge of the desk is not a change of mind, so the mouse has to really move.
	if event is InputEventKey or event is InputEventMouseButton \
			or (event is InputEventMouseMotion and event.relative.length() > 2.0):
		pad = NO_PAD
	# While a name is being entered, the keys write it.
	if event is InputEventKey and score_view.entering:
		if event.pressed:
			score_view.type(event)
	elif event is InputEventKey and is_dev_key(event):
		if event.pressed and not event.echo:
			pressed |= DEV_MENU
	elif event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_G:
		stage_view.next_quality()
	elif event is InputEventKey and not event.echo and KEYS.has(event.keycode):
		record_input(event.keycode, KEYS[event.keycode], event.pressed)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		record_input(-1, SLASH, event.pressed)
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT:
		record_input(-2, ULTIMATE, event.pressed)

func pad_input(event: InputEvent) -> void:
	if event is InputEventJoypadButton:
		var action := pad_action(event.button_index)
		if action == 0:
			return
		if event.pressed:
			use_pad(event.device)
		record_input(pad_id(event.device, event.button_index), action, event.pressed)
		return
	if event.axis == JOY_AXIS_RIGHT_X or event.axis == JOY_AXIS_RIGHT_Y:
		if absf(event.axis_value) > AIM_DEADZONE:
			use_pad(event.device)
		if event.device == pad_device:
			pad_aim[0 if event.axis == JOY_AXIS_RIGHT_X else 1] = event.axis_value
		return
	for i in PAD_AXES.size():
		var rule: Array = PAD_AXES[i]
		if rule[0] != event.axis:
			continue
		var id := pad_id(event.device, 100 + i)
		var push: float = event.axis_value * rule[1]
		# It lets go a little later than it takes hold, so a shaky thumb does not press twice.
		if not down.has(id) and push > rule[3]:
			use_pad(event.device)
			record_input(id, rule[2], true)
		elif down.has(id) and push < rule[3] - 0.1:
			record_input(id, rule[2], false)

# Keys have positive ids and the mouse has -1 and -2.
func pad_id(device: int, control: int) -> int:
	return -1000 * (device + 1) - control

func pad_action(button: int) -> int:
	match button:
		JOY_BUTTON_B:
			return DODGE if mode == RUNNING else PAUSE
		JOY_BUTTON_START:
			return PAUSE if mode == RUNNING or mode == PAUSED else CONFIRM
	return PAD_BUTTONS.get(button, 0)

func use_pad(device: int) -> void:
	if device != pad_device:
		pad_device = device
		pad_aim = Vector2.ZERO
	if pad != NO_PAD:
		return
	var title := Input.get_joy_name(device).to_lower()
	pad = XBOX
	for word: String in ["playstation", "dualsense", "dualshock", "sony", "ps3", "ps4", "ps5"]:
		if word in title:
			pad = PLAYSTATION
	for word: String in ["nintendo", "switch", "joy-con"]:
		if word in title:
			pad = NINTENDO

func on_pad_connection(device: int, connected: bool) -> void:
	if connected:
		stage_view.say("CONTROLLER CONNECTED")
		return
	for id: int in down.keys():
		if id <= pad_id(device, 0) and id > pad_id(device + 1, 0):
			down.erase(id)
	if device == pad_device:
		# Wait for the player when the batteries run out in the middle of a fight.
		if pad != NO_PAD and mode == RUNNING:
			pressed |= PAUSE
		pad_device = -1
		pad_aim = Vector2.ZERO
		stage_view.say("CONTROLLER DISCONNECTED")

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
		pad_aim = Vector2.ZERO
		pressed = PAUSE if mode == RUNNING else 0
	elif what == NOTIFICATION_APPLICATION_FOCUS_IN:
		focused = true

func _process(delta: float) -> void:
	if canvas == null:
		return
	if story.running:
		tell_story(delta)
		return
	var held := 0
	for action in down.values():
		held |= int(action)
	canvas.set_layered(stage_view.quality > StageView.CLASSIC)
	canvas.set_pad(pad, pad_aim if pad_aim.length() > AIM_DEADZONE else Vector2.ZERO)
	# The mouse is kept off the buttons on screen while a controller is in use.
	var mouse := get_local_mouse_position() if pad == NO_PAD else Vector2(-99, -99)
	if mode == SCORES:
		pressed &= ~DEV_MENU
		score_view.act(pressed, held, mouse, pad, delta)
		if score_view.done:
			canvas.close_scores()
			pressed = 0
	var before := mode
	var on_title := title_view.showing and not title_view.covered
	if on_title and (title_view.age > 1.0 and not StoryView.was_seen()):
		StoryView.prepare()
	if on_title and not title_view.reading and before != PAUSED and wants_story(mouse):
		begin_story(true)
		return
	mode = canvas.advance(delta, held, pressed, mouse)
	# The first game of all begins with the story. The stage waits behind it.
	if on_title and mode == RUNNING and before != PAUSED and not StoryView.was_seen():
		begin_story(false)
		return
	score_view.show_frame(mode == SCORES, canvas.run_info(), mouse, pad, delta)
	commands = canvas.frame_commands()
	var menu: PackedFloat32Array = canvas.menu_info()
	# The controls screen is drawn at the window's resolution, even over a stage that is not.
	stage_view.show_frame(canvas, commands, delta, menu[1] > 0.0 or mode == SCORES)
	match canvas.take_request():
		NEXT_GRAPHICS:
			stage_view.next_quality()
			# The menu shows the new setting itself.
			stage_view.toast = 0.0
		PREVIOUS_GRAPHICS:
			stage_view.next_quality(-1)
			stage_view.toast = 0.0
		QUIT_GAME:
			get_tree().quit()
	title_view.pad = pad
	title_view.covered = mode == SCORES
	title_view.graphics = StageView.QUALITY_NAMES[stage_view.quality].get_slice(" ", 1)
	title_view.show_frame(menu, commands, mouse, mode == RUNNING, delta)
	queue_redraw()
	pressed = 0
	Input.mouse_mode = Input.MOUSE_MODE_HIDDEN if (mode == RUNNING or pad != NO_PAD) and focused else Input.MOUSE_MODE_VISIBLE
	if canvas.wants_fullscreen():
		toggle_fullscreen()

	var flags: int = canvas.sound_flags()
	var audible := focused and (flags & MUTE_FLAG) == 0
	# The undead king has his own music. It starts once he has risen, and the old one waits until he is gone.
	var haunted := flags & UNDEAD_FLAG != 0
	if not haunted:
		dirge.stop()
	elif not dirge.playing and mode == RUNNING and not flags & ENTRANCE_FLAG:
		dirge.play()
	if not music.playing and mode == RUNNING:
		music.play()
	music.stream_paused = not focused or haunted
	dirge.stream_paused = not focused
	# The music steps back while the boss makes his entrance.
	var loud := 0.14 if flags & ENTRANCE_FLAG else 0.38
	music.volume_db = linear_to_db(loud) if audible and (flags & QUIET_FLAG) == 0 else -80.0
	dirge.volume_db = linear_to_db(0.4) if audible and (flags & QUIET_FLAG) == 0 else -80.0
	if in_entrance and not flags & ENTRANCE_FLAG:
		for i in ENTRANCE_SOUNDS:
			effects[i].stop()
	in_entrance = flags & ENTRANCE_FLAG != 0
	for i in ENTRANCE_SOUNDS:
		effects[i].stream_paused = in_entrance and mode != RUNNING
	for i in range(effects.size()):
		effects[i].volume_db = 0.0 if audible else -80.0
		if audible and (flags & (1 << i)) != 0:
			effects[i].play()
	if score_view.cue >= 0 and audible:
		effects[score_view.cue].play()
	score_view.cue = -1

# T, Y on a controller, or a click on the words at the bottom of the title screen.
func wants_story(mouse: Vector2) -> bool:
	return pressed & STORY or (pad != NO_PAD and pressed & ULTIMATE) or (pressed & SLASH and title_view.story_button.has_point(mouse))

func begin_story(again: bool) -> void:
	retold = again
	pressed = 0
	music.stream_paused = true
	stage_view.rest()
	story.begin()
	tell_story(0.0)

func tell_story(delta: float) -> void:
	var keys := 0
	for action in down.values():
		keys |= int(action)
	# Sound and full screen work as ever. No time passes in the game itself.
	if pressed & (MUTE | FULLSCREEN):
		canvas.advance(0.0, 0, pressed & (MUTE | FULLSCREEN), Vector2(-99, -99))
	pressed = 0
	if canvas.wants_fullscreen():
		toggle_fullscreen()
	var menu: PackedFloat32Array = canvas.menu_info()
	canvas.sound_flags()
	story.pad = pad
	story.audible = menu[3] == 0.0
	var goes_on := story.advance(delta, keys & SKIP != 0, focused)
	if not goes_on:
		# The last picture is cut in two, like the title was, and what comes next lies behind it.
		title_view.slice()
		story.finish_up()
		music.stream_paused = false
		down.clear()
	menu[0] = 0.0
	menu[1] = 0.0
	title_view.show_frame(menu, commands, Vector2(-99, -99), true, delta)
	Input.mouse_mode = Input.MOUSE_MODE_HIDDEN if focused else Input.MOUSE_MODE_VISIBLE

func toggle_fullscreen() -> void:
	if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
	else:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)

func _draw() -> void:
	# The stage view draws the stages itself unless the graphics are set to classic.
	if not stage_view.visible and not title_view.showing:
		StageView.paint(self, ART, commands, 0, commands.size() / COMMAND_SIZE)
		stage_view.paint_toast(self)
