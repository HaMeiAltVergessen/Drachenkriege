# Meta loop: stats, equipment rolls, transform, healing, recruiting, idle,
# troop upgrades, map locks / demo boundary / side choice, match rewards.
extends TestSuite


func _run() -> void:
	_test_bestiary_entries()
	tag = "META"
	_test_progression_math()
	_test_equipment_rolls()
	_test_transform()
	_test_heal_and_regen()
	_test_recruit()
	_test_idle()
	_test_troop_upgrades()
	_test_map_locks()
	_test_leaving_heroes()
	_test_dev_skip()
	_test_match_result()
	_test_stars()
	_test_difficulty()
	_test_campaign_switch()
	_test_cutscene_wrap()
	_test_known_enemies()


func _fresh() -> void:
	GameState.start_new_game("zireal")


func _test_progression_math() -> void:
	var s := Progression.scaled_stats({ "hp": 1000, "attack": 100, "defense": 50 }, 3, Enums.TransformState.NONE)
	expect_eq(s["hp"], 1300, "level 3 = +30 %")
	var t := Progression.scaled_stats({ "hp": 1000, "attack": 100, "defense": 50 }, 1, Enums.TransformState.NOBLE)
	expect_eq(t["attack"], 130, "transform +30 %")
	expect_eq(Progression.story_level(0), 1, "story level starts at 1")
	expect_eq(Progression.story_level(9), 5, "story level capped at 5")
	var h := ContentDB.get_hero("zir_warden")
	var st := Progression.hero_stats(h, 1, 0, { "hp": 100, "attack": 10, "defense": 0, "haste": 100 })
	expect_eq(st["max_hp"], h.max_hp + 100, "flat equip HP")
	expect(is_equal_approx(st["attack_interval"], h.attack_interval / 2.0), "100 % haste halves the interval")


func _test_equipment_rolls() -> void:
	_fresh()
	var tpl := ContentDB.get_item("wrath_edge")
	var a := RandomNumberGenerator.new()
	a.seed = 42
	var b := RandomNumberGenerator.new()
	b.seed = 42
	expect_eq(tpl.roll(a), tpl.roll(b), "rolls deterministic for a seed")
	for i in 20:
		var r := tpl.roll(a)
		expect(r["attack"] >= 26 and r["attack"] <= 36 and r["hp"] == 0, "roll inside range")
	var inst := GameState.grant_item("wrath_edge", { "hp": 0, "attack": 30, "defense": 0, "haste": 7 })
	var base_atk: int = GameState.hero_stats("zir_warden")["attack"]
	expect(GameState.equip("zir_warden", Enums.EquipSlot.WEAPON, inst), "equip weapon")
	expect(not GameState.equip("zir_warden", Enums.EquipSlot.ARMOR, inst), "wrong slot rejected")
	expect_eq(GameState.hero_stats("zir_warden")["attack"], base_atk + 30, "rolled attack applied")
	expect_eq(GameState.equipment_bonus("zir_warden")["haste"], 7, "rolled haste summed")
	expect(inst not in GameState.inventory_for_slot(Enums.EquipSlot.WEAPON), "equipped item leaves inventory")
	# Damage is kept in absolute terms when max HP changes.
	var armor := GameState.grant_item("dragon_scale", { "hp": 300, "attack": 0, "defense": 25, "haste": 0 })
	GameState.set_hero_hp("zir_warden", GameState.hero_max_hp("zir_warden") - 200)
	GameState.equip("zir_warden", Enums.EquipSlot.ARMOR, armor)
	expect_eq(GameState.missing_hp("zir_warden"), 200, "damage kept after equipping armor")
	GameState.unequip("zir_warden", Enums.EquipSlot.ARMOR)
	expect_eq(GameState.missing_hp("zir_warden"), 200, "damage kept after unequipping")
	GameState.unequip("zir_warden", Enums.EquipSlot.WEAPON)
	expect_eq(GameState.hero_stats("zir_warden")["attack"], base_atk, "unequip removes bonus")


