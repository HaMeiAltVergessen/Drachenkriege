# Epilogue (trigger, one scar per campaign for all 8 side combinations) and chronicle.
extends TestSuite

const FACTIONS := ["zireal", "goldagath", "azar"]


func _run() -> void:
	tag = "STORY"
	Unlock.set_full(true)
	for combo in 8:
		_combination(combo)
	_both_sides()
	await _chronicle()
	_music()
	_art()


func _finish(fid: String, side: int) -> void:
	GameState.choose_side(side, fid)
	GameState.campaign(fid)["cleared"].append(ContentDB.get_faction(fid).act(3, side).maps[-1].id)


func _combination(combo: int) -> void:
	GameState.start_new_game("zireal")
	var want: Array[String] = []
	for i in FACTIONS.size():
		expect(not GameState.all_campaigns_done(), "no epilogue before the last campaign (combination %d)" % combo)
		var noble := combo & (1 << i) == 0
		_finish(FACTIONS[i], Enums.ActVariant.NOBLE if noble else Enums.ActVariant.CORRUPT)
		want.append("cs_epilogue_%s_%s" % [["zir", "gol", "aza"][i], "n" if noble else "c"])
	expect(SceneRouter.epilogue_due(), "epilogue due (combination %d)" % combo)
	var panels := SceneRouter.epilogue().panels.filter(GameState.panel_applies)
	var scars: Array[String] = []
	for p in panels:
		if p.if_faction != "":
			scars.append(p.image_id)
	expect_eq(scars, want, "scars of combination %d" % combo)
	expect_eq(panels.size(), SceneRouter.epilogue().panels.size() - 3, "all other panels stay")
	GameState.mark_dialog_seen(SceneRouter.EPILOGUE_ID)
	expect(not SceneRouter.epilogue_due(), "the epilogue plays once")


# Whoever also finishes the other side keeps the scar of the first choice.
func _both_sides() -> void:
	GameState.start_new_game("zireal")
	_finish("zireal", Enums.ActVariant.CORRUPT)
	GameState.campaign("zireal")["cleared"].append(ContentDB.get_faction("zireal").act(3, Enums.ActVariant.NOBLE).maps[-1].id)
	var ids := SceneRouter.epilogue().panels.filter(GameState.panel_applies).map(func(p): return p.image_id)
	expect("cs_epilogue_zir_c" in ids and "cs_epilogue_zir_n" not in ids, "first choice counts")


func _chronicle() -> void:
	GameState.start_new_game("zireal")
	var f := ContentDB.get_faction("zireal")
	var first := f.acts[0].maps[0]
	expect_eq(await _buttons(), 0, "nothing seen, nothing listed")
	GameState.mark_dialog_seen(first.intro_cutscene().id)
	expect_eq(await _buttons(), 1, "only the seen scene is listed")
	var ids := {}
	for fac in ContentDB.playable_factions():
		for s in load("res://scenes/chronicle/chronicle.gd").sections(fac):
			for e in s["scenes"]:
				expect(not ids.has(e["scene"].id), "scene %s listed once" % e["scene"].id)
				ids[e["scene"].id] = true
	expect(ids.size() > 180, "the chronicle knows all scenes (%d)" % ids.size())


func _buttons() -> int:
	var c: Control = load("res://scenes/chronicle/chronicle.tscn").instantiate()
	add_child(c)
	await get_tree().process_frame
	var n: int = c._list.get_children().filter(func(x): return x is Button).size()
	c.free()
	return n


func _music() -> void:
	for key in AudioManager.MUSIC:
		expect(ResourceLoader.exists(AudioManager.MUSIC[key]), "music file of %s" % key)
	expect_eq(AudioManager.music_path("battle", "azar"), AudioManager.MUSIC["battle_azar"], "a campaign's own track wins")
	expect_eq(AudioManager.music_path("battle", "zireal"), AudioManager.MUSIC["battle"], "else the general one")
	expect_eq(AudioManager.music_path("nonsense", "azar"), "", "unknown keys stay silent")
	for key in SceneRouter._SCENE_MUSIC.values():
		expect(AudioManager.music_path(key) != "", "scene music %s" % key)
	for ws in ContentDB.wavesets.values():
		expect(AudioManager.music_path(ws.music_key, ws.faction_id) != "", "music of %s" % ws.id)


# No real art yet: the lookup must hand over to the token in the data, then to the drawn one.
func _art() -> void:
	expect_eq(ArtLookup.id_of_key("UNIT_DRC_SURT_NAME"), "drc_surt", "id from the name key")
	expect_eq(ArtLookup.id_of_key("SPEAKER_VOICE"), "", "speakers without a unit have no picture")
	expect(ArtLookup.find("res://assets/units/heroes/gareth_face") != null, "finds a file by name")
	expect(ArtLookup.find("res://assets/units/heroes/nobody") == null, "missing files are null")
	var warden := ContentDB.get_hero("zir_warden")
	if ArtLookup.unit(warden) == null:
		expect_eq(PlaceholderArt.token_of(warden), warden.token, "falls back to the token in the data")
	# A picture in the cache stands in for a dropped file.
	var pic := PlaceholderTexture2D.new()
	ArtLookup._cache[ArtLookup.HEROES + "zir_warden"] = pic
	expect_eq(PlaceholderArt.token_of(warden), pic, "a file beats the token in the data")
	expect_eq(ArtLookup.speaker("HERO_ZIR_WARDEN_NAME"), pic, "dialogs show it as well")
	var tower: TowerData = ContentDB.towers.values()[0]
	ArtLookup._cache[ArtLookup.BUILDINGS + tower.id + "_2"] = pic
	expect_eq(ArtLookup.building(tower, 3), pic, "a level without a picture shows the one below")
	ArtLookup._cache.clear()
