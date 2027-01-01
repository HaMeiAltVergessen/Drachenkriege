# The playable map: MatchSim (rules) + MatchWorld (visuals) + HUD. Input comes
# from InputRouter: tap = select/deploy, long-press = retreat hero.
extends Node2D

const QUICKTEST_CFG := "user://quicktest.cfg"

var ws: WaveSet
var sim: MatchSim
var world: MatchWorld
var speed := 1.0
var clock := SimClock.new()
var paused := false
var ended := false
var quicktest := false

## Card chosen in the deploy bar: { "kind": "hero"|"building", "id": String, "data": Resource }
var _card: Dictionary = {}
## Selected hero (SimUnit) or building (SimBuilding).
var _selected: Object = null

var _res_label: Label
var _lives_label: Label
var _wave_label: Label
var _next_btn: Button
var _speed_btn: Button
var _pause_btn: Button
var _toast: Label
## Waits until the arrival dialog is over, which introduces the guest.
var _arrival := ""
var _toast_tween: Tween
var _cards: Dictionary = {}   # id -> { "button", "hp", "info" }
var _sel_panel: PanelContainer
var _sel_title: Label
var _sel_info: Label
var _sel_buttons: VBoxContainer
var _pause_menu: Control
var _pause_blessings: Label
var _end_overlay: Control
## Leaves the finished match (button and back key).
var _leave := Callable()
var _hud_blockers: Array[Control] = []
var _boss_box: HBoxContainer
## Living boss -> { "box", "name", "bar" }; several bosses share the width.
var _bosses: Dictionary = {}
var _dialog_root: Control
## Story dialogs waiting to be shown (several can fire in one step).
var _story_queue: Array[DialogData] = []
var _story_playing := false
var tut: TutorialRunner = null
var _hint_panel: PanelContainer
var _hint_speaker: Label
var _hint_text: Label
var _hint_ok: Button
var _hint_arrow: Label
var _hint_target: Control = null


func _ready() -> void:
	ws = GameState.pending_waveset
	if ws == null:
		ws = _quicktest_waveset()
	if ws == null:
		SceneRouter.goto("base")
		return
	sim = MatchSim.new()
	sim.setup(ws, _hero_entries(), ContentDB.target_rules)
	sim.auto_tower_abilities = Settings.auto_tower_abilities
	sim.enemy_hp_mult = ContentDB.economy.hp_mult(GameState.difficulty)
	sim.enemy_attack_mult = ContentDB.economy.attack_mult(GameState.difficulty)
	sim.potions = mini(GameState.match_potions, GameState.potion_count())
	sim.potion_heal_ratio = ContentDB.economy.potion_heal_ratio
	sim.allowed_buildings.assign(GameState.loadout_of(ws)["loadout_buildings"])
	if ws.endless:
		sim.enemy_hp_mult = 1.0   # the rift is the same for everyone
		sim.enemy_attack_mult = 1.0
		sim.setup_endless(ContentDB.get_roster(ws.enemy_faction_id), ContentDB.blessings.values(), randi())
		sim.blessing_offered.connect(_on_blessing_offered)
		sim.favour_won.connect(_on_favour)
		GameState.start_rift()
	for bid in ContentDB.barracks:
		sim.troop_mults[bid] = GameState.troop_mult(bid)
	var buildings := []
	for f in ContentDB.factions_of(ws):
		buildings.append_array((f.towers + f.barracks).filter(func(b): return sim.allowed_buildings.is_empty() or b.id in sim.allowed_buildings))
	MatchWorld.preload_art(sim, buildings)
	world = MatchWorld.new()
	add_child(world)
	world.start(sim)
	world.popups = Settings.show_damage
	sim.ended.connect(_on_ended)
	sim.wave_started.connect(_on_wave_started)
	sim.lives_changed.connect(func(_l): _flash_lives())
	sim.boss_spawned.connect(_on_boss_spawned)
	sim.boss_phase_changed.connect(_on_boss_phase)
	sim.boss_ability_used.connect(_on_boss_ability)
	sim.story_event.connect(_on_story_event)
	sim.potion_used.connect(func(_id, _a): AudioManager.play_sfx("potion"))
	sim.hero_overload.connect(_on_overload)
	sim.unit_removed.connect(func(u, why):
		if why == "fled":
			AudioManager.play_sfx("boss_fled")
			_toast_text(tr("UI_BOSS_FLED") % tr(u.display_name_key()), 3.0))
	sim.guests_left.connect(func(_ids): _toast_text(tr("UI_GUESTS_LEFT"), 3.0))
	sim.guests_arrived.connect(func(ids):
		AudioManager.play_sfx("guest_arrive")
		_arrival = tr("UI_GUEST_ARRIVED") % ", ".join(PackedStringArray(ids.map(func(id): return tr(sim.heroes[id]["data"].name_key))))
		_announce_arrival.call_deferred())
	_build_hud()
	InputRouter.tapped.connect(_on_tap)
	InputRouter.long_pressed.connect(_on_long_press)
	Settings.changed.connect(_on_settings_changed)
	_play_battle_music()
	AudioManager.set_muffled("prep", true)   # opens with the first wave
	AudioManager.play_ambience(Score.map_ambience(ws))
	if not ws.tutorial.is_empty() and Settings.show_hints:
		_start_tutorial()   # always at 1x
	else:
		_set_speed(Settings.match_speed)
		_toast_text(tr("UI_PREP_HINT"), 4.0)


# ---------------------------------------------------------------------------
# Tutorial hints
# ---------------------------------------------------------------------------
func _start_tutorial() -> void:
	tut = TutorialRunner.new()
	tut.setup(ws.tutorial)
	tut.step_shown.connect(_show_hint)
	tut.step_done.connect(func(_s): _hide_hint())
	tut.finished.connect(_hide_hint)
	sim.wave_started.connect(func(i):
		if i == 0:
			tut.notify(Enums.TutorialUntil.START_WAVES))
	sim.ability_used.connect(func(src, _ab, _at):
		if src is SimUnit:
			tut.notify(Enums.TutorialUntil.ABILITY))
	sim.building_upgraded.connect(func(_b): tut.notify(Enums.TutorialUntil.UPGRADE))


func _tut_notify(action: int) -> void:
	if tut != null:
		tut.notify(action)


func _show_hint(st: TutorialStep) -> void:
	_hint_speaker.text = tr(st.speaker_key) if st.speaker_key != "" else ""
	_hint_speaker.visible = st.speaker_key != ""
	_hint_text.text = tr(st.text_key)
	_hint_ok.visible = st.until == Enums.TutorialUntil.ACK
	_hint_panel.visible = true
	FX.punch(_hint_panel, 1.05)
	_hint_target = _focus_control(st)


