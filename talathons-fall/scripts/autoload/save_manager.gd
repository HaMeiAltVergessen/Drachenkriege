# Autoload: persists GameState to user://savegame.json as versioned JSON.
# Every format change bumps VERSION and adds a step to _migrate().
extends Node

const SAVE_PATH := "user://savegame.json"
const VERSION := 6

## Tests point this at a scratch file so a real savegame is never touched.
var save_path: String = SAVE_PATH


func has_save() -> bool:
	return FileAccess.file_exists(save_path)


func to_dict() -> Dictionary:
	return {
		"version": VERSION,
		"faction_id": GameState.faction_id,
		"campaigns": GameState.campaigns,
		"owned_heroes": GameState.owned_heroes,
		"team_ids": GameState.team_ids,
		"loadout_buildings": GameState.loadout_buildings,
		"hero_hp": GameState.hero_hp,
		"hero_transform": GameState.hero_transform,
		"currencies": GameState.currencies,
		"item_instances": GameState.item_instances,
		"equipped": GameState.equipped,
		"next_item_uid": GameState.next_item_uid,
		"troop_levels": GameState.troop_levels,
		"seen_dialogs": GameState.seen_dialogs,
		"known_enemies": GameState.known_enemies,
		"last_tick_unix": GameState.last_tick_unix,
		"full_unlocked": GameState.full_unlocked,
		"difficulty": GameState.difficulty,
		"unlocked_factions": GameState.unlocked_factions,
		"wallets": GameState.wallets,
	}


func save_game() -> void:
	var f := FileAccess.open(save_path, FileAccess.WRITE)
	if f == null:
		push_error("Could not open save file for writing.")
		return
	f.store_string(JSON.stringify(to_dict(), "\t"))


func load_game() -> bool:
	if not has_save():
		return false
	var f := FileAccess.open(save_path, FileAccess.READ)
	if f == null:
		return false
	var parsed = JSON.parse_string(f.get_as_text())
	if typeof(parsed) != TYPE_DICTIONARY:
		return false
	return from_dict(parsed)


func from_dict(d: Dictionary) -> bool:
	d = _migrate(d)
	GameState.reset()
	GameState.faction_id = str(d.get("faction_id", ""))
	GameState.campaigns = {}
	var camps: Dictionary = d.get("campaigns", {})
	for fid in camps:
		var c: Dictionary = camps[fid]
		GameState.campaigns[fid] = {
			"cleared": _to_string_array(c.get("cleared", [])),
			"side": int(c.get("side", Enums.ActVariant.NONE)),
			"stars": _int_values(c.get("stars", {})),
		}
	GameState.load_wallet(_parse_wallet(d))
	GameState.wallets = {}
	var wallets: Dictionary = d.get("wallets", {})
	for fid in wallets:
		GameState.wallets[str(fid)] = _parse_wallet(wallets[fid])
	GameState.next_item_uid = int(d.get("next_item_uid", 1))
	GameState.difficulty = int(d.get("difficulty", Enums.Difficulty.NORMAL))
	GameState.unlocked_factions = _to_string_array(d.get("unlocked_factions", []))
	GameState.seen_dialogs = _to_string_array(d.get("seen_dialogs", []))
	GameState.known_enemies = _to_string_array(d.get("known_enemies", []))
	GameState.last_tick_unix = int(d.get("last_tick_unix", 0))
	GameState.full_unlocked = bool(d.get("full_unlocked", false))
	GameState.roster_changed.emit()
	GameState.currencies_changed.emit()
	return GameState.faction_id != ""


# Upgrades older save dictionaries step by step to VERSION.
func _migrate(d: Dictionary) -> Dictionary:
	var v := int(d.get("version", 1))
	if v < 2:
		d = _v1_to_v2(d)
		v = 2
	if v < 3:
		d = _v2_to_v3(d)
		v = 3
	if v < 4:
		d = _v3_to_v4(d)
		v = 4
	if v < 5:
		d = _open_after_side(d, "zireal", "goldagath")
		v = 5
	if v < 6:
		d = _open_after_side(d, "goldagath", "azar")
		v = 6
	d["version"] = v
	return d


