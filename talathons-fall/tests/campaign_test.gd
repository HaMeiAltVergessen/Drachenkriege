# Campaign content (M7): the 24 shared layouts + prologue, deterministic wave
# generation, Zirael prologue/act 1 wiring, boss phases.
extends TestSuite


func _run() -> void:
	tag = "CAMPAIGN"
	_test_layouts()
	_test_wave_gen()
	_test_wave_gen_elites()
	_test_rosters()
	_test_zirael()
	_test_zirael_acts()
	_test_goldagath_acts()
	_test_azar_acts()
	_test_story_structure()
	_test_bosses()
	_test_placeholder_tokens()


func _test_layouts() -> void:
	var specs := CampaignLayouts.all()
	var ids := {}
	for spec in specs:
		expect(not ids.has(spec["id"]), "unique layout id %s" % spec["id"])
		ids[spec["id"]] = true
		var r := MapValidator.validate_layout(load("res://tools/gen_campaign.gd").build_layout(spec))
		expect(r["errors"].is_empty(), "%s valid: %s" % [spec["id"], str(r["errors"])])
		if spec.has("flyer"):
			expect(int(spec["flyer"]) < spec["paths"].size(), "%s flyer route exists" % spec["id"])
	var per_act := { 1: 0, 2: 0, 3: 0 }
	for id in ContentDB.layouts:
		for a in [1, 2, 3]:
			if id.begins_with("layout_a%d_" % a):
				per_act[a] += 1
	expect_eq(per_act, { 1: 9, 2: 8, 3: 7 }, "24 layouts: 9 / 8 / 7")
	expect(ContentDB.layouts.has("layout_p_00"), "prologue layout")


func _spec(seed: int) -> Dictionary:
	return {
		"seed": seed, "act": 2, "step": 0.5, "waves": 8, "paths": 3, "flyer_path": 2, "boss": null,
		"roster": { "melee": ContentDB.get_unit("drc_imp"), "ranged": ContentDB.get_unit("myr_hexer"),
			"flyer": ContentDB.get_unit("myr_gargoyle"), "assassin": ContentDB.get_unit("myr_wraith"),
			"siege": ContentDB.get_unit("myr_colossus") },
	}


func _sig(waves: Array[WaveData]) -> String:
	var s := ""
	for w in waves:
		for g in w.groups:
			s += "%s:%d:%d|" % [g.unit.id, g.count, g.path_index]
		s += "/"
	return s


func _test_wave_gen() -> void:
	var a := WaveGen.build(_spec(42))
	expect_eq(_sig(a), _sig(WaveGen.build(_spec(42))), "same seed, same waves")
	expect(_sig(a) != _sig(WaveGen.build(_spec(7))), "other seed, other waves")
	expect_eq(a.size(), 8, "wave count from spec")
	for i in a.size():
		for g in a[i].groups:
			if g.unit.target_class == Enums.TargetClass.FLYER:
				expect_eq(g.path_index, 2, "flyers use the flyer route")
			else:
				expect(g.path_index != 2, "ground units stay off the flyer route")
			if i < 3:
				expect(g.unit.target_class != Enums.TargetClass.SIEGE, "no siege in the first three waves")
	expect(WaveGen.budget_for(_spec(1), 5) > WaveGen.budget_for(_spec(1), 0), "budget grows per wave")
	for act in [1, 2, 3]:
		var r: Vector2i = MapValidator.WAVE_TARGETS[act]
		expect_eq(WaveGen.wave_count(act, 0.0, false), r.x, "act %d first map: min waves" % act)
		expect_eq(WaveGen.wave_count(act, 0.3, true), r.y, "act %d boss: max waves" % act)
	var boss := _spec(3)
	boss["boss"] = ContentDB.get_unit("myr_light_herald")
	var bw := WaveGen.build(boss)
	var last: WaveData = bw[bw.size() - 1]
	expect(last.groups[0].unit.is_boss and last.announce_key == "WAVE_BOSS_GENERIC", "boss leads the final wave")