func _hide_hint() -> void:
	_hint_panel.visible = false
	_hint_target = null
	_hint_arrow.visible = false


func _focus_control(st: TutorialStep) -> Control:
	match st.focus:
		Enums.TutorialFocus.HERO_CARD, Enums.TutorialFocus.BUILDING_CARD:
			var want_hero := st.focus == Enums.TutorialFocus.HERO_CARD
			for id in _cards:
				var c: Dictionary = _cards[id]
				if (c["card"]["kind"] == "hero") == want_hero and (st.focus_id == "" or id == st.focus_id):
					return c["button"]
		Enums.TutorialFocus.NEXT_WAVE:
			return _next_btn
		Enums.TutorialFocus.SELECTION:
			return _sel_panel
	return null


# A bobbing arrow above the focused control.
func _place_hint_arrow() -> void:
	var show := _hint_target != null and _hint_target.is_visible_in_tree()
	_hint_arrow.visible = show
	if not show:
		return
	var r := _hint_target.get_global_rect()
	var bob := sin(Time.get_ticks_msec() / 160.0) * 6.0
	var above := r.position.y > 200.0
	_hint_arrow.text = "▼" if above else "▲"
	_hint_arrow.position = Vector2(r.position.x + r.size.x * 0.5 - 20.0,
		(r.position.y - 46.0 if above else r.end.y + 4.0) + bob)


func _exit_tree() -> void:
	if sim != null:
		sim.dispose()


func _hero_entries() -> Array:
	var out := []
	var limit := ws.hero_limit()
	for g in ws.guest_heroes:
		var abilities: Array[AbilityData] = []
		if g.ability != null:
			abilities.append(g.ability)
		out.append({ "id": g.id, "data": g, "stats": Progression.hero_stats(g, ws.guest_level, Enums.TransformState.NONE, {}),
			"abilities": abilities, "guest": true })
	for id in GameState.loadout_of(ws)["team_ids"]:
		var h := ContentDB.get_hero(id)
		if h == null or out.size() >= limit or ws.guest_heroes.has(h) or id in ws.absent_heroes:
			continue
		out.append({ "id": id, "data": h, "stats": GameState.hero_stats(id),
			"hp": GameState.hero_max_hp(id) if ws.endless else GameState.hero_current_hp(id), "abilities": GameState.hero_abilities(id) })
	return out


# Editor "Schnelltest" / F6: no hand-over state -> temporary game with the whole roster.
func _quicktest_waveset() -> WaveSet:
	var path := ""
	var cfg := ConfigFile.new()
	if cfg.load(QUICKTEST_CFG) == OK:
		path = str(cfg.get_value("quicktest", "waveset", ""))
	var qws: WaveSet = load(path) if path != "" and ResourceLoader.exists(path) else ContentDB.get_waveset("zir_a1_01")
	if qws == null:
		return null
	quicktest = true
	GameState.start_new_game(qws.faction_id)
	var team: Array[String] = []
	for h in ContentDB.heroes_of(qws.faction_id):
		if h.tier != Enums.HeroTier.MYTH:
			GameState.own(h.id)
			team.append(h.id)
	GameState.set_team(team, qws.hero_limit())
	return qws


func _process(delta: float) -> void:
	if sim == null:
		return
	if tut != null:
		tut.update(sim)
		_place_hint_arrow()
	if not paused and not ended and not (tut != null and tut.wants_pause()):
		clock.add(delta, speed)
		while not paused and clock.take():   # a story or a blessing stops the clock at once
			sim.step(SimClock.STEP)
		world.alpha = clock.alpha()
	_update_hud()


# ---------------------------------------------------------------------------
# Input
# ---------------------------------------------------------------------------
func _on_tap(p: Vector2) -> void:
	if ended or paused or _over_hud(p):
		return
	var cell := world.cell_at_screen(p)
	if not _card.is_empty():
		_try_place(cell)
		return
	var hero := sim.hero_at(cell)
	if hero != null:
		_select(hero)
		return
	var b := sim.building_at(cell)
	if b != null:
		_select(b)
		return
	var e := sim.enemy_near(world.map.grid.to_grid(world.screen_to_world(p)), 0.6)
	if e != null:
		_select(e)
		return
	_select(null)


func _on_long_press(p: Vector2) -> void:
	if ended or paused or _over_hud(p):
		return
	var hero := sim.hero_at(world.cell_at_screen(p))
	if hero != null:
		_retreat(hero)


func _try_place(cell: Vector2i) -> void:
	var err: int
	if _card["kind"] == "hero":
		err = sim.can_deploy_hero(_card["id"], cell)
		if err == MatchSim.DeployError.OK:
			_select(sim.deploy_hero(_card["id"], cell))
	else:
		err = sim.can_build(_card["data"], cell)
		if err == MatchSim.DeployError.OK:
			_select(sim.build(_card["data"], cell))
	if err == MatchSim.DeployError.OK:
		AudioManager.play_sfx("ui_confirm")
		_tut_notify(Enums.TutorialUntil.DEPLOY_HERO if _card["kind"] == "hero" else Enums.TutorialUntil.BUILD)
		_set_card({})
	elif err == MatchSim.DeployError.TILE_KIND:
		_set_card({})   # tapping elsewhere cancels placement
	else:
		_toast_text(tr(_error_key(err)))


func _error_key(err: int) -> String:
	match err:
		MatchSim.DeployError.COST: return "UI_ERR_COST"
		MatchSim.DeployError.OCCUPIED: return "UI_ERR_OCCUPIED"
		MatchSim.DeployError.LIMIT: return "UI_ERR_LIMIT"
		MatchSim.DeployError.COOLDOWN: return "UI_ERR_COOLDOWN"
		MatchSim.DeployError.FALLEN: return "UI_ERR_FALLEN"
		MatchSim.DeployError.ALREADY_DEPLOYED: return "UI_ERR_DEPLOYED"
		MatchSim.DeployError.NOT_ALLOWED: return "UI_ERR_NOT_ALLOWED"
		MatchSim.DeployError.MAX_LEVEL: return "UI_MAX_LEVEL"
	return "UI_ERR_TILE"


func _retreat(hero: SimUnit) -> void:
	var refund := sim.retreat(hero)
	_toast_text(tr("UI_RETREATED") % refund)
	_tut_notify(Enums.TutorialUntil.RETREAT)
	if _selected == hero:
		_select(null)


func _upgrade_hero(u: SimUnit) -> void:
	if not sim.upgrade_hero(u):
		_toast_text(tr(_error_key(sim.can_upgrade_hero(u))))


func _upgrade(b: SimBuilding) -> void:
	if not sim.upgrade(b):
		_toast_text(tr(_error_key(sim.can_upgrade(b))))
	_update_selection_panel()


