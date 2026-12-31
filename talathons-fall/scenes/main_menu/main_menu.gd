# Title screen: continue / new game / save slots / chronicle / settings / credits
# (+ performance test for measurements).
extends Control


# Painting behind the menu, darkened so that the buttons stay readable.
func _backdrop() -> void:
	var art := ArtLookup.find("res://assets/ui/main_menu")
	if art == null:
		return
	var r := TextureRect.new()
	r.texture = art
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	r.self_modulate = Color(0.42, 0.42, 0.42)
	UITheme.fill(r)
	add_child(r)
	move_child(r, 1)  # above the plain background, below the buttons


func _ready() -> void:
	var vb := UITheme.screen(self, 12)
	_backdrop()
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_child(UITheme.title(tr("UI_TITLE")))
	vb.add_child(UITheme.label(tr("UI_SUBTITLE"), 22, UITheme.MUTED))

	var col := UITheme.vbox(10)
	col.custom_minimum_size = Vector2(420, 0)
	col.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(col)

	if GameState.faction_id != "":
		var cont := UITheme.button(tr("UI_CONTINUE"), 26, "ui_confirm")
		cont.pressed.connect(func(): SceneRouter.goto("base"))
		col.add_child(cont)
		col.add_child(UITheme.label(tr("UI_SLOT") % SaveManager.slot + " · " + _slot_text(SaveManager.slot_info(SaveManager.slot)), 16, UITheme.MUTED))
	var new_game := UITheme.button(tr("UI_NEW_GAME"), 26, "ui_confirm")
	new_game.pressed.connect(_on_new_game)
	col.add_child(new_game)
	# two columns: the list must fit at 150 % UI scale as well
	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 10)
	grid.add_theme_constant_override("v_separation", 10)
	col.add_child(grid)
	var slots := UITheme.button(tr("UI_SLOTS"), 22)
	slots.pressed.connect(_slot_picker)
	slots.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_child(slots)
	if GameState.faction_id != "":
		var chronicle := UITheme.button(tr("UI_CHRONICLE"), 22)
		chronicle.pressed.connect(func(): SceneRouter.goto("chronicle"))
		chronicle.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		grid.add_child(chronicle)
	var settings := UITheme.button(tr("UI_SETTINGS"), 22)
	settings.pressed.connect(func(): SceneRouter.goto("settings"))
	settings.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_child(settings)
	var credits := UITheme.button(tr("UI_CREDITS"), 22)
	credits.pressed.connect(func(): SceneRouter.goto("credits"))
	credits.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_child(credits)
	var perf := UITheme.button(tr("UI_PERF_TEST"), 18)
	perf.pressed.connect(func(): SceneRouter.goto("perf_test"))
	perf.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_child(perf)

	var version := UITheme.label(_version_text(), 14, UITheme.MUTED)
	version.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	version.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	version.grow_vertical = Control.GROW_DIRECTION_BEGIN
	version.offset_right = -14
	version.offset_bottom = -8
	add_child(version)


func _version_text() -> String:
	return "v%s · %s" % [ProjectSettings.get_setting("application/config/version", ""),
		tr("UI_FULL_VERSION") if Unlock.is_full() else tr("UI_DEMO_VERSION")]


# Back key on the title screen: ask before leaving the app.
func on_back() -> bool:
	_confirm(tr("UI_QUIT_CONFIRM"), func(): get_tree().quit())
	return true


# ---------------------------------------------------------------------------
# Save slots
# ---------------------------------------------------------------------------
# A new game never overwrites: it takes the first free slot, else the player frees one.
func _on_new_game() -> void:
	var free := SaveManager.first_free_slot()
	if free > 0:
		_difficulty_picker(free)
	else:
		_slot_picker(tr("UI_SLOTS_FULL"))


func _slot_text(info: Dictionary) -> String:
	if info.is_empty():
		return tr("UI_SLOT_EMPTY")
	if info.get("broken", false):
		return tr("UI_SLOT_BROKEN")
	var f := ContentDB.get_faction(info["faction_id"])
	return "%s · %s · ★ %d · %s" % [tr(f.name_key) if f != null else info["faction_id"],
		tr(Enums.difficulty_name_key(info["difficulty"])), info["stars"], tr("UI_SLOT_MAPS") % info["cleared"]]


