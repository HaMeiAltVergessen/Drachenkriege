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
	await _back_key()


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