# Asks once more on the button itself: a slip of the finger must not cost a tower.
func _demolish(b: SimBuilding, btn: Button) -> void:
	if not btn.has_meta("armed"):
		btn.set_meta("armed", true)
		btn.text = tr("UI_DEMOLISH_SURE")
		var tw := btn.create_tween()   # ends with the button
		tw.tween_interval(3.0)
		tw.tween_callback(func():
			btn.remove_meta("armed")
			_update_selection_panel())
		return
	if not b.alive or sim.phase == MatchSim.Phase.ENDED:
		return
	_toast_text(tr("UI_DEMOLISHED") % sim.demolish(b))
	_select(null)


func _set_card(card: Dictionary) -> void:
	if not card.is_empty() and not _card.is_empty() and card["id"] == _card["id"]:
		card = {}   # tapping the same card again cancels
	_card = card
	if not card.is_empty():
		_select(null)
	for id in _cards:
		_cards[id]["button"].button_pressed = not card.is_empty() and id == card["id"]
	_refresh_highlight()


func _select(obj: Object) -> void:
	for o in [_selected, obj]:
		var v := world.visual_of(o) if o != null else null
		if v != null and is_instance_valid(v):
			v.set_selected(o == obj)
	_selected = obj
	_refresh_highlight()
	_rebuild_selection_panel()


func _refresh_highlight() -> void:
	var cells := {}
	if not _card.is_empty():
		if _card["kind"] == "hero":
			var h: HeroData = _card["data"]
			var list: Array[Vector2i] = ws.layout.deploy_path_cells if h.placement == Enums.Placement.PATH else ws.layout.deploy_edge_cells
			for c in list:
				if sim.hero_at(c) == null:
					cells[c] = Color(1.0, 0.85, 0.3, 0.35)
		else:
			for c in ws.layout.build_slots:
				if sim.building_at(c) == null:
					cells[c] = Color(1.0, 1.0, 1.0, 0.3)
	elif _selected is SimUnit and _selected.alive:
		for off in _selected.range_pattern:
			cells[_selected.cell + off] = Color(0.9, 0.3, 0.3, 0.22) if not _selected.heals else Color(0.3, 0.9, 0.4, 0.22)
	world.map.highlight(cells)


# ---------------------------------------------------------------------------
# HUD
# ---------------------------------------------------------------------------
func _build_hud() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	var root := Control.new()
	UITheme.fill(root)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(root)

	# Top bar
	var top := UITheme.panel(Color(0.05, 0.05, 0.08, 0.82))
	top.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	top.offset_bottom = 60
	root.add_child(top)
	_hud_blockers.append(top)
	var row := UITheme.hbox(18)
	top.add_child(row)
	_pause_btn = _small_button("II", _toggle_pause)
	row.add_child(_pause_btn)
	_res_label = UITheme.label("", 26, Color(0.55, 0.85, 1.0))
	row.add_child(_res_label)
	_lives_label = UITheme.label("", 26, Color(1.0, 0.45, 0.45))
	row.add_child(_lives_label)
	_wave_label = UITheme.label("", 24)
	_wave_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(_wave_label)
	_next_btn = UITheme.button("", 20, "ui_confirm")
	_next_btn.custom_minimum_size = Vector2(230, 48)
	_next_btn.pressed.connect(func(): sim.call_next_wave())
	row.add_child(_next_btn)
	_speed_btn = _small_button("1×", _toggle_speed)
	row.add_child(_speed_btn)

	# Deploy bar
	var bottom := UITheme.panel(Color(0.05, 0.05, 0.08, 0.82))
	bottom.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	bottom.offset_top = -132
	root.add_child(bottom)
	_hud_blockers.append(bottom)
	var scroll := ScrollContainer.new()
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	bottom.add_child(scroll)
	var cards := UITheme.hbox(10)
	scroll.add_child(cards)
	for id in sim.heroes:
		var h: HeroData = sim.heroes[id]["data"]
		cards.add_child(_make_card(id, tr(h.name_key), PlaceholderArt.face_of(h), sim.hero_cost(id), { "kind": "hero", "id": id, "data": h }, true))
	cards.add_child(VSeparator.new())
	for f in ContentDB.factions_of(ws):
		for b in f.towers + f.barracks:
			if not sim.allowed_buildings.is_empty() and b.id not in sim.allowed_buildings:
				continue
			var art := ArtLookup.building_icon(b)
			if art == null:
				art = b.texture
			var tex: Texture2D = art if art != null else (PlaceholderArt.face_of(b.unit) if b is BarracksData and b.unit != null else _swatch(b.color))
			cards.add_child(_make_card(b.id, tr(b.name_key), tex, b.cost, { "kind": "building", "id": b.id, "data": b }, false))

	# Selection panel (right)
	_sel_panel = UITheme.panel(Color(0.08, 0.07, 0.11, 0.9), UITheme.ACCENT, 2)
	_sel_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_sel_panel.offset_left = -330
	_sel_panel.offset_right = -12
	_sel_panel.offset_top = -196   # grows both ways from the middle between top bar and cards
	_sel_panel.offset_bottom = 124
	_sel_panel.grow_vertical = Control.GROW_DIRECTION_BOTH
	_sel_panel.visible = false
	root.add_child(_sel_panel)
	_hud_blockers.append(_sel_panel)
	var sv := UITheme.vbox(8)
	_sel_panel.add_child(sv)
	_sel_title = UITheme.label("", 22, UITheme.ACCENT)
	sv.add_child(_sel_title)
	_sel_info = UITheme.label("", 18, UITheme.TEXT, true)
	_sel_info.custom_minimum_size = Vector2(240, 0)
	sv.add_child(_sel_info)
	_sel_buttons = UITheme.vbox(8)
	sv.add_child(_sel_buttons)

	# Toast
	_toast = UITheme.label("", 24, Color(1, 0.95, 0.8), true)
	_toast.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_toast.offset_top = 70
	_toast.offset_left = -400
	_toast.offset_right = 400
	_toast.add_theme_color_override("font_outline_color", Color(0, 0, 0))
	_toast.add_theme_constant_override("outline_size", 6)
	_toast.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast.modulate.a = 0.0
	root.add_child(_toast)

	# Boss HP bar (top centre, below the top bar)
	_boss_box = UITheme.hbox(10)
	_boss_box.alignment = BoxContainer.ALIGNMENT_CENTER
	_boss_box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_boss_box.offset_top = 66
	_boss_box.offset_left = -375
	_boss_box.offset_right = 375
	_boss_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_boss_box.visible = false
	root.add_child(_boss_box)
	_dialog_root = root

	# Tutorial hint (left side, the selection panel lives on the right)
	_hint_panel = UITheme.panel(Color(0.08, 0.07, 0.11, 0.94), Color(0.55, 0.85, 1.0), 2)
	_hint_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT)
	_hint_panel.offset_left = 12
	_hint_panel.offset_right = 400
	_hint_panel.offset_top = -150
	_hint_panel.offset_bottom = 110
	_hint_panel.visible = false
	root.add_child(_hint_panel)
	_hud_blockers.append(_hint_panel)
	var hv := UITheme.vbox(8)
	var hm := UITheme.margin(12)
	hm.add_child(hv)
	_hint_panel.add_child(hm)
	_hint_speaker = UITheme.label("", 20, UITheme.ACCENT)
	_hint_speaker.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	hv.add_child(_hint_speaker)
	_hint_text = UITheme.label("", 18, UITheme.TEXT, true)
	_hint_text.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_hint_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	hv.add_child(_hint_text)
	var hb := UITheme.hbox(8)
	hv.add_child(hb)
	var skip := UITheme.button(tr("UI_TUTORIAL_SKIP"), 16)
	skip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	skip.pressed.connect(func():
		if tut != null:
			tut.skip_all())
	hb.add_child(skip)
	_hint_ok = UITheme.button(tr("UI_GOT_IT"), 18, "ui_confirm")
	_hint_ok.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_hint_ok.pressed.connect(func():
		if tut != null:
			tut.acknowledge())
	hb.add_child(_hint_ok)
	_hint_arrow = UITheme.label("▼", 40, Color(0.55, 0.85, 1.0))
	_hint_arrow.add_theme_color_override("font_outline_color", Color.BLACK)
	_hint_arrow.add_theme_constant_override("outline_size", 8)
	_hint_arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_hint_arrow.custom_minimum_size = Vector2(40, 40)
	_hint_arrow.visible = false
	root.add_child(_hint_arrow)

	_pause_menu = _build_pause_menu()
	root.add_child(_pause_menu)
	_end_overlay = Control.new()
	UITheme.fill(_end_overlay)
	_end_overlay.visible = false
	root.add_child(_end_overlay)


