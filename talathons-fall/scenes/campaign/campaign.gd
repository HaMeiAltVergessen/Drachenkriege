# Campaign map: one drawn route per act with a station per map (stars, boss mark,
# lock state). Act tabs on top, details of the selected station at the bottom.
# Act 3 shows the chosen side's branch, or both locked branches before the choice.
extends Control

const STATION := 68.0
## Room around the stations on a painted map: left/right, top, bottom (with stars and name).
const STATION_PAD := Vector3(100, 40, 82)

var _faction: FactionData
var _acts: Array[ActData] = []
var _act: ActData
var _selected: WaveSet

var _tabs: HBoxContainer
var _map: Control
var _picture: TextureRect
var _line: RouteLine
var _points: Array[Vector2] = []
var _stations: Array[Control] = []
var _info_title: Label
var _info_sub: Label
var _info_stars: Label
var _play: Button


func _ready() -> void:
	_faction = ContentDB.get_faction(GameState.faction_id)
	var vb := UITheme.screen(self, 10)
	var title := tr("UI_SERVICE_CAMPAIGN") + (" — " + tr(_faction.name_key) if _faction != null else "")
	var head := UITheme.header(title, "base")
	vb.add_child(head)
	if _faction == null:
		return
	head.add_child(UITheme.label("★ %d" % GameState.faction_stars(_faction.id), 22, UITheme.ACCENT))

	_tabs = UITheme.hbox(8)
	vb.add_child(_tabs)
	_map = Control.new()
	_map.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_map.clip_contents = true
	_map.resized.connect(_layout)
	vb.add_child(_map)

	var info := UITheme.panel(UITheme.PANEL, UITheme.ACCENT, 2)
	vb.add_child(info)
	var row := UITheme.hbox(16)
	info.add_child(row)
	var col := UITheme.vbox(2)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(col)
	_info_title = UITheme.label("", 24, UITheme.ACCENT)
	_info_title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	col.add_child(_info_title)
	_info_sub = UITheme.label("", 17, UITheme.MUTED, true)
	_info_sub.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	col.add_child(_info_sub)
	_info_stars = UITheme.label("", 28, UITheme.ACCENT)
	row.add_child(_info_stars)
	_play = UITheme.button(tr("UI_PLAY"), 24, "ui_confirm")
	_play.custom_minimum_size = Vector2(200, 56)
	_play.pressed.connect(func():
		if _selected != null:
			SceneRouter.goto_loadout(_selected))
	row.add_child(_play)

	_acts = _visible_acts()
	_build_tabs()
	_select_act(_current_act())


# Acts 1/2 plus act 3: only the chosen branch once the side is picked, both after its finale.
func _visible_acts() -> Array[ActData]:
	var out: Array[ActData] = []
	if _faction.prologue != null:
		var pro := ActData.new()
		pro.name_key = "UI_PROLOGUE"
		pro.act_number = 0
		pro.demo_playable = true
		pro.maps = [_faction.prologue] as Array[WaveSet]
		if _faction.prologue.intro != null:
			pro.map_texture = ArtLookup.panel(_faction.prologue.intro.panels[0])
		out.append(pro)
	for a in _faction.acts:
		if a.act_number == 3 and GameState.chosen_side(_faction.id) != Enums.ActVariant.NONE \
				and not GameState.is_side_open(a.variant, _faction.id):
			continue
		out.append(a)
	return out


# The act holding the first open, not yet cleared map (else the last act with progress).
func _current_act() -> ActData:
	var best: ActData = _acts[0] if not _acts.is_empty() else null
	for a in _acts:
		for ws in a.maps:
			if GameState.is_map_unlocked(ws):
				best = a
				if not GameState.is_cleared(ws.id):
					return a
	return best


func _build_tabs() -> void:
	for a in _acts:
		var b := UITheme.button(tr(a.name_key), 18)
		b.toggle_mode = true
		b.set_meta("act", a)
		var act := a
		b.pressed.connect(func(): _select_act(act))
		_tabs.add_child(b)


func _select_act(a: ActData) -> void:
	_act = a
	_picture = null
	_line = null
	_points.clear()
	_stations.clear()
	for b in _tabs.get_children():
		b.button_pressed = b.get_meta("act") == a
	for ch in _map.get_children():
		ch.queue_free()
	if a == null:
		return
	var picture := a.map_texture if a.map_texture != null else ArtLookup.map(a.id)
	if picture != null:
		_picture = TextureRect.new()
		_picture.texture = picture
		_picture.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_picture.modulate = Color(0.82, 0.82, 0.82)   # stations and route stand out
		_map.add_child(_picture)
	else:
		var bg := ColorRect.new()
		bg.color = a.map_color
		UITheme.fill(bg)
		_map.add_child(bg)
	_line = RouteLine.new()
	UITheme.fill(_line)
	_map.add_child(_line)
	if a.maps.is_empty():
		_show_info(null)
		return
	var states: Array[int] = []
	var first_open: WaveSet = null
	for i in a.maps.size():
		var ws := a.maps[i]
		_points.append(_station_pos(ws, i, a.maps.size()))
		var cleared := GameState.is_cleared(ws.id)
		var open := GameState.is_map_unlocked(ws)
		states.append(2 if cleared else (1 if open else 0))
		if open and not cleared and first_open == null:
			first_open = ws
		_stations.append(_station(ws, i + 1, open, cleared))
		_map.add_child(_stations[-1])
	_line.states = states
	_layout()
	if a.act_number == 3 and GameState.chosen_side(_faction.id) == Enums.ActVariant.NONE:
		var hint := UITheme.label(tr("UI_LOCK_SIDE_PENDING"), 20, UITheme.MUTED, true)
		hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
		hint.offset_top = 12
		hint.offset_left = -360
		hint.offset_right = 360
		_map.add_child(hint)
	if not a.demo_playable and not Unlock.is_full():
		var demo := UITheme.label(tr("UI_DEMO_END"), 18, UITheme.MUTED, true)
		demo.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
		demo.offset_top = -40
		demo.offset_left = -360
		demo.offset_right = 360
		_map.add_child(demo)
	_show_info(first_open if first_open != null else a.maps[0])