func _test_transform() -> void:
	_fresh()
	expect(not GameState.can_transform("zir_warden", Enums.TransformState.NOBLE), "no energy, no transform")
	GameState.add_currency(GameState.ENERGY_NOBLE, 5)
	var atk: int = GameState.hero_stats("zir_warden")["attack"]
	expect(GameState.transform("zir_warden", Enums.TransformState.NOBLE), "transform with 5 energy")
	expect_eq(GameState.get_currency(GameState.ENERGY_NOBLE), 0, "energy spent")
	expect(GameState.hero_stats("zir_warden")["attack"] > atk, "transform raises stats")
	expect_eq(GameState.hero_abilities("zir_warden").size(), 2, "transform ability added")
	GameState.add_currency(GameState.ENERGY_CORRUPT, 5)
	expect(not GameState.transform("zir_warden", Enums.TransformState.CORRUPT), "only one transform per hero")


func _test_heal_and_regen() -> void:
	_fresh()
	var mx := GameState.hero_max_hp("zir_warden")
	GameState.set_hero_hp("zir_warden", mx - 1000)
	var cost := GameState.heal_cost("zir_warden")
	expect_eq(cost, 100, "1000 missing HP * 0.1 gold (champion)")
	GameState.currencies[GameState.GOLD] = 50
	expect(not GameState.heal("zir_warden"), "cannot heal without gold")
	GameState.currencies[GameState.GOLD] = 150
	expect(GameState.heal("zir_warden"), "paid heal")
	expect_eq(GameState.hero_current_hp("zir_warden"), mx, "fully healed")
	expect_eq(GameState.get_currency(GameState.GOLD), 50, "gold spent")
	GameState.set_hero_hp("zir_warden", 0)
	expect(GameState.is_fallen("zir_warden"), "0 HP = fallen")
	GameState.regen_all(0.1)
	expect_eq(GameState.hero_current_hp("zir_warden"), int(ceil(mx * 0.1)), "free regeneration 10 %")


func _test_recruit() -> void:
	_fresh()
	expect(not GameState.can_recruit("zir_bladesinger"), "legends are story rewards")
	expect(not GameState.can_recruit("zir_myth"), "myths are faction finales")
	expect(not GameState.can_recruit("zir_archer"), "cannot afford at start")
	GameState.currencies[GameState.GOLD] = 1000
	GameState.currencies[GameState.material_id()] = 10
	expect(GameState.recruit("zir_archer"), "champion recruited")
	expect(GameState.is_owned("zir_archer"), "now owned")
	expect_eq(GameState.get_currency(GameState.GOLD), 750, "gold price paid")
	expect_eq(GameState.get_currency("mat_zireal"), 8, "material price paid")
	expect(not GameState.recruit("zir_archer"), "cannot recruit twice")


func _test_idle() -> void:
	_fresh()
	var cfg := ContentDB.economy
	expect_eq(Idle.effective_seconds(1000, 1000 + 3600, 8.0), 3600.0, "one hour")
	expect_eq(Idle.effective_seconds(1000, 1000 + 20 * 3600, 8.0), 8.0 * 3600.0, "soft cap 8 h")
	expect_eq(Idle.effective_seconds(5000, 1000, 8.0), 0.0, "clock going back gives nothing")
	expect_eq(Idle.gold_for(3600.0, 0, cfg), int(cfg.idle_gold_base_per_hour), "base gold per hour")
	var gold := GameState.get_currency(GameState.GOLD)
	GameState.set_hero_hp("zir_warden", 0)
	GameState.last_tick_unix = 100000
	var rep := GameState.apply_elapsed(100000 + 2 * 3600)
	expect_eq(rep["gold"], int(2 * cfg.idle_gold_base_per_hour), "two idle hours of gold")
	expect_eq(GameState.get_currency(GameState.GOLD), gold + rep["gold"], "idle gold credited")
	expect(GameState.hero_current_hp("zir_warden") > 0, "idle regeneration heals fallen heroes")


