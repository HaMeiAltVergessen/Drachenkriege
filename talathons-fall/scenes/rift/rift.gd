# The gate to the endless map: records, start and the way to Galdur's citadel (ritual).
extends Control


func _ready() -> void:
	if not GameState.is_endgame_open():
		SceneRouter.goto.call_deferred("base" if GameState.faction_id != "" else "main_menu")
		return
	GameState.pending_waveset = null
	var vb := UITheme.screen(self, 14)
	var head := UITheme.header(tr("MAP_RIFT_NAME"), "base")
	head.add_child(CurrencyBar.new())
	vb.add_child(head)
	var row := UITheme.hbox(16)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(row)

	var left := _column(row)
	left.add_child(UITheme.label(tr("MAP_RIFT_SUB"), 20, UITheme.TEXT, true))
	left.add_child(UITheme.label(tr("UI_RIFT_RULES"), 17, UITheme.MUTED, true))
	var r := GameState.rift
	left.add_child(UITheme.label(tr("UI_RIFT_BEST") % int(r["best"]), 28, UITheme.ACCENT))
	if int(r["runs"]) > 0:
		left.add_child(UITheme.label(tr("UI_RIFT_LAST") % [int(r["last"]), int(r["runs"])], 18, UITheme.MUTED))
	var start := UITheme.button(tr("UI_RIFT_ENTER"), 26, "ui_confirm")
	start.pressed.connect(func(): SceneRouter.goto_loadout(ContentDB.rift))
	left.get_meta("footer").add_child(start)

	var right := _column(row)
	right.add_child(UITheme.label(tr("UI_CITADEL"), 26, UITheme.ACCENT))
	right.add_child(UITheme.label(tr("UI_CITADEL_TEXT"), 18, UITheme.TEXT, true))
	var ritual := UITheme.button(tr("UI_RITUAL"), 24, "ui_confirm")
	ritual.pressed.connect(func(): SceneRouter.play_cutscenes([load(SceneRouter.RITUAL_INTRO_PATH)] as Array[CutsceneData], "ritual"))
	right.get_meta("footer").add_child(ritual)


# A panel with scrolling text; its button goes into the "footer", which stays in view.
func _column(row: Control) -> VBoxContainer:
	var p := UITheme.panel()
	p.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(p)
	var m := UITheme.margin(16)
	p.add_child(m)
	var footer := UITheme.vbox(12)
	m.add_child(footer)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	footer.add_child(scroll)
	var vb := UITheme.vbox(14)
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(vb)
	vb.set_meta("footer", footer)
	return vb
