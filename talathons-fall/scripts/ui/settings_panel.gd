# The settings rows, shared by the settings screen and the pause menu of a match.
# in_match leaves out what cannot change under a running map (language, difficulty, developer tools).
class_name SettingsPanel
extends GridContainer

var in_match := false


func _init(p_in_match := false) -> void:
	in_match = p_in_match


func _ready() -> void:
	columns = 2
	add_theme_constant_override("h_separation", 24)
	add_theme_constant_override("v_separation", 8 if in_match else 10)
	size_flags_horizontal = Control.SIZE_EXPAND | Control.SIZE_SHRINK_CENTER

	for bus in Settings.AUDIO_BUSES:
		var s := HSlider.new()
		s.min_value = 0.0
		s.max_value = 1.0
		s.step = 0.05
		s.value = Settings.get_volume(bus)
		s.custom_minimum_size = Vector2(360, 40)
		s.value_changed.connect(func(v): Settings.set_volume(bus, v))
		_row("UI_VOLUME_" + bus.to_upper(), s)

	var scales: Array = Settings.SCALE_PRESETS
	_row("UI_UI_SCALE", _options(scales.map(func(p): return "%d %%" % int(p * 100)),
		scales.find(Settings.window_scale), func(i): Settings.set_scale(scales[i])))
	if not in_match:
		_row("UI_LANGUAGE", _options(Settings.LOCALES.map(func(l): return l.to_upper()),
			Settings.LOCALES.find(Settings.locale), func(i):
				Settings.set_locale(Settings.LOCALES[i])
				SceneRouter.goto("settings")))
		_difficulty()
	var speeds: Array = Settings.SPEEDS
	_row("UI_MATCH_SPEED", _options(speeds.map(func(v): return "%d×" % int(v)),
		speeds.find(Settings.match_speed), func(i): Settings.set_match_speed(speeds[i])))
	_row("UI_SHOW_DAMAGE", _toggle(Settings.show_damage, Settings.set_show_damage))
	if not in_match:
		_row("UI_SHOW_HINTS", _toggle(Settings.show_hints, Settings.set_show_hints))
	_row("UI_AUTO_TOWER_ABILITIES", _toggle(Settings.auto_tower_abilities, Settings.set_auto_tower_abilities))
	if not in_match and Unlock.dev_tools_allowed() and GameState.faction_id != "":
		_dev_tools()


func _difficulty() -> void:
	if GameState.faction_id == "":
		return
	if not GameState.can_change_difficulty():
		_row("UI_DIFFICULTY", UITheme.label(tr("UI_DIFF_LOCKED"), 20, Color(1.0, 0.5, 0.4)))
		return
	var ids := [Enums.Difficulty.EASY, Enums.Difficulty.NORMAL]
	_row("UI_DIFFICULTY", _options([tr("UI_DIFF_EASY"), tr("UI_DIFF_NORMAL")], ids.find(GameState.difficulty), func(i):
		GameState.set_difficulty(ids[i])
		SaveManager.save_game()))


# Debug builds only: unlock the full version and skip through the campaign.
func _dev_tools() -> void:
	_row("UI_DEV_FULL", _toggle(Unlock.is_full(), Unlock.set_full))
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
	_row("UI_DEV_SKIP", skip)
	var endgame := UITheme.button(tr("UI_DEV_ENDGAME_OPEN"), 18)
	endgame.disabled = GameState.is_endgame_open()
	endgame.pressed.connect(func():
		GameState.dev_open_endgame()
		SaveManager.save_game()
		endgame.disabled = true
		label.call())
	_row("UI_DEV_ENDGAME", endgame)


func _row(key: String, control: Control) -> void:
	var l := UITheme.label(tr(key), 20 if in_match else 22)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	add_child(l)
	add_child(control)


func _options(texts: Array, selected: int, on_select: Callable) -> OptionButton:
	var o := OptionButton.new()
	for t in texts:
		o.add_item(t)
	o.selected = selected
	o.item_selected.connect(on_select)
	return o


func _toggle(value: bool, on_toggle: Callable) -> CheckButton:
	var c := CheckButton.new()
	c.button_pressed = value
	c.toggled.connect(on_toggle)
	return c