func _small_button(text: String, cb: Callable) -> Button:
	var b := UITheme.button(text, 22)
	b.custom_minimum_size = Vector2(64, 48)
	b.pressed.connect(cb)
	return b


func _make_card(id: String, title: String, tex: Texture2D, cost: int, card: Dictionary, is_hero: bool) -> Control:
	var col := UITheme.vbox(2)
	var b := Button.new()
	b.toggle_mode = true
	b.custom_minimum_size = Vector2(96, 92)
	b.icon = tex
	UITheme.style_toggle(b, 56)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
	b.text = str(cost)
	b.add_theme_font_size_override("font_size", 20)
	b.tooltip_text = title
	b.pressed.connect(func():
		AudioManager.play_sfx("ui_click")
		_set_card(card))
	col.add_child(b)
	var hp := ProgressBar.new()
	hp.custom_minimum_size = Vector2(96, 8)
	hp.show_percentage = false
	hp.max_value = 1.0
	hp.visible = is_hero
	col.add_child(hp)
	var info := UITheme.label("", 14, UITheme.MUTED)
	info.custom_minimum_size = Vector2(96, 0)
	info.clip_text = true
	col.add_child(info)
	_cards[id] = { "button": b, "hp": hp, "info": info, "card": card, "cost": cost }
	return col


func _update_hud() -> void:
	_res_label.text = "◆ %d" % sim.resource_int()
	_lives_label.text = "♥ %d" % sim.lives
	var total := sim.total_waves()
	if sim.phase == MatchSim.Phase.PREP:
		_wave_label.text = tr("UI_PREP_OPEN") if sim.prep_left > 120.0 else tr("UI_PREP") % int(ceil(sim.prep_left))
		_next_btn.text = tr("UI_START_WAVES")
		_next_btn.disabled = false
	elif ws.victory == Enums.Victory.SURVIVE:
		_wave_label.text = tr("UI_SURVIVE_LEFT") % int(ceil(sim.survive_left))
	elif ws.endless:
		var picks: int = sim.blessing_picks[0] + sim.blessing_picks[1]
		_wave_label.text = tr("UI_WAVE_ENDLESS") % (sim.wave_index + 1) + ("" if picks == 0 else "   " + tr("UI_BLESSING_COUNT") % picks)
	else:
		_wave_label.text = tr("UI_WAVE") % [mini(sim.wave_index + 1, total), total]
	if sim.phase != MatchSim.Phase.PREP:
		var more := sim.wave_index + 1 < total
		_next_btn.disabled = not more or ended
		_next_btn.text = (tr("UI_NEXT_WAVE") % int(ceil(maxf(0.0, sim.next_wave_timer)))) if more else tr("UI_LAST_WAVE")
	for u in _bosses.keys():
		var row: Dictionary = _bosses[u]
		if not u.alive:
			row["box"].queue_free()
			_bosses.erase(u)
			_size_boss_bars()
			if _bosses.is_empty() and not ended:
				_play_battle_music()
			continue
		row["bar"].value = u.hp_ratio()
		row["bar"].modulate = Color(0.6, 0.85, 1.0) if u.shield_hp > 0.0 else Color(1, 1, 1)
	_boss_box.visible = not _bosses.is_empty()
	for id in _cards:
		var c: Dictionary = _cards[id]
		var b: Button = c["button"]
		if c["card"]["kind"] == "hero":
			var slot: Dictionary = sim.heroes[id]
			var hp_now: float = slot["unit"].hp if slot["unit"] != null else float(slot["hp"])
			c["hp"].value = hp_now / maxf(1.0, slot["unit"].max_hp if slot["unit"] != null else float(slot["max_hp"]))
			var status := ""
			if slot["gone"]:
				status = tr("UI_SEALED")
			elif slot["away"]:
				status = tr("UI_ON_THE_WAY")
			elif slot["hp"] <= 0 and slot["unit"] == null:
				status = tr("UI_FALLEN")
			elif slot["unit"] != null:
				status = tr("UI_DEPLOYED")
			elif slot["cooldown_left"] > 0.0:
				status = "%ds" % int(ceil(slot["cooldown_left"]))
			b.visible = not (ws.secret_arrival and (slot["away"] or tr(slot["data"].name_key) in _arrival))
			c["info"].text = status
			b.disabled = status != "" or ended
			if c["cost"] != sim.hero_cost(id):   # Galdur makes heroes cheaper
				c["cost"] = sim.hero_cost(id)
				b.text = str(c["cost"])
			b.modulate = Color(1, 1, 1) if sim.resource_int() >= c["cost"] else Color(0.6, 0.6, 0.6)
		else:
			b.disabled = ended
			b.modulate = Color(1, 1, 1) if sim.resource_int() >= c["cost"] else Color(0.6, 0.6, 0.6)
	if _selected != null:
		if (_selected is SimUnit or _selected is SimBuilding) and not _selected.alive:
			_select(null)
		else:
			_update_selection_panel()