func _test_zirael() -> void:
	var z := ContentDB.get_faction("zireal")
	expect(z.prologue != null and z.prologue.id == "zir_p_00", "prologue wired")
	var p := z.prologue
	expect(not p.tutorial.is_empty(), "prologue has tutorial steps")
	expect(p.guest_heroes.size() == 1 and p.guest_heroes[0].id == "zir_myth", "Lorin is the guest")
	var seals := p.waves.filter(func(w): return w.guests_leave)
	expect_eq(seals.size(), 1, "one wave closes the seals")
	expect(seals[0].event_dialog != null, "seal wave tells the story")
	expect(p.intro != null and p.intro.panels.size() == 4, "prologue intro: 4 panels (ARTBOOK)")
	var act := z.act(1)
	expect_eq(act.maps.size(), 9, "act 1 has 9 maps")
	for i in act.maps.size():
		expect_eq(act.maps[i].id, "zir_a1_%02d" % (i + 1), "act 1 order")
		var r := MapValidator.validate_waveset(act.maps[i])
		expect(r["errors"].is_empty(), "%s valid: %s" % [act.maps[i].id, str(r["errors"])])
		expect(act.maps[i].subtitle_key != "", "%s has a story subtitle" % act.maps[i].id)
	var finale := act.maps[8]
	expect(finale.is_boss and finale.victory == Enums.Victory.KILL_BOSS, "act 1 finale is a boss map")
	expect_eq(finale.reward_hero_id, "zir_bladesinger", "Egon joins after the act 1 boss")
	expect_eq(act.maps[2].reward_hero_id, "", "no longer after zir_a1_03")
	var raising := act.maps.filter(func(m): return m.raises_hero_level).map(func(m): return m.id)
	expect_eq(raising, ["zir_a1_03", "zir_a1_09"], "story levels from the act bosses")


func _test_bosses() -> void:
	for id in ["drc_demon_lord", "myr_light_herald", "drc_dragon_woman", "drc_leviathan", "drc_boss_lorin", "myr_boss_etrusial", "myr_ascharam"]:
		var u := ContentDB.get_unit(id)
		expect(u != null and u.is_boss, "%s is a boss" % id)
		expect(u.boss_phases.size() >= 2, "%s has phases" % id)
		var last := 2.0
		for ph in u.boss_phases:
			expect(ph.hp_threshold < last, "%s thresholds descend" % id)
			last = ph.hp_threshold
			expect(ph.abilities.size() >= 1 and ph.abilities.size() <= 3, "%s: 1-3 skills per phase" % id)


func _test_placeholder_tokens() -> void:
	var u := UnitData.new()
	u.faction_id = "myrkur"
	u.target_class = Enums.TargetClass.FLYER
	var a := PlaceholderArt.token_of(u)
	expect(a != null and a.get_width() == PlaceholderArt.SIZE, "generated token for a unit without art")
	expect_eq(PlaceholderArt.token_of(u), a, "tokens are cached")
	u.target_class = Enums.TargetClass.SIEGE
	expect(PlaceholderArt.token_of(u) != a, "class changes the glyph")
	var h := ContentDB.get_hero("zir_warden")
	var file := ArtLookup.unit(h)
	expect_eq(PlaceholderArt.token_of(h), file if file != null else h.token, "real art wins")


func _test_wave_gen_elites() -> void:
	var r := EnemyRoster.new()
	r.melee = ContentDB.get_unit("drc_imp")
	r.ranged = ContentDB.get_unit("myr_hexer")
	r.flyer = ContentDB.get_unit("myr_gargoyle")
	r.assassin = ContentDB.get_unit("myr_wraith")
	r.siege = ContentDB.get_unit("myr_colossus")
	var elite := UnitData.new()
	elite.id = "test_elite"
	elite.target_class = Enums.TargetClass.MELEE
	elite.threat = 2.0
	var e := RosterElite.new()
	e.role = "melee"
	e.unit = elite
	e.min_act = 2
	e.share = 0.5
	r.elites = [e] as Array[RosterElite]
	expect(r.missing_classes().is_empty(), "roster covers all classes")
	var count := func(waves: Array[WaveData], id: String) -> int:
		var n := 0
		for w in waves:
			for g in w.groups:
				if g.unit.id == id:
					n += g.count
		return n
	var spec := _spec(5)
	spec["roster"] = r
	spec["act"] = 1
	var act1 := WaveGen.build(spec)
	expect_eq(count.call(act1, "test_elite"), 0, "no elites before min_act")
	spec["act"] = 2
	var act2 := WaveGen.build(spec)
	var n_elite: int = count.call(act2, "test_elite")
	var n_base: int = count.call(act2, "drc_imp")
	expect(n_elite > 0, "elites from min_act on")
	expect(n_elite < n_base, "threat 2 elites are fewer than base units (%d vs %d)" % [n_elite, n_base])
	var dict_spec := _spec(5)
	expect_eq(_sig(WaveGen.build(dict_spec)), _sig(WaveGen.build(_spec(5))), "dict rosters still work")


