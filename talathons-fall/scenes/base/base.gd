# Faction base: continent with cities; each city offers services (heal, recruit,
# troop training, heroes, campaign). Applies idle gains + free regeneration on entry.
extends Control

var _faction: FactionData
var _map_area: Control
var _service_box: VBoxContainer
var _city: CityData


func _ready() -> void:
	if GameState.faction_id == "":
		SceneRouter.goto("main_menu")
		return
	_faction = ContentDB.get_faction(GameState.faction_id)
	if GameState.needs_side_choice():
		SceneRouter.goto.call_deferred("side_choice")
		return
	if SceneRouter.epilogue_due():
		SceneRouter.play_cutscenes.call_deferred([SceneRouter.epilogue()] as Array[CutsceneData], "credits")
		return
	GameState.check_endgame()
	var report := GameState.apply_elapsed(int(Time.get_unix_time_from_system()))
	if int(report["gold"]) > 0:
		GameState.last_idle_report = report
	SaveManager.save_game()

	var vb := UITheme.screen(self, 10)
	var head := UITheme.header(tr(_faction.name_key), "main_menu")
	if GameState.unlocked_factions.size() > 1:
		var sw := UITheme.button(tr("UI_SWITCH_CAMPAIGN"), 20)
		sw.pressed.connect(_campaign_picker)
		head.add_child(sw)
	var best := UITheme.button(tr("UI_BESTIARY"), 20)
	best.pressed.connect(func(): SceneRouter.goto("bestiary"))
	head.add_child(best)
	var settings := UITheme.button(tr("UI_SETTINGS"), 20)
	settings.pressed.connect(func(): SceneRouter.goto("settings"))
	head.add_child(settings)
	vb.add_child(head)
	vb.add_child(CurrencyBar.new())

	var body := UITheme.hbox(16)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(body)
	_map_area = ContinentMap.new()
	_map_area.faction = _faction
	_map_area.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_map_area.size_flags_stretch_ratio = 1.6
	body.add_child(_map_area)
	for c in _faction.cities:
		var b := UITheme.button(tr(c.name_key), 20)
		b.custom_minimum_size = Vector2(180, 48)
		if ArtLookup.map(_faction.id) != null:   # covers the name painted below it
			b.custom_minimum_size = Vector2(140, 44)
			for s in ["normal", "hover", "pressed"]:
				b.add_theme_stylebox_override(s, UITheme.stylebox(Color(0.10, 0.08, 0.08), UITheme.ACCENT, 1))
		b.set_meta("map_pos", c.map_pos)
		b.pressed.connect(_open_city.bind(c))
		_map_area.add_child(b)

	var side := UITheme.panel(UITheme.PANEL)
	side.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_child(side)
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	var column := UITheme.vbox(10)
	side.add_child(column)
	if GameState.is_endgame_open():
		var rift := UITheme.button(tr("MAP_RIFT_NAME"), 24, "ui_confirm")
		rift.add_theme_color_override("font_color", Color(0.72, 0.62, 1.0))
		rift.pressed.connect(func(): SceneRouter.goto("rift"))
		column.add_child(rift)
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	column.add_child(scroll)
	_service_box = UITheme.vbox(10)
	_service_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_service_box)

	GameState.currencies_changed.connect(_refresh)
	GameState.roster_changed.connect(_refresh)
	_open_city(_faction.cities[0] if not _faction.cities.is_empty() else null)
	if GameState.is_endgame_open() and not GameState.has_seen("endgame_open"):
		GameState.mark_dialog_seen("endgame_open")
		SaveManager.save_game()
		_show_merged()
	else:
		_show_idle_report()


# Once, right after the epilogue: the campaigns now share everything.
func _show_merged() -> void:
	var vb := UITheme.overlay(self, 640)
	vb.add_child(UITheme.label(tr("UI_MERGED_TITLE"), 26, UITheme.ACCENT))
	vb.add_child(UITheme.label(tr("UI_MERGED_TEXT"), 20, UITheme.TEXT, true))
	var close := UITheme.button(tr("UI_GOT_IT"), 22, "ui_confirm")
	close.pressed.connect(UITheme.close_overlay.bind(vb))
	vb.add_child(close)


