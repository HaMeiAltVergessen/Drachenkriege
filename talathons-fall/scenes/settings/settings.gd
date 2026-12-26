# Settings: volumes, UI scale, language, tower-ability automation.
extends Control


func _ready() -> void:
	var vb := UITheme.screen(self, 14)
	vb.add_child(UITheme.header(tr("UI_SETTINGS"), "main_menu" if GameState.faction_id == "" else "base"))

	var grid := GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override("h_separation", 24)
	grid.add_theme_constant_override("v_separation", 14)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(grid)

	for bus in Settings.AUDIO_BUSES:
		grid.add_child(_row_label(tr("UI_VOLUME_" + bus.to_upper())))
		var s := HSlider.new()
		s.min_value = 0.0
		s.max_value = 1.0
		s.step = 0.05
		s.value = Settings.get_volume(bus)
		s.custom_minimum_size = Vector2(360, 40)
		s.value_changed.connect(func(v): Settings.set_volume(bus, v))
		grid.add_child(s)

	grid.add_child(_row_label(tr("UI_UI_SCALE")))
	var scale_opt := OptionButton.new()
	for p in Settings.SCALE_PRESETS:
		scale_opt.add_item("%d %%" % int(p * 100))
	scale_opt.selected = Settings.SCALE_PRESETS.find(Settings.window_scale)
	scale_opt.item_selected.connect(func(i): Settings.set_scale(Settings.SCALE_PRESETS[i]))
	grid.add_child(scale_opt)

	grid.add_child(_row_label(tr("UI_LANGUAGE")))
	var lang := OptionButton.new()
	for l in Settings.LOCALES:
		lang.add_item(l.to_upper())
	lang.selected = Settings.LOCALES.find(Settings.locale)
	lang.item_selected.connect(func(i):
		Settings.set_locale(Settings.LOCALES[i])
		SceneRouter.goto("settings"))
	grid.add_child(lang)

	if GameState.faction_id != "":
		grid.add_child(_row_label(tr("UI_DIFFICULTY")))
		if GameState.can_change_difficulty():
			var diff := OptionButton.new()
			diff.add_item(tr("UI_DIFF_EASY"), Enums.Difficulty.EASY)
			diff.add_item(tr("UI_DIFF_NORMAL"), Enums.Difficulty.NORMAL)
			diff.selected = diff.get_item_index(GameState.difficulty)
			diff.item_selected.connect(func(i):
				GameState.set_difficulty(diff.get_item_id(i))
				SaveManager.save_game())
			grid.add_child(diff)
		else:
			grid.add_child(UITheme.label(tr("UI_DIFF_LOCKED"), 20, Color(1.0, 0.5, 0.4)))

	grid.add_child(_row_label(tr("UI_SHOW_HINTS")))
	var hints := CheckButton.new()
	hints.button_pressed = Settings.show_hints
	hints.toggled.connect(func(v): Settings.set_show_hints(v))
	grid.add_child(hints)

	grid.add_child(_row_label(tr("UI_AUTO_TOWER_ABILITIES")))
	var auto := CheckButton.new()
	auto.button_pressed = Settings.auto_tower_abilities
	auto.toggled.connect(func(v): Settings.set_auto_tower_abilities(v))
	grid.add_child(auto)

	if OS.is_debug_build() and GameState.faction_id != "":
		_dev_tools(grid)


# Debug builds only: unlock the full version and skip through the campaign.
func _dev_tools(grid: GridContainer) -> void:
	grid.add_child(_row_label(tr("UI_DEV_FULL")))
	var full := CheckButton.new()
	full.button_pressed = GameState.full_unlocked
	full.toggled.connect(func(v):
		GameState.full_unlocked = v
		SaveManager.save_game())
	grid.add_child(full)
	grid.add_child(_row_label(tr("UI_DEV_SKIP")))
	var skip := UITheme.button("", 18)
	var label := func():
		var ws := GameState.next_story_map()
		skip.disabled = ws == null or GameState.needs_side_choice()
		skip.text = tr("UI_DEV_SKIP_NONE") if skip.disabled else tr("UI_DEV_SKIP_MAP") % tr(ws.name_key)
	skip.pressed.connect(func():
		GameState.dev_clear_next_map()
		SaveManager.save_game()
		label.call())
	label.call()
	grid.add_child(skip)

func _row_label(text: String) -> Label:
	var l := UITheme.label(text, 22)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	return l
