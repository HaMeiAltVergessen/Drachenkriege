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
	_field_art()
	_borrowed_art()
	_standing()
	_maps()
	_forget()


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
	for pair in [["zir_archer", "hit_arrow"], ["zir_warden", "hit_blunt"], ["zir_mender", "hit_blade"], ["aza_ardavan", "hit_fire"]]:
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
	for h: HeroData in ContentDB.heroes.values():
		if ArtLookup.unit(h) == null and h.token != null:
			expect_eq(PlaceholderArt.token_of(h), h.token, "falls back to the token in the data")
			break
	# A picture in the cache stands in for a dropped file.
	var pic := PlaceholderTexture2D.new()
	ArtLookup._cache[ArtLookup.HEROES + "zir_warden"] = pic
	expect_eq(PlaceholderArt.token_of(warden), pic, "a file beats the token in the data")
	ArtLookup._cache[ArtLookup.HEROES + "zir_warden_portrait"] = null
	expect_eq(ArtLookup.speaker("HERO_ZIR_WARDEN_NAME"), pic, "dialogs show it as well")
	expect_eq(PlaceholderArt.face_of(warden), pic, "cards show the figure without a portrait")
	var face := PlaceholderTexture2D.new()
	ArtLookup._cache[ArtLookup.HEROES + "zir_warden_portrait"] = face
	expect_eq(PlaceholderArt.face_of(warden), face, "a portrait beats the figure on cards")
	expect_eq(PlaceholderArt.token_of(warden), pic, "the map keeps the figure")
	ArtLookup._cache[ArtLookup.HEROES + "zir_warden_portrait_test"] = pic
	expect_eq(ArtLookup.speaker("HERO_ZIR_WARDEN_NAME", "test"), pic, "a scene can ask for another look")
	expect_eq(ArtLookup.speaker("HERO_ZIR_WARDEN_NAME", "unknown"), face, "a look without a file shows the usual portrait")
	expect_eq(ArtLookup.speaker("UNIT_ZIR_BOSS_THORGRIMM_NAME"), face, "the same person as a boss has the same face")
	expect_eq(ArtLookup.portrait(ContentDB.get_unit("zir_boss_thorgrimm")), face, "in the bestiary as well")
	var line := DialogLine.new()
	line.speaker_name_key = "HERO_ZIR_WARDEN_NAME"
	line.portrait = pic
	expect_eq(ArtLookup.line_portrait(line), face, "a line shows the portrait")
	line.look = ArtLookup.NO_PORTRAIT
	expect(ArtLookup.line_portrait(line) == null, "or none at all")
	for boss in ArtLookup.SAME_FACE:
		expect(ContentDB.get_hero(ArtLookup.SAME_FACE[boss]) != null and ContentDB.get_unit(boss) != null, "same face: %s exists" % boss)
	var tower: TowerData = ContentDB.towers.values()[0]
	ArtLookup._cache[ArtLookup.BUILDINGS + tower.id + "_2"] = pic
	ArtLookup._cache[ArtLookup.BUILDINGS + tower.id + "_3"] = null
	expect_eq(ArtLookup.building(tower, 3), pic, "a level without a picture shows the one below")
	var tall := PlaceholderTexture2D.new()
	tall.size = Vector2(512, 768)
	ArtLookup._cache[ArtLookup.BUILDINGS + tower.id] = tall
	expect_eq(ArtLookup.building_icon(tower).get_size(), Vector2(512, 512), "cards get a square of a tall building")
	_check_looks(pic, face)
	ArtLookup._cache.clear()


