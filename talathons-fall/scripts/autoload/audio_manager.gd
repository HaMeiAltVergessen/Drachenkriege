# Autoload: zentrale SFX-Wiedergabe über einen Pool von AudioStreamPlayern, zwei Musik-Player
# zum Überblenden und einer für die Umgebung. Was wo läuft, entscheidet Score; hier wird nur
# gespielt. Fehlende Dateien sind nie ein Fehler: Es springt der nächstbeste Klang ein oder es
# bleibt still (MUSIC.md, SOUND.md).
extends Node

const _POOL_SIZE := 12
const _SFX_DIR := "res://audio/sfx/%s.ogg"
const _MUSIC_DIR := "res://audio/music/%s.%s"
const _AMBIENCE_DIR := "res://audio/ambience/%s.ogg"

## Kürzester Abstand (ms) zwischen zwei gleichen Klängen, damit Horden nicht dröhnen.
const _MIN_GAP := { "hit": 70, "attack": 70, "enemy_death": 60, "heal": 150, "summon": 80, "dot": 200 }
## Dasselbe für ganze Gruppen (Anfang des Namens).
const _GROUP_GAP := { "hit_": 70, "death_": 60, "voice_": 900 }

# Platzhalter aus Eldmyrdur, bis audio/music/<key>.ogg oder .mp3 da ist (MUSIC.md).
const MUSIC := {
	"main_theme": "res://audio/music/music_maintheme.mp3",
	"base_zireal": "res://audio/music/music_atmo01.mp3",
	"base_goldagath": "res://audio/music/music_atmo02.mp3",
	"base_azar": "res://audio/music/music_atmo03.mp3",
	"story": "res://audio/music/music_atmo04.mp3",
	"epilogue": "res://audio/music/music_atmo05.mp3",
	"battle_zireal_1": "res://audio/music/music_battle01.mp3",
	"battle_goldagath_1": "res://audio/music/music_battle02.mp3",
	"battle_azar_1": "res://audio/music/music_battle03.mp3",
	"boss_zireal": "res://audio/music/music_elite01.mp3",
	"boss_goldagath": "res://audio/music/music_elite01.mp3",
	"boss_azar": "res://audio/music/music_elite01.mp3",
	"boss_lorin": "res://audio/music/music_boss01.mp3",
	"boss_ascharam": "res://audio/music/music_boss01.mp3",
	"boss_harkim": "res://audio/music/music_boss01.mp3",
	"boss_leviathan": "res://audio/music/music_boss01.mp3",
}

const _MUSIC_FADE := 1.2
const _SILENT_DB := -40.0
## Stille zwischen dem Schlag und dem Boss-Stück.
const BOSS_SILENCE := 1.4
## Dumpf (Vorbereitung, Pause, ferne Erinnerung) und offen.
const _MUFFLED_HZ := 650.0
const _OPEN_HZ := 20000.0
const _DUCK_DB := -9.0

## Das laufende Stück (Key, nicht Datei). Zum Mitlesen für Musikraum und Tests.
var current_key := ""

var _players: Array[AudioStreamPlayer] = []
var _next := 0
var _sfx_cache := {}
var _sfx_last := {}   # name -> Startzeit in ms

var _music: AudioStreamPlayer       # der laufende Track
var _music_old: AudioStreamPlayer   # blendet gerade aus
var _current_music := ""
var _music_tween: Tween
var _boss_tween: Tween

var _ambience: AudioStreamPlayer
var _current_ambience := ""
var _ambience_tween: Tween

var _muffles := {}      # Grund -> true
var _ducked := false
var _filter_tween: Tween
var _duck_tween: Tween


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in _POOL_SIZE:
		_players.append(_player("SFX"))
	_music = _player("Music")
	_music_old = _player("Music")
	_ambience = _player("Ambience")


func _player(bus: String) -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new()
	p.bus = bus
	add_child(p)
	return p


