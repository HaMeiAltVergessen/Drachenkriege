# Autoload: zentrale SFX-Wiedergabe über einen Pool von AudioStreamPlayern plus
# zwei Musik-Player zum Überblenden. Sounds werden per Kurzname angesprochen; fehlende Dateien
# werden still ignoriert, damit Platzhalter jederzeit austauschbar sind (MUSIC.md).
extends Node

const _POOL_SIZE := 12
const _SFX_DIR := "res://audio/sfx/%s.ogg"

const _MUSIC_DIR := "res://audio/music/%s.%s"

## Kürzester Abstand (ms) zwischen zwei gleichen Klängen, damit Horden nicht dröhnen.
const _MIN_GAP := { "hit": 70, "attack": 70, "enemy_death": 60, "heal": 150, "summon": 80, "dot": 200 }

# Logische Musik-Keys -> Pfad. Mehrere Keys dürfen auf denselben Track zeigen.
# <key>_<fraktion> geht vor <key>. Eine Datei audio/music/<key>.ogg oder .mp3 geht vor
# dieser Tabelle: neue Musik nur ablegen, kein Code nötig (MUSIC.md).
const MUSIC := {
	"main_theme": "res://audio/music/music_maintheme.mp3",
	"base": "res://audio/music/music_atmo01.mp3",
	"base_goldagath": "res://audio/music/music_atmo02.mp3",
	"base_azar": "res://audio/music/music_atmo03.mp3",
	"story": "res://audio/music/music_atmo04.mp3",
	"ritual": "res://audio/music/music_atmo05.mp3",
	"epilogue": "res://audio/music/music_atmo05.mp3",
	"battle": "res://audio/music/music_battle01.mp3",
	"battle_goldagath": "res://audio/music/music_battle02.mp3",
	"battle_azar": "res://audio/music/music_battle03.mp3",
	"boss": "res://audio/music/music_elite01.mp3",
	"finale": "res://audio/music/music_boss01.mp3",
}

const _MUSIC_FADE := 1.2
const _SILENT_DB := -40.0

var _players: Array[AudioStreamPlayer] = []
var _next := 0
var _sfx_cache := {}
var _sfx_last := {}   # name -> Startzeit in ms

var _music: AudioStreamPlayer       # der laufende Track
var _music_old: AudioStreamPlayer   # blendet gerade aus
var _current_music := ""
var _music_tween: Tween


func _ready() -> void:
	for i in _POOL_SIZE:
		var p := AudioStreamPlayer.new()
		p.bus = "SFX"
		add_child(p)
		_players.append(p)
	_music = _music_player()
	_music_old = _music_player()


func _music_player() -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = "Music"
	add_child(p)
	return p


func _sfx(sfx_name: String) -> AudioStream:
	if _sfx_cache.has(sfx_name):
		return _sfx_cache[sfx_name]
	var path := _SFX_DIR % sfx_name
	var stream: AudioStream = load(path) if ResourceLoader.exists(path) else null
	_sfx_cache[sfx_name] = stream
	return stream


# Spielt einen Sound per Kurzname. Unbekannte Namen werden ignoriert (kein Crash).
# pitch_var > 0 variiert die Tonhöhe zufällig (±pitch_var).
func play_sfx(sfx_name: String, pitch_var := 0.0, volume_db := 0.0) -> void:
	var now := Time.get_ticks_msec()
	if now - int(_sfx_last.get(sfx_name, -10000)) < int(_MIN_GAP.get(sfx_name, 0)):
		return
	var stream := _sfx(sfx_name)
	if stream == null or _players.is_empty():
		return
	var p := _players[_next]
	_next = (_next + 1) % _players.size()
	_sfx_last[sfx_name] = now
	p.stream = stream
	p.volume_db = volume_db
	p.pitch_scale = 1.0 + randf_range(-pitch_var, pitch_var) if pitch_var > 0.0 else 1.0
	p.play()


## Der Pfad zu einem Key: erst der eigene Track der Fraktion, dann der allgemeine. "" = keiner.
func music_path(key: String, faction := "") -> String:
	for k in ([key + "_" + faction, key] if faction != "" else [key]):
		for ext in ["ogg", "mp3"]:
			if ResourceLoader.exists(_MUSIC_DIR % [k, ext]):
				return _MUSIC_DIR % [k, ext]
		if MUSIC.has(k) and ResourceLoader.exists(MUSIC[k]):
			return MUSIC[k]
	return ""


# Blendet auf den Loop-Track eines logischen Keys über. "", unbekannte Keys und der
# bereits laufende Track sind ein No-Op.
func play_music(key: String, faction := "") -> void:
	var path := music_path(key, faction) if key != "" else ""
	if path == "" or path == _current_music or _music == null:
		return
	var stream: AudioStream = load(path)
	if "loop" in stream:
		stream.loop = true
	_current_music = path
	var last := _music
	_music = _music_old
	_music_old = last
	_music.stream = stream
	_music.volume_db = _SILENT_DB
	_music.play()
	_fade_music(0.0)


func stop_music() -> void:
	_current_music = ""
	var last := _music
	_music = _music_old
	_music_old = last
	_music.stop()
	_fade_music(_SILENT_DB)


# _music blendet auf target_db, _music_old aus.
func _fade_music(target_db: float) -> void:
	if _music_tween != null:
		_music_tween.kill()
	_music_tween = create_tween().set_parallel()
	_music_tween.tween_property(_music, "volume_db", target_db, _MUSIC_FADE).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	_music_tween.tween_property(_music_old, "volume_db", _SILENT_DB, _MUSIC_FADE).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
	_music_tween.chain().tween_callback(_music_old.stop)