# Everything that walks on a map of the three campaigns has a real picture, also what is called, left behind or turned into.
func _field_art() -> void:
	var maps: Array = []
	for fid in ["zireal", "goldagath", "azar"]:
		var f := ContentDB.get_faction(fid)
		maps.append(f.prologue)
		for a in f.acts:
			maps.append_array(a.maps)
	var met := {}
	for ws: WaveSet in maps:
		if ws == null:
			continue
		MatchWorld._preload_unit(ws.spirit_melee, met)
		MatchWorld._preload_unit(ws.spirit_ranged, met)
		for w in ws.waves:
			for g in w.groups:
				MatchWorld._preload_unit(g.unit, met)
	for id in ["drc_surt", "myr_boss_lordling", "zir_boss_captain", "drc_boss_lorin_friend", "aza_spirit_blade", "aza_spirit_spark", "hrk_alar_blade", "hrk_alar_judge", "hrk_alar_monk",
			"hrk_harkim", "hrk_boss_prince", "drc_boss_azagor", "hrk_boss_kevthar", "hrk_boss_sahir", "hrk_boss_bone_lord", "hrk_palace_captain"]:
		MatchWorld._preload_unit(ContentDB.get_unit(id), met)
	expect_eq(ArtLookup.variants(ContentDB.get_unit("hrk_risen")).size(), 3, "three shapes of the risen")
	expect(met.size() > 45, "the walk finds the enemies (%d)" % met.size())
	for u: UnitData in met:
		expect(ArtLookup.unit(u) != null, "%s has a picture" % u.id)
		for ph in u.boss_phases:
			if ph.form_scale > 0.0:
				expect(ArtLookup.unit(u, "_form") != null, "%s has a picture after turning" % u.id)
	for h: HeroData in ContentDB.heroes.values():
		if h.faction_id in ["zireal", "goldagath", "azar"]:
			expect(ArtLookup.unit(h) != null, "%s has a picture" % h.id)
	var own := 0
	for b in ContentDB.towers.values() + ContentDB.barracks.values():
		if b.faction_id not in ["zireal", "goldagath", "azar"]:
			continue
		own += 1
		for level in range(1, b.upgrades.size() + 2):
			expect(ArtLookup.find(ArtLookup.BUILDINGS + b.id + ("_%d" % level if level > 1 else "")) != null, "%s has a picture at level %d" % [b.id, level])
		if b is BarracksData:
			expect(ArtLookup.unit(b.unit) != null, "%s has a picture" % b.unit.id)
	expect_eq(own, 12, "all buildings of the three campaigns")


# Pictures that borrow another one: the source exists and is a key image itself, an own file wins.
func _borrowed_art() -> void:
	var borrows := {}
	for file in ResourceLoader.list_directory("res://data/cutscenes"):
		for p in (load("res://data/cutscenes/" + file) as CutsceneData).panels:
			borrows[p.image_id] = p.art_from
			expect(p.crop.position.x >= 0.0 and p.crop.position.y >= 0.0 and p.crop.end.x <= 1.001 and p.crop.end.y <= 1.001, "crop inside the picture: %s" % p.image_id)
			expect(is_equal_approx(p.crop.size.x, p.crop.size.y), "crop keeps 16:9: %s" % p.image_id)
	for id in borrows:
		if borrows[id] != "":
			expect(borrows.has(borrows[id]), "%s borrows an existing picture" % id)
			expect_eq(borrows.get(borrows[id], ""), "", "%s borrows a key image, not a borrowed one" % id)
	var p := CutscenePanel.new()
	p.image_id = "cs_test_own"
	p.art_from = "cs_test_source"
	p.crop = Rect2(0.5, 0.5, 0.5, 0.5)
	p.tint = Color.RED
	expect(ArtLookup.panel(p) == null, "no picture at all")
	var source := PlaceholderTexture2D.new()
	source.size = Vector2(1600, 900)
	ArtLookup._cache[ArtLookup.CUTSCENES + "cs_test_source"] = source
	var cut := ArtLookup.panel(p) as AtlasTexture
	expect(cut != null and cut.region == Rect2(800, 450, 800, 450), "shows the cut of the borrowed picture")
	expect_eq(ArtLookup.panel_tint(p), Color.RED, "in the borrowed light")
	var own := PlaceholderTexture2D.new()
	ArtLookup._cache[ArtLookup.CUTSCENES + "cs_test_own"] = own
	expect_eq(ArtLookup.panel(p), own, "a picture of its own wins")
	expect_eq(ArtLookup.panel_tint(p), Color.WHITE, "and keeps its colours")
	ArtLookup._cache.clear()


