# Instantiates every scene registered in SceneRouter in a real tree (autoloads
# present) to catch _ready / UI-build errors. Scenes that need hand-over state
# (match, dialog, loadout) get it prepared here.
extends TestSuite


func _run() -> void:
	tag = "HARNESS"
	GameState.start_new_game("zireal")
	GameState.own("zir_archer")
	GameState.own("zir_mender")
	GameState.learn_enemies(["myr_myrk", "myr_wraith", "myr_myrk_lord"])
	var ws := ContentDB.get_waveset("zir_a1_01")
	for key in SceneRouter.SCENES:
		if key == "boot":
			continue   # boot immediately routes to the menu
		if key in ["rift", "ritual"]:
			continue   # need the endgame, see _endgame
		GameState.pending_waveset = ws
		GameState.pending_dialog = ContentDB.dialogs["zir_hub_warden_1"] if key == "dialog" else null
		GameState.team_ids = ["zir_warden", "zir_archer", "zir_mender"] as Array[String]
		if key == "cutscene":
			var c := ws.intro.duplicate(true)
			var pic := CutscenePanel.new()
			pic.image_id = "ZIR-TEST"
			pic.title_key = "UI_TITLE"
			c.panels.push_front(pic)
			GameState.pending_cutscenes = [c] as Array[CutsceneData]
			GameState.after_cutscene = "base"
		await _try_scene(SceneRouter.SCENES[key], key)
	await _hero_form()
	await _boss_form()
	await _back_key()
	await _endgame()
	await _leads_on()


# Overlays close one by one, then the header's target is next.
func _back_key() -> void:
	var menu: Control = load(SceneRouter.SCENES["main_menu"]).instantiate()
	add_child(menu)
	menu._slot_picker()
	menu._on_new_game()
	var overlays := func(): return get_tree().get_nodes_in_group(UITheme.OVERLAY_GROUP).filter(func(n): return not n.is_queued_for_deletion()).size()
	expect_eq(overlays.call(), 2, "two overlays open")
	SceneRouter.go_back()
	expect_eq(overlays.call(), 1, "back closes only the topmost")
	SceneRouter.go_back()
	expect_eq(overlays.call(), 0, "then the next")
	menu.queue_free()
	var bestiary: Control = load(SceneRouter.SCENES["bestiary"]).instantiate()
	add_child(bestiary)
	expect_eq(SceneRouter.back_key, "base", "the header sets the back target")
	bestiary.queue_free()
	GameState.pending_waveset = ContentDB.get_waveset("zir_a1_01")
	var m: Node = load(SceneRouter.SCENES["match"]).instantiate()
	add_child(m)
	await get_tree().process_frame
	m.on_back()
	expect(m.paused, "back pauses a match")
	m.on_back()
	expect(not m.paused, "and resumes it")
	m.on_app_paused()
	m.on_app_paused()
	expect(m.paused, "going to the background pauses, never resumes")
	m.queue_free()
	await get_tree().process_frame


func _try_scene(path: String, key: String) -> void:
	if not ResourceLoader.exists(path):
		expect(false, "scene missing: %s (%s)" % [key, path])
		return
	var ps: PackedScene = load(path)
	if ps == null:
		expect(false, "load failed: %s" % key)
		return
	var inst := ps.instantiate()
	add_child(inst)
	for i in 3:
		await get_tree().process_frame
	inst.queue_free()
	await get_tree().process_frame
	print("  scene ok: ", key)


# M13: every endgame screen, a blessing taken in a running match and the end of a run.
func _endgame() -> void:
	GameState.start_new_game("zireal")
	Unlock.set_full(true)
	GameState.dev_open_endgame()
	GameState.mark_dialog_seen("endgame_open")
	for id in ["rift_wave_10", "rift_wave_20", "rift_wave_30"]:
		expect(ContentDB.dialogs.has(id), id)
	for key in ["base", "rift", "ritual", "heroes"]:
		GameState.pending_waveset = null
		await _try_scene(SceneRouter.SCENES[key], key)
	GameState.pending_waveset = ContentDB.rift
	var l: Control = load(SceneRouter.SCENES["loadout"]).instantiate()
	add_child(l)
	expect_eq(l._hero_box.get_child_count(), ContentDB.heroes.size(), "all heroes to choose from")
	expect_eq(l._building_box.get_child_count(), ContentDB.towers.size() + ContentDB.barracks.size(), "all buildings")
	for b in l._hero_box.get_children():
		if b.get_meta("hero") in ["zir_etrusial", "aza_etrusial", "gol_fala"]:
			b.button_pressed = true
	expect_eq(l._team.filter(func(id): return id.ends_with("etrusial")).size(), 1, "one Etrusial at most")
	expect(l._team.has("gol_fala"), "heroes of another campaign")
	for id in l._team:
		GameState.set_hero_hp(id, 0)
	GameState.set_loadout(ContentDB.rift, l._team, ["zir_ballista", "gol_hearth"] as Array[String])
	l.queue_free()
	var m: Node = load(SceneRouter.SCENES["match"]).instantiate()
	add_child(m)
	expect_eq(m.sim.heroes["gol_fala"]["hp"], GameState.hero_max_hp("gol_fala"), "wounds stay outside")
	expect(m._cards.has("gol_hearth") and not m._cards.has("aza_fire_bowl"), "chosen buildings")
	m.sim.call_next_wave()
	await get_tree().process_frame
	var boss: SimUnit = m.sim.spawn_enemy(ContentDB.get_unit("myr_light_herald"))
	m.sim._kill(boss)
	expect(m.paused and m.sim.blessing_options.size() == 3, "the match waits for the choice")
	m.on_back()
	expect(m.paused, "back does not skip it")
	var takes: Array = m._dialog_root.find_children("*", "Button", true, false).filter(func(b): return b.text == tr("UI_BLESSING_TAKE"))
	expect_eq(takes.size(), 3, "three cards")
	takes[0].pressed.emit()
	expect(not m.paused and m.sim.blessings.size() == 1, "and goes on")
	m.on_back()
	expect(m._pause_blessings.text != "", "the pause menu lists the blessings")
	m.on_back()
	m.sim._end(false)
	expect(m.ended and GameState.rift_run.is_empty() and GameState.rift["runs"] == 1, "the run is settled")
	expect(GameState.is_fallen("gol_fala"), "and changes no HP")
	m.queue_free()
	await get_tree().process_frame
	GameState.mark_dialog_seen("rift_intro")
	GameState.mark_dialog_seen("rift_wave_10")
	var c: Control = load(SceneRouter.SCENES["chronicle"]).instantiate()
	add_child(c)
	c._show_tab("rift")
	expect_eq(c._list.get_children().filter(func(x): return not x.is_queued_for_deletion()).size(), 2, "the chronicle lists what was seen")
	c.queue_free()
	await get_tree().process_frame