func _test_troop_upgrades() -> void:
	_fresh()
	var id := "zir_barracks_footman"
	expect(not GameState.can_upgrade_troop(id), "not affordable at start without material")
	GameState.currencies[GameState.GOLD] = 10000
	GameState.currencies["mat_zireal"] = 100
	for i in 5:
		expect(GameState.upgrade_troop(id), "upgrade %d" % (i + 1))
	expect(not GameState.upgrade_troop(id), "max level 5")
	expect(is_equal_approx(GameState.troop_mult(id), 1.5), "+10 % per level")


func _test_map_locks() -> void:
	_fresh()
	var ws1 := ContentDB.get_waveset("zir_a1_01")
	var ws2 := ContentDB.get_waveset("zir_a1_02")
	expect(GameState.is_map_unlocked(ws1), "first map open")
	expect_eq(GameState.map_lock_reason(ws2), "UI_LOCK_PREVIOUS", "second map locked")
	GameState.campaign()["cleared"].append("zir_a1_01")
	expect(GameState.is_map_unlocked(ws2), "second map unlocked after first")
	# Demo boundary: act 2 is not demo-playable.
	var z := ContentDB.get_faction("zireal")
	var a2 := z.act(2).maps
	for m in z.act(1).maps:
		GameState.campaign()["cleared"].append(m.id)
	expect_eq(GameState.map_lock_reason(a2[0]), "UI_LOCK_DEMO", "act 2 behind demo boundary")
	GameState.full_unlocked = true
	expect(GameState.is_map_unlocked(a2[0]), "full version unlocks act 2")
	expect(not GameState.needs_side_choice(), "no side choice before act 2 is done")
	for m in a2:
		GameState.campaign()["cleared"].append(m.id)
	expect(GameState.needs_side_choice(), "side choice after act-2 finale")
	GameState.choose_side(Enums.ActVariant.CORRUPT)
	expect(not GameState.needs_side_choice(), "side chosen once")
	GameState.choose_side(Enums.ActVariant.NOBLE)
	expect_eq(GameState.chosen_side(), Enums.ActVariant.CORRUPT, "side cannot be changed")
	# The other side opens after the finale of the chosen one.
	var noble := z.act(3, Enums.ActVariant.NOBLE).maps
	var chaos := z.act(3, Enums.ActVariant.CORRUPT).maps
	expect(GameState.is_map_unlocked(chaos[0]), "chosen side open")
	expect_eq(GameState.map_lock_reason(noble[0]), "UI_LOCK_SIDE", "other side closed")
	for m in chaos:
		GameState.campaign()["cleared"].append(m.id)
	expect(GameState.is_side_open(Enums.ActVariant.NOBLE) and GameState.is_map_unlocked(noble[0]), "other side opens after the finale")
	expect(not GameState.is_map_unlocked(noble[1]), "and is played in order")