func _rebuild_selection_panel() -> void:
	for ch in _sel_buttons.get_children():
		ch.queue_free()
	_sel_panel.visible = _selected != null
	if _selected == null:
		return
	if _selected is SimUnit and (_selected as SimUnit).kind == SimUnit.Kind.ENEMY:
		pass   # enemy info only (see _update_selection_panel)
	elif _selected is SimUnit:
		var u: SimUnit = _selected
		_sel_title.text = tr(u.data.name_key)
		var abilities: Array = sim.heroes[u.hero_id]["abilities"]
		for i in abilities.size():
			var ab: AbilityData = abilities[i]
			var b := UITheme.button(tr(ab.name_key), 20)
			b.tooltip_text = tr(ab.desc_key)
			var idx := i
			b.pressed.connect(func(): sim.trigger_hero_ability(u.hero_id, idx))
			b.set_meta("ability", idx)
			_sel_buttons.add_child(b)
		var up := UITheme.button("", 17)
		up.pressed.connect(func(): _upgrade_hero(u))
		up.set_meta("upgrade", true)
		if sim.potions > 0:
			var pb := UITheme.button("", 20, "")
			pb.pressed.connect(func(): sim.use_potion(u.hero_id))
			pb.set_meta("potion", true)
			_sel_buttons.add_child(pb)
		var r := UITheme.button("", 17)
		r.pressed.connect(func(): _retreat(u))
		r.set_meta("retreat", true)
		var row := UITheme.hbox(8)
		for b in [up, r]:
			b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(b)
		_sel_buttons.add_child(row)
	else:
		var bl: SimBuilding = _selected
		_sel_title.text = tr(bl.data.name_key)
		if bl.is_tower and bl.data.ability != null:
			var b := UITheme.button(tr(bl.data.ability.name_key), 20)
			b.tooltip_text = tr(bl.data.ability.desc_key)
			b.pressed.connect(func(): sim.trigger_tower_ability(bl))
			b.set_meta("tower", true)
			_sel_buttons.add_child(b)
		var up := UITheme.button("", 20)
		up.pressed.connect(func(): _upgrade(bl))
		up.set_meta("upgrade", true)
		_sel_buttons.add_child(up)
		var down := UITheme.button("", 20)
		down.pressed.connect(func(): _demolish(bl, down))
		down.set_meta("demolish", true)
		_sel_buttons.add_child(down)
	_update_selection_panel()


func _update_selection_panel() -> void:
	if _selected is SimUnit and (_selected as SimUnit).kind == SimUnit.Kind.ENEMY:
		_update_enemy_panel(_selected)
	elif _selected is SimUnit:
		var u: SimUnit = _selected
		_sel_info.text = "%s %d / %d\n%s %d   %s %d   %s %d / %d" % [tr("UI_STAT_HP"), int(ceil(u.hp)), int(u.max_hp),
			tr("UI_STAT_ATK"), int(u.effective_attack()), tr("UI_STAT_BLOCK"), u.block_capacity,
			tr("UI_LEVEL"), u.stage, Progression.STAGE_STATS.size()]
		if u.stage < Progression.STAGE_STATS.size():
			var gain := Progression.STAGE_STATS[u.stage] / Progression.STAGE_STATS[u.stage - 1]
			_sel_info.text += "\n" + tr("UI_NEXT_STAGE") % [int(u.max_hp * gain), int(u.effective_attack() * gain)]
		var bonus: HeroPassive = (u.data as HeroData).passive
		if bonus != null and u.stage >= 2:   # first as a promise, then as a fact
			_sel_info.text += "\n" + (tr("UI_LEVEL") + " 3: %s. %s" if u.passive == null else "%s: %s") % [tr(bonus.name_key), tr(bonus.desc_key)]
		if u.power_mult > 1.0:
			_sel_info.text += "\n" + tr("UI_POWER_BONUS") % int(round((u.power_mult - 1.0) * 100.0))
		if u.rage_bonus() >= 0.01:
			_sel_info.text += "\n" + tr("UI_RAGE_BONUS") % int(round(u.rage_bonus() * 100.0))
		if u.overloaded():
			_sel_info.text += "\n" + tr("UI_OVERLOADED")
		var slot: Dictionary = sim.heroes[u.hero_id]
		for b in _sel_buttons.find_children("*", "Button", true, false):
			if b.has_meta("ability"):
				var cd: float = slot["ability_cd"][b.get_meta("ability")]
				b.disabled = not sim.hero_ability_ready(u.hero_id, b.get_meta("ability"))
				var ab: AbilityData = slot["abilities"][b.get_meta("ability")]
				var wait := "" if cd <= 0.0 else "  (%ds)" % int(ceil(cd))
				if ab.kind == Enums.AbilityKind.FORM and u.form != null:
					wait = "  (%ds)" % int(ceil(u.form_left))
				elif ab.charge_kills > 0:
					wait = "  (%d / %d)" % [int(slot["charge"]), ab.charge_kills]
				b.text = tr(ab.name_key) + wait
			elif b.has_meta("upgrade"):
				var err := sim.can_upgrade_hero(u)
				b.disabled = err != MatchSim.DeployError.OK
				b.text = tr("UI_MAX_LEVEL") if err == MatchSim.DeployError.MAX_LEVEL else tr("UI_UPGRADE") % sim.hero_stage_cost(u)
			elif b.has_meta("retreat"):
				b.text = tr("UI_RETREAT") % sim.retreat_refund(u)
			elif b.has_meta("potion"):
				b.text = tr("UI_POTION_DRINK") % (sim.potions - sim.potions_used)
				b.disabled = not sim.can_use_potion(u.hero_id)
	elif _selected is SimBuilding:
		var bl: SimBuilding = _selected
		var extra := ""
		if not bl.is_tower:
			extra = "   %s %d / %d" % [tr("UI_SQUAD"), bl.squad.size(), (bl.data as BarracksData).squad_size]
		else:
			extra = "   %s %d" % [tr("UI_STAT_ATK"), int(bl.attack())]
		_sel_info.text = "%s %d / %d\n%s %d / %d%s" % [tr("UI_STAT_HP"), int(ceil(bl.hp)), int(bl.max_hp),
			tr("UI_LEVEL"), bl.level, bl.max_level(), extra]
		for b in _sel_buttons.find_children("*", "Button", true, false):
			if b.has_meta("tower"):
				b.disabled = not bl.ability_ready()
			elif b.has_meta("upgrade"):
				var err := sim.can_upgrade(bl)
				b.disabled = err != MatchSim.DeployError.OK
				b.text = tr("UI_MAX_LEVEL") if err == MatchSim.DeployError.MAX_LEVEL else tr("UI_UPGRADE") % sim.upgrade_cost(bl)
			elif b.has_meta("demolish") and not b.has_meta("armed"):
				b.text = tr("UI_DEMOLISH") % sim.demolish_refund(bl)


