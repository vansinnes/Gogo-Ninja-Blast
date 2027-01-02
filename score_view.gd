class_name ScoreView
extends Node2D

# The high scores: the ten best finished runs, kept on this computer, and the panel where a new one gets its
# name. It opens after the Oni King falls, and from the title menu. native/Run.h only knows that it is open.
const SAVE := "user://scores.cfg"
const KEPT := 10
const LONGEST := 10
const NOBODY := "NINJA"
const SIZE := Vector2(640, 360)
# The bits of main.gd's actions that count here.
const LEFT := 1
const RIGHT := 2
const JUMP := 4
const CLICK := 8
const CONFIRM := 32
const BACK := 64
const UP := 2048
const DOWN := 4096
# The cues of native/Run.h.
enum { COLLECT = 5, CHECKPOINT = 6, MENU = 11 }
# The letters a controller or the mouse can pick.
const LETTERS := "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ-0123456789"
const COLUMNS := 10
const LETTER_ROWS := 4
const WIDE_KEYS: Array[String] = ["SPACE", "DELETE", "DONE"]
const GRID := Vector2(394, 170)
const KEY := Vector2(20, 21)
const WIDE_KEY := 200.0 / 3.0
const TABLE := Vector2(46, 92)
const ROW := 21.5
# The time before the panel listens, so that a button mashed in the fight does not pick a letter.
const QUIET_TIME := 0.4
const BACK_BUTTON := Rect2(54, 320, 100, 20)

var kit: TitleView
var toast: Callable
var scores: Array[Dictionary] = []
var last_name := ""
# The run that has just ended, where it stands in the list, or -1, and whether its name is being entered.
var run := {}
var mine := -1
var entering := false
var done := false
# The sound to play next, or -1.
var cue := -1
var title := ""
# The name of the last run is offered again. The first letter replaces it.
var offered := false
var cell := Vector2i.ZERO
var repeat := 0.0
var open := false
var age := 0.0
var panel := 0.0
var clock := 0.0
var pad := 0
var mouse := Vector2(-99, -99)

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	visible = false
	load_scores()

func load_scores() -> void:
	scores.clear()
	var file := ConfigFile.new()
	if file.load(SAVE) != OK:
		return
	last_name = clean(str(file.get_value("player", "name", "")))
	var list = file.get_value("scores", "list", [])
	if list is Array:
		for entry in list:
			# Anything damaged or changed by hand is left out.
			if entry is Dictionary and entry.get("score") is int:
				scores.append({
					"name": clean(str(entry.get("name", NOBODY))), "score": entry.score, "kills": int(entry.get("kills", 0)),
					"falls": int(entry.get("falls", 0)), "time": float(entry.get("time", 0.0)),
				})
	scores.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return a.score > b.score)
	scores.resize(mini(scores.size(), KEPT))

func save_scores() -> void:
	var file := ConfigFile.new()
	file.set_value("player", "name", last_name)
	file.set_value("scores", "list", scores)
	if file.save(SAVE) != OK:
		push_warning("The high scores could not be saved.")

func clean(text: String) -> String:
	var kept := ""
	for letter in text.to_upper():
		if allowed(letter):
			kept += letter
	return kept.strip_edges().left(LONGEST)

func allowed(letter: String) -> bool:
	return letter == " " or (letter.unicode_at(0) > 32 and TitleView.HEAVY.has_char(letter.unicode_at(0)))

func begin(info: PackedFloat32Array) -> void:
	age = 0.0
	done = false
	mine = -1
	entering = false
	run = {}
	if info[0] > 0.0:
		run = {"name": NOBODY, "score": int(info[1]), "kills": int(info[2]), "falls": int(info[3]), "time": info[4]}
		var place := 0
		# On a tie, the one who was there first stays ahead.
		while place < scores.size() and scores[place].score >= run.score:
			place += 1
		if place < KEPT:
			mine = place
			scores.insert(place, run)
			scores.resize(mini(scores.size(), KEPT))
			title = last_name
			offered = title != ""
			if offered:
				run.name = title
			cell = Vector2i(2, LETTER_ROWS) if offered else Vector2i.ZERO
			entering = true
			cue = CHECKPOINT
			# Saved at once, so that the score is kept even if the game is closed before the name is done.
			save_scores()
	panel = 1.0 if entering else 0.0

