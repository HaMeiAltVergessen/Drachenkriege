# Autoload: persists GameState as versioned JSON, one file per save slot.
# Every format change bumps VERSION and adds a step to _migrate().
extends Node

const SLOTS := 3
const SLOT_PATH := "user://save_%d.json"
## The single savegame from before M12; copied to slot 1 once, never deleted.
const LEGACY_PATH := "user://savegame.json"
const VERSION := 8

## Tests point this at a scratch file so a real savegame is never touched.
var save_path: String = SLOT_PATH % 1
var slot_pattern: String = SLOT_PATH
var slot: int = 1


func has_save() -> bool:
	return SafeFile.exists(save_path)


# ---------------------------------------------------------------------------
# Slots
# ---------------------------------------------------------------------------
func select_slot(n: int) -> void:
	slot = clampi(n, 1, SLOTS)
	save_path = slot_pattern % slot
	if Unlock.last_slot != slot:
		Unlock.set_last_slot(slot)


func slot_used(n: int) -> bool:
	return SafeFile.exists(slot_pattern % n)


## 0 = every slot is in use.
func first_free_slot() -> int:
	for n in range(1, SLOTS + 1):
		if not slot_used(n):
			return n
	return 0


## What the menu shows about a slot, without loading it: {} = empty,
## { "broken": true } = unreadable, else faction_id, difficulty, stars, cleared.
func slot_info(n: int) -> Dictionary:
	if not slot_used(n):
		return {}
	var d = SafeFile.read_json(slot_pattern % n)
	if d == null or str(d.get("faction_id", "")) == "":
		return { "broken": true }
	var stars := 0
	var cleared := 0
	var camps = d.get("campaigns", {})
	if camps is Dictionary:
		for c in camps.values():
			cleared += c.get("cleared", []).size()
			for v in c.get("stars", {}).values():
				stars += int(v)
	return { "faction_id": str(d["faction_id"]), "difficulty": int(d.get("difficulty", Enums.Difficulty.NORMAL)),
		"stars": stars, "cleared": cleared }


func delete_slot(n: int) -> void:
	SafeFile.delete(slot_pattern % n)
	if n == slot:
		GameState.reset()


func import_legacy(from := LEGACY_PATH) -> void:
	if Unlock.legacy_imported:
		return
	if FileAccess.file_exists(from) and not slot_used(1):
		if DirAccess.copy_absolute(ProjectSettings.globalize_path(from), ProjectSettings.globalize_path(slot_pattern % 1)) != OK:
			push_error("Could not copy the old savegame.")
			return   # try again next time
	Unlock.legacy_imported = true
	Unlock.save_profile()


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
		"difficulty": GameState.difficulty,
		"unlocked_factions": GameState.unlocked_factions,
		"wallets": GameState.wallets,
		"shared_economy": GameState.shared_economy,
		"teams": GameState.teams,
		"rift": GameState.rift,
		"ascension": GameState.ascension,
	}


func save_game() -> void:
	SafeFile.write_json(save_path, to_dict())


func load_game() -> bool:
	var d = SafeFile.read_json(save_path)
	return d != null and from_dict(d)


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
	GameState.shared_economy = bool(d.get("shared_economy", false))
	var teams: Dictionary = d.get("teams", {})
	for key in teams:
		GameState.teams[str(key)] = { "team_ids": _to_string_array(teams[key].get("team_ids", [])),
			"loadout_buildings": _to_string_array(teams[key].get("loadout_buildings", [])) }
	GameState.rift.merge(_int_values(d.get("rift", {})), true)
	GameState.ascension = _int_values(d.get("ascension", {}))
	GameState.next_item_uid = int(d.get("next_item_uid", 1))
	GameState.difficulty = int(d.get("difficulty", Enums.Difficulty.NORMAL))
	GameState.unlocked_factions = _to_string_array(d.get("unlocked_factions", []))
	GameState.seen_dialogs = _to_string_array(d.get("seen_dialogs", []))
	GameState.known_enemies = _to_string_array(d.get("known_enemies", []))
	GameState.last_tick_unix = int(d.get("last_tick_unix", 0))
	GameState.check_endgame()   # v7 games that finished the epilogue before the endgame existed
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
	if v < 7:
		# v7: the purchase moved to the profile, so that a new game keeps it.
		if bool(d.get("full_unlocked", false)):
			Unlock.set_full(true)
		d.erase("full_unlocked")
		v = 7
	v = VERSION   # v8 only adds fields with defaults; the merge itself follows after loading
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
	SafeFile.delete(save_path)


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
