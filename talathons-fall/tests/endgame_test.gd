# M13: the shared economy after the epilogue, the endless map, blessings and the ritual.
extends TestSuite


func _run() -> void:
	tag = "ENDGAME"
	Unlock.set_full(true)
	_merge()
	_load_old_save()
	_waves()
	_blessings()
	_run_ends()
	_rewards()
	_ritual()


func _merge() -> void:
	GameState.start_new_game("zireal")
	expect(not GameState.check_endgame(), "no endgame before the epilogue")
	GameState.currencies[GameState.GOLD] = 100
	GameState.add_currency(GameState.POTION, 2)
	GameState.set_hero_hp("zir_warden", 50)
	var a := GameState.grant_item("iron_blade")
	GameState.equip("zir_warden", Enums.EquipSlot.WEAPON, a)
	GameState.unlock_faction("goldagath")
	GameState.switch_faction("goldagath")
	GameState.currencies[GameState.GOLD] = 30
	GameState.add_currency(GameState.POTION, 1)
	GameState.add_currency("mat_goldagath", 4)
	var b := GameState.grant_item("iron_blade")
	GameState.troop_levels["gol_barracks_clan"] = 3
	expect(GameState.merge_wallets(), "merges")
	expect(not GameState.merge_wallets(), "only once")
	expect(GameState.wallets.is_empty(), "no separate wallets left")
	expect_eq(GameState.get_currency(GameState.GOLD), 130, "gold adds up")
	expect_eq(GameState.potion_count(), 3, "potions add up")
	expect_eq(GameState.get_currency("mat_goldagath"), 4, "materials stay apart")
	expect(GameState.is_owned("zir_warden") and GameState.is_owned("gol_grom"), "all heroes")
	expect_eq(GameState.hero_current_hp("zir_warden"), 50, "HP kept")
	expect_eq(GameState.equipped_item("zir_warden", Enums.EquipSlot.WEAPON), a, "equipment kept")
	expect(b in GameState.inventory_for_slot(Enums.EquipSlot.WEAPON) and a != b, "both inventories")
	expect_eq(GameState.troop_level("gol_barracks_clan"), 3, "troop levels kept")
	expect_eq(GameState.team_ids, ["gol_grom"] as Array[String], "the active team stays")
	GameState.equip("gol_grom", Enums.EquipSlot.WEAPON, a)
	expect_eq(GameState.equipped_item("zir_warden", Enums.EquipSlot.WEAPON), "", "equipment moves between factions")
	var before := SaveManager.to_dict()
	expect(SaveManager.from_dict(JSON.parse_string(JSON.stringify(before))), "saves")
	expect_eq(JSON.stringify(SaveManager.to_dict()), JSON.stringify(before), "round trip")
	expect(GameState.switch_faction("zireal"), "switches")
	expect_eq(GameState.team_ids, ["zir_warden"] as Array[String], "every campaign keeps its team")
	expect(GameState.loadout_buildings.size() > 0 and GameState.loadout_buildings[0].begins_with("zir_"), "and its buildings")
	expect_eq(GameState.get_currency(GameState.GOLD), 130, "same purse")


# A game that saw the epilogue before the endgame existed (save v7).
func _load_old_save() -> void:
	GameState.start_new_game("zireal")
	expect(GameState.dev_open_endgame(), "developer shortcut")
	expect(GameState.is_endgame_open() and GameState.all_campaigns_done(), "opens the endgame")
	expect_eq(GameState.owned_heroes.size(), ContentDB.heroes.size(), "with all heroes")
	expect_eq(GameState.faction_id, "zireal", "and stays in the campaign")
	var d := SaveManager.to_dict()
	d = JSON.parse_string(JSON.stringify(d))
	d["version"] = 7
	d.erase("shared_economy")
	d.erase("teams")
	d["wallets"] = { "azar": { "owned_heroes": ["aza_ibraham"], "team_ids": ["aza_ibraham"], "currencies": { "gold": 7 } } }
	var gold := int(d["currencies"]["gold"])
	expect(SaveManager.from_dict(d), "v7 loads")
	expect(GameState.is_endgame_open(), "and is merged")
	expect_eq(GameState.get_currency(GameState.GOLD), gold + 7, "nothing lost")
	d["seen_dialogs"] = []
	expect(SaveManager.from_dict(d) and not GameState.is_endgame_open(), "without the epilogue nothing merges")


# ---------------------------------------------------------------------------
# The rift
# ---------------------------------------------------------------------------
func _roster() -> EnemyRoster:
	return ContentDB.get_roster("myrkur")


func _sig(w: WaveData) -> String:
	var s := ""
	for g in w.groups:
		s += "%s:%d:%d:%.1f|" % [g.unit.id, g.count, g.path_index, g.delay]
	return s


