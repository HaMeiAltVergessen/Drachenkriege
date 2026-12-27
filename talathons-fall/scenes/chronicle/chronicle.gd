# Chronicle: every story scene this savegame has seen, by campaign and act, to watch
# again. Unseen scenes are only counted, never named.
extends Control

const EPILOGUE_TAB := "epilogue"
const RIFT_TAB := "rift"
const MUSIC_TAB := "music"

## Kept while a scene plays, so the player returns to the same list.
static var _tab := ""

var _tabs: HBoxContainer
var _list: VBoxContainer


func _ready() -> void:
	var vb := UITheme.screen(self, 10)
	vb.add_child(UITheme.header(tr("UI_CHRONICLE"), "main_menu"))
	_tabs = UITheme.hbox(8)
	vb.add_child(_tabs)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(scroll)
	_list = UITheme.vbox(6)
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_list)

	var ids: Array[String] = []
	for f in ContentDB.playable_factions():
		if GameState.is_faction_unlocked(f.id):
			_add_tab(f.id, tr(f.name_key))
			ids.append(f.id)
	if GameState.has_seen(SceneRouter.EPILOGUE_ID):
		_add_tab(EPILOGUE_TAB, tr("UI_EPILOGUE"))
		ids.append(EPILOGUE_TAB)
	if GameState.has_seen(ContentDB.rift.intro.id):
		_add_tab(RIFT_TAB, tr("MAP_RIFT_NAME"))
		ids.append(RIFT_TAB)
	_add_tab(MUSIC_TAB, tr("UI_VOLUME_MUSIC"))
	ids.append(MUSIC_TAB)
	if _tab not in ids:
		_tab = GameState.faction_id if GameState.faction_id in ids else ("" if ids.is_empty() else ids[0])
	_show_tab(_tab)


## Story scenes of a campaign in order: [{ "act": ActData or null, "scenes": [{ "scene", "title" }] }]
static func sections(f: FactionData) -> Array:
	var out := []
	if f.prologue != null:
		out.append({ "act": null, "scenes": _map_scenes(f.prologue) })
	for a in f.acts:
		var scenes := []
		if a.intro != null:
			scenes.append({ "scene": a.intro, "title": "UI_CHRONICLE_ACT_INTRO", "map": "" })
		for ws in a.maps:
			scenes.append_array(_map_scenes(ws))
		if a.outro != null:
			scenes.append({ "scene": a.outro, "title": "UI_CHRONICLE_ACT_OUTRO", "map": "" })
		out.append({ "act": a, "scenes": scenes })
	return out


static func rift_scenes() -> Array:
	var out := [{ "scene": ContentDB.rift.intro, "title": "UI_CHRONICLE_ACT_INTRO", "wave": 0 }]
	for n in [10, 20, 30]:
		out.append({ "scene": CutsceneData.from_dialog(ContentDB.dialogs["rift_wave_%d" % n]), "title": "", "wave": n })
	out.append({ "scene": load(SceneRouter.RITUAL_INTRO_PATH), "title": "UI_RITUAL", "wave": 0 })
	return out


static func _map_scenes(ws: WaveSet) -> Array:
	var out := []
	if ws.intro_cutscene() != null:
		out.append({ "scene": ws.intro_cutscene(), "title": "UI_CHRONICLE_BEFORE", "map": ws.name_key })
	if ws.outro != null:
		out.append({ "scene": ws.outro, "title": "UI_CHRONICLE_AFTER", "map": ws.name_key })
	return out


func _add_tab(id: String, text: String) -> void:
	var b := UITheme.button(text, 20)
	b.toggle_mode = true
	b.set_meta("tab", id)
	b.pressed.connect(_show_tab.bind(id))
	_tabs.add_child(b)