func finish() -> void:
	title = clean(title)
	run.name = title if title != "" else NOBODY
	if title != "":
		last_name = title
	entering = false
	cue = COLLECT
	save_scores()

func add(letter: String) -> void:
	if offered:
		title = ""
		offered = false
	if title.length() >= LONGEST or (letter == " " and title == ""):
		return
	title += letter
	cue = MENU

func erase() -> void:
	offered = false
	title = title.left(-1)
	cue = MENU

# A key on the keyboard while a name is entered.
func type(event: InputEventKey) -> void:
	if age < QUIET_TIME:
		return
	if event.keycode == KEY_BACKSPACE or event.keycode == KEY_DELETE:
		erase()
	elif event.echo:
		return
	elif event.keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_ESCAPE]:
		finish()
	elif event.unicode >= 32 and not (event.ctrl_pressed and not event.alt_pressed):
		var letter := char(event.unicode).to_upper()
		if allowed(letter):
			add(letter)

func pick() -> void:
	if cell.y < LETTER_ROWS:
		add(LETTERS[cell.y * COLUMNS + cell.x])
	elif cell.x == 0:
		add(" ")
	elif cell.x == 1:
		erase()
	else:
		finish()

func key_rect(at: Vector2i) -> Rect2:
	if at.y < LETTER_ROWS:
		return Rect2(GRID + Vector2(at) * KEY, KEY)
	return Rect2(GRID + Vector2(at.x * WIDE_KEY, at.y * KEY.y + 3), Vector2(WIDE_KEY, KEY.y))

func key_under(point: Vector2) -> Vector2i:
	for y in LETTER_ROWS + 1:
		for x in COLUMNS if y < LETTER_ROWS else WIDE_KEYS.size():
			if key_rect(Vector2i(x, y)).has_point(point):
				return Vector2i(x, y)
	return Vector2i(-1, -1)

func step(held: int) -> void:
	var was := cell
	if held & (UP | DOWN):
		cell.y = posmod(cell.y + (1 if held & DOWN else -1), LETTER_ROWS + 1)
		# The last row has three wide keys below the ten letters.
		if was.y < LETTER_ROWS and cell.y == LETTER_ROWS:
			cell.x = mini(int((cell.x + 0.5) * KEY.x / WIDE_KEY), 2)
		elif was.y == LETTER_ROWS and cell.y < LETTER_ROWS:
			cell.x = int((cell.x + 0.5) * WIDE_KEY / KEY.x)
	elif held & (LEFT | RIGHT):
		cell.x = posmod(cell.x + (1 if held & RIGHT else -1), COLUMNS if cell.y < LETTER_ROWS else WIDE_KEYS.size())
	if cell != was:
		cue = MENU

# What was pressed this frame, other than keys that write.
func act(pressed: int, held: int, pointer: Vector2, kind: int, delta: float) -> void:
	if not open or age < QUIET_TIME:
		return
	var click := kind == 0 and pressed & CLICK != 0
	if not entering:
		if pressed & (CONFIRM | BACK | JUMP) or (click and BACK_BUTTON.has_point(pointer)):
			done = true
		return
	if kind == 0:
		if click:
			var under := key_under(pointer)
			if under.x >= 0:
				cell = under
				pick()
		return
	var ways := LEFT | RIGHT | UP | DOWN
	if pressed & ways:
		step(pressed & ways)
		repeat = 0.35
	elif held & ways:
		repeat -= delta
		if repeat <= 0.0:
			step(held & ways)
			repeat = 0.09
	# A is both jump and confirm, and Start only confirms.
	if pressed & BACK:
		erase()
	elif pressed & CONFIRM and not pressed & JUMP:
		finish()
	elif pressed & CONFIRM:
		pick()