func _waves() -> void:
	var ws := ContentDB.rift
	expect(ws != null and ws.endless, "the rift map exists")
	var r := MapValidator.validate_waveset(ws)
	expect(r["errors"].is_empty(), "rift valid: %s" % str(r["errors"]))
	var bosses := {}
	var differs := false
	for i in 60:
		var w := EndlessGen.build(ws.layout, _roster(), ws.endless_bosses, 7, i)
		expect_eq(_sig(w), _sig(EndlessGen.build(ws.layout, _roster(), ws.endless_bosses, 7, i)), "same seed, same wave %d" % i)
		differs = differs or _sig(w) != _sig(EndlessGen.build(ws.layout, _roster(), ws.endless_bosses, 8, i))
		var n := 0
		var b := 0
		for g in w.groups:
			n += g.count
			if g.unit.is_boss:
				b += 1
				bosses[g.unit.id] = true
			elif g.unit.target_class == Enums.TargetClass.FLYER:
				expect_eq(g.path_index, ws.layout.paths.size() - 1, "flyers take their own route")
			if i + 1 < EndlessGen.ELITES[2]:
				expect(g.unit.threat <= 1.0 or g.unit.is_boss, "no elites in wave %d (%s)" % [i + 1, g.unit.id])
		expect(n > 0 and n <= 45, "wave %d has a sane size (%d)" % [i + 1, n])
		expect_eq(b > 0, EndlessGen.is_boss_wave(i), "bosses every fifth wave (%d)" % (i + 1))
	expect(differs, "another seed, other waves")
	expect(bosses.size() >= 8, "many different bosses (%d)" % bosses.size())
	expect(EndlessGen.hp_mult(20) > EndlessGen.hp_mult(10), "it gets harder")


func _hero_entry(id: String) -> Dictionary:
	var h := ContentDB.get_hero(id)
	return { "id": id, "data": h, "stats": Progression.hero_stats(h, 5, 0, {}), "abilities": [h.ability] }


func _sim(ids := ["gol_fala", "zir_archer"]) -> MatchSim:
	var sim := MatchSim.new()
	sim.setup(ContentDB.rift, ids.map(_hero_entry), ContentDB.target_rules)
	sim.setup_endless(_roster(), ContentDB.blessings.values(), 5)
	return sim


func _run_ends() -> void:
	var sim := _sim()
	sim.call_next_wave()
	expect_eq(sim.waves_cleared(), 0, "nothing cleared while the wave is coming")
	var t := 0.0
	while sim.phase != MatchSim.Phase.ENDED and t < 600.0:
		sim.step(0.1)
		t += 0.1
	expect(sim.phase == MatchSim.Phase.ENDED, "a run without defence ends")
	expect(ContentDB.rift.waves.is_empty(), "the shared resource stays untouched")
	expect(sim.result()["waves_cleared"] < sim.wave_index + 1, "lost waves do not count")
	sim.dispose()
	# Reinforcements wait at the cap.
	sim = _sim()
	sim.lives = 100000
	for i in 30:
		sim.call_next_wave()
	for i in 200:
		sim.step(0.1)
		expect(sim.alive_enemies().size() <= MatchSim.ENDLESS_MAX_ALIVE + 10, "enemy cap")
		if sim.alive_enemies().size() > MatchSim.ENDLESS_MAX_ALIVE + 10:
			break
	sim.dispose()


# ---------------------------------------------------------------------------
# Blessings
# ---------------------------------------------------------------------------
func _bless(sim: MatchSim, effect: int, times := 1) -> void:
	for b in ContentDB.blessings.values():
		if b.effect == effect:
			for i in times:
				sim.add_blessing(b)
			return


func _dummy(sim: MatchSim) -> SimUnit:
	var e := sim.spawn_enemy(ContentDB.get_unit("myr_colossus"))
	e.max_hp = 1e7
	e.hp = 1e7
	e.defense = 0.0
	return e