func _show_tab(id: String) -> void:
	_tab = id
	for b in _tabs.get_children():
		b.button_pressed = b.get_meta("tab") == id
	for ch in _list.get_children():
		ch.queue_free()
	if id == EPILOGUE_TAB:
		_entry(tr("UI_EPILOGUE"), SceneRouter.epilogue())
		var credits := UITheme.button(tr("UI_CREDITS"), 18)
		credits.pressed.connect(func(): SceneRouter.goto("credits"))
		_list.add_child(credits)
		return
	if id == RIFT_TAB:
		for e in rift_scenes():
			if GameState.has_seen(e["scene"].id):
				_entry(tr(e["title"]) if e["wave"] == 0 else tr("UI_WAVE_ENDLESS") % e["wave"], e["scene"])
		return
	if id == MUSIC_TAB:
		_music_room()
		return
	var f := ContentDB.get_faction(id)
	if f == null:
		return
	for s in sections(f):
		var seen: Array = s["scenes"].filter(func(e): return GameState.has_seen(e["scene"].id))
		if seen.is_empty():
			continue
		var name := tr("UI_PROLOGUE") if s["act"] == null else tr(s["act"].name_key)
		_list.add_child(UITheme.label("%s  (%d / %d)" % [name, seen.size(), s["scenes"].size()], 22, UITheme.ACCENT))
		for e in seen:
			_entry(tr(e["title"]) if e["map"] == "" else "%s – %s" % [tr(e["map"]), tr(e["title"])], e["scene"])
	if _list.get_children().all(func(c): return c.is_queued_for_deletion()):
		_list.add_child(UITheme.label(tr("UI_CHRONICLE_EMPTY"), 20, UITheme.MUTED, true))


## The music room: tracks heard in any savegame. Developers also see new files not heard yet.
static func known_tracks() -> Array:
	return Score.TRACKS.filter(func(k): return k in Unlock.heard_music or (Unlock.dev_tools_allowed() and AudioManager.own_music(k) != ""))


func _music_room() -> void:
	var known := known_tracks()
	_list.add_child(UITheme.label(tr("UI_MUSIC_HEARD") % [known.size(), Score.TRACKS.size()], 20, UITheme.MUTED, true))
	for key in known:
		var text := tr("TRACK_" + key.to_upper())
		if AudioManager.own_music(key) == "":
			text += "  " + tr("UI_MUSIC_PLACEHOLDER")
		var b := UITheme.button(text, 18, "ui_confirm")
		b.pressed.connect(func():
			AudioManager.play_music(key, GameState.faction_id)
			if key in Score.SONGS:
				_show_lyrics(key))
		_list.add_child(b)


# The sung words next to what they mean.
func _show_lyrics(key: String) -> void:
	var vb := UITheme.overlay(self, int(minf(860.0, get_viewport_rect().size.x - 80.0)))
	vb.add_child(UITheme.label(tr("TRACK_" + key.to_upper()), 26, UITheme.ACCENT))
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size = Vector2(0, minf(400.0, get_viewport_rect().size.y - 220.0))
	vb.add_child(scroll)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 24)
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(grid)
	var sung := tr(key.to_upper() + "_TEXT").split("\n")
	var meaning := tr(key.to_upper() + "_MEANING").split("\n")
	for i in sung.size():
		for part in [[sung[i], Color.WHITE], [meaning[i] if i < meaning.size() else "", UITheme.MUTED]]:
			var l := UITheme.label(part[0], 18, part[1], true)
			l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			l.size_flags_vertical = Control.SIZE_SHRINK_BEGIN   # a wrapped line keeps its partner on top
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
			grid.add_child(l)
	var close := UITheme.button(tr("UI_CLOSE"), 20)
	close.pressed.connect(UITheme.close_overlay.bind(vb))
	vb.add_child(close)


func _entry(text: String, scene: CutsceneData) -> void:
	var b := UITheme.button(text, 18, "ui_confirm")
	b.pressed.connect(func(): SceneRouter.replay_cutscene(scene, "chronicle"))
	_list.add_child(b)