# Lists every playable campaign; locked ones show why.
func _campaign_picker() -> void:
	var vb := UITheme.overlay(self)
	vb.add_child(UITheme.label(tr("UI_SWITCH_CAMPAIGN"), 26, UITheme.ACCENT))
	for f in ContentDB.playable_factions():
		var open := GameState.is_faction_unlocked(f.id)
		var text := tr(f.name_key) + ("" if open else "\n" + tr("UI_LOCK_FACTION"))
		var b := UITheme.button(text, 20, "ui_confirm")
		b.disabled = not open or f.id == GameState.faction_id
		var fid := f.id
		b.pressed.connect(func():
			GameState.switch_faction(fid)
			SaveManager.save_game()
			SceneRouter.goto("base"))
		vb.add_child(b)
	var close := UITheme.button(tr("UI_CLOSE"), 20)
	close.pressed.connect(UITheme.close_overlay.bind(vb))
	vb.add_child(close)


func _show_idle_report() -> void:
	var rep := GameState.last_idle_report
	if rep.is_empty() or int(rep.get("gold", 0)) <= 0:
		return
	GameState.last_idle_report = {}
	var hours := float(rep["seconds"]) / 3600.0
	var dlg := AcceptDialog.new()
	dlg.title = tr("UI_IDLE_TITLE")
	dlg.dialog_text = tr("UI_IDLE_TEXT") % [hours, int(rep["gold"]), int(rep["healed"])]
	add_child(dlg)
	dlg.popup_centered()


func _refresh() -> void:
	if is_inside_tree():
		_open_city(_city)


func _open_city(c: CityData) -> void:
	_city = c
	for ch in _service_box.get_children():
		ch.queue_free()
	if c == null:
		return
	_service_box.add_child(UITheme.label(tr(c.name_key), 28, UITheme.ACCENT))
	if not c.dialogs.is_empty():
		_dialog_service(c)
	for s in c.services:
		match s:
			Enums.CityService.HEAL: _heal_service()
			Enums.CityService.RECRUIT: _recruit_service()
			Enums.CityService.TRAINING: _training_service()
			Enums.CityService.HEROES: _nav_service("UI_SERVICE_HEROES", "heroes")
			Enums.CityService.CAMPAIGN: _nav_service("UI_SERVICE_CAMPAIGN", "campaign")


func _section(key: String) -> void:
	var l := UITheme.label(tr(key), 22)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_service_box.add_child(l)


func _nav_service(key: String, scene: String) -> void:
	var b := UITheme.button(tr(key), 24, "ui_confirm")
	b.pressed.connect(func(): SceneRouter.goto(scene))
	_service_box.add_child(b)


func _heal_service() -> void:
	_section("UI_SERVICE_HEAL")
	_service_box.add_child(UITheme.label(tr("UI_REGEN_HINT"), 16, UITheme.MUTED, true))
	var prow := UITheme.hbox(8)
	var stock := UITheme.label(tr("UI_POTION_STOCK") % GameState.potion_count(), 18)
	stock.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	stock.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	prow.add_child(stock)
	var price := GameState.economy().potion_price_gold
	var buy := UITheme.button(tr("UI_POTION_BUY") % price, 18, "potion")
	buy.custom_minimum_size = Vector2(190, 44)
	buy.disabled = GameState.get_currency(GameState.GOLD) < price
	buy.pressed.connect(func():
		GameState.buy_potion()
		SaveManager.save_game())
	prow.add_child(buy)
	_service_box.add_child(prow)
	for h in GameState.get_owned(_faction.id):
		var row := UITheme.hbox(8)
		var name := UITheme.label(tr(h.name_key), 18)
		name.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(name)
		var bar := ProgressBar.new()
		bar.custom_minimum_size = Vector2(140, 20)
		bar.max_value = GameState.hero_max_hp(h.id)
		bar.value = GameState.hero_current_hp(h.id)
		bar.show_percentage = false
		bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		row.add_child(bar)
		var cost := GameState.heal_cost(h.id)
		var b := UITheme.button(tr("UI_HEAL_FOR") % cost if cost > 0 else tr("UI_HEALTHY"), 18, "heal")
		b.custom_minimum_size = Vector2(150, 44)
		b.disabled = cost <= 0 or GameState.get_currency(GameState.GOLD) < cost
		b.pressed.connect(func():
			GameState.heal(h.id)
			SaveManager.save_game())
		row.add_child(b)
		var p := UITheme.button(tr("UI_POTION_USE"), 18, "potion")
		p.custom_minimum_size = Vector2(110, 44)
		p.disabled = cost <= 0 or GameState.potion_count() <= 0
		p.pressed.connect(func():
			GameState.use_potion_on(h.id)
			SaveManager.save_game())
		row.add_child(p)
		_service_box.add_child(row)


