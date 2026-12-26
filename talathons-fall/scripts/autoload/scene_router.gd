# Autoload: centralized scene transitions by key, with a soft fade between scenes.
extends Node

const SCENES := {
	"boot": "res://scenes/boot/boot.tscn",
	"main_menu": "res://scenes/main_menu/main_menu.tscn",
	"base": "res://scenes/base/base.tscn",
	"campaign": "res://scenes/campaign/campaign.tscn",
	"loadout": "res://scenes/loadout/loadout.tscn",
	"match": "res://scenes/match/match.tscn",
	"heroes": "res://scenes/heroes/heroes.tscn",
	"bestiary": "res://scenes/bestiary/bestiary.tscn",
	"settings": "res://scenes/settings/settings.tscn",
	"dialog": "res://scenes/dialog/dialog.tscn",
	"cutscene": "res://scenes/cutscene/cutscene.tscn",
	"side_choice": "res://scenes/side_choice/side_choice.tscn",
	"perf_test": "res://scenes/perf_test/perf_test.tscn",
}

const FADE_TIME := 0.22

# Background music per scene. "match" picks its own track per WaveSet,
# "dialog" keeps whatever is playing.
const _SCENE_MUSIC := {
	"boot": "main_theme",
	"main_menu": "main_theme",
	"base": "main_theme",
	"campaign": "main_theme",
	"loadout": "main_theme",
	"heroes": "main_theme",
	"bestiary": "main_theme",
	"settings": "main_theme",
	"side_choice": "main_theme",
}

# Fade overlay lives on the autoload so it survives change_scene_to_file.
var _fade_rect: ColorRect
var _transitioning := false


func _ready() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 128
	add_child(layer)
	_fade_rect = ColorRect.new()
	_fade_rect.color = Color.BLACK
	_fade_rect.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fade_rect.modulate.a = 0.0
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_fade_rect)


func goto(key: String) -> void:
	if not SCENES.has(key):
		push_error("Unknown scene key: %s" % key)
		return
	if _transitioning:
		return
	AudioManager.play_sfx("scene_transition")
	AudioManager.play_music(_SCENE_MUSIC.get(key, ""))
	_change(SCENES[key])


# Enter a map: stash the WaveSet for the loadout/match scenes, then switch.
func goto_loadout(ws: WaveSet) -> void:
	GameState.pending_waveset = ws
	goto("loadout")


# Story before a map: the act intro (first map of an act) and the map intro.
func goto_match(ws: WaveSet) -> void:
	GameState.pending_waveset = ws
	var list: Array[CutsceneData] = []
	var a := GameState.act_of(ws)
	if a != null and not a.maps.is_empty() and a.maps[0] == ws and a.intro != null:
		list.append(a.intro)
	var intro := ws.intro_cutscene()
	if intro != null:
		list.append(intro)
	play_cutscenes(list, "match")


# Story after a won map: the map outro and, when the act is now complete, the act outro.
func goto_after_match(ws: WaveSet, rewards: Dictionary) -> void:
	var list: Array[CutsceneData] = []
	if rewards.get("victory", false):
		if ws.outro != null:
			list.append(ws.outro)
		var a := GameState.act_of(ws)
		if a != null and a.outro != null and not a.maps.is_empty() and a.maps[a.maps.size() - 1] == ws:
			list.append(a.outro)
	play_cutscenes(list, "base")


## Plays every not-yet-seen cutscene of the list, then switches to then_key.
func play_cutscenes(list: Array[CutsceneData], then_key: String) -> void:
	var todo: Array[CutsceneData] = []
	for c in list:
		if c != null and not GameState.has_seen(c.id) and not c.panels.is_empty():
			todo.append(c)
	if todo.is_empty():
		goto(then_key)
		return
	GameState.pending_cutscenes = todo
	GameState.after_cutscene = then_key
	goto("cutscene")


func _change(path: String) -> void:
	_transitioning = true
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_STOP
	await _fade(1.0)
	get_tree().change_scene_to_file(path)
	await get_tree().process_frame
	await _fade(0.0)
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_transitioning = false


func _fade(target_alpha: float) -> void:
	var tw := _fade_rect.create_tween()
	tw.tween_property(_fade_rect, "modulate:a", target_alpha, FADE_TIME)
	await tw.finished