# Enemy info is only readable once its type was defeated (ever, or in this match).
func _enemy_known(u: SimUnit) -> bool:
	var id: String = (u.data as UnitData).id
	return GameState.is_enemy_known(id) or sim.killed_types.has(id)


func _update_enemy_panel(u: SimUnit) -> void:
	var d: UnitData = u.data
	if not _enemy_known(u):
		_sel_title.text = "???"
		_sel_info.text = tr("UI_ENEMY_UNKNOWN")
		return
	_sel_title.text = tr(u.display_name_key())
	var lines := PackedStringArray()
	lines.append("%s %d / %d" % [tr("UI_STAT_HP"), int(ceil(u.hp)), int(u.max_hp)])
	lines.append("%s · %s %d" % [tr(Enums.target_class_key(d.target_class)), tr("UI_BOUNTY"), u.bounty])
	if not d.traits.is_empty():
		var names := PackedStringArray()
		for t in d.traits:
			names.append(tr(Enums.trait_name_key(t.kind)))
		lines.append(", ".join(names))
	_sel_info.text = "\n".join(lines)


func _toast_text(text: String, secs := 1.8) -> void:
	_toast.position.y = 122.0 if not _bosses.is_empty() else 70.0   # below the boss bar
	_toast.text = text
	if _toast_tween != null:
		_toast_tween.kill()
	_toast.modulate.a = 1.0
	_toast_tween = create_tween()
	_toast_tween.tween_interval(secs)
	_toast_tween.tween_property(_toast, "modulate:a", 0.0, 0.4)


func _flash_lives() -> void:
	AudioManager.play_sfx("life_lost")
	FX.punch(_lives_label, 1.35)


func _on_wave_started(i: int) -> void:
	var wave := sim.wave(i)
	var text := tr("UI_WAVE_INCOMING") % (i + 1)
	if wave.announce_key != "":
		text += "\n" + tr(wave.announce_key)
	_toast_text(text, 2.5)
	AudioManager.play_sfx("wave_start")
	AudioManager.set_muffled("prep", false)
	if ws.endless:
		if GameState.bank_rift(sim.waves_cleared()):
			SaveManager.save_game()
		_on_story_event(ContentDB.dialogs.get("rift_wave_%d" % (i + 1)))


func _add_boss_bar(u: SimUnit) -> void:
	var box := UITheme.vbox(2)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var label := UITheme.label(tr(u.data.name_key), 20, Color(1.0, 0.55, 0.4))
	label.clip_text = true
	label.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	box.add_child(label)
	var bar := ProgressBar.new()
	bar.show_percentage = false
	bar.max_value = 1.0
	bar.value = u.hp_ratio()
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	box.add_child(bar)
	_boss_box.add_child(box)
	_bosses[u] = { "box": box, "name": label, "bar": bar }
	_size_boss_bars()


func _size_boss_bars() -> void:
	var n := _bosses.size()
	for u in _bosses:
		_bosses[u]["bar"].custom_minimum_size = Vector2(maxf(520.0 / n, 180.0), 18)
		_bosses[u]["name"].add_theme_font_size_override("font_size", 20 if n <= 2 else 16)


func _play_battle_music() -> void:
	var a := GameState.act_of(ws)
	AudioManager.play_music(Score.battle(ws, a.variant if a != null else Enums.ActVariant.NONE), _music_faction())


func _music_faction() -> String:
	return "" if ws.endless else ws.faction_id


func _on_boss_spawned(u: SimUnit) -> void:
	_add_boss_bar(u)
	AudioManager.play_boss_music(Score.boss(ws, _bosses.keys().map(func(b): return b.data)), _music_faction())
	_toast_text(tr("UI_BOSS_INCOMING") % tr(u.data.name_key), 3.0)


func _on_boss_phase(u: SimUnit, index: int, ph: BossPhase) -> void:
	if not _bosses.has(u):
		return
	_bosses[u]["name"].text = tr(u.display_name_key())
	if index == 0:
		return
	AudioManager.play_sfx("boss_phase")
	FX.punch(_bosses[u]["bar"], 1.15)
	var text := tr("UI_BOSS_PHASE") % (index + 1)
	if ph.announce_key != "":
		text += "\n" + tr(ph.announce_key)
	_toast_text(text, 2.5)


func _on_overload(u: SimUnit, started: bool) -> void:
	if started:
		_toast_text(tr("UI_OVERLOAD_WARNING") % tr(u.data.name_key), 3.0)


func _on_boss_ability(_u: SimUnit, ab: BossAbility) -> void:
	AudioManager.play_sfx("boss_ability")
	if ab.name_key != "":
		_toast_text(tr(ab.name_key), 1.5)


# Story beats mid-match: freeze the sim and play the dialog over the map.
func _on_story_event(d: DialogData) -> void:
	if d == null or (GameState.has_seen(d.id) and not quicktest):
		return
	if ws.endless and not d.id.begins_with("rift_"):
		return   # remembered bosses do not tell their old story again
	_story_queue.append(d)
	if not _story_playing:
		_play_next_story()


func _announce_arrival() -> void:
	if _arrival != "" and not _story_playing:
		_toast_text(_arrival, 4.0)
		_arrival = ""


func _play_next_story() -> void:
	if _story_queue.is_empty() and not ended and not sim.blessing_options.is_empty():
		_story_playing = true
		paused = true
		_show_blessings()
		return
	if _story_queue.is_empty() or ended:
		_story_playing = false
		AudioManager.set_ducked(false)
		paused = _pause_menu.visible
		_announce_arrival()
		return
	_story_playing = true
	paused = true
	var d: DialogData = _story_queue.pop_front()
	AudioManager.set_ducked(true)
	if d.id.begins_with("rift_wave"):
		AudioManager.play_sfx("whisper_myrkur")
	var box := DialogBox.new()
	_dialog_root.add_child(box)
	box.finished.connect(func():
		GameState.mark_dialog_seen(d.id)
		box.queue_free()
		_play_next_story())
	box.play(d)


# ---------------------------------------------------------------------------
# Blessings (endless map): the match waits for the choice
# ---------------------------------------------------------------------------
const POWER_COLORS := [Color(1.0, 0.55, 0.3), Color(0.55, 0.75, 1.0)]


