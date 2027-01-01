# Heroes & equipment (landscape): roster list left, details right. Picking an
# inventory item shows a live stat preview before it is equipped.
extends Control

var _hero_id := ""
var _slot := -1
var _preview_inst := ""
var _list: VBoxContainer
var _detail: VBoxContainer


func _ready() -> void:
	var vb := UITheme.screen(self, 10)
	var head := UITheme.header(tr("UI_SERVICE_HEROES"), "loadout" if GameState.pending_waveset != null else "base")
	head.add_child(CurrencyBar.new())
	vb.add_child(head)
	var body := UITheme.hbox(16)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(body)
	var ls := ScrollContainer.new()
	ls.custom_minimum_size = Vector2(300, 0)
	ls.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(ls)
	_list = UITheme.vbox(8)
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ls.add_child(_list)
	var ds := ScrollContainer.new()
	ds.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ds.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(ds)
	_detail = UITheme.vbox(10)
	_detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ds.add_child(_detail)
	var owned := GameState.get_owned()
	if not owned.is_empty():
		_hero_id = owned[0].id
	_rebuild()


func _rebuild() -> void:
	for ch in _list.get_children():
		ch.queue_free()
	for h in GameState.get_owned():
		var b := Button.new()
		b.toggle_mode = true
		b.button_pressed = h.id == _hero_id
		b.custom_minimum_size = Vector2(0, 64)
		b.icon = PlaceholderArt.face_of(h)
		UITheme.style_toggle(b, 52)
		b.icon_alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.text = "%s\n%s %d%%" % [tr(h.name_key), tr("UI_STAT_HP"), int(100.0 * GameState.hero_current_hp(h.id) / maxf(1.0, GameState.hero_max_hp(h.id)))]
		b.add_theme_font_size_override("font_size", 16)
		b.add_theme_color_override("font_color", Enums.tier_color(GameState.hero_tier(h.id)).lightened(0.3))
		b.pressed.connect(func():
			_hero_id = h.id
			_slot = -1
			_preview_inst = ""
			_rebuild())
		_list.add_child(b)
	_build_detail()


func _build_detail() -> void:
	for ch in _detail.get_children():
		ch.queue_free()
	var h := ContentDB.get_hero(_hero_id)
	if h == null:
		return
	var top := UITheme.hbox(16)
	_detail.add_child(top)
	var portrait := TextureRect.new()
	portrait.texture = PlaceholderArt.face_of(h)
	portrait.custom_minimum_size = Vector2(128, 128)
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	portrait.modulate = Enums.transform_color(GameState.get_transform(h.id))
	top.add_child(portrait)
	var info := UITheme.vbox(4)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(info)
	info.add_child(_left(UITheme.label(tr(h.name_key), 28, Enums.tier_color(GameState.hero_tier(h.id)).lightened(0.3))))
	info.add_child(_left(UITheme.label("%s · %s · %s %d / %d · %s" % [tr(Enums.tier_name_key(GameState.hero_tier(h.id))), tr(Enums.class_name_key(h.hero_class)),
		tr("UI_LEVEL"), GameState.hero_level(h.id), Progression.MAX_LEVEL, tr(Enums.transform_state_key(GameState.get_transform(h.id)))], 18, UITheme.MUTED)))
	info.add_child(_left(UITheme.label(tr("UI_PLACEMENT_PATH") if h.placement == Enums.Placement.PATH else tr("UI_PLACEMENT_EDGE"), 16, UITheme.MUTED)))
	if GameState.is_away(h.id):
		info.add_child(_left(UITheme.label(tr("UI_HERO_AWAY"), 18, UITheme.BAD)))
	var cost := GameState.heal_cost(h.id)
	if cost > 0:
		var heal := UITheme.button(tr("UI_HEAL_FOR") % cost, 18, "heal")
		heal.disabled = GameState.get_currency(GameState.GOLD) < cost
		heal.pressed.connect(func():
			GameState.heal(h.id)
			SaveManager.save_game()
			_rebuild())
		info.add_child(heal)

	_detail.add_child(_stats_grid(h))

	# Equipment
	_detail.add_child(_left(UITheme.label(tr("UI_EQUIPMENT"), 22, UITheme.ACCENT)))
	for slot in Enums.equip_slots():
		var row := UITheme.hbox(8)
		var name := UITheme.label(tr(Enums.equip_slot_name_key(slot)), 18)
		name.custom_minimum_size = Vector2(110, 0)
		name.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		row.add_child(name)
		var inst := GameState.equipped_item(h.id, slot)
		var tpl := GameState.item_template(inst)
		var cur := UITheme.button((tr(tpl.name_key) + "  " + _rolls_text(GameState.item_rolls(inst))) if tpl != null else tr("UI_EMPTY_SLOT"), 16)
		cur.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		cur.alignment = HORIZONTAL_ALIGNMENT_LEFT
		if tpl != null:
			cur.add_theme_color_override("font_color", Enums.rarity_color(tpl.rarity))
		var s: int = slot
		cur.pressed.connect(func():
			_slot = -1 if _slot == s else s
			_preview_inst = ""
			_build_detail())
		row.add_child(cur)
		if tpl != null:
			var off := UITheme.button(tr("UI_UNEQUIP"), 16, "equip")
			off.custom_minimum_size = Vector2(120, 44)
			off.pressed.connect(func():
				GameState.unequip(h.id, s)
				SaveManager.save_game()
				_rebuild())
			row.add_child(off)
		_detail.add_child(row)
		if _slot == slot:
			_detail.add_child(_inventory(h, slot))

	# Abilities + transform
	_detail.add_child(_left(UITheme.label(tr("UI_ABILITIES"), 22, UITheme.ACCENT)))
	if h.blood_rage > 0.0:
		_detail.add_child(_left(UITheme.label(tr("UI_BLOOD_RAGE") % int(round(h.blood_rage * 100.0)), 16, Color(1.0, 0.6, 0.5), true)))
	if h.burn_power > 0.0:
		_detail.add_child(_left(UITheme.label(tr("UI_BURN_HINT") % [int(round(h.burn_power * 100.0)), int(round(h.burn_time))], 16, Color(1.0, 0.7, 0.4), true)))
	for ab in GameState.hero_abilities(h.id):
		_detail.add_child(_left(UITheme.label("%s — %s" % [tr(ab.name_key), tr(ab.desc_key)], 16, UITheme.TEXT, true)))
	if h.passive != null:
		_detail.add_child(_left(UITheme.label(tr("UI_STAGE_BONUS") % [tr(h.passive.name_key), tr(h.passive.desc_key)], 16, Color(1.0, 0.85, 0.45), true)))
	if GameState.get_transform(h.id) == Enums.TransformState.NONE:
		var trow := UITheme.hbox(10)
		for t in [Enums.TransformState.NOBLE, Enums.TransformState.CORRUPT]:
			var eid := GameState.energy_id(t)
			var b := UITheme.button(tr("UI_TRANSFORM_" + ("NOBLE" if t == Enums.TransformState.NOBLE else "CORRUPT")) % [ContentDB.economy.transform_cost, tr("CURRENCY_" + eid.to_upper())], 16, "transform")
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			b.disabled = not GameState.can_transform(h.id, t)
			var tt: int = t
			b.pressed.connect(func():
				GameState.transform(h.id, tt)
				SaveManager.save_game()
				_rebuild())
			trow.add_child(b)
		_detail.add_child(trow)