func _test_leaving_heroes() -> void:
	_fresh()
	GameState.full_unlocked = true
	for id in ["zir_bladesinger", "zir_liliana", "zir_etrusial"]:
		GameState.own(id)
	var blade := GameState.grant_item("iron_blade")
	var spear := GameState.grant_item("runed_spear")
	GameState.equip("zir_bladesinger", Enums.EquipSlot.WEAPON, blade)
	GameState.equip("zir_warden", Enums.EquipSlot.WEAPON, spear)
	expect(not GameState.is_away("zir_bladesinger"), "nobody is away before the choice")
	GameState.choose_side(Enums.ActVariant.CORRUPT)
	expect(GameState.is_away("zir_bladesinger") and not GameState.is_away("zir_liliana"), "Chaos: Egon leaves")
	expect(blade in GameState.inventory_for_slot(Enums.EquipSlot.WEAPON), "the gear of the leaving hero is free again")
	expect(GameState.is_equipped(spear), "others keep theirs")
	expect(GameState.is_owned("zir_bladesinger"), "still in the roster for older maps")
	# Darkness: Liliana leaves at once, Etrusial after the fifth map.
	_fresh()
	GameState.full_unlocked = true
	GameState.own("zir_liliana")
	GameState.own("zir_etrusial")
	blade = GameState.grant_item("iron_blade")
	GameState.equip("zir_etrusial", Enums.EquipSlot.WEAPON, blade)
	GameState.choose_side(Enums.ActVariant.NOBLE)
	expect(GameState.is_away("zir_liliana") and not GameState.is_away("zir_etrusial"), "Darkness: Liliana leaves first")
	var maps := ContentDB.get_faction("zireal").act(3, Enums.ActVariant.NOBLE).maps
	for i in 5:
		expect(GameState.is_equipped(blade), "Etrusial keeps the blade until map 5")
		GameState.apply_match_result(maps[i], { "victory": true })
	expect(GameState.is_away("zir_etrusial") and not GameState.is_equipped(blade), "Etrusial is gone after the last watch")
	GameState.apply_match_result(maps[5], { "victory": true })
	var r := GameState.apply_match_result(maps[6], { "victory": true })
	expect_eq(r["new_hero"], "zir_myth", "Lorin after the finale")
	expect_eq(GameState.get_transform("zir_myth"), Enums.TransformState.NOBLE, "as an ennobled avatar")
	expect(not GameState.is_away("zir_liliana"), "nobody is away once the path is finished")
	expect(GameState.get_currency(GameState.ENERGY_NOBLE) >= 4 * GameState.economy().transform_cost, "energy for four transformations")


func _test_dev_skip() -> void:
	_fresh()
	GameState.full_unlocked = true
	var n := 0
	while GameState.dev_clear_next_map() != "":
		n += 1
	expect_eq(n, 17, "skips to the side choice")
	expect(GameState.needs_side_choice(), "and stops there")
	GameState.choose_side(Enums.ActVariant.NOBLE)
	while GameState.dev_clear_next_map() != "" and n < 100:
		n += 1
	expect_eq(n, 31, "then clears both sides")


func _test_match_result() -> void:
	_fresh()
	var ws := ContentDB.get_waveset("zir_a1_09")   # act-1 boss: Egon + story level
	GameState.own("zir_archer")
	var mx := GameState.hero_max_hp("zir_warden")
	var defeat := GameState.apply_match_result(ws, { "victory": false, "hero_hp": { "zir_warden": 0, "zir_archer": 0 } })
	expect(not defeat["victory"] and defeat["gold"] == 0, "no rewards on defeat")
	expect_eq(GameState.hero_current_hp("zir_warden"), int(ceil(mx * 0.3)), "starter returns with the 30 % floor")
	expect(GameState.is_fallen("zir_archer"), "other heroes can fall")
	var gold := GameState.get_currency(GameState.GOLD)
	var r := GameState.apply_match_result(ws, { "victory": true, "hero_hp": { "zir_warden": 500 } })
	expect(r["first_clear"], "first clear")
	expect_eq(r["gold"], ws.reward_gold, "full gold on first clear")
	expect_eq(GameState.get_currency(GameState.GOLD), gold + ws.reward_gold, "gold credited")
	expect_eq(GameState.get_currency("mat_zireal"), ws.reward_material, "material credited")
	expect_eq(r["new_hero"], "zir_bladesinger", "story hero reward")
	expect(GameState.is_owned("zir_bladesinger"), "legend owned after boss")
	expect(r["level_up"], "story level up")
	expect_eq(GameState.story_level("zireal"), 2, "story level 2")
	expect(r["items"].size() >= 1, "boss loot drops at least one item")
	var r2 := GameState.apply_match_result(ws, { "victory": true, "hero_hp": {} })
	expect(not r2["first_clear"] and r2["new_hero"] == "", "repeat clear")
	expect_eq(r2["gold"], int(ws.reward_gold * 0.5), "half gold on repeat")
	expect_eq(r2["material"], int(round(ws.reward_material * 0.5)), "half material on repeat")
	expect(not r2["level_up"], "no story level on repeat")


