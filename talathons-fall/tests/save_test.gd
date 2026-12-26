# save -> wipe -> load round-trip of the whole GameState (writes a scratch file).
extends TestSuite


func _run() -> void:
	tag = "SAVE"
	GameState.start_new_game("zireal")
	GameState.own("zir_archer")
	GameState.set_team(["zir_warden", "zir_archer"] as Array[String], 4)
	GameState.set_hero_hp("zir_archer", 123)
	GameState.add_currency(GameState.GOLD, 999)
	GameState.add_currency("mat_zireal", 7)
	GameState.add_currency(GameState.ENERGY_NOBLE, 5)
	GameState.transform("zir_warden", Enums.TransformState.NOBLE)
	var inst := GameState.grant_item("runed_spear", { "hp": 0, "attack": 20, "defense": 0, "haste": 3 })
	GameState.equip("zir_warden", Enums.EquipSlot.WEAPON, inst)
	GameState.campaign()["cleared"].append("zir_a1_01")
	GameState.choose_side(Enums.ActVariant.NOBLE)
	GameState.troop_levels["zir_barracks_spear"] = 2
	GameState.mark_dialog_seen("zir_a1_01_intro")
	GameState.last_tick_unix = 1234567
	GameState.full_unlocked = true
	GameState.learn_enemies(["drc_imp", "myr_hexer"])
	var before := SaveManager.to_dict()
	var atk: int = GameState.hero_stats("zir_warden")["attack"]
	SaveManager.save_game()

	GameState.reset()
	expect(GameState.faction_id == "", "wiped")
	expect(SaveManager.load_game(), "load_game returned false")
	var after := SaveManager.to_dict()
	for k in before:
		expect_eq(JSON.stringify(after[k]), JSON.stringify(before[k]), "field '%s' survives round-trip" % k)
	expect_eq(GameState.hero_current_hp("zir_archer"), 123, "hero HP restored")
	expect_eq(GameState.hero_stats("zir_warden")["attack"], atk, "stats (transform + rolled item) restored")
	expect_eq(GameState.item_rolls(inst)["attack"], 20, "rolled values are ints after JSON")
	expect_eq(typeof(GameState.item_rolls(inst)["attack"]), TYPE_INT, "roll type int")
	expect(GameState.is_cleared("zir_a1_01"), "campaign progress restored")
	expect_eq(GameState.chosen_side(), Enums.ActVariant.NOBLE, "side restored")
	expect_eq(GameState.troop_level("zir_barracks_spear"), 2, "troop level restored")
	expect(GameState.has_seen("zir_a1_01_intro"), "seen dialogs restored")
	expect(GameState.full_unlocked, "unlock flag restored")
	expect(GameState.is_enemy_known("myr_hexer") and not GameState.is_enemy_known("myr_wraith"), "bestiary knowledge restored")

	expect_eq(GameState.difficulty, Enums.Difficulty.NORMAL, "difficulty restored")
	expect(GameState.is_faction_unlocked("zireal"), "unlocked campaigns restored")

	# v1 save (pre-campaign economies): top-level economy becomes the active wallet.
	var legacy := before.duplicate(true)
	legacy.erase("version")
	legacy.erase("difficulty")
	legacy.erase("unlocked_factions")
	legacy.erase("wallets")
	legacy["campaigns"] = { "zireal": { "cleared": ["zir_a1_01"], "side": 1 } }
	expect(SaveManager.from_dict(legacy), "v1 save loads")
	expect_eq(GameState.get_currency(GameState.GOLD), before["currencies"]["gold"], "v1 gold kept")
	expect(GameState.is_owned("zir_archer"), "v1 roster kept")
	expect(GameState.is_faction_unlocked("zireal"), "v1 active faction unlocked")
	expect_eq(GameState.difficulty, Enums.Difficulty.NORMAL, "v1 defaults to normal")
	expect_eq(GameState.map_stars("zir_a1_01"), 0, "v1 has no stars yet")
	expect_eq(SaveManager.to_dict()["version"], SaveManager.VERSION, "saved as current version")

	# v2 save (before the bestiary): loads with no known enemies.
	var v2 := before.duplicate(true)
	v2["version"] = 2
	v2.erase("known_enemies")
	expect(SaveManager.from_dict(v2), "v2 save loads")
	expect(GameState.known_enemies.is_empty(), "v2 starts with an empty bestiary")
	expect(GameState.is_cleared("zir_a1_01"), "v2 progress kept")

	# v3 save (before M9): the cut herald is refunded, in the active campaign and in wallets.
	var v3 := before.duplicate(true)
	v3["version"] = 3
	v3["owned_heroes"].append("zir_herald")
	v3["team_ids"].append("zir_herald")
	v3["equipped"]["zir_herald"] = v3["equipped"]["zir_warden"]
	v3["equipped"].erase("zir_warden")
	v3["campaigns"]["zireal"]["cleared"].append("zir_a1_05")
	var other := v3.duplicate(true)
	expect(SaveManager.from_dict(v3), "v3 save loads")
	expect(not GameState.is_owned("zir_herald") and "zir_herald" not in GameState.team_ids, "herald removed")
	expect_eq(GameState.get_currency(GameState.GOLD), int(before["currencies"]["gold"]) + 350, "gold refunded")
	expect_eq(GameState.get_currency("mat_zireal"), int(before["currencies"]["mat_zireal"]) + 4, "material refunded")
	expect(inst in GameState.inventory_for_slot(Enums.EquipSlot.WEAPON), "the herald's item is free again")
	expect(GameState.is_owned("zir_etrusial"), "Etrusial joins games that are past his map")
	expect(not GameState.has_seen("zir_a1_01_intro"), "the rewritten intro plays again")
	var wallet := {}
	for k in ["owned_heroes", "team_ids", "currencies", "equipped", "item_instances"]:
		wallet[k] = other[k]
	other["wallets"] = { "zireal": wallet }
	other["faction_id"] = "goldagath"
	for k in ["owned_heroes", "team_ids"]:
		other[k] = []
	other["currencies"] = { "gold": 5 }
	expect(SaveManager.from_dict(other), "v3 save with a stashed campaign loads")
	expect_eq(GameState.get_currency(GameState.GOLD), 5, "no refund without the herald")
	expect_eq(int(GameState.wallets["zireal"]["currencies"]["gold"]), int(before["currencies"]["gold"]) + 350, "refund in the stashed wallet")
	expect("zir_etrusial" in GameState.wallets["zireal"]["owned_heroes"], "Etrusial in the stashed wallet")

	# v4 save (before M10): whoever has already chosen Zirael's side gets Gol'dagath now.
	var v4 := before.duplicate(true)
	v4["version"] = 4
	v4["unlocked_factions"] = ["zireal"]
	v4["campaigns"]["zireal"]["side"] = Enums.ActVariant.NOBLE
	var undecided := v4.duplicate(true)
	expect(SaveManager.from_dict(v4), "v4 save loads")
	expect(GameState.is_faction_unlocked("goldagath"), "Gol'dagath opens for finished side choices")
	expect(not GameState.is_faction_unlocked("azar"), "Azar waits for the north")
	undecided["campaigns"]["zireal"]["side"] = Enums.ActVariant.NONE
	expect(SaveManager.from_dict(undecided), "v4 save without a side loads")
	expect(not GameState.is_faction_unlocked("goldagath"), "stays locked before the side choice")

	# v5 save (before M11): the same step for Azar after Gol'dagath's side choice.
	var v5 := before.duplicate(true)
	v5["version"] = 5
	v5["unlocked_factions"] = ["zireal", "goldagath"]
	v5["campaigns"]["goldagath"] = { "cleared": [], "side": Enums.ActVariant.CORRUPT, "stars": {} }
	expect(SaveManager.from_dict(v5), "v5 save loads")
	expect(GameState.is_faction_unlocked("azar"), "Azar opens for finished side choices")