# Stations and route follow the picture (MapFrame), without one they share out the whole area.
func _layout() -> void:
	if _line == null:
		return
	var frame := Rect2(Vector2.ZERO, _map.size)
	if _picture != null:
		frame = MapFrame.rect(_picture.texture.get_size(), _map.size, _points, STATION_PAD)
		_picture.position = frame.position
		_picture.size = frame.size
	var at: Array[Vector2] = []
	for i in _stations.size():
		at.append(MapFrame.place(_points[i], frame))
		_stations[i].position = at[i] - Vector2(_stations[i].size.x * 0.5, STATION * 0.5)
	_line.points = at
	_line.queue_redraw()


# Explicit station_pos, else an even zig-zag across the map.
func _station_pos(ws: WaveSet, i: int, n: int) -> Vector2:
	if ws.station_pos != Vector2.ZERO:
		return ws.station_pos
	if n == 1:
		return Vector2(0.5, 0.45)
	var x := 0.11 + 0.78 * (float(i) / float(maxi(1, n - 1)))
	var y := 0.5 + 0.28 * sin(float(i) * 1.25)
	return Vector2(x, y)


func _station(ws: WaveSet, n: int, open: bool, cleared: bool) -> Control:
	var holder := VBoxContainer.new()
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_theme_constant_override("separation", 2)
	holder.size = Vector2(190, STATION + 44)
	var b := Button.new()
	b.text = "★" if ws.is_boss else str(n)
	b.custom_minimum_size = Vector2(STATION, STATION)
	b.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	b.add_theme_font_size_override("font_size", 26)
	var col := UITheme.ACCENT if cleared else (Color(0.95, 0.95, 0.95) if open else Color(0.35, 0.35, 0.38))
	if ws.is_boss and open:
		col = Color(1.0, 0.45, 0.35) if not cleared else UITheme.ACCENT
	var sb := UITheme.stylebox(Color(0.08, 0.07, 0.1, 0.92), col, 3)
	sb.set_corner_radius_all(int(STATION * 0.5))
	for s in ["normal", "hover", "pressed", "disabled", "focus"]:
		b.add_theme_stylebox_override(s, sb)
	b.add_theme_color_override("font_color", col)
	b.add_theme_color_override("font_disabled_color", col)
	b.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		_show_info(ws))
	holder.add_child(b)
	var stars := GameState.map_stars(ws.id, _faction.id)
	var st := UITheme.label("★".repeat(stars) + "☆".repeat(3 - stars) if cleared else "", 16, UITheme.ACCENT)
	holder.add_child(st)
	var name := UITheme.label(tr(ws.name_key), 14, UITheme.TEXT if open else UITheme.MUTED)
	name.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	name.add_theme_color_override("font_outline_color", Color.BLACK)
	name.add_theme_constant_override("outline_size", 4)
	holder.add_child(name)
	return holder


func _show_info(ws: WaveSet) -> void:
	_selected = ws
	if ws == null:
		_info_title.text = ""
		_info_sub.text = ""
		_info_stars.text = ""
		_play.disabled = true
		return
	_info_title.text = ("★ " if ws.is_boss else "") + tr(ws.name_key)
	var reason := GameState.map_lock_reason(ws)
	var sub := tr(ws.subtitle_key) if ws.subtitle_key != "" else ""
	if reason != "":
		sub = tr(reason) + ("\n" + sub if sub != "" else "")
	_info_sub.text = sub
	var stars := GameState.map_stars(ws.id, _faction.id)
	_info_stars.text = "★".repeat(stars) + "☆".repeat(3 - stars)
	_play.disabled = reason != ""
	_play.text = tr("UI_REPLAY") if GameState.is_cleared(ws.id) else tr("UI_PLAY")


# The route between stations: gold where cleared, light where open, dark ahead.
class RouteLine extends Control:
	var points: Array[Vector2] = []
	var states: Array[int] = []

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_IGNORE
		resized.connect(queue_redraw)

	func _draw() -> void:
		for i in range(points.size() - 1):
			var a := points[i]
			var b := points[i + 1]
			var col := Color(0.86, 0.62, 0.28) if states[i + 1] == 2 else (Color(0.9, 0.9, 0.9, 0.8) if states[i + 1] == 1 else Color(0.3, 0.3, 0.32, 0.8))
			draw_dashed_line(a, b, col, 4.0, 14.0)