func _slot_picker(hint := "") -> void:
	var vb := UITheme.overlay(self, 640)
	vb.add_child(UITheme.label(tr("UI_SLOTS"), 28, UITheme.ACCENT))
	if hint != "":
		vb.add_child(UITheme.label(hint, 18, UITheme.TEXT, true))
	for n in range(1, SaveManager.SLOTS + 1):
		var info := SaveManager.slot_info(n)
		var slot := n
		var row := UITheme.hbox(8)
		vb.add_child(row)
		var text := tr("UI_SLOT") % n + ("  ◀" if n == SaveManager.slot and GameState.faction_id != "" else "")
		var b := UITheme.button(text + "\n" + (_slot_text(info) if not info.is_empty() else tr("UI_NEW_GAME")), 18, "ui_confirm")
		b.custom_minimum_size = Vector2(0, 68)
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.disabled = info.get("broken", false)
		b.pressed.connect(func():
			if info.is_empty():
				UITheme.close_overlay(vb)
				_difficulty_picker(slot)
			else:
				_load_slot(slot))
		row.add_child(b)
		if info.is_empty():
			continue
		var del := UITheme.button(tr("UI_DELETE"), 16)
		del.custom_minimum_size = Vector2(120, 68)
		del.pressed.connect(func():
			_confirm(tr("UI_SLOT_DELETE_CONFIRM") % [slot, _slot_text(info)], func():
				SaveManager.delete_slot(slot)
				SceneRouter.goto("main_menu")))
		row.add_child(del)
	var close := UITheme.button(tr("UI_CLOSE"), 20)
	close.pressed.connect(UITheme.close_overlay.bind(vb))
	vb.add_child(close)


func _load_slot(n: int) -> void:
	if n != SaveManager.slot or GameState.faction_id == "":
		if GameState.faction_id != "":
			SaveManager.save_game()
		SaveManager.select_slot(n)
		if not SaveManager.load_game():
			SceneRouter.goto("main_menu")
			return
	SceneRouter.goto("base")


# ---------------------------------------------------------------------------
# New game
# ---------------------------------------------------------------------------
# Easy / Normal / Hard. Hard needs a second confirmation: it can never be changed.
func _difficulty_picker(slot := 1) -> void:
	var vb := UITheme.overlay(self)
	vb.add_child(UITheme.label(tr("UI_DIFFICULTY"), 28, UITheme.ACCENT))
	for d in [Enums.Difficulty.EASY, Enums.Difficulty.NORMAL, Enums.Difficulty.HARD]:
		var b := UITheme.button(tr(Enums.difficulty_name_key(d)), 24, "ui_confirm")
		var diff: int = d
		b.pressed.connect(func():
			if diff == Enums.Difficulty.HARD:
				_confirm(tr("UI_DIFF_HARD_WARNING"), func(): _start(slot, diff))
			else:
				_start(slot, diff))
		vb.add_child(b)
	vb.add_child(UITheme.label(tr("UI_DIFF_HINT"), 16, UITheme.MUTED, true))
	var cancel := UITheme.button(tr("UI_CLOSE"), 20)
	cancel.pressed.connect(UITheme.close_overlay.bind(vb))
	vb.add_child(cancel)


# New game: straight into the faction prologue (tutorial) when there is one.
func _start(slot: int, diff: int) -> void:
	if GameState.faction_id != "":
		SaveManager.save_game()
	SaveManager.select_slot(slot)
	GameState.start_new_game("zireal", diff)
	SaveManager.save_game()
	var f := ContentDB.get_faction("zireal")
	if f != null and f.prologue != null:
		SceneRouter.goto_match(f.prologue)
	else:
		SceneRouter.goto("base")


func _confirm(text: String, on_yes: Callable) -> void:
	var vb := UITheme.overlay(self)
	vb.add_child(UITheme.label(text, 20, UITheme.TEXT, true))
	var row := UITheme.hbox(12)
	vb.add_child(row)
	var no := UITheme.button(tr("UI_CANCEL"), 22)
	no.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	no.pressed.connect(UITheme.close_overlay.bind(vb))
	row.add_child(no)
	var yes := UITheme.button(tr("UI_CONFIRM"), 22, "ui_confirm")
	yes.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	yes.pressed.connect(func():
		UITheme.close_overlay(vb)
		on_yes.call())
	row.add_child(yes)