# ---------------------------------------------------------------------------
# Effekte
# ---------------------------------------------------------------------------
## Der Name, der wirklich klingt: der eigene Klang oder sein Ersatz. "" = still.
func sfx_name(wanted: String) -> String:
	while wanted != "" and not ResourceLoader.exists(_SFX_DIR % wanted):
		wanted = Score.SFX_FALLBACK.get(wanted, "")
	return wanted


func _sfx(wanted: String) -> Array:   # [name, stream]
	if not _sfx_cache.has(wanted):
		var found := sfx_name(wanted)
		_sfx_cache[wanted] = [found, load(_SFX_DIR % found) if found != "" else null]
	return _sfx_cache[wanted]


static func _gap(sfx: String) -> int:
	for prefix in _GROUP_GAP:
		if sfx.begins_with(prefix):
			return _GROUP_GAP[prefix]
	return int(_MIN_GAP.get(sfx, 0))


# Spielt einen Sound per Kurzname. Unbekannte Namen werden ignoriert (kein Crash).
# pitch_var > 0 variiert die Tonhöhe zufällig (±pitch_var).
func play_sfx(wanted: String, pitch_var := 0.0, volume_db := 0.0) -> void:
	var found := _sfx(wanted)
	if found[1] == null or _players.is_empty():
		return
	var now := Time.get_ticks_msec()
	if now - int(_sfx_last.get(found[0], -10000)) < _gap(found[0]):
		return
	var p := _players[_next]
	_next = (_next + 1) % _players.size()
	_sfx_last[found[0]] = now
	p.stream = found[1]
	p.volume_db = volume_db
	p.pitch_scale = 1.0 + randf_range(-pitch_var, pitch_var) if pitch_var > 0.0 else 1.0
	p.play()


# ---------------------------------------------------------------------------
# Musik
# ---------------------------------------------------------------------------
## Die eigene Datei eines Stücks oder "".
func own_music(key: String) -> String:
	for ext in ["ogg", "mp3"]:
		if ResourceLoader.exists(_MUSIC_DIR % [key, ext]):
			return _MUSIC_DIR % [key, ext]
	return ""


## Der Pfad zu einem Key: erst eigene Dateien entlang der Ersatzkette, dann Platzhalter. "" = keiner.
func music_path(key: String, faction := "") -> String:
	var chain := Score.chain(key, faction)
	for k in chain:
		if own_music(k) != "":
			return own_music(k)
	for k in chain:
		if MUSIC.has(k) and ResourceLoader.exists(MUSIC[k]):
			return MUSIC[k]
	return ""


# Blendet auf den Loop-Track eines Keys über. "", unbekannte Keys und der bereits
# laufende Track sind ein No-Op.
func play_music(key: String, faction := "", fade := _MUSIC_FADE) -> void:
	_kill(_boss_tween)
	var path := music_path(key, faction) if key != "" else ""
	if path == "" or _music == null:
		return
	current_key = key
	Unlock.mark_heard(key)
	if path == _current_music:
		return
	var stream: AudioStream = load(path)
	if "loop" in stream:
		stream.loop = true
	_current_music = path
	_swap_players()
	_music.stream = stream
	_music.volume_db = _SILENT_DB
	_music.play()
	_fade_music(0.0, fade)


func stop_music(fade := _MUSIC_FADE) -> void:
	_kill(_boss_tween)
	_current_music = ""
	current_key = ""
	_swap_players()
	_music.stop()
	_fade_music(_SILENT_DB, fade)


## Auftritt eines Bosses: Die Musik bricht ab, ein Schlag, Stille, dann sein Stück.
func play_boss_music(key: String, faction := "") -> void:
	play_sfx("boss_intro")
	if music_path(key, faction) == _current_music:
		play_music(key, faction)
		return
	stop_music(0.15)
	_boss_tween = create_tween()
	_boss_tween.tween_interval(BOSS_SILENCE)
	_boss_tween.tween_callback(func(): play_music(key, faction, 0.25))