func _blessings() -> void:
	var E := Enums.BlessingEffect
	expect_eq(ContentDB.blessings.size(), 12, "12 blessings")
	var per := [0, 0]
	for b in ContentDB.blessings.values():
		per[b.power] += 1
		expect(b.max_level() == 3 and b.value(3) > b.value(1), "%s grows" % b.id)
	expect_eq(per, [6, 6], "six of each power")

	var sim := _sim()
	sim.resource = 99.0
	var hero := sim.deploy_hero("gol_fala", ContentDB.rift.layout.deploy_path_cells[0])
	var foe := _dummy(sim)
	hero.hp = hero.max_hp
	var plain := sim._hit(hero, foe, 100.0)
	expect_eq(plain, 100.0, "no blessing, no change")
	_bless(sim, E.ATTACK)
	expect(is_equal_approx(sim._hit(hero, foe, 100.0), 112.0), "attack +12 %")
	_bless(sim, E.BURN_HITS)
	sim._hit(hero, foe, 100.0)
	expect(foe.burn_dps > 0.0, "hits burn")
	var dps := foe.burn_dps
	foe.burn_dps = 0.0
	_bless(sim, E.BURN_POWER)
	sim._hit(hero, foe, 100.0)
	expect(foe.burn_dps > dps * 1.4, "fire burns hotter")
	expect(sim.favours[Enums.BlessingPower.ELDUR] and not sim.alliance, "three picks win Eldur's favour")
	hero.hp = hero.max_hp * 0.5
	_bless(sim, E.LIFESTEAL)
	sim._hit(hero, foe, 100.0)
	expect(hero.hp > hero.max_hp * 0.5, "life steal")
	hero.hp = hero.max_hp * 0.5
	var before := sim._hit(hero, foe, 100.0)
	hero.hp = hero.max_hp * 0.5
	_bless(sim, E.RAGE)
	expect(sim._hit(hero, foe, 100.0) > before * 1.1, "wounded heroes hit harder")
	expect_eq(sim._hit(foe, hero, 200.0), Targeting.damage(200.0, hero.defense), "enemies are not blessed")
	# Eldur's favour
	var a := sim.spawn_enemy(ContentDB.get_unit("myr_myrk"))
	a.pos = foe.pos
	var hp := foe.hp
	sim._kill(a)
	expect(foe.hp < hp, "fallen enemies explode")
	# Galdur
	var cost := sim.hero_cost("zir_archer")
	_bless(sim, E.DEPLOY, 3)
	expect(sim.hero_cost("zir_archer") < cost, "cheaper to deploy")
	expect(sim.alliance and sim.lives == ContentDB.rift.lives + 1, "3 + 3 = alliance and one life")
	var slot: Dictionary = sim.heroes["gol_fala"]
	var recharged := 0
	for i in 3:
		slot["ability_cd"][0] = 0.0
		sim.trigger_hero_ability("gol_fala", 0)
		recharged += int(slot["ability_cd"][0] == 0.0)
	expect_eq(recharged, 1, "every third ability is ready at once")
	_bless(sim, E.COOLDOWN)
	slot["ability_cd"][0] = 10.0
	sim._tick_heroes(1.0)
	expect(is_equal_approx(slot["ability_cd"][0], 8.8), "abilities charge 20 % faster")
	hero.hp = 100.0
	hero.shield_hp = 0.0
	_bless(sim, E.HEAL)
	_bless(sim, E.SHIELD)
	sim._tick_blessings(1.0)
	expect(hero.hp > 100.0 and hero.shield_hp > 0.0, "healing over time and a shield")
	sim.resource = 0.0
	sim.phase = MatchSim.Phase.PREP
	_bless(sim, E.REGEN)
	sim.step(1.0)
	expect(is_equal_approx(sim.resource, 1.2), "more resource (%.2f)" % sim.resource)
	_bless(sim, E.BOUNTY)
	sim.resource = 0.0
	var m := sim.spawn_enemy(ContentDB.get_unit("myr_colossus"))
	m.pos = Vector2(100, 100)
	sim._kill(m)
	expect(is_equal_approx(sim.resource, 5.0), "more bounty (%.2f)" % sim.resource)
	_bless(sim, E.TOWERS)
	expect(sim._blessed_attack(SimBuilding.new(), 100.0) > 100.0 * 1.12 * 1.2, "stronger towers")
	sim.dispose()

	# The offer after a boss
	sim = _sim()
	var offers := []
	sim.blessing_offered.connect(func(o): offers.append(o.duplicate()))
	var boss := sim.spawn_enemy(ContentDB.get_unit("myr_light_herald"), 0, 4)
	var twin := sim.spawn_enemy(ContentDB.get_unit("myr_myrk_lord"), 0, 4)
	sim._kill(boss)
	expect(offers.is_empty(), "both bosses of a wave must fall")
	sim._kill(twin)
	expect_eq(offers.size(), 1, "then the powers offer something")
	expect_eq(offers[0].size(), 3, "three to choose from")
	expect(offers[0].any(func(b): return b.power == 0) and offers[0].any(func(b): return b.power == 1), "from both powers")
	expect(sim.choose_blessing(offers[0][1]) and sim.blessing_level(offers[0][1].id) == 1, "one is taken")
	expect(not sim.choose_blessing(offers[0][0]), "only one")
	sim.dispose()