func _on_blessing_offered(_options: Array[BlessingData]) -> void:
	if GameState.bank_rift(sim.waves_cleared()):
		SaveManager.save_game()
	if not _story_playing:
		_play_next_story()


static func power_key(power: int) -> String:
	return "UI_POWER_" + str(Enums.BlessingPower.keys()[power])


func _show_blessings() -> void:
	AudioManager.set_ducked(false)
	AudioManager.play_sfx("blessing_offer")
	_set_card({})
	if _toast_tween != null:
		_toast_tween.kill()
	_toast.modulate.a = 0.0
	var width := minf(290.0, get_viewport().get_visible_rect().size.x / 3.0 - 24.0)
	var shade := UITheme.background(Color(0, 0, 0, 0.6))
	shade.mouse_filter = Control.MOUSE_FILTER_STOP
	_dialog_root.add_child(shade)
	var center := CenterContainer.new()
	UITheme.fill(center)
	shade.add_child(center)
	var vb := UITheme.vbox(14)
	center.add_child(vb)
	vb.add_child(UITheme.label(tr("UI_BLESSING_CHOOSE"), 30, UITheme.ACCENT))
	vb.add_child(UITheme.label("%s %d   ·   %s %d" % [tr(power_key(0)), sim.blessing_picks[0], tr(power_key(1)), sim.blessing_picks[1]], 18, UITheme.MUTED))
	var row := UITheme.hbox(16)
	vb.add_child(row)
	for b in sim.blessing_options:
		row.add_child(_blessing_card(b, shade, width))
	var hint := UITheme.label(tr("UI_BLESSING_HINT"), 16, UITheme.MUTED, true)
	hint.custom_minimum_size = Vector2(width * 2.7, 0)
	vb.add_child(hint)


func _blessing_card(b: BlessingData, shade: Control, width: float) -> Control:
	var col: Color = POWER_COLORS[b.power]
	var level := sim.blessing_level(b.id) + 1
	var card := UITheme.panel(UITheme.PANEL, col, 2)
	card.custom_minimum_size = Vector2(width, 250)
	var m := UITheme.margin(10)
	card.add_child(m)
	var vb := UITheme.vbox(8)
	m.add_child(vb)
	vb.add_child(UITheme.label(tr(power_key(b.power)), 18, col))
	vb.add_child(UITheme.label(tr(b.name_key), 22, UITheme.TEXT, true))
	vb.add_child(UITheme.label("★".repeat(level) + "☆".repeat(b.max_level() - level), 20, col))
	var text := UITheme.label(blessing_text(b, level), 17, UITheme.TEXT, true)
	text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(text)
	var take := UITheme.button(tr("UI_BLESSING_TAKE"), 20, "ui_confirm")
	take.pressed.connect(func():
		shade.queue_free()
		sim.choose_blessing(b)
		_play_next_story())
	vb.add_child(take)
	return card


func blessing_text(b: BlessingData, level: int) -> String:
	return (tr(b.desc_key) % int(round(b.value(level) * 100.0))).replace(" %", "\u00a0%")


func _on_favour(power: int) -> void:
	AudioManager.play_sfx("favour")
	_toast_text(tr("UI_ALLIANCE_WON") if power < 0 else tr("UI_FAVOUR_" + str(Enums.BlessingPower.keys()[power])), 5.0)


func _toggle_speed() -> void:
	_set_speed(2.0 if speed == 1.0 else 1.0)


func _set_speed(v: float) -> void:
	speed = v
	_speed_btn.text = "%d×" % int(speed)


func _toggle_pause() -> void:
	if ended or _story_playing:
		return
	paused = not paused
	_pause_menu.visible = paused
	AudioManager.set_muffled("pause", paused)
	if ws.endless:
		_pause_blessings.text = "\n".join(PackedStringArray(_blessing_lines()))


# Back key: opens or closes the pause menu; after the match it leads on like the button.
func on_back() -> bool:
	if ended:
		if _leave.is_valid():
			_leave.call()
	else:
		_toggle_pause()
	return true


func on_app_paused() -> void:
	if not paused:
		_toggle_pause()


func _blessing_lines() -> Array:
	return sim.blessings.keys().map(func(id):
		var b: BlessingData = ContentDB.blessings[id]
		return "%s %s: %s" % [tr(b.name_key), "★".repeat(sim.blessing_level(id)), blessing_text(b, sim.blessing_level(id))])


func _on_settings_changed() -> void:
	world.popups = Settings.show_damage
	sim.auto_tower_abilities = Settings.auto_tower_abilities


func _build_pause_menu() -> Control:
	var shade := ColorRect.new()
	shade.color = Color(0, 0, 0, 0.55)
	UITheme.fill(shade)
	shade.visible = false
	var box := UITheme.vbox(14)
	box.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	box.custom_minimum_size = Vector2(380, 0)
	box.offset_left = -190
	box.offset_right = 190
	box.offset_top = -150
	shade.add_child(box)
	box.add_child(UITheme.title(tr("UI_PAUSED")))
	var resume := UITheme.button(tr("UI_RESUME"))
	resume.pressed.connect(_toggle_pause)
	box.add_child(resume)
	var options := UITheme.button(tr("UI_SETTINGS"), 20)
	options.pressed.connect(func():
		var vb := UITheme.overlay(shade, 720)
		vb.add_child(UITheme.label(tr("UI_SETTINGS"), 26, UITheme.ACCENT))
		vb.add_child(SettingsPanel.new(true))
		var close := UITheme.button(tr("UI_CLOSE"), 20)
		close.pressed.connect(UITheme.close_overlay.bind(vb))
		vb.add_child(close))
	box.add_child(options)
	var give_up := UITheme.button(tr("UI_GIVE_UP"))
	give_up.pressed.connect(func():
		paused = false
		AudioManager.set_muffled("pause", false)
		shade.visible = false
		sim._end(false))
	box.add_child(give_up)
	_pause_blessings = UITheme.label("", 15, UITheme.MUTED)
	box.add_child(_pause_blessings)
	return shade


# ---------------------------------------------------------------------------
# End of match
# ---------------------------------------------------------------------------
func _on_ended(victory: bool) -> void:
	ended = true
	_set_card({})
	_select(null)
	AudioManager.stop_music()
	if ws.endless:
		var run := GameState.finish_rift(sim.result())
		SaveManager.save_game()
		AudioManager.play_sfx("victory" if run["record"] else "defeat")
		_show_rift_end(run)
		return
	AudioManager.play_sfx("victory" if victory else "defeat")
	var rewards := {}
	if not quicktest:
		rewards = GameState.apply_match_result(ws, sim.result())
		GameState.last_result = rewards
		SaveManager.save_game()
	_show_end(victory, rewards)