func _recruit_service() -> void:
	_section("UI_SERVICE_RECRUIT")
	var any := false
	for h in ContentDB.recruitable_heroes(_faction.id):
		if GameState.is_owned(h.id):
			continue
		any = true
		var row := UITheme.hbox(8)
		var tex := TextureRect.new()
		tex.texture = PlaceholderArt.face_of(h)
		tex.custom_minimum_size = Vector2(48, 48)
		tex.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tex.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		row.add_child(tex)
		var info := UITheme.label("%s\n%s · %s" % [tr(h.name_key), tr(Enums.tier_name_key(h.tier)), tr(Enums.class_name_key(h.hero_class))], 16)
		info.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(info)
		var price := "%d %s" % [h.recruit_gold, tr("CURRENCY_GOLD")]
		if h.recruit_material > 0:
			price += " + %d %s" % [h.recruit_material, tr(_faction.material_name_key)]
		var b := UITheme.button(price, 16, "summon")
		b.custom_minimum_size = Vector2(190, 48)
		b.disabled = not GameState.can_recruit(h.id)
		b.pressed.connect(func():
			if GameState.recruit(h.id):
				SaveManager.save_game())
		row.add_child(b)
		_service_box.add_child(row)
	if not any:
		_service_box.add_child(UITheme.label(tr("UI_RECRUIT_NONE"), 16, UITheme.MUTED, true))
	_service_box.add_child(UITheme.label(tr("UI_RECRUIT_HINT"), 14, UITheme.MUTED, true))


func _training_service() -> void:
	_section("UI_SERVICE_TRAINING")
	var eco := ContentDB.economy
	for b in _faction.barracks:
		var row := UITheme.hbox(8)
		var lvl := GameState.troop_level(b.id)
		var info := UITheme.label("%s\n%s %d / %d  (+%d %%)" % [tr(b.name_key), tr("UI_LEVEL"), lvl, eco.troop_max_level,
			int(round((GameState.troop_mult(b.id) - 1.0) * 100.0))], 16)
		info.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(info)
		var costs := GameState.troop_upgrade_costs(b.id)
		var price := "%d %s" % [costs.get(GameState.GOLD, 0), tr("CURRENCY_GOLD")]
		if costs.has(_faction.material_id):
			price += " + %d %s" % [costs[_faction.material_id], tr(_faction.material_name_key)]
		var btn := UITheme.button(price if lvl < eco.troop_max_level else tr("UI_MAXED"), 16, "level_up")
		btn.custom_minimum_size = Vector2(190, 48)
		btn.disabled = not GameState.can_upgrade_troop(b.id)
		btn.pressed.connect(func():
			if GameState.upgrade_troop(b.id):
				SaveManager.save_game()
				_refresh())
		row.add_child(btn)
		_service_box.add_child(row)


# Hub conversations: unseen ones are marked; they play as an overlay in the base.
func _dialog_service(c: CityData) -> void:
	_section("UI_SERVICE_TALK")
	for d in c.dialogs:
		if d == null or d.lines.is_empty() or (d.requires_cleared != "" and not GameState.is_cleared(d.requires_cleared)):
			continue
		var speaker := tr(d.lines[0].speaker_name_key)
		var b := UITheme.button((tr("UI_TALK_NEW") if not GameState.has_seen(d.id) else tr("UI_TALK")) % speaker, 18, "ui_confirm")
		b.pressed.connect(_play_dialog.bind(d))
		_service_box.add_child(b)


func _play_dialog(d: DialogData) -> void:
	var shade := UITheme.background(Color(0, 0, 0, 0.55))
	shade.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(shade)
	var box := DialogBox.new()
	shade.add_child(box)
	box.finished.connect(func():
		GameState.mark_dialog_seen(d.id)
		SaveManager.save_game()
		shade.queue_free()
		_refresh())
	box.play(d)
