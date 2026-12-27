# M13: the shared economy after the epilogue, the endless map, blessings and the ritual.
extends TestSuite


func _run() -> void:
	tag = "ENDGAME"
	Unlock.set_full(true)
	_merge()
	_load_old_save()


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
