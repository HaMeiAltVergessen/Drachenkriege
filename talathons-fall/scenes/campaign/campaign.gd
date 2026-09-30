# Campaign map: acts of the active faction with their maps (cleared / open / locked).
extends Control


func _ready() -> void:
	var f := ContentDB.get_faction(GameState.faction_id)
	var vb := UITheme.screen(self, 12)
	vb.add_child(UITheme.header(tr("UI_SERVICE_CAMPAIGN") + " — " + (tr(f.name_key) if f != null else ""), "base"))
	if f == null:
		return
	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vb.add_child(scroll)
	var list := UITheme.vbox(16)
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	var side := GameState.chosen_side(f.id)
	for a in f.acts:
		if a.act_number == 3 and side != Enums.ActVariant.NONE and a.variant != side:
			continue   # only the chosen act-3 branch once decided
		var panel := UITheme.panel(UITheme.PANEL)
		list.add_child(panel)
		var pv := UITheme.vbox(8)
		panel.add_child(pv)
		var title := UITheme.label(tr(a.name_key), 24, UITheme.ACCENT)
		title.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		pv.add_child(title)
		if a.maps.is_empty():
			pv.add_child(UITheme.label(tr("UI_ACT_COMING"), 18, UITheme.MUTED, true))
			continue
		var row := HFlowContainer.new()
		row.add_theme_constant_override("h_separation", 10)
		row.add_theme_constant_override("v_separation", 10)
		pv.add_child(row)
		for i in a.maps.size():
			row.add_child(_map_button(a.maps[i], i + 1))
		if not a.demo_playable and not GameState.full_unlocked:
			pv.add_child(UITheme.label(tr("UI_DEMO_END"), 16, UITheme.MUTED, true))


func _map_button(ws: WaveSet, n: int) -> Button:
	var reason := GameState.map_lock_reason(ws)
	var done := GameState.is_cleared(ws.id)
	var text := "%d. %s" % [n, tr(ws.name_key)]
	if done:
		text += "  ✓"
	elif reason != "":
		text += "\n" + tr(reason)
	if ws.is_boss:
		text = "★ " + text
	var b := UITheme.button(text, 18, "ui_confirm")
	b.custom_minimum_size = Vector2(240, 72)
	b.disabled = reason != ""
	b.pressed.connect(func(): SceneRouter.goto_loadout(ws))
	return b