func show_frame(now: bool, info: PackedFloat32Array, pointer: Vector2, kind: int, delta: float) -> void:
	if now and not open:
		begin(info)
	open = now
	visible = now
	if not now:
		entering = false
		return
	delta = minf(delta, 0.05)
	pad = kind
	mouse = pointer
	age += delta
	clock += delta
	panel = move_toward(panel, 1.0 if entering else 0.0, delta * 4.0)
	queue_redraw()

# --- Drawing ---

static func points(amount: int) -> String:
	var text := str(amount)
	for i in range(text.length() - 3, 0, -3):
		text = text.insert(i, " ")
	return text

static func clock_time(seconds: float) -> String:
	var whole := int(seconds)
	return "%d:%02d" % [whole / 60, whole % 60]

func _draw() -> void:
	var t := TitleView.ease_out(age / 0.3)
	draw_rect(Rect2(Vector2.ZERO, SIZE), Color(0.008, 0.016, 0.075, 0.9 * t))
	var slide := (1.0 - t) * 30.0
	kit.slab(self, Rect2(46 - slide, 30, 5, 26), Color(TitleView.SCARLET, t))
	kit.words_at(self, TitleView.HEAVY, "HIGH SCORES", Vector2(62 - slide, 52), 27, Color(TitleView.IVORY, t))
	paint_table(t)
	if panel > 0.0:
		paint_entry(t * TitleView.ease_out(panel))
	elif not run.is_empty() and mine < 0:
		kit.words_at(self, TitleView.PLAIN, "YOUR SCORE  %s" % points(run.score), Vector2(584, 42), 11, Color(TitleView.AMBER, t), 1.0)
		kit.words_at(self, TitleView.PLAIN, "Not in the top ten this time.", Vector2(584, 54), 8.5, Color(TitleView.PALE, t), 1.0)
	paint_hints(t)
	kit.paint_corner(self)
	toast.call(self)

func paint_table(t: float) -> void:
	# The list is narrow beside the panel, and grows once the name is in.
	var wide := 1.0 - TitleView.ease_out(panel)
	var right := lerpf(372.0, 584.0, wide)
	var score_x := lerpf(364.0, 350.0, wide)
	var heading := Color(TitleView.PALE, 0.75 * t)
	kit.words_at(self, TitleView.PLAIN, "NAME", Vector2(100, 84), 8.5, heading)
	kit.words_at(self, TitleView.PLAIN, "SCORE", Vector2(score_x, 84), 8.5, heading, 1.0)
	var columns: Array[Array] = [["KILLS", 426.0], ["FALLS", 492.0], ["TIME", 570.0]]
	for column in columns:
		kit.words_at(self, TitleView.PLAIN, column[0], Vector2(column[1], 84), 8.5, Color(heading, heading.a * wide), 1.0)
	for i in KEPT:
		var shown := TitleView.ease_out(age * 3.0 - i * 0.12)
		var y := TABLE.y + i * ROW
		var line := y + 15.0
		var own := i == mine
		if own:
			var glow := 0.75 + 0.25 * sin(clock * 5.0) if entering else 1.0
			kit.slab(self, Rect2(TABLE.x, y, right - TABLE.x, ROW - 1.5), Color(TitleView.SCARLET, 0.85 * glow * shown))
			kit.slab(self, Rect2(TABLE.x - 6, y, 3, ROW - 1.5), Color(TitleView.IVORY, shown))
		elif i % 2 == 0:
			kit.slab(self, Rect2(TABLE.x, y, right - TABLE.x, ROW - 1.5), Color(0.3, 0.5, 1.0, 0.085 * t))
		var there := i < scores.size()
		var tint := TitleView.IVORY if own else TitleView.AMBER if i == 0 and there else TitleView.IVORY if there else TitleView.PALE
		var color := Color(tint, shown * (1.0 if there else 0.35))
		var left := 62.0 - (1.0 - shown) * 20.0
		kit.words_at(self, TitleView.HEAVY, str(i + 1), Vector2(left + 18, line), 13, color, 1.0)
		if not there:
			kit.words_at(self, TitleView.PLAIN, "- - -", Vector2(left + 38, line), 11, color)
			continue
		var entry := scores[i]
		var label: String = title if own and entering else entry.name
		kit.words_at(self, TitleView.HEAVY, label, Vector2(left + 38, line), 13, color)
		kit.words_at(self, TitleView.HEAVY, points(entry.score), Vector2(score_x, line), 13, color, 1.0)
		var more: Array[String] = [str(entry.kills), str(entry.falls), clock_time(entry.time)]
		for k in 3:
			kit.words_at(self, TitleView.PLAIN, more[k], Vector2(columns[k][1], line), 11, Color(color, color.a * wide), 1.0)