func _swap_players() -> void:
	var last := _music
	_music = _music_old
	_music_old = last


# _music blendet auf target_db, _music_old aus.
func _fade_music(target_db: float, time: float) -> void:
	_kill(_music_tween)
	_music_tween = create_tween().set_parallel()
	_music_tween.tween_property(_music, "volume_db", target_db, time).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	_music_tween.tween_property(_music_old, "volume_db", _SILENT_DB, time).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_CUBIC)
	_music_tween.chain().tween_callback(_music_old.stop)


# ---------------------------------------------------------------------------
# Umgebung
# ---------------------------------------------------------------------------
## Leise Schleife unter der Musik. "" oder eine fehlende Datei blendet aus.
func play_ambience(key: String) -> void:
	var path := _AMBIENCE_DIR % key if key != "" and ResourceLoader.exists(_AMBIENCE_DIR % key) else ""
	if path == _current_ambience:
		return
	_current_ambience = path
	_kill(_ambience_tween)
	_ambience_tween = create_tween()
	if _ambience.playing:
		_ambience_tween.tween_property(_ambience, "volume_db", _SILENT_DB, 0.6)
	_ambience_tween.tween_callback(func():
		_ambience.stop()
		if path == "":
			return
		var stream: AudioStream = load(path)
		if "loop" in stream:
			stream.loop = true
		_ambience.stream = stream
		_ambience.volume_db = _SILENT_DB
		_ambience.play())
	if path != "":
		_ambience_tween.tween_property(_ambience, "volume_db", 0.0, 1.5).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)


# ---------------------------------------------------------------------------
# Zustände: dumpf und abgesenkt
# ---------------------------------------------------------------------------
## Musik wie durch eine Wand. Mehrere Gründe ("prep", "pause", "far") gelten nebeneinander.
func set_muffled(reason: String, on: bool) -> void:
	var before := is_muffled()
	if on:
		_muffles[reason] = true
	else:
		_muffles.erase(reason)
	if is_muffled() == before:
		return
	var bus := AudioServer.get_bus_index("Music")
	if bus < 0 or AudioServer.get_bus_effect_count(bus) < 2:
		return
	var filter: AudioEffectLowPassFilter = AudioServer.get_bus_effect(bus, 0)
	AudioServer.set_bus_effect_enabled(bus, 0, true)
	_kill(_filter_tween)
	_filter_tween = create_tween()
	_filter_tween.tween_property(filter, "cutoff_hz", _MUFFLED_HZ if is_muffled() else _OPEN_HZ, 0.5).set_trans(Tween.TRANS_EXPO).set_ease(Tween.EASE_OUT if is_muffled() else Tween.EASE_IN)
	if not is_muffled():
		_filter_tween.tween_callback(AudioServer.set_bus_effect_enabled.bind(bus, 0, false))


func is_muffled() -> bool:
	return not _muffles.is_empty()


## Musik und Umgebung treten zurück, solange im Kampf jemand spricht.
func set_ducked(on: bool) -> void:
	if on == _ducked:
		return
	_ducked = on
	_kill(_duck_tween)
	_duck_tween = create_tween().set_parallel()
	for bus_name in ["Music", "Ambience"]:
		var bus := AudioServer.get_bus_index(bus_name)
		if bus >= 0 and AudioServer.get_bus_effect_count(bus) > 0:
			var amp: AudioEffectAmplify = AudioServer.get_bus_effect(bus, AudioServer.get_bus_effect_count(bus) - 1)
			_duck_tween.tween_property(amp, "volume_db", _DUCK_DB if on else 0.0, 0.4)


func is_ducked() -> bool:
	return _ducked


## Beim Szenenwechsel: kein Zustand überlebt den Bildschirm, der ihn gesetzt hat.
func clear_states() -> void:
	for reason in _muffles.keys():
		set_muffled(reason, false)
	set_ducked(false)


func _kill(t: Tween) -> void:
	if t != null:
		t.kill()