func _test_stars() -> void:
	expect_eq(Progression.stars_for(3, 3), 3, "no life lost = 3 stars")
	expect_eq(Progression.stars_for(2, 3), 2, "one life lost = 2 stars")
	expect_eq(Progression.stars_for(1, 3), 1, "two lost = 1 star")
	expect_eq(Progression.stars_for(0, 3), 0, "lost = 0 stars")
	_fresh()
	var ws := ContentDB.get_waveset("zir_a1_01")
	var r := GameState.apply_match_result(ws, { "victory": true, "hero_hp": {}, "lives": ws.lives - 1 })
	expect_eq(r["stars"], 2, "stars from remaining lives")
	GameState.apply_match_result(ws, { "victory": true, "hero_hp": {}, "lives": ws.lives })
	expect_eq(GameState.map_stars(ws.id), 3, "best rating is kept and improved")
	GameState.apply_match_result(ws, { "victory": true, "hero_hp": {}, "lives": 1 })
	expect_eq(GameState.map_stars(ws.id), 3, "worse replay does not lower stars")
	expect_eq(GameState.faction_stars(), 3, "faction star total")


func _test_difficulty() -> void:
	GameState.start_new_game("zireal", Enums.Difficulty.NORMAL)
	expect(GameState.set_difficulty(Enums.Difficulty.EASY), "normal -> easy allowed")
	expect(GameState.set_difficulty(Enums.Difficulty.NORMAL), "easy -> normal allowed")
	expect(not GameState.set_difficulty(Enums.Difficulty.HARD), "hard only with a new game")
	GameState.start_new_game("zireal", Enums.Difficulty.HARD)
	expect(not GameState.can_change_difficulty(), "hard is locked")
	expect(not GameState.set_difficulty(Enums.Difficulty.EASY), "cannot leave hard")
	expect_eq(GameState.difficulty, Enums.Difficulty.HARD, "still hard")
	var eco := ContentDB.economy
	expect(eco.hp_mult(Enums.Difficulty.HARD) > eco.hp_mult(Enums.Difficulty.NORMAL), "hard enemies have more HP")
	expect(eco.hp_mult(Enums.Difficulty.EASY) < 1.0, "easy enemies have less HP")
	var ws := ContentDB.get_waveset("zir_a1_01")
	var r := GameState.apply_match_result(ws, { "victory": true, "hero_hp": {} })
	expect_eq(r["gold"], int(ws.reward_gold * eco.reward_mult_for(Enums.Difficulty.HARD)), "hard reward bonus")
	# The sim applies the multipliers to spawned enemies.
	var sim := MatchSim.new()
	sim.setup(ws, [])
	sim.enemy_hp_mult = 2.0
	var u := sim.spawn_enemy(ContentDB.get_unit("drc_imp"))
	expect_eq(u.max_hp, ContentDB.get_unit("drc_imp").max_hp * 2.0, "enemy HP scaled")
	expect_eq(u.hp, u.max_hp, "spawned at full scaled HP")
	sim.dispose()


# Separate economies per campaign, unlock via the act-3 side choice.
func _test_campaign_switch() -> void:
	_fresh()
	var other := FactionData.new()
	other.id = "test_north"
	other.playable = true
	other.material_id = "mat_test"
	ContentDB.factions[other.id] = other
	var z := ContentDB.get_faction("zireal")
	var old_unlock := z.unlocks_faction_id
	z.unlocks_faction_id = other.id

	expect(not GameState.switch_faction(other.id), "locked campaign cannot be entered")
	GameState.add_currency(GameState.GOLD, 500)
	GameState.own("zir_archer")
	var zir_gold := GameState.get_currency(GameState.GOLD)
	GameState.choose_side(Enums.ActVariant.NOBLE)
	expect(GameState.is_faction_unlocked(other.id), "side choice unlocks the next campaign")
	expect(GameState.switch_faction(other.id), "switch to the new campaign")
	expect_eq(GameState.get_currency(GameState.GOLD), ContentDB.economy.start_gold, "new campaign starts with its own gold")
	expect(not GameState.is_owned("zir_archer"), "heroes stay with their campaign")
	GameState.add_currency(GameState.GOLD, 7)
	expect(GameState.switch_faction("zireal"), "switch back")
	expect_eq(GameState.get_currency(GameState.GOLD), zir_gold, "zirael gold untouched")
	expect(GameState.is_owned("zir_archer"), "zirael roster restored")

	# Wallets survive save/load.
	SaveManager.save_game()
	GameState.reset()
	expect(SaveManager.load_game(), "load with wallets")
	expect(GameState.switch_faction(other.id), "switch after load")
	expect_eq(GameState.get_currency(GameState.GOLD), ContentDB.economy.start_gold + 7, "stashed wallet restored from save")

	z.unlocks_faction_id = old_unlock
	ContentDB.factions.erase(other.id)
	GameState.start_new_game("zireal")