func _test_rosters() -> void:
	for id in ["myrkur", "dragon", "goldagath", "zireal", "harkim"]:
		var r := ContentDB.get_roster(id)
		expect(r != null, "roster %s exists" % id)
		if r == null:
			continue
		expect(r.missing_classes().is_empty(), "roster %s covers all 5 target classes: missing %s" % [id, str(r.missing_classes())])
		expect(not r.bosses.is_empty(), "roster %s has a boss" % id)
		expect(r.elites.size() >= 2 and r.elites.size() <= 3, "roster %s has 2-3 elites" % id)
		for b in r.bosses:
			expect(b.is_boss and not b.boss_phases.is_empty(), "%s: boss with phases" % b.id)
		for e in r.elites:
			expect(e.unit.threat > 1.0, "%s: elite threat > 1" % e.unit.id)
			expect(EnemyRoster.ROLE_CLASS[e.role] == e.unit.target_class, "%s: elite role matches its class" % e.unit.id)
		for u in r.all_units():
			expect(u.move_speed > 0.0, "%s walks" % u.id)
			expect(ContentDB.roster_of(u) == r, "%s maps back to roster %s" % [u.id, id])
			for t in u.traits:
				if t.kind == Enums.TraitKind.SPLIT:
					expect(t.spawn != null and t.spawn in r.all_units(), "%s: SPLIT child is part of the roster" % u.id)
	var traits := {}
	for r in ContentDB.rosters.values():
		for u in r.all_units():
			for t in u.traits:
				traits[t.kind] = true
	expect_eq(traits.size(), Enums.TraitKind.size(), "every trait is used by some enemy")


# Structure shared by every playable campaign; p = id prefix of its maps.
func _check_campaign(z: FactionData, p: String) -> void:
	var V := Enums.ActVariant
	for spec in [[1, V.NONE, p + "_a1_%02d", 9], [2, V.NONE, p + "_a2_%02d", 8], [3, V.NOBLE, p + "_a3n_%02d", 7], [3, V.CORRUPT, p + "_a3c_%02d", 7]]:
		var act := z.act(spec[0], spec[1])
		expect_eq(act.maps.size(), spec[3], "%s: map count" % act.id)
		for i in act.maps.size():
			expect_eq(act.maps[i].id, spec[2] % (i + 1), "%s: order" % act.id)
		expect(act.maps[act.maps.size() - 1].is_boss, "%s ends with a boss" % act.id)
		expect((act.intro != null and act.outro != null) or act.act_number == 1, "%s has an intro and an outro" % act.id)
		expect_eq(act.maps.filter(func(m): return m.raises_hero_level).size(), 2 if act.act_number == 1 else 1, "%s raises the level" % act.id)
	for ws in z.all_maps():
		expect(ws.intro != null and ws.outro != null, "%s has an intro and an outro" % ws.id)
		var r := MapValidator.validate_waveset(ws)
		expect(r["errors"].is_empty(), "%s valid: %s" % [ws.id, str(r["errors"])])
		expect(ws.guest_heroes.size() < ws.hero_limit(), "%s: room for own heroes" % ws.id)
		if ws.victory == Enums.Victory.KILL_BOSS:
			var has_boss := false
			for w in ws.waves:
				for g in w.groups:
					has_boss = has_boss or g.unit.is_boss
			expect(has_boss, "%s has a boss to kill" % ws.id)