func paint_entry(t: float) -> void:
	var left := GRID.x
	kit.words_at(self, TitleView.HEAVY, "NEW HIGH SCORE!" if mine == 0 else "YOU ARE NUMBER %d!" % (mine + 1), Vector2(left, 98), 15, Color(TitleView.AMBER, t))
	kit.words_at(self, TitleView.PLAIN, "Enter your name", Vector2(left, 112), 9.5, Color(TitleView.PALE, t))
	var field := Rect2(left, 121, 200, 34)
	draw_style_box(frame(Color(TitleView.NAVY, 0.9 * t), Color(TitleView.CYAN, 0.8 * t)), field)
	var size := 20.0
	var wide := kit.font_width(TitleView.HEAVY, title, size)
	if offered:
		draw_rect(Rect2(left + 8, 126, wide + 4, 24), Color(TitleView.SCARLET, 0.55 * t))
	kit.words_at(self, TitleView.HEAVY, title, Vector2(left + 10, 145), size, Color(TitleView.IVORY, t))
	if fmod(clock, 0.9) < 0.55 and title.length() < LONGEST:
		draw_rect(Rect2(left + 13 + wide, 127, 1.6, 22), Color(TitleView.CYAN, t))
	var over := key_under(mouse) if pad == 0 else cell
	for y in LETTER_ROWS + 1:
		for x in COLUMNS if y < LETTER_ROWS else WIDE_KEYS.size():
			var at := Vector2i(x, y)
			var rect := key_rect(at).grow(-1.0)
			var chosen := at == over and entering
			var finish_key := y == LETTER_ROWS and x == 2
			var back := TitleView.SCARLET if chosen else Color(0.1, 0.18, 0.42)
			var edge := TitleView.IVORY if chosen else TitleView.AMBER if finish_key else Color(TitleView.PALE, 0.3)
			draw_style_box(frame(Color(back, (1.0 if chosen else 0.7) * t), Color(edge, edge.a * t)), rect)
			var text := WIDE_KEYS[x] if y == LETTER_ROWS else LETTERS[y * COLUMNS + x]
			var tall := 9.0 if y == LETTER_ROWS else 12.0
			kit.words_at(self, TitleView.PLAIN, text, rect.get_center() + Vector2(0, tall * 0.35), tall,
				Color(TitleView.AMBER if finish_key and not chosen else TitleView.IVORY, t), 0.5)

func frame(back: Color, edge: Color) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = back
	box.border_color = edge
	box.set_border_width_all(1)
	box.set_corner_radius_all(3)
	box.anti_aliasing_size = 0.5
	return box

func paint_hints(t: float) -> void:
	var names: Array = TitleView.PAD_NAMES[pad]
	var color := Color(TitleView.IVORY, t)
	var hints: Array[Array] = [[names[4] if pad else "ESC", "Back"]]
	if entering and pad:
		hints = [["D-PAD", "Select"], [names[0], "Pick"], [names[4], "Delete"], [names[6], "Done"]]
	elif entering:
		hints = [["A - Z", "Type your name"], ["ENTER", "Done"]]
	elif BACK_BUTTON.has_point(mouse):
		color = Color(TitleView.CYAN, t)
	var at := Vector2(62, 334)
	for hint in hints:
		at.x = kit.keycap(self, hint[0], at, color) + 2
		at.x += kit.words_at(self, TitleView.PLAIN, hint[1], at, 9.5, color) + 12