func _inventory(h: HeroData, slot: int) -> Control:
	var box := UITheme.panel(Color(0.12, 0.11, 0.15))
	var vb := UITheme.vbox(6)
	box.add_child(vb)
	var items := GameState.inventory_for_slot(slot)
	if items.is_empty():
		vb.add_child(UITheme.label(tr("UI_NO_ITEMS"), 16, UITheme.MUTED))
		return box
	for inst in items:
		var tpl := GameState.item_template(inst)
		var b := UITheme.button("%s  %s" % [tr(tpl.name_key), _rolls_text(GameState.item_rolls(inst))], 16)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.add_theme_color_override("font_color", Enums.rarity_color(tpl.rarity))
		b.toggle_mode = true
		b.button_pressed = inst == _preview_inst
		b.pressed.connect(func():
			_preview_inst = inst if _preview_inst != inst else ""
			_build_detail())
		vb.add_child(b)
	if _preview_inst != "":
		var equip := UITheme.button(tr("UI_EQUIP"), 20, "equip")
		equip.pressed.connect(func():
			GameState.equip(h.id, slot, _preview_inst)
			_preview_inst = ""
			_slot = -1
			SaveManager.save_game()
			_rebuild())
		vb.add_child(equip)
	return box


func _stats_grid(h: HeroData) -> Control:
	var now := GameState.hero_stats(h.id)
	var pre := {}
	if _preview_inst != "" and _slot >= 0:
		var bonus := GameState.equipment_bonus(h.id)
		var old := GameState.item_rolls(GameState.equipped_item(h.id, _slot))
		var neu := GameState.item_rolls(_preview_inst)
		for k in bonus:
			bonus[k] = int(bonus[k]) - int(old.get(k, 0)) + int(neu.get(k, 0))
		pre = Progression.hero_stats(h, GameState.hero_level(h.id), GameState.get_transform(h.id), bonus, GameState.ascension_of(h.id))
	var grid := GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 18)
	var rows := [
		["UI_STAT_HP", "max_hp", false], ["UI_STAT_ATK", "attack", false], ["UI_STAT_DEF", "defense", false],
		["UI_STAT_SPEED", "attack_interval", true], ["UI_STAT_BLOCK", "block", false],
	]
	for r in rows:
		grid.add_child(_left(UITheme.label(tr(r[0]), 18, UITheme.MUTED)))
		var v = now[r[1]]
		var text := ("%.2f/s" % (1.0 / v)) if r[2] else str(v)
		if r[1] == "max_hp":
			text = "%d / %d" % [GameState.hero_current_hp(h.id), v]
		grid.add_child(_left(UITheme.label(text, 18)))
		if not pre.is_empty() and pre[r[1]] != v:
			var better: bool = pre[r[1]] < v if r[2] else pre[r[1]] > v
			var ptxt := ("%.2f/s" % (1.0 / pre[r[1]])) if r[2] else str(pre[r[1]])
			grid.add_child(_left(UITheme.label("→ " + ptxt, 18, UITheme.GOOD if better else UITheme.BAD)))
		else:
			grid.add_child(Control.new())
		grid.add_child(Control.new())
	grid.add_child(_left(UITheme.label(tr("UI_COST"), 18, UITheme.MUTED)))
	grid.add_child(_left(UITheme.label(str(h.deploy_cost), 18)))
	return grid


func _rolls_text(rolls: Dictionary) -> String:
	var parts: Array[String] = []
	for k in ["attack", "hp", "defense", "haste"]:
		var v := int(rolls.get(k, 0))
		if v != 0:
			parts.append(("+%d %% " % v + tr("UI_STAT_SPEED")) if k == "haste" else ("+%d %s" % [v, tr("UI_STAT_" + { "attack": "ATK", "hp": "HP", "defense": "DEF" }[k])]))
	return ", ".join(parts)


func _left(l: Label) -> Label:
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	return l