func _test_zirael_acts() -> void:
	var z := ContentDB.get_faction("zireal")
	var V := Enums.ActVariant
	_check_campaign(z, "zir")
	var a1 := z.act(1).maps
	expect_eq(a1[3].guest_heroes.map(func(h): return h.id), ["zir_etrusial"], "Etrusial is a guest on zir_a1_04")
	expect_eq(a1[3].waves.filter(func(w): return w.guests_leave and w.event_dialog != null).size(), 1, "and falls once")
	expect_eq(a1[4].reward_hero_id, "zir_etrusial", "Etrusial joins after zir_a1_05")
	expect_eq(z.act(2).maps[3].reward_hero_id, "zir_liliana", "Liliana joins after zir_a2_04")
	for m in z.act(3, V.NOBLE).maps:
		expect("zir_liliana" in m.absent_heroes, "%s without Liliana" % m.id)
	for m in z.act(3, V.CORRUPT).maps:
		expect("zir_bladesinger" in m.absent_heroes and m.guest_heroes.size() == 1, "%s: Lorin instead of Egon" % m.id)
	var woman := ContentDB.get_unit("drc_dragon_woman")
	expect(woman.flees and woman.boss_phases[1].form_name_key == "UNIT_DRC_LEVIATHAN_NAME", "the dragon woman becomes the leviathan")


func _test_goldagath_acts() -> void:
	var g := ContentDB.get_faction("goldagath")
	var V := Enums.ActVariant
	_check_campaign(g, "gol")
	expect(g.playable and g.tileset != null and g.material_id == "mat_goldagath", "playable with its own look and material")
	expect_eq(ContentDB.get_faction("zireal").unlocks_faction_id, "goldagath", "Zirael's side choice opens the north")
	expect_eq(g.starter_hero_id, "gol_grom", "Grom is the starter")
	var services := {}
	for c in g.cities:
		for s in c.services:
			services[s] = true
	expect_eq(services.size(), Enums.CityService.size(), "the base offers every service")
	for ws in g.all_maps():
		expect_eq(ws.faction_id, "goldagath", "%s belongs to the north" % ws.id)
		expect(ws.loot_table.id.begins_with("loot_gol"), "%s has northern loot" % ws.id)
	var rewards := {}
	for ws in g.all_maps():
		if ws.reward_hero_id != "":
			rewards[ws.id] = ws.reward_hero_id
	expect_eq(rewards, { "gol_a1_05": "gol_fala", "gol_a1_09": "gol_arnora", "gol_a3n_07": "gol_illya", "gol_a3c_07": "gol_illya" }, "heroes join")
	var noble := g.act(3, V.NOBLE).maps
	var corrupt := g.act(3, V.CORRUPT).maps
	for i in 7:
		expect_eq(noble[i].absent_heroes, ["gol_grom", "gol_iskor", "gol_reithur"] if i == 6 else [], "%s: the friends leave before the finale" % noble[i].id)
		expect_eq(corrupt[i].absent_heroes, ["gol_fala"] if i >= 3 else [], "%s: Fala after his betrayal" % corrupt[i].id)
	expect_eq(noble[6].reward_hero_transform, Enums.TransformState.NOBLE, "Illya joins ennobled")
	expect_eq(corrupt[6].reward_hero_transform, Enums.TransformState.CORRUPT, "or corrupted")
	var bosses := []
	for w in noble[6].waves:
		for grp in w.groups:
			if grp.unit.is_boss:
				bosses.append(grp.unit.id)
	expect_eq(bosses, ["gol_boss_reithur", "gol_boss_iskor", "gol_boss_grom", "drc_boss_lorin_friend"], "four men come, Lorin last")
	expect_eq(ContentDB.heroes["gol_illya"].ability.charge_kills, 12, "Dracul mode charges by kills")
	for h in ContentDB.heroes_of("goldagath"):
		expect(h.blood_rage > 0.0, "%s has hot blood" % h.id)


