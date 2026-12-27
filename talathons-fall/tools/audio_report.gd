# Lists every track, background loop, sound and voice the game asks for, whether its own file is
# there, and in which scenes, maps and bosses each track plays.
#   godot --headless --path . --script res://tools/audio_report.gd   -> docs/AUDIO_LIST.md
extends SceneTree

const OWN_MUSIC := "res://audio/music/%s.%s"
const SFX := "res://audio/sfx/%s.ogg"
const AMBIENCE := "res://audio/ambience/%s.ogg"

var _lines: PackedStringArray = []
var _have := 0
var _all := 0


func _initialize() -> void:
	var de: Translation = load("res://localization/text.de.translation")
	var places := _places()
	_lines.append("\n## Musik (`audio/music/<key>.ogg`)\n\n| | Key | Titel | Wo |\n|---|---|---|---|")
	for k in Score.TRACKS:
		var own := ["ogg", "mp3"].any(func(ext): return ResourceLoader.exists(OWN_MUSIC % [k, ext]))
		_row(own, "`%s` | %s | %s" % [k, de.get_message("TRACK_" + k.to_upper()), ", ".join(PackedStringArray(places.get(k, [_default_place(k)])))])
	_lines.append("\n## Umgebung (`audio/ambience/<name>.ogg`)\n\n| | Name |\n|---|---|")
	for k in Score.AMBIENCES:
		_row(ResourceLoader.exists(AMBIENCE % k), "`%s`" % k)
	_lines.append("\n## Effekte (`audio/sfx/<name>.ogg`)\n\n| | Name | Bis dahin |\n|---|---|---|")
	for k in Score.SFX:
		var own := ResourceLoader.exists(SFX % k)
		_row(own, "`%s` | %s" % [k, "" if own else ("`%s`" % Score.SFX_FALLBACK[k] if Score.SFX_FALLBACK.has(k) else "still")])
	_lines.append("\n## Laute der Figuren (`audio/sfx/<name>.ogg`)\n\n| | Name | Figur |\n|---|---|---|")
	var seen := {}
	for file in ResourceLoader.list_directory("res://data/heroes"):
		var h: HeroData = load("res://data/heroes/" + file)
		var person := ArtLookup.id_of_key(h.name_key)
		if seen.has(person):
			continue
		seen[person] = true
		for kind in ["call", "hurt"]:
			var n := "voice_%s_%s" % [person, kind]
			_row(ResourceLoader.exists(SFX % n), "`%s` | %s" % [n, de.get_message(h.name_key)])
	var head := "# Klangliste\n\nErzeugt von `tools/audio_report.gd`, nicht von Hand ändern. Eigene Datei vorhanden: **%d von %d**.\n„–“ heißt: Es läuft ein Ersatz, oder es bleibt still. Beschreibungen und Prompts: `MUSIC.md`, `SOUND.md`.\n✅ bei den Effekten kann auch ein Platzhalter aus Eldmyrdur sein.\n" % [_have, _all]
	var f := FileAccess.open("res://docs/AUDIO_LIST.md", FileAccess.WRITE)
	f.store_string(head + "\n".join(_lines) + "\n")
	f.close()
	print("AUDIO_REPORT_DONE %d / %d" % [_have, _all])
	quit()


func _default_place(k: String) -> String:
	if k.begins_with("base_"):
		return "Basis und Feldzug"
	if k in ["battle_dark", "battle_chaos"]:
		return "Karten in Akt 3"
	if k.begins_with("battle_"):
		return "Schwellenwelt" if k == "battle_rift" else "Karten in Akt " + k[-1]
	if k.begins_with("boss_"):
		return "Bosse ohne eigenes Stück"
	return "Abspann" if k == "song_credits" else "Menü"


# Track -> scenes that ask for it. "story" only gets a count.
func _places() -> Dictionary:
	var out := {}
	var calm := 0
	for file in ResourceLoader.list_directory("res://data/cutscenes"):
		var c: CutsceneData = load("res://data/cutscenes/" + file)
		if c.music_key in ["", "story"]:
			calm += 1
		else:
			out.get_or_add(c.music_key, []).append(c.id + (" (fern)" if c.music_far else ""))
		for i in c.panels.size():
			if c.panels[i].music_key != "":
				out.get_or_add(c.panels[i].music_key, []).append("%s ab Bild %d" % [c.id, i + 1])
	out["story"] = ["alle übrigen Szenen (%d)" % calm]
	for file in ResourceLoader.list_directory("res://data/units"):
		var u: UnitData = load("res://data/units/" + file)
		if u.music_key != "":
			out.get_or_add(u.music_key, []).append("Boss " + u.id)
	return out


func _row(have: bool, text: String) -> void:
	_all += 1
	_have += 1 if have else 0
	_lines.append("| %s | %s |" % ["✅" if have else "–", text])