# ---------------------------------------------------------------------------
# Rewards and the ritual
# ---------------------------------------------------------------------------
func _rewards() -> void:
	GameState.start_new_game("zireal")
	GameState.dev_open_endgame()
	GameState.currencies[GameState.CRYSTAL] = 0
	GameState.start_rift()
	GameState.bank_rift(12)
	expect_eq(GameState.get_currency(GameState.CRYSTAL), 9 + 3 * 2, "crystals per wave, deeper gives more")
	expect(not GameState.bank_rift(12), "no wave pays twice")
	var hp := GameState.hero_current_hp("zir_warden")
	var r := GameState.finish_rift({ "waves_cleared": 30, "hero_hp": { "zir_warden": 0 } })
	expect_eq(r["crystals"], 9 + 20 + 33, "30 waves")
	expect(r["gold"] > 0 and not r["items"].is_empty() and r["record"], "gold, loot, a record")
	expect_eq(GameState.hero_current_hp("zir_warden"), hp, "no wounds from the rift")
	expect_eq(GameState.rift["best"], 30, "best depth")
	GameState.start_rift()
	expect(not GameState.finish_rift({ "waves_cleared": 3 })["record"], "no record")
	expect_eq([GameState.rift["best"], GameState.rift["last"], GameState.rift["runs"]], [30, 3, 2], "statistics")
	GameState.set_loadout(ContentDB.rift, ["gol_fala"] as Array[String], ["aza_x"] as Array[String])
	expect_eq(GameState.loadout_of(ContentDB.rift)["team_ids"], ["gol_fala"] as Array[String], "the rift has its own team")
	expect(GameState.team_ids[0] != "gol_fala", "the campaign keeps its own")
	GameState.ascension["gol_fala"] = 1
	var before := SaveManager.to_dict()
	expect(SaveManager.from_dict(JSON.parse_string(JSON.stringify(before))), "loads")
	expect_eq(JSON.stringify(SaveManager.to_dict()), JSON.stringify(before), "rift and ascension survive the save")


func _ritual() -> void:
	GameState.start_new_game("zireal")
	expect(not GameState.can_ascend("zir_warden"), "no ritual before the epilogue")
	GameState.dev_open_endgame()
	GameState.currencies = {}
	expect(not GameState.ascend("zir_warden"), "it has its price")
	for c in [GameState.CRYSTAL, GameState.GOLD, "mat_zireal", "mat_goldagath", "mat_azar"]:
		GameState.currencies[c] = 100000
	var h := ContentDB.get_hero("zir_warden")
	GameState.set_hero_hp("zir_warden", 1000)
	var mx := GameState.hero_max_hp("zir_warden")
	var ab := GameState.hero_abilities("zir_warden")
	expect(GameState.ascend("zir_warden"), "Champion -> Legend")
	expect_eq(GameState.get_currency(GameState.CRYSTAL), 100000 - 180, "crystals paid")
	expect_eq(GameState.get_currency("mat_zireal"), 100000 - 10, "material of the hero's faction")
	expect_eq(GameState.hero_tier("zir_warden"), Enums.HeroTier.LEGEND, "tier rises")
	expect_eq(GameState.hero_max_hp("zir_warden"), int(round(h.max_hp * 1.6 * 1.2)), "+20 % HP")
	expect_eq(GameState.missing_hp("zir_warden"), mx - 1000, "wounds stay the same")
	expect(GameState.hero_abilities("zir_warden")[0].cooldown < ab[0].cooldown and h.ability.cooldown == ab[0].cooldown, "faster ability, data untouched")
	expect_eq(GameState.hero_abilities("zir_warden").size(), ab.size(), "no own ability yet")
	expect(GameState.ascend("zir_warden") and not GameState.ascend("zir_warden"), "-> Myth, then it ends")
	expect_eq(GameState.hero_abilities("zir_warden")[-1], h.ability_myth, "the own ability of the myth")
	GameState.ascend("zir_etrusial")
	expect_eq(GameState.hero_tier("aza_etrusial"), Enums.HeroTier.MYTH, "one person, one ascension")
	expect(not GameState.can_ascend("aza_etrusial"), "and one price")
	for id in ["zir_myth", "gol_illya", "aza_ardavan"]:
		expect(not GameState.can_ascend(id), "%s is the top already" % id)
	# The real myths stay on top.
	var weakest := INF
	var strongest := 0.0
	for hero in ContentDB.heroes.values():
		var steps: int = Enums.HeroTier.MYTH - hero.tier
		var st := Progression.hero_stats(hero, 5, 0, {}, steps)
		var power: float = st["max_hp"] * st["attack"] / st["attack_interval"]
		if steps == 0:
			weakest = minf(weakest, power)
			expect(hero.ability_myth == null, "%s needs none" % hero.id)
		else:
			strongest = maxf(strongest, power)
			expect(hero.ability_myth != null, "%s has an own ability" % hero.id)
	expect(strongest < weakest, "risen myths stay below the born ones (%d < %d)" % [strongest, weakest])
