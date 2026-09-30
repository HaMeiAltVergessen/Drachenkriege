# Autoload: persists GameState to user://savegame.json as versioned JSON.
# Every format change bumps VERSION and adds a step to _migrate().
extends Node

const SAVE_PATH := "user://savegame.json"
const VERSION := 1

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
		"last_tick_unix": GameState.last_tick_unix,
		"full_unlocked": GameState.full_unlocked,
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
		}
	GameState.owned_heroes = _to_string_array(d.get("owned_heroes", []))
	GameState.team_ids = _to_string_array(d.get("team_ids", []))
	GameState.loadout_buildings = _to_string_array(d.get("loadout_buildings", []))
	GameState.hero_hp = _int_values(d.get("hero_hp", {}))
	GameState.hero_transform = _int_values(d.get("hero_transform", {}))
	GameState.currencies = _int_values(d.get("currencies", {}))
	GameState.item_instances = {}
	var items: Dictionary = d.get("item_instances", {})
	for inst_id in items:
		var inst: Dictionary = items[inst_id]
		GameState.item_instances[inst_id] = { "tpl": str(inst.get("tpl", "")), "rolls": _int_values(inst.get("rolls", {})) }
	GameState.equipped = d.get("equipped", {})
	GameState.next_item_uid = int(d.get("next_item_uid", 1))
	GameState.troop_levels = _int_values(d.get("troop_levels", {}))
	GameState.seen_dialogs = _to_string_array(d.get("seen_dialogs", []))
	GameState.last_tick_unix = int(d.get("last_tick_unix", 0))
	GameState.full_unlocked = bool(d.get("full_unlocked", false))
	GameState.roster_changed.emit()
	GameState.currencies_changed.emit()
	return GameState.faction_id != ""


# Upgrades older save dictionaries step by step to VERSION.
func _migrate(d: Dictionary) -> Dictionary:
	var v := int(d.get("version", 1))
	# if v < 2: d = _v1_to_v2(d); v = 2   <- future steps go here
	d["version"] = v
	return d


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