# A scene that leads on right away (nothing to show) asks while the fade still runs.
func _leads_on() -> void:
	get_tree().current_scene = null   # the router must not free this test
	GameState.pending_cutscenes = [] as Array[CutsceneData]
	GameState.after_cutscene = "credits"
	SceneRouter.goto("cutscene")
	for i in 200:
		await get_tree().create_timer(0.02).timeout
		if SceneRouter.current_key == "credits" and not SceneRouter._transitioning:
			break
	expect_eq(SceneRouter.current_key, "credits", "the request during the fade is not lost")
	expect(get_tree().current_scene != null and get_tree().current_scene.scene_file_path.contains("credits"), "and the scene is there")
	if get_tree().current_scene != null:
		get_tree().current_scene.queue_free()


# Illya's Dracul has an own picture: it comes with the form and goes with it, and nobody returns to the field in it.
func _hero_form() -> void:
	GameState.start_new_game("goldagath")
	GameState.own("gol_illya")
	GameState.team_ids = ["gol_illya"] as Array[String]
	GameState.pending_waveset = ContentDB.get_waveset("gol_a1_09")
	var m: Node = load(SceneRouter.SCENES["match"]).instantiate()
	add_child(m)
	await get_tree().process_frame
	m.set_process(false)   # only the test moves the clock
	var sim: MatchSim = m.sim
	var world: MatchWorld = m.world
	expect(sim.heroes.has("gol_illya"), "Illya is in the match")
	var data: HeroData = sim.heroes["gol_illya"]["data"]
	var plain := ArtLookup.unit(data)
	var dracul := ArtLookup.unit(data, "_form")
	expect(plain != null and dracul != null and plain != dracul, "two pictures")
	for end in ["over", "retreated", "died"]:
		sim.resource = 99.0
		sim.heroes["gol_illya"]["cooldown_left"] = 0.0
		sim.heroes["gol_illya"]["hp"] = int(sim.heroes["gol_illya"]["stats"]["max_hp"])
		var u: SimUnit = null
		for y in sim.layout.size.y:
			for x in sim.layout.size.x:
				if u == null:
					u = sim.deploy_hero("gol_illya", Vector2i(x, y))
		expect(u != null, "deployed (%s)" % end)
		if u == null:
			break
		var v: UnitVisual = world.unit_visuals[u]
		world._process(0.0)
		expect(v._sprite.texture == plain, "starts as herself (%s)" % end)
		sim.heroes["gol_illya"]["charge"] = data.ability.charge_kills
		expect(sim.trigger_hero_ability("gol_illya", 0), "the dragon breaks out (%s)" % end)
		world._process(0.0)
		expect(v._sprite.texture == dracul and v.is_standing(), "shows the Dracul (%s)" % end)
		expect(v._sprite.modulate.r <= v._sprite.modulate.b, "cold light, no orange (%s)" % end)
		match end:
			"over":
				u.form = null
				world._process(0.0)
				expect(v._sprite.texture == plain, "and turns back")
				sim.retreat(u)
			"retreated":
				sim.retreat(u)
				world._process(0.0)
			"died":
				u.hp = 0.0
				sim._kill(u)
				world._process(0.0)
		expect(not world.unit_visuals.has(u), "gone from the field (%s)" % end)
	m.queue_free()
	await get_tree().process_frame


# Harkim turns into the dragon in his second phase and never turns back.
func _boss_form() -> void:
	GameState.start_new_game("azar")
	GameState.pending_waveset = ContentDB.get_waveset("aza_a1_01")
	var m: Node = load(SceneRouter.SCENES["match"]).instantiate()
	add_child(m)
	await get_tree().process_frame
	m.set_process(false)   # only the test moves the clock
	var world: MatchWorld = m.world
	var data := ContentDB.get_unit("hrk_harkim")
	var man := ArtLookup.unit(data)
	var dragon := ArtLookup.unit(data, "_form")
	expect(man != null and dragon != null and man != dragon, "Harkim has two pictures")
	var u: SimUnit = m.sim.spawn_enemy(data)
	world._process(0.0)
	var v: UnitVisual = world.unit_visuals[u]
	expect(v._sprite.texture == man, "he comes as a man")
	var small := v.size_mult
	m.sim._enter_boss_phase(u, 1)
	world._process(0.0)
	expect(v._sprite.texture == dragon and v.is_standing(), "the splinter wakes: the dragon stands there")
	expect(v.size_mult > small, "and is bigger")
	m.sim._enter_boss_phase(u, 2)
	world._process(0.0)
	expect(v._sprite.texture == dragon, "he stays the dragon to the end")
	m.queue_free()
	await get_tree().process_frame