func _test_cutscene_wrap() -> void:
	var ws := WaveSet.new()
	expect(ws.intro_cutscene() == null, "no story, no intro")
	ws.pre_dialog = ContentDB.dialogs["zir_hub_warden_1"]
	var c := ws.intro_cutscene()
	expect(c != null, "legacy pre_dialog becomes an intro cutscene")
	expect_eq(c.id, ws.pre_dialog.id, "wrapped cutscene keeps the dialog id (seen flag)")
	expect_eq(c.panels.size(), 1, "one panel")
	var own := CutsceneData.new()
	own.id = "own"
	ws.intro = own
	expect_eq(ws.intro_cutscene(), own, "explicit intro wins")
	ws.intro = null
	var first := GameState.act_of(ContentDB.get_waveset("zir_a1_01"))
	expect(first != null and first.act_number == 1, "act lookup")


func _test_known_enemies() -> void:
	_fresh()
	expect(not GameState.is_enemy_known("drc_imp"), "nothing known in a new game")
	var ws := ContentDB.get_waveset("zir_a1_01")
	var r := GameState.apply_match_result(ws, { "victory": false, "hero_hp": {}, "killed_types": ["drc_imp"] })
	expect(GameState.is_enemy_known("drc_imp"), "a defeat still teaches the defeated types")
	expect_eq(r["new_enemies"], ["drc_imp"], "new types reported")
	var r2 := GameState.apply_match_result(ws, { "victory": true, "hero_hp": {}, "killed_types": ["drc_imp", "myr_hexer"] })
	expect_eq(r2["new_enemies"], ["myr_hexer"], "only unknown types are new")
	GameState.switch_faction("zireal")
	expect(GameState.is_enemy_known("myr_hexer"), "knowledge is shared, not part of a wallet")
	# The sim reports killed types.
	var sim := MatchSim.new()
	sim.setup(ws, [])
	var u := sim.spawn_enemy(ContentDB.get_unit("myr_wraith"))
	sim._hit(null, u, 100000.0)
	expect_eq(sim.result()["killed_types"], ["myr_wraith"], "sim result lists killed types")
	expect(sim.enemy_near(u.pos) == null, "dead enemies are not selectable")
	var v := sim.spawn_enemy(ContentDB.get_unit("drc_imp"))
	expect(sim.enemy_near(v.pos + Vector2(0.3, 0.0)) == v, "enemy_near picks the tapped enemy")
	expect(sim.enemy_near(v.pos + Vector2(3.0, 0.0)) == null, "too far away: nothing")
	sim.dispose()


# Variants of a boss share one bestiary entry; any of them unlocks it.
func _test_bestiary_entries() -> void:
	var Bestiary := preload("res://scenes/bestiary/bestiary.gd")
	var old := GameState.known_enemies.duplicate()
	GameState.known_enemies.assign(["hrk_boss_sahir_last"])
	var got := Bestiary.entries(ContentDB.get_roster("harkim")).filter(func(u): return u.desc_key == "UNIT_HRK_BOSS_SAHIR_DESC")
	expect_eq(got.map(func(u): return u.id), ["hrk_boss_sahir_last"], "one entry for Sahir, the defeated variant")
	GameState.known_enemies.assign(old)
