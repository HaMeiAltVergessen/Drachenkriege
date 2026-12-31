# Autoload: centralized scene transitions by key, with a soft fade between scenes.
# Also the one place for the back key (Android back / Esc) and for the app going to
# the background: scenes may answer with on_back() -> bool and on_app_paused().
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
	"credits": "res://scenes/credits/credits.tscn",
	"chronicle": "res://scenes/chronicle/chronicle.tscn",
	"rift": "res://scenes/rift/rift.tscn",
	"ritual": "res://scenes/ritual/ritual.tscn",
	"perf_test": "res://scenes/perf_test/perf_test.tscn",
}

const EPILOGUE_ID := "epilogue"
const RITUAL_INTRO_PATH := "res://data/cutscenes/ritual_intro.tres"
const EPILOGUE_PATH := "res://data/cutscenes/epilogue.tres"

# Scenes that show many or large pictures: these are freed before and after. The menus in
# between keep theirs, otherwise every way back to the base would load all faces again.
const _PICTURE_SCENES := ["match", "cutscene", "bestiary", "chronicle"]

const FADE_TIME := 0.22

# Background music per scene (AudioManager key, with the campaign's own track where it has
# one). "match" and "cutscene" pick their own; settings and dialogs keep what is playing.
const _SCENE_MUSIC := {
	"boot": "main_theme",
	"main_menu": "main_theme",
	"credits": "song_credits",
	"base": "base",
	"campaign": "base",
	"loadout": "base",
	"heroes": "base",
	"bestiary": "base",
	"side_choice": "choice",
	"chronicle": "story",
	"rift": "battle_rift",
	"ritual": "ritual",
}

# Fade overlay lives on the autoload so it survives change_scene_to_file.
var _fade_rect: ColorRect
var _transitioning := false
## A scene that leads on right away asks while the fade still runs: done afterwards.
var _waiting := ""
var current_key := "boot"
var previous_key := ""
## Where the back key leads; set by UITheme.header, "" = nowhere.
var back_key := ""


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
		_waiting = key
		return
	if key != current_key:
		previous_key = current_key
	current_key = key
	AudioManager.play_sfx("scene_transition")
	_play_scene_audio(key)
	_change(SCENES[key], key in _PICTURE_SCENES or previous_key in _PICTURE_SCENES)


# "base" stands for the track of the current campaign; the rift is heard from afar.
func _play_scene_audio(key: String) -> void:
	AudioManager.clear_states()
	var music: String = _SCENE_MUSIC.get(key, "")
	AudioManager.play_music(Score.base(GameState.faction_id) if music == "base" else music, GameState.faction_id)
	AudioManager.set_muffled("far", key == "rift")
	if key == "ritual" or key == "rift":
		AudioManager.play_ambience("black_water" if key == "rift" else "fog")
	elif key not in ["match", "cutscene", "settings"]:
		AudioManager.play_ambience(Score.base_ambience(GameState.faction_id) if music == "base" else "")


func _notification(what: int) -> void:
	match what:
		NOTIFICATION_WM_GO_BACK_REQUEST:
			go_back()
		NOTIFICATION_APPLICATION_PAUSED:
			app_paused()


func _unhandled_key_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		get_viewport().set_input_as_handled()
		go_back()


## One step back: close the topmost overlay, else ask the scene, else its header target.
func go_back() -> void:
	if _transitioning:
		return
	var overlays := get_tree().get_nodes_in_group(UITheme.OVERLAY_GROUP).filter(func(n): return not n.is_queued_for_deletion())
	if not overlays.is_empty():
		overlays[-1].queue_free()
		return
	var scene := get_tree().current_scene
	if scene != null and scene.has_method("on_back") and scene.on_back():
		return
	if back_key != "":
		goto(back_key)


## The system may kill the app from here on: pause a running match and save.
func app_paused() -> void:
	var scene := get_tree().current_scene
	if scene != null and scene.has_method("on_app_paused"):
		scene.on_app_paused()
	if GameState.faction_id != "" and SaveManager.has_save():
		SaveManager.save_game()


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
func goto_after_match(ws: WaveSet, rewards: Dictionary, then_key := "base") -> void:
	var list: Array[CutsceneData] = []
	if rewards.get("victory", false):
		if ws.outro != null:
			list.append(ws.outro)
		var a := GameState.act_of(ws)
		if a != null and a.outro != null and not a.maps.is_empty() and a.maps[a.maps.size() - 1] == ws:
			list.append(a.outro)
	if epilogue_due():
		list.append(epilogue())
		then_key = "credits"
	play_cutscenes(list, then_key)


## Once, when all campaigns are finished (also asked by the base, for older savegames).
func epilogue_due() -> bool:
	return GameState.all_campaigns_done() and not GameState.has_seen(EPILOGUE_ID)


func epilogue() -> CutsceneData:
	return load(EPILOGUE_PATH)


func replay_cutscene(c: CutsceneData, then_key: String) -> void:
	GameState.pending_cutscenes = [c] as Array[CutsceneData]
	GameState.after_cutscene = then_key
	goto("cutscene")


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


func _change(path: String, forget_pictures := false) -> void:
	_transitioning = true
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_STOP
	await _fade(1.0)
	back_key = ""
	_waiting = ""   # from here on only the new scene may ask
	if forget_pictures:
		ArtLookup.forget()
	get_tree().change_scene_to_file(path)
	await get_tree().process_frame
	await _fade(0.0)
	_fade_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_transitioning = false
	if _waiting != "":
		var next := _waiting
		_waiting = ""
		goto(next)


func _fade(target_alpha: float) -> void:
	var tw := _fade_rect.create_tween()
	tw.tween_property(_fade_rect, "modulate:a", target_alpha, FADE_TIME)
	await tw.finished
