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