func _test_azar_acts() -> void:
	var a := ContentDB.get_faction("azar")
	var V := Enums.ActVariant
	_check_campaign(a, "aza")
	expect(a.playable and a.tileset != null and a.material_id == "mat_azar", "playable with its own look and material")
	expect_eq(ContentDB.get_faction("goldagath").unlocks_faction_id, "azar", "the north's side choice opens the south")
	expect_eq(a.starter_hero_id, "aza_ibraham", "Ibraham is the starter")
	var services := {}
	for c in a.cities:
		for s in c.services:
			services[s] = true
	expect_eq(services.size(), Enums.CityService.size(), "the base offers every service")
	var rewards := {}
	var arrivals := {}
	for ws in a.all_maps():
		expect_eq(ws.faction_id, "azar", "%s belongs to the south" % ws.id)
		expect(ws.loot_table.id.begins_with("loot_aza"), "%s has southern loot" % ws.id)
		expect(ws.spirit_melee != null and ws.spirit_ranged != null, "%s: the fallen leave spirits" % ws.id)
		if ws.reward_hero_id != "":
			rewards[ws.id] = ws.reward_hero_id
		for w in ws.waves:
			for id in w.guests_arrive:
				arrivals[ws.id] = id
				expect(w.event_dialog != null and ws.guest_heroes.any(func(h): return h.id == id), "%s: %s is a guest and says something" % [ws.id, id])
	expect_eq(rewards, { "aza_a1_03": "aza_azagor", "aza_a2_02": "aza_etrusial", "aza_a2_03": "aza_liliana",
		"aza_a3n_07": "aza_ardavan", "aza_a3c_07": "aza_ardavan" }, "heroes join")
	expect_eq(arrivals, { "aza_a1_07": "aza_ardavan", "aza_a2_04": "aza_ardavan", "aza_a2_08": "zir_myth", "aza_a3c_07": "zir_myth" }, "rescues mid-match")
	var noble := a.act(3, V.NOBLE).maps
	var corrupt := a.act(3, V.CORRUPT).maps
	for i in 7:
		expect("aza_liliana" in noble[i].absent_heroes and "aza_etrusial" in noble[i].absent_heroes, "%s: both leave him" % noble[i].id)
		expect_eq("aza_azagor" in noble[i].absent_heroes, i >= 5, "%s: Azagor leaves before he becomes the boss" % noble[i].id)
		expect_eq(corrupt[i].absent_heroes, ["aza_kevthar"], "%s: Kevthar leaves" % corrupt[i].id)
	expect_eq(noble[6].reward_hero_transform, Enums.TransformState.NOBLE, "Ardavan joins ennobled")
	expect_eq(corrupt[6].reward_hero_transform, Enums.TransformState.CORRUPT, "or corrupted")
	expect(not ContentDB.get_unit("hrk_boss_prince").flees and ContentDB.get_unit("hrk_boss_prince_freed").flees, "the prince dies or is freed")
	for id in ["hrk_alar_blade", "hrk_alar_judge", "hrk_alar_monk"]:
		var u := ContentDB.get_unit(id)
		expect(u != null and not u.is_boss and u.threat >= 5.0, "%s: elite without a boss bar" % id)
	for id in CampaignAza.COPIES:
		var own: HeroData = ContentDB.heroes[id]
		var model: HeroData = ContentDB.heroes[CampaignAza.COPIES[id]]
		expect(own.name_key == model.name_key and own.max_hp == model.max_hp and own.faction_id == "azar", "%s is the same person" % id)


# Every scene of the story structure is used by a map, an act, a boss or a city.
func _test_story_structure() -> void:
	var z := ContentDB.get_faction("zireal")
	var g := ContentDB.get_faction("goldagath")
	var s := ContentDB.get_faction("azar")
	var used := {}
	var maps := z.all_maps() + g.all_maps() + s.all_maps()
	maps.append(z.prologue)
	for ws in maps:
		for c in [ws.intro, ws.outro]:
			if c != null:
				used[c.id] = true
		for w in ws.waves:
			if w.event_dialog != null:
				used[w.event_dialog.id] = true
	used[SceneRouter.EPILOGUE_ID] = true   # played by the router (story_test)
	for a in z.acts + g.acts + s.acts:
		for c in [a.intro, a.outro]:
			if c != null:
				used[c.id] = true
	for c in z.cities + g.cities + s.cities:
		expect(c.dialogs.size() >= 2, "%s: conversations" % c.id)
		for d in c.dialogs:
			used[d.id] = true
			expect(d.requires_cleared == "" or ContentDB.get_waveset(d.requires_cleared) != null, "%s: condition exists" % d.id)
	for u in ContentDB.units.values():
		for ph in u.boss_phases:
			if ph.dialog != null:
				used[ph.dialog.id] = true
	for table in [CampaignStory.CUTSCENES, CampaignStory.DIALOGS, CampaignStory.HUB,
			CampaignStoryGol.CUTSCENES, CampaignStoryGol.DIALOGS, CampaignStoryGol.HUB,
			CampaignStoryAza.CUTSCENES, CampaignStoryAza.DIALOGS, CampaignStoryAza.HUB]:
		for id in table:
			expect(used.has(id), "story scene %s is used" % id)