# v2: per-campaign economy, difficulty, stars, campaign unlocks. The v1 top-level
# economy simply becomes the active campaign's wallet; the active faction is unlocked.
func _v1_to_v2(d: Dictionary) -> Dictionary:
	d["difficulty"] = Enums.Difficulty.NORMAL
	var fid := str(d.get("faction_id", ""))
	d["unlocked_factions"] = [fid] if fid != "" else []
	d["wallets"] = {}
	return d


# v3: bestiary knowledge (enemy types defeated at least once). Old saves start empty.
func _v2_to_v3(d: Dictionary) -> Dictionary:
	d["known_enemies"] = []
	return d


# v4: the hero zir_herald was cut. Refunds the recruiting price; the equipment stays in
# the inventory because only the assignment goes away.
const HERALD_REFUND := { "gold": 350, "mat_zireal": 4 }


func _v3_to_v4(d: Dictionary) -> Dictionary:
	_drop_herald(d)
	if d.get("seen_dialogs") is Array:
		d["seen_dialogs"].erase("zir_a1_01_intro")   # the placeholder intro was rewritten
	var wallets = d.get("wallets", {})
	if wallets is Dictionary:
		for fid in wallets:
			if wallets[fid] is Dictionary:
				_drop_herald(wallets[fid])
	# Etrusial now joins after zir_a1_05: hand him to games that are already past it.
	var camp = d.get("campaigns", {})
	if camp is Dictionary and camp.get("zireal") is Dictionary and "zir_a1_05" in camp["zireal"].get("cleared", []):
		var home = d if d.get("faction_id") == "zireal" else wallets.get("zireal", {})
		if home.get("owned_heroes") is Array and "zir_etrusial" not in home["owned_heroes"]:
			home["owned_heroes"].append("zir_etrusial")
	return d


# v5 / v6: a campaign opens with the side choice of the one before; games that already chose get it now.
func _open_after_side(d: Dictionary, fid: String, next: String) -> Dictionary:
	var camp = d.get("campaigns", {})
	var open = d.get("unlocked_factions")
	if open is Array and next not in open and camp is Dictionary and camp.get(fid) is Dictionary \
			and int(camp[fid].get("side", 0)) != Enums.ActVariant.NONE:
		open.append(next)
	return d


func _drop_herald(w: Dictionary) -> void:
	var id := "zir_herald"
	for k in ["hero_hp", "hero_transform", "equipped"]:
		if w.get(k) is Dictionary:
			w[k].erase(id)
	if w.get("team_ids") is Array:
		w["team_ids"].erase(id)
	var owned = w.get("owned_heroes")
	if not owned is Array or id not in owned:
		return
	owned.erase(id)
	if not w.get("currencies") is Dictionary:
		w["currencies"] = {}
	for c in HERALD_REFUND:
		w["currencies"][c] = int(w["currencies"].get(c, 0)) + int(HERALD_REFUND[c])


# One campaign economy from JSON (top level of the save or an entry of "wallets").
func _parse_wallet(w) -> Dictionary:
	if not w is Dictionary:
		return {}
	var items := {}
	var raw: Dictionary = w.get("item_instances", {})
	for inst_id in raw:
		var inst: Dictionary = raw[inst_id]
		items[str(inst_id)] = { "tpl": str(inst.get("tpl", "")), "rolls": _int_values(inst.get("rolls", {})) }
	return {
		"owned_heroes": _to_string_array(w.get("owned_heroes", [])),
		"team_ids": _to_string_array(w.get("team_ids", [])),
		"loadout_buildings": _to_string_array(w.get("loadout_buildings", [])),
		"hero_hp": _int_values(w.get("hero_hp", {})),
		"hero_transform": _int_values(w.get("hero_transform", {})),
		"currencies": _int_values(w.get("currencies", {})),
		"item_instances": items,
		"equipped": w.get("equipped", {}),
		"troop_levels": _int_values(w.get("troop_levels", {})),
	}


func delete_save() -> void:
	if has_save():
		DirAccess.remove_absolute(ProjectSettings.globalize_path(save_path))


func _to_string_array(arr) -> Array[String]:
	var out: Array[String] = []
	if arr is Array:
		for v in arr:
			out.append(str(v))
	return out


# JSON turns every number into float; restore ints for counters/HP.
func _int_values(d) -> Dictionary:
	var out := {}
	if d is Dictionary:
		for k in d:
			out[str(k)] = int(d[k])
	return out
