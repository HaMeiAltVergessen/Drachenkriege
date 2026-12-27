# Pre-match loadout: heroes up to the map's hero_limit (fallen heroes cannot go)
# and the buildings (towers / barracks = troop types) to bring.
extends Control

const MAX_BUILDINGS := 4

var ws: WaveSet
var _team: Array[String] = []
var _buildings: Array[String] = []
var _potions := 0
var _hero_box: HFlowContainer
var _building_box: HFlowContainer
var _start: Button
var _count: Label


func _ready() -> void:
	ws = GameState.pending_waveset
	if ws == null:
		SceneRouter.goto("campaign")
		return
	var last := GameState.loadout_of(ws)
	for id in last["team_ids"]:
		if GameState.is_owned(id) and (ws.endless or not GameState.is_fallen(id)) and _team.size() < _limit() and _blocked_key(id) == "":
			_team.append(id)
	for id in last["loadout_buildings"]:
		if ContentDB.get_building(id) != null and _buildings.size() < MAX_BUILDINGS:
			_buildings.append(id)

	var vb := UITheme.screen(self, 12)
	vb.add_child(UITheme.header(tr("UI_LOADOUT") + " — " + tr(ws.name_key), "rift" if ws.endless else "campaign"))
	_count = UITheme.label("", 20)
	_count.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	vb.add_child(_count)
	var scroll := ScrollContainer.new()   # the endless map offers heroes and buildings of all campaigns
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(scroll)
	var lists := UITheme.vbox(12)
	lists.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(lists)
	_hero_box = HFlowContainer.new()
	_hero_box.add_theme_constant_override("h_separation", 10)
	_hero_box.add_theme_constant_override("v_separation", 10)
	lists.add_child(_hero_box)
	var bl := UITheme.label(tr("UI_LOADOUT_BUILDINGS") % MAX_BUILDINGS, 20)
	bl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	lists.add_child(bl)
	_building_box = HFlowContainer.new()
	_building_box.add_theme_constant_override("h_separation", 10)
	_building_box.add_theme_constant_override("v_separation", 10)
	lists.add_child(_building_box)
	vb.add_child(_potion_row())
	var row := UITheme.hbox(12)
	vb.add_child(row)
	var heroes := UITheme.button(tr("UI_SERVICE_HEROES"), 22)
	heroes.pressed.connect(func(): SceneRouter.goto("heroes"))
	row.add_child(heroes)
	_start = UITheme.button(tr("UI_START_MATCH"), 26, "ui_confirm")
	_start.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_start.pressed.connect(_on_start)
	row.add_child(_start)

	for h in GameState.get_owned(ws.faction_id):
		_hero_box.add_child(_hero_card(h))
	for f in ContentDB.factions_of(ws):
		for b in f.towers + f.barracks:
			_building_box.add_child(_building_card(b))
	_refresh()


# Guests take up slots of the hero limit.
func _limit() -> int:
	return maxi(0, ws.hero_limit() - ws.guest_heroes.size())


# Why an owned hero cannot be picked on this map ("" = fine).
func _blocked_key(id: String) -> String:
	if id in ws.absent_heroes:
		return "UI_HERO_AWAY_SHORT"
	for g in ws.guest_heroes:
		if g.id == id:
			return "UI_HERO_GUEST"
	return ""


func _hero_card(h: HeroData) -> Button:
	var b := Button.new()
	b.toggle_mode = true
	b.custom_minimum_size = Vector2(190, 110)
	b.icon = PlaceholderArt.token_of(h)
	UITheme.style_toggle(b, 72)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_LEFT
	var mx := GameState.hero_max_hp(h.id)
	var hp := mx if ws.endless else GameState.hero_current_hp(h.id)   # nobody brings wounds into the rift
	b.text = "%s\n%s · %s %d\n%s %d%%" % [tr(h.name_key), tr(Enums.class_name_key(h.hero_class)), tr("UI_LEVEL"),
		GameState.hero_level(h.id), tr("UI_STAT_HP"), int(100.0 * hp / maxf(1.0, mx))]
	b.add_theme_font_size_override("font_size", 15)
	b.button_pressed = h.id in _team
	b.add_theme_color_override("font_color", Enums.tier_color(GameState.hero_tier(h.id)).lightened(0.4))
	var blocked := _blocked_key(h.id)
	if blocked != "":
		b.disabled = true
		b.text += "\n" + tr(blocked)
	elif GameState.is_fallen(h.id) and not ws.endless:
		b.disabled = true
		b.tooltip_text = tr("UI_FALLEN_HINT")
		b.text += "\n" + tr("UI_FALLEN")
	b.set_meta("hero", h.id)
	b.toggled.connect(func(on):
		AudioManager.play_sfx("ui_click")
		if on and h.id not in _team:
			_drop_same_person(h.id)
			if _team.size() >= _limit():
				b.set_pressed_no_signal(false)
				return
			_team.append(h.id)
		elif not on:
			_team.erase(h.id)
		_refresh())
	return b


# Etrusial and Liliana exist in two campaigns, but only once in a team.
func _drop_same_person(id: String) -> void:
	for b in _hero_box.get_children():
		var other: String = b.get_meta("hero")
		if other != id and other in _team and GameState.person_id(other) == GameState.person_id(id):
			_team.erase(other)
			b.set_pressed_no_signal(false)


func _building_card(data: Resource) -> Button:
	var b := Button.new()
	b.toggle_mode = true
	b.custom_minimum_size = Vector2(200, 64)
	UITheme.style_toggle(b)
	b.text = "%s\n%s %d" % [tr(data.name_key), tr("UI_COST"), data.cost]
	b.add_theme_font_size_override("font_size", 15)
	b.button_pressed = data.id in _buildings
	b.toggled.connect(func(on):
		AudioManager.play_sfx("ui_click")
		if on and data.id not in _buildings:
			if _buildings.size() >= MAX_BUILDINGS:
				b.set_pressed_no_signal(false)
				return
			_buildings.append(data.id)
		elif not on:
			_buildings.erase(data.id)
		_refresh())
	return b


func _refresh() -> void:
	_count.text = tr("UI_LOADOUT_HEROES") % [_team.size(), _limit()]
	_start.disabled = _team.is_empty() and ws.guest_heroes.is_empty()


func _potion_max() -> int:
	return mini(GameState.economy().potion_loadout_max, GameState.potion_count())


# Healing potions to take along (0..max, defaults to as many as allowed).
func _potion_row() -> Control:
	_potions = _potion_max()
	var row := UITheme.hbox(10)
	var l := UITheme.label("", 20)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	var upd := func(): l.text = tr("UI_LOADOUT_POTIONS") % [_potions, _potion_max(), GameState.potion_count()]
	var minus := UITheme.button("−", 22)
	minus.custom_minimum_size = Vector2(52, 44)
	minus.pressed.connect(func():
		_potions = maxi(0, _potions - 1)
		upd.call())
	var plus := UITheme.button("+", 22)
	plus.custom_minimum_size = Vector2(52, 44)
	plus.pressed.connect(func():
		_potions = mini(_potion_max(), _potions + 1)
		upd.call())
	row.add_child(l)
	row.add_child(minus)
	row.add_child(plus)
	upd.call()
	return row


func _on_start() -> void:
	GameState.match_potions = _potions
	GameState.set_loadout(ws, _team, _buildings)
	SaveManager.save_game()
	SceneRouter.goto_match(ws)