func _show_end(victory: bool, rewards: Dictionary) -> void:
	for ch in _end_overlay.get_children():
		ch.queue_free()
	var shade := UITheme.background(Color(0, 0, 0, 0.6))
	_end_overlay.add_child(shade)
	var panel := UITheme.panel(UITheme.PANEL, UITheme.ACCENT, 2)
	panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	panel.custom_minimum_size = Vector2(560, 0)
	panel.offset_left = -280
	panel.offset_right = 280
	panel.offset_top = -230
	_end_overlay.add_child(panel)
	var vb := UITheme.vbox(10)
	var m := UITheme.margin(20)
	m.add_child(vb)
	panel.add_child(m)
	vb.add_child(UITheme.title(tr("UI_VICTORY") if victory else tr("UI_DEFEAT")))
	if quicktest:
		vb.add_child(UITheme.label(tr("UI_QUICKTEST_DONE"), 20, UITheme.MUTED))
	elif victory:
		var stars: int = rewards.get("stars", 0)
		vb.add_child(UITheme.label("★".repeat(stars) + "☆".repeat(3 - stars), 40, UITheme.ACCENT))
		if rewards.get("first_clear", false):
			vb.add_child(UITheme.label(tr("UI_FIRST_CLEAR"), 20, UITheme.GOOD))
		vb.add_child(UITheme.label("+%d %s   +%d %s" % [rewards["gold"], tr("CURRENCY_GOLD"), rewards["material"],
			tr(ContentDB.get_faction(ws.faction_id).material_name_key)], 22))
		if rewards.get("energy", 0) > 0:
			vb.add_child(UITheme.label("+%d %s" % [rewards["energy"], tr("CURRENCY_" + rewards["energy_id"].to_upper())], 20))
		if rewards.get("new_hero", "") != "":
			vb.add_child(UITheme.label(tr("UI_NEW_HERO") % tr(ContentDB.get_hero(rewards["new_hero"]).name_key), 22, UITheme.ACCENT))
		if rewards.get("level_up", false):
			vb.add_child(UITheme.label(tr("UI_STORY_LEVEL_UP") % GameState.story_level(ws.faction_id), 20, UITheme.GOOD))
		if not rewards.get("items", []).is_empty():
			AudioManager.play_sfx("loot")
		for inst in rewards.get("items", []):
			var tpl := GameState.item_template(inst)
			if tpl != null:
				vb.add_child(UITheme.label(tr("UI_LOOT") % tr(tpl.name_key), 20, Enums.rarity_color(tpl.rarity)))
	else:
		vb.add_child(UITheme.label(tr("UI_DEFEAT_HINT"), 20, UITheme.MUTED, true))
	var fresh: Array = rewards.get("new_enemies", [])
	if not fresh.is_empty():
		vb.add_child(UITheme.label(tr("UI_BESTIARY_NEW") % fresh.size(), 18, UITheme.MUTED))
	var row := UITheme.hbox(12)
	vb.add_child(row)
	var back := UITheme.button(tr("UI_TO_BASE"), 22, "ui_confirm")
	back.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_leave = func():
		if quicktest:
			SceneRouter.goto("main_menu")
		else:
			SceneRouter.goto_after_match(ws, rewards)
	back.pressed.connect(_leave)
	row.add_child(back)
	var again := UITheme.button(tr("UI_RETRY"), 22)
	again.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	again.pressed.connect(func():
		if quicktest:
			GameState.pending_waveset = null
			SceneRouter.goto("match")
		else:
			# the story of a first win plays before the next try
			GameState.pending_waveset = ws
			SceneRouter.goto_after_match(ws, rewards, "loadout"))
	row.add_child(again)
	_end_overlay.visible = true
	_end_overlay.modulate.a = 0.0
	_end_overlay.create_tween().tween_property(_end_overlay, "modulate:a", 1.0, 0.3)


# The endless map knows no defeat, only a depth.
func _show_rift_end(run: Dictionary) -> void:
	_end_overlay.add_child(UITheme.background(Color(0, 0, 0, 0.6)))
	var center := CenterContainer.new()
	UITheme.fill(center)
	_end_overlay.add_child(center)
	var panel := UITheme.panel(UITheme.PANEL, UITheme.ACCENT, 2)
	panel.custom_minimum_size = Vector2(620, 0)
	center.add_child(panel)
	var m := UITheme.margin(18)
	panel.add_child(m)
	var vb := UITheme.vbox(8)
	m.add_child(vb)
	vb.add_child(UITheme.title(tr("UI_RIFT_DEPTH") % int(run["waves"])))
	vb.add_child(UITheme.label(tr("UI_RIFT_RECORD") if run["record"] else tr("UI_RIFT_BEST") % int(GameState.rift["best"]), 20, UITheme.GOOD if run["record"] else UITheme.MUTED))
	vb.add_child(UITheme.label("+%d %s   +%d %s" % [run["crystals"], tr("CURRENCY_VOID_CRYSTAL"), run["gold"], tr("CURRENCY_GOLD")], 24, UITheme.ACCENT))
	if not run["items"].is_empty():
		var count := {}
		for i in run["items"]:
			var item := tr(GameState.item_template(i).name_key)
			count[item] = int(count.get(item, 0)) + 1
		var names := PackedStringArray(count.keys().map(func(n): return n if count[n] == 1 else "%d× %s" % [count[n], n]))
		vb.add_child(UITheme.label(tr("UI_LOOT") % ", ".join(names), 16, UITheme.TEXT, true))
	if not sim.blessings.is_empty():
		var got := PackedStringArray(sim.blessings.keys().map(func(id): return "%s %s" % [tr(ContentDB.blessings[id].name_key), "★".repeat(sim.blessing_level(id))]))
		vb.add_child(UITheme.label(", ".join(got), 16, UITheme.MUTED, true))
	if sim.alliance:
		vb.add_child(UITheme.label(tr("UI_ALLIANCE"), 20, UITheme.GOOD))
	var row := UITheme.hbox(12)
	vb.add_child(row)
	_leave = func(): SceneRouter.goto("rift")
	for e in [["UI_TO_RIFT", _leave], ["UI_RETRY", func(): SceneRouter.goto_loadout(ws)]]:
		var b := UITheme.button(tr(e[0]), 22, "ui_confirm")
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(e[1])
		row.add_child(b)
	_end_overlay.visible = true


# Touch events that land on HUD panels must not also act on the map below.
func _over_hud(p: Vector2) -> bool:
	for c in _hud_blockers:
		if c.is_visible_in_tree() and c.get_global_rect().has_point(p):
			return true
	return false


# Plain colour icon for buildings without art yet.
func _swatch(c: Color) -> Texture2D:
	var img := Image.create(48, 48, false, Image.FORMAT_RGBA8)
	img.fill(c)
	return ImageTexture.create_from_image(img)