# Painted maps: cities and stations stay on their place whatever the shape of the screen.
func _maps() -> void:
	for id in ["zir_etrusial", "aza_etrusial", "aza_nadarin"]:
		var own := "aza_nadarin" if id == "aza_nadarin" else "zir_etrusial"
		expect_eq(ArtLookup.portrait(ContentDB.get_hero(id)), ArtLookup.find(ArtLookup.HEROES + own + "_portrait"), "%s: painted portrait" % id)
	var hero := ArtLookup.unit(ContentDB.get_hero("zir_etrusial"))
	expect(hero != null and ArtLookup.unit(ContentDB.get_hero("aza_etrusial")) == hero, "Etrusial is the same figure in Azar")
	var boss := ContentDB.get_unit("myr_boss_etrusial")
	expect_eq(ArtLookup.portrait(boss), ArtLookup.find(ArtLookup.HEROES + "zir_etrusial_portrait"), "and has the same face as a boss")
	expect(ArtLookup.unit(boss) != null and ArtLookup.unit(boss) != hero, "but a figure of his own")

	var z := ContentDB.get_faction("zireal")
	var picture := ArtLookup.map("zireal")
	expect(picture != null and z.act(1).map_texture == picture, "Zirael has a painted map, act 1 as well")
	var size := picture.get_size()
	var cities: Array[Vector2] = []
	for c in z.cities:
		cities.append(c.map_pos)
	var stations: Array[Vector2] = []
	for ws in z.act(1).maps:
		expect(ws.station_pos != Vector2.ZERO, "%s has a place" % ws.id)
		stations.append(ws.station_pos)
	for area in [Vector2(1240, 478), Vector2(1560, 478), Vector2(1240, 718)]:
		var frame := MapFrame.rect(size, area, stations, Vector3(100, 40, 82))
		expect(frame.grow(0.5).encloses(Rect2(Vector2.ZERO, area)), "the map fills %s" % area)
		expect(absf(frame.size.aspect() - size.aspect()) < 0.001, "and is not stretched")
		for i in stations.size():
			var p := MapFrame.place(stations[i], frame)
			expect(Rect2(95, 34, area.x - 190, area.y - 34 - 78).has_point(p), "station %d is visible in %s: %s" % [i + 1, area, p])
			for j in i:
				expect(p.distance_to(MapFrame.place(stations[j], frame)) > 90.0, "stations %d and %d do not touch in %s" % [j + 1, i + 1, area])
	for area in [Vector2(686, 580), Vector2(950, 580)]:
		var frame := MapFrame.rect(size, area, cities, Vector3(90, 40, 40), 0.0)
		expect(frame.grow(0.5).encloses(Rect2(Vector2.ZERO, area)), "the base map fills %s" % area)
		var signs: Array[Rect2] = []
		for c in cities:
			var r := Rect2(MapFrame.place(c, frame) - Vector2(73, 22), Vector2(146, 44))
			expect(Rect2(Vector2.ZERO, area).encloses(r), "city sign inside %s: %s" % [area, r])
			expect(not signs.any(func(o): return o.intersects(r)), "city signs do not overlap in %s" % area)
			signs.append(r)


