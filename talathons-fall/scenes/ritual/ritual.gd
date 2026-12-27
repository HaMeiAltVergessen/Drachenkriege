# Galdur's citadel: St. Ohmear raises a hero by one tier (Champion -> Legend -> Myth).
# Heroes left, what the next step brings and costs on the right.
extends Control

var _hero_id := ""
var _list: VBoxContainer
var _detail: VBoxContainer


func _ready() -> void:
	if not GameState.is_endgame_open():
		SceneRouter.goto.call_deferred("base" if GameState.faction_id != "" else "main_menu")
		return
	var vb := UITheme.screen(self, 10)
	var head := UITheme.header(tr("UI_RITUAL"), "rift")
	head.add_child(CurrencyBar.new())
	vb.add_child(head)
	var body := UITheme.hbox(16)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(body)
	_list = _scroll(body, 1.0)
	_detail = _scroll(body, 2.2)
	_hero_id = heroes()[0].id
	_rebuild()


## Every person once (Etrusial and Liliana exist twice), the highest tiers last.
static func heroes() -> Array[HeroData]:
	var out: Array[HeroData] = []
	var seen := {}
	for h in GameState.get_owned():
		var pid := GameState.person_id(h.id)
		if not seen.has(pid):
			seen[pid] = true
			out.append(h)
	out.sort_custom(func(a, b): return GameState.hero_tier(a.id) < GameState.hero_tier(b.id) or (GameState.hero_tier(a.id) == GameState.hero_tier(b.id) and a.id < b.id))
	return out


func _scroll(parent: Control, stretch: float) -> VBoxContainer:
	var s := ScrollContainer.new()
	s.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	s.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.size_flags_stretch_ratio = stretch
	parent.add_child(s)
	var vb := UITheme.vbox(8)
	vb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	s.add_child(vb)
	return vb


func _rebuild() -> void:
	for ch in _list.get_children() + _detail.get_children():
		ch.queue_free()
	for h in heroes():
		var b := Button.new()
		b.toggle_mode = true
		b.button_pressed = h.id == _hero_id
		b.custom_minimum_size = Vector2(0, 64)
		b.icon = PlaceholderArt.token_of(h)
		UITheme.style_toggle(b, 52)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.text = "%s\n%s" % [tr(h.name_key), tr(Enums.tier_name_key(GameState.hero_tier(h.id)))]
		b.add_theme_font_size_override("font_size", 16)
		b.add_theme_color_override("font_color", Enums.tier_color(GameState.hero_tier(h.id)).lightened(0.3))
		b.pressed.connect(func():
			_hero_id = h.id
			_rebuild())
		_list.add_child(b)
	_build_detail(ContentDB.get_hero(_hero_id))


func _build_detail(h: HeroData) -> void:
	var tier := GameState.hero_tier(h.id)
	_detail.add_child(UITheme.label(tr(h.name_key), 30, Enums.tier_color(tier).lightened(0.3)))
	if tier >= Enums.HeroTier.MYTH:
		_detail.add_child(UITheme.label(tr("UI_RITUAL_TOP"), 20, UITheme.MUTED, true))
		if GameState.ascension_of(h.id) > 0:
			_ability(h.ability_myth)
		return
	_detail.add_child(UITheme.label("%s  →  %s" % [tr(Enums.tier_name_key(tier)), tr(Enums.tier_name_key(tier + 1))], 24, Enums.tier_color(tier + 1).lightened(0.2)))
	var steps := GameState.ascension_of(h.id)
	var now := GameState.hero_stats(h.id)
	var then := Progression.hero_stats(h, GameState.hero_level(h.id), GameState.get_transform(h.id), GameState.equipment_bonus(h.id), steps + 1)
	var grid := GridContainer.new()
	grid.columns = 3
	grid.add_theme_constant_override("h_separation", 24)
	grid.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_detail.add_child(grid)
	for r in [["UI_STAT_HP", "max_hp"], ["UI_STAT_ATK", "attack"], ["UI_STAT_DEF", "defense"]]:
		grid.add_child(UITheme.label(tr(r[0]), 20, UITheme.MUTED))
		grid.add_child(UITheme.label(str(now[r[1]]), 20))
		grid.add_child(UITheme.label("→ %d" % then[r[1]], 20, UITheme.GOOD))
	_detail.add_child(UITheme.label(tr("UI_RITUAL_ABILITY") % [tr(h.ability.name_key), int(round((Progression.ASCEND_POWER - 1.0) * 100.0)),
		int(round((1.0 - Progression.ASCEND_COOLDOWN) * 100.0))], 18, UITheme.TEXT, true))
	if tier + 1 == Enums.HeroTier.MYTH:
		_ability(h.ability_myth)
	else:
		_detail.add_child(UITheme.label(tr("UI_RITUAL_LATER") % tr(h.ability_myth.name_key), 16, UITheme.MUTED, true))
	var costs := GameState.ascend_costs(h.id)
	for c in costs:
		var have := GameState.get_currency(c)
		_detail.add_child(UITheme.label("%s  %d / %d" % [_currency_name(c, h), have, costs[c]], 20, UITheme.GOOD if have >= costs[c] else UITheme.BAD))
	var go := UITheme.button(tr("UI_RITUAL_START"), 24, "")
	go.disabled = not GameState.can_ascend(h.id)
	go.pressed.connect(_confirm.bind(h))
	_detail.add_child(go)


func _ability(ab: AbilityData) -> void:
	_detail.add_child(UITheme.label(tr("UI_RITUAL_NEW") % tr(ab.name_key), 20, UITheme.ACCENT, true))
	_detail.add_child(UITheme.label(tr(ab.desc_key), 17, UITheme.TEXT, true))


func _currency_name(c: String, h: HeroData) -> String:
	if c == GameState.material_id(h.faction_id):
		return tr(ContentDB.get_faction(h.faction_id).material_name_key)
	return tr("CURRENCY_" + c.to_upper())


func _confirm(h: HeroData) -> void:
	var vb := UITheme.overlay(self, 600)
	vb.add_child(UITheme.label(tr("UI_RITUAL_ASK") % tr(h.name_key), 22, UITheme.TEXT, true))
	var row := UITheme.hbox(12)
	vb.add_child(row)
	var no := UITheme.button(tr("UI_CANCEL"), 22)
	no.pressed.connect(UITheme.close_overlay.bind(vb))
	var yes := UITheme.button(tr("UI_RITUAL_START"), 22, "transform")
	yes.pressed.connect(func():
		UITheme.close_overlay(vb)
		_ascend(h))
	for b in [no, yes]:
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(b)


func _ascend(h: HeroData) -> void:
	if not GameState.ascend(h.id):
		return
	SaveManager.save_game()
	AudioManager.play_sfx("summon_rare")
	_rebuild()
	var tier := GameState.hero_tier(h.id)
	var flash := UITheme.background(Enums.tier_color(tier).lightened(0.5))
	add_child(flash)
	var word := UITheme.label("%s\n%s" % [tr(h.name_key), tr(Enums.tier_name_key(tier))], 56, Color.WHITE)
	word.add_theme_color_override("font_outline_color", Color.BLACK)
	word.add_theme_constant_override("outline_size", 12)
	word.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	word.mouse_filter = Control.MOUSE_FILTER_IGNORE
	UITheme.fill(word)
	add_child(word)
	var tw := create_tween()
	tw.tween_property(flash, "modulate:a", 0.0, 0.9)
	tw.tween_interval(0.6)
	tw.tween_property(word, "modulate:a", 0.0, 0.6)
	tw.tween_callback(func():
		flash.queue_free()
		word.queue_free())
