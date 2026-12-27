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
		expect(key in Score.TRACKS, "placeholder %s belongs to a track" % key)
	for key in Score.TRACKS:
		for f in FACTIONS + [""]:
			expect(AudioManager.music_path(key, f) != "", "track %s (%s) always finds a file" % [key, f])
			for k in Score.chain(key, f):
				expect(k in Score.TRACKS, "stand-in %s of %s is a track" % [k, key])
	expect_eq(Score.chain("battle_dark", "azar"), ["battle_dark", "battle_azar_2", "battle_azar_1"] as Array[String], "act 3 falls back to the campaign")
	expect_eq(AudioManager.music_path("nonsense", "azar"), "", "unknown keys stay silent")
	for key in SceneRouter._SCENE_MUSIC.values():
		expect(key == "base" or key in Score.TRACKS, "scene music %s" % key)
	for ws in ContentDB.wavesets.values() + [ContentDB.rift]:
		expect(_battle(ws) in Score.TRACKS, "battle track of %s" % ws.id)
		expect(Score.map_ambience(ws) in Score.AMBIENCES, "ambience of %s" % ws.id)
	expect_eq(_battle(ContentDB.get_waveset("gol_a1_05")), "battle_goldagath_1", "act 1")
	expect_eq(_battle(ContentDB.get_waveset("aza_a2_08")), "battle_azar_2", "a boss map starts with battle music")
	expect_eq(_battle(ContentDB.get_waveset("zir_a3n_03")), "battle_dark", "act 3, darkness")
	expect_eq(_battle(ContentDB.get_waveset("zir_a3c_03")), "battle_chaos", "act 3, chaos")
	expect_eq(_battle(ContentDB.rift), "battle_rift", "the rift")
	var gol := ContentDB.get_waveset("gol_a3n_07")
	expect_eq(Score.boss(gol, [ContentDB.get_unit("gol_boss_grom")]), "boss_goldagath", "a boss without his own track")
	expect_eq(Score.boss(gol, [ContentDB.get_unit("gol_boss_grom"), ContentDB.get_unit("drc_boss_lorin_friend")]), "boss_lorin", "his own track goes first")
	expect_eq(Score.boss(ContentDB.rift, [ContentDB.get_unit("gol_boss_grom")]), "boss_rift", "bosses of the rift")
	for u in ContentDB.units.values():
		expect(u.music_key == "" or u.music_key in Score.TRACKS, "track of %s" % u.id)
	for file in ResourceLoader.list_directory("res://data/cutscenes"):
		_scene_music(load("res://data/cutscenes/" + file))
	_playback()
	_sounds()
	_documents()


func _battle(ws: WaveSet) -> String:
	var a := GameState.act_of(ws)
	return Score.battle(ws, a.variant if a != null else Enums.ActVariant.NONE)


func _scene_music(c: CutsceneData) -> void:
	expect(c.music_key == "" or c.music_key in Score.TRACKS, "track of scene %s" % c.id)
	for p in c.panels:
		expect(p.music_key == "" or p.music_key in Score.TRACKS, "track of a picture in %s" % c.id)
		expect(p.ambience == "" or p.ambience in Score.AMBIENCES, "ambience of a picture in %s" % c.id)


func _playback() -> void:
	Unlock.heard_music.clear()
	AudioManager.play_music("farewell", "azar")
	expect_eq(AudioManager.current_key, "farewell", "the wanted track counts, not its stand-in")
	expect("farewell" in Unlock.heard_music, "heard tracks are remembered")
	Unlock.load_profile()
	expect("farewell" in Unlock.heard_music, "in the profile")
	AudioManager.play_boss_music("boss_lorin", "zireal")
	expect_eq(AudioManager.current_key, "", "silence before the boss")
	AudioManager.play_music("story")
	AudioManager.set_muffled("prep", true)
	AudioManager.set_muffled("pause", true)
	AudioManager.set_muffled("pause", false)
	expect(AudioManager.is_muffled(), "one reason left")
	AudioManager.set_ducked(true)
	AudioManager.clear_states()
	expect(not AudioManager.is_muffled() and not AudioManager.is_ducked(), "a new screen starts clean")
	for bus in Settings.AUDIO_BUSES:
		expect(AudioServer.get_bus_index(bus) >= 0, "bus %s" % bus)
	expect_eq(AudioServer.get_bus_effect_count(AudioServer.get_bus_index("Music")), 2, "filter and duck on the music bus")


func _sounds() -> void:
	for wanted in Score.SFX_FALLBACK:
		expect(wanted in Score.SFX, "sound %s is listed" % wanted)
		expect(AudioManager.sfx_name(wanted) != "", "sound %s has a stand-in" % wanted)
	for path in ["res://scripts/match/match_world.gd", "res://scenes/match/match.gd", "res://scenes/ritual/ritual.gd", "res://scripts/ui/dialog_box.gd"]:
		var re := RegEx.create_from_string("play_sfx\\(\"([a-z_]+)\"")
		for m in re.search_all(FileAccess.get_file_as_string(path)):
			expect(m.get_string(1) in Score.SFX, "%s plays the listed sound %s" % [path.get_file(), m.get_string(1)])
	for pair in [["zir_archer", "hit_arrow"], ["zir_warden", "hit_blunt"], ["zir_mender", "hit_magic"], ["aza_ardavan", "hit_fire"]]:
		expect_eq(Score.hit(_Attacker.new(ContentDB.get_hero(pair[0]))), pair[1], "attack of %s" % pair[0])
	for list in [ContentDB.heroes, ContentDB.units, ContentDB.towers]:
		for d in list.values():
			expect(Score.hit(_Attacker.new(d)) in Score.SFX, "attack sound of %s" % d.id)
	for u in ContentDB.units.values():
		expect(Score.death(u) in Score.SFX, "death sound of %s" % u.id)
	expect_eq(GameState.person_id("aza_liliana"), GameState.person_id("zir_liliana"), "one voice per person")


class _Attacker:
	var data: Resource
	func _init(d: Resource) -> void:
		data = d


# The documents name everything the game asks for, and the prompts fit into Suno's field.
func _documents() -> void:
	var music := FileAccess.get_file_as_string("res://MUSIC.md")
	var sound := FileAccess.get_file_as_string("res://SOUND.md")
	for key in Score.TRACKS:
		var at := music.find("### `%s`" % key)
		expect(at >= 0, "MUSIC.md describes %s" % key)
		var from := music.find("```text\n", at) + 8
		var prompt := music.substr(from, music.find("\n```", from) - from)
		expect(prompt.length() > 150 and prompt.length() <= 1000, "prompt of %s has %d characters" % [key, prompt.length()])
	for key in Score.SFX + Score.AMBIENCES:
		expect("`%s`" % key in sound, "SOUND.md describes %s" % key)
	TranslationServer.set_locale("de")
	for key in Score.SONGS:
		expect_eq(tr(key.to_upper() + "_TEXT").count("\n"), tr(key.to_upper() + "_MEANING").count("\n"), "line by line: %s" % key)
		for line in tr(key.to_upper() + "_TEXT").split("\n", false):
			expect(line in music, "MUSIC.md has the sung line: %s" % line)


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