# Real art stands on the ground, placeholders stay medallions.
func _standing() -> void:
	var tex := PlaceholderTexture2D.new()
	tex.size = Vector2(512, 512)
	var fig := UnitVisual.new()
	fig.setup(tex, null, Color.RED, 1.0, true)
	expect(fig.is_standing() and fig._sprite.material == null, "a figure has no mask")
	expect_eq(fig._body.position, Vector2.ZERO, "a figure stands on the ground point")
	expect_eq(fig._sprite.scale.x * 512.0, UnitVisual.FIGURE_SIZE, "width of a figure on the map")
	var feet := (fig._sprite.offset.y + 256.0) - 512.0 * UnitVisual.FOOT
	expect(absf(feet) < 0.01, "the feet are on the ground point")
	var token := UnitVisual.new()
	token.setup(tex, null, Color.RED)
	expect(not token.is_standing() and token._sprite.material != null, "a placeholder stays a medallion")
	expect(token._body.position.y < 0.0, "and floats above the ground")
	fig.free()
	token.free()
	# Painted tile sheets are larger than a field: the grid must not change.
	for path in DirAccess.get_files_at("res://assets/tiles"):
		if not path.ends_with("_tileset.tres"):
			continue
		var ground := TileMapLayer.new()
		ground.tile_set = load("res://assets/tiles/" + path)
		ground.scale = Vector2(IsoGrid.TILE_SIZE) / Vector2(ground.tile_set.tile_size)
		var g := IsoGrid.from_tilemap(ground)
		expect_eq(g.axis_x, Vector2(64, 32), "axis x with %s" % path)
		expect_eq(g.axis_y, Vector2(-64, 32), "axis y with %s" % path)
		var src := ground.tile_set.get_source(0) as TileSetAtlasSource
		for row in MapView.variants(ground.tile_set):
			for col in 6:
				expect(src.has_tile(Vector2i(col, row)), "tile %d/%d in %s" % [col, row, path])
		ground.free()
	var seen := [0, 0, 0]
	for i in 144:
		seen[MapView.variant_at(Vector2i(i % 12, i / 12), 3)] += 1
	expect(seen.min() > 30, "variants are mixed evenly: %s" % str(seen))
	expect_eq(MapView.variant_at(Vector2i(3, 4), 1), 0, "one row: always the first")
	expect_eq(MapView.variant_at(Vector2i(3, 4), 3), MapView.variant_at(Vector2i(3, 4), 3), "a cell keeps its variant")


# Several pictures of one unit: only on the field, in turns, and never with a gap.
func _check_looks(pic: Texture2D, other: Texture2D) -> void:
	var imp: UnitData = ContentDB.get_unit("drc_imp")
	var base := ArtLookup.ENEMIES + imp.id
	for suffix in ["_b", "_c", "_d"]:
		ArtLookup._cache[base + suffix] = null
	ArtLookup._cache[base] = null
	expect_eq(ArtLookup.variants(imp).size(), 0, "no picture, no looks")
	ArtLookup._cache[base] = pic
	expect_eq(ArtLookup.variants(imp).size(), 1, "one picture is one look")
	ArtLookup._cache[base + "_c"] = other
	expect_eq(ArtLookup.variants(imp).size(), 1, "a gap ends the list")
	ArtLookup._cache[base + "_b"] = other
	expect_eq(ArtLookup.variants(imp).size(), 3, "three pictures are three looks")
	expect_eq(PlaceholderArt.token_of(imp), pic, "lists keep the first look")
	var world: Node = load("res://scripts/match/match_world.gd").new()
	var seen := [world._look_of(imp), world._look_of(imp), world._look_of(imp), world._look_of(imp)]
	expect_eq(seen, [pic, other, other, pic], "units on the field take turns")
	world.free()


# Pictures are let go of when a scene full of them is left; what is missing stays known.
func _forget() -> void:
	ArtLookup._cache.clear()
	ArtLookup.find("res://assets/units/heroes/nobody")
	MatchWorld._preload_unit(ContentDB.get_unit("drc_dragon_woman"), {})
	expect(ArtLookup._cache.get(ArtLookup.ENEMIES + "drc_dragon_woman_form") != null, "a boss brings her other shape along")
	var ref: WeakRef = weakref(ArtLookup._cache[ArtLookup.ENEMIES + "drc_dragon_woman_form"])
	ArtLookup.forget()
	expect(ref.get_ref() == null, "the memory is free again")
	expect(ArtLookup._cache.has("res://assets/units/heroes/nobody"), "missing files are not searched again")
