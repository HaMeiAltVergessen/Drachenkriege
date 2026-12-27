# Autoload: the player profile outside of any savegame (user://profile.json): whether the
# full version is unlocked, and the save slot used last. A new game never touches it.
# M15 plugs the store purchase in here; the rest of the game only asks is_full().
extends Node

signal changed

const PROFILE_PATH := "user://profile.json"
## Export feature of the full tester builds (export_presets.cfg).
const FULL_FEATURE := "full_version"
## Export feature of the demo builds: hides the developer switches in debug exports.
const DEMO_FEATURE := "demo_version"

## Tests point this at a scratch file.
var profile_path: String = PROFILE_PATH
var last_slot: int = 1
## The savegame from before the slots was copied to slot 1 (once; deleting slot 1 is final).
var legacy_imported: bool = false
## Tracks heard so far, for the music room (across all savegames).
var heard_music: Array[String] = []
var _full: bool = false


func _ready() -> void:
	load_profile()


func is_full() -> bool:
	if OS.has_feature(DEMO_FEATURE):
		return false   # tester demo: always ends after act 1 (M15 adds the purchase)
	return _full or OS.has_feature(FULL_FEATURE)


func set_full(v: bool) -> void:
	_full = v
	save_profile()
	changed.emit()


func dev_tools_allowed() -> bool:
	return OS.is_debug_build() and not OS.has_feature(DEMO_FEATURE)


func set_last_slot(n: int) -> void:
	last_slot = n
	save_profile()


func mark_heard(track: String) -> void:
	if track in Score.TRACKS and track not in heard_music:
		heard_music.append(track)
		save_profile()


func reset() -> void:
	_full = false
	heard_music.clear()
	last_slot = 1
	legacy_imported = false


func load_profile() -> void:
	reset()
	var d = SafeFile.read_json(profile_path)
	if d is Dictionary:
		_full = bool(d.get("full_unlocked", false))
		last_slot = int(d.get("last_slot", 1))
		legacy_imported = bool(d.get("legacy_imported", false))
		heard_music.assign(d.get("heard_music", []))


func save_profile() -> void:
	SafeFile.write_json(profile_path, { "full_unlocked": _full, "last_slot": last_slot, "legacy_imported": legacy_imported,
		"heard_music": heard_music })
