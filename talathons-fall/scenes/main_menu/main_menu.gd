# Title screen: continue / new game / settings (+ performance test for measurements).
extends Control


func _ready() -> void:
	var vb := UITheme.screen(self, 16)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_child(UITheme.title(tr("UI_TITLE")))
	vb.add_child(UITheme.label(tr("UI_SUBTITLE"), 22, UITheme.MUTED))

	var col := UITheme.vbox(12)
	col.custom_minimum_size = Vector2(420, 0)
	col.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(col)

	if GameState.faction_id != "":
		var cont := UITheme.button(tr("UI_CONTINUE"), 26, "ui_confirm")
		cont.pressed.connect(func(): SceneRouter.goto("base"))
		col.add_child(cont)
	var new_game := UITheme.button(tr("UI_NEW_GAME"), 26, "ui_confirm")
	new_game.pressed.connect(_on_new_game)
	col.add_child(new_game)
	var settings := UITheme.button(tr("UI_SETTINGS"), 24)
	settings.pressed.connect(func(): SceneRouter.goto("settings"))
	col.add_child(settings)
	var perf := UITheme.button(tr("UI_PERF_TEST"), 20)
	perf.pressed.connect(func(): SceneRouter.goto("perf_test"))
	col.add_child(perf)


func _on_new_game() -> void:
	if GameState.faction_id != "":
		_confirm(tr("UI_OVERWRITE_SAVE"), _difficulty_picker)
	else:
		_difficulty_picker()


# Easy / Normal / Hard. Hard needs a second confirmation: it can never be changed.
func _difficulty_picker() -> void:
	var shade := _overlay()
	var vb: VBoxContainer = shade.get_meta("box")
	vb.add_child(UITheme.label(tr("UI_DIFFICULTY"), 28, UITheme.ACCENT))
	for d in [Enums.Difficulty.EASY, Enums.Difficulty.NORMAL, Enums.Difficulty.HARD]:
		var b := UITheme.button(tr(Enums.difficulty_name_key(d)), 24, "ui_confirm")
		var diff: int = d
		b.pressed.connect(func():
			if diff == Enums.Difficulty.HARD:
				_confirm(tr("UI_DIFF_HARD_WARNING"), func(): _start(diff))
			else:
				_start(diff))
		vb.add_child(b)
	vb.add_child(UITheme.label(tr("UI_DIFF_HINT"), 16, UITheme.MUTED, true))
	var cancel := UITheme.button(tr("UI_CLOSE"), 20)
	cancel.pressed.connect(shade.queue_free)
	vb.add_child(cancel)


# New game: straight into the faction prologue (tutorial) when there is one.
func _start(diff: int) -> void:
	GameState.start_new_game("zireal", diff)
	SaveManager.save_game()
	var f := ContentDB.get_faction("zireal")
	if f != null and f.prologue != null:
		SceneRouter.goto_match(f.prologue)
	else:
		SceneRouter.goto("base")


func _confirm(text: String, on_yes: Callable) -> void:
	var shade := _overlay()
	var vb: VBoxContainer = shade.get_meta("box")
	vb.add_child(UITheme.label(text, 20, UITheme.TEXT, true))
	var row := UITheme.hbox(12)
	vb.add_child(row)
	var no := UITheme.button(tr("UI_CANCEL"), 22)
	no.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	no.pressed.connect(shade.queue_free)
	row.add_child(no)
	var yes := UITheme.button(tr("UI_CONFIRM"), 22, "ui_confirm")
	yes.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	yes.pressed.connect(func():
		shade.queue_free()
		on_yes.call())
	row.add_child(yes)


func _overlay() -> Control:
	var shade := UITheme.background(Color(0, 0, 0, 0.65))
	shade.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(shade)
	var panel := UITheme.panel(UITheme.PANEL, UITheme.ACCENT, 2)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	panel.custom_minimum_size = Vector2(520, 0)
	panel.offset_left = -260
	panel.offset_right = 260
	panel.offset_top = -180
	shade.add_child(panel)
	var vb := UITheme.vbox(12)
	var m := UITheme.margin(20)
	m.add_child(vb)
	panel.add_child(m)
	shade.set_meta("box", vb)
	return shade
