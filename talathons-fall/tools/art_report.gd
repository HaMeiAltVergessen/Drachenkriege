# Lists every picture the game looks for by name (ArtLookup) and whether it is there.
# Run: --headless --path . --script res://tools/art_report.gd   -> docs/ART_LIST.md
extends SceneTree

var _lines: PackedStringArray = []
var _have := 0
var _all := 0


func _initialize() -> void:
	_section("Helden (512 × 512, freigestellt)", "heroes", ArtLookup.HEROES)
	_section("Gegner und Truppen (512 × 512, freigestellt)", "units", ArtLookup.ENEMIES)
	_section("Türme (ca. 128 px breit, Fußpunkt unten mittig)", "towers", ArtLookup.BUILDINGS)
	_section("Kasernen (ca. 128 px breit, Fußpunkt unten mittig)", "barracks", ArtLookup.BUILDINGS)
	_lines.append("\n## Sprecher ohne Einheit (512 × 512, freigestellt)\n\n| | Datei | Name |\n|---|---|---|")
	_row(ArtLookup.speaker("HERO_ST_OHMEAR_NAME") != null, "assets/units/heroes/st_ohmear_portrait.png", "St. Ohmear")
	_cutscenes()
	var head := "# Bilderliste\n\nErzeugt von `tools/art_report.gd`, nicht von Hand ändern. Vorhanden: **%d von %d**.\nPfade und Zusätze (`_portrait`, `_form`, `_2`) stehen in `ASSETS.md`, Prompts in `ARTBOOK.md`.\n" % [_have, _all]
	var f := FileAccess.open("res://docs/ART_LIST.md", FileAccess.WRITE)
	f.store_string(head + "\n".join(_lines) + "\n")
	f.close()
	print("ART_REPORT_DONE %d / %d" % [_have, _all])
	quit()


func _section(title: String, dir: String, target: String) -> void:
	_lines.append("\n## %s\n\n| | Datei | Name |\n|---|---|---|" % title)
	var de: Translation = load("res://localization/text.de.translation")
	for file in ResourceLoader.list_directory("res://data/" + dir):
		if not file.ends_with(".tres"):
			continue
		var d: Resource = load("res://data/%s/%s" % [dir, file])
		var tex := ArtLookup.building(d) if target == ArtLookup.BUILDINGS else ArtLookup.unit(d)
		if d is UnitData and tex == null and ArtLookup.unit_ids(d).size() > 1:
			continue   # a variant shows the picture of the unit it shares its texts with
		_row(tex != null, "%s%s.png" % [target.trim_prefix("res://"), d.id], de.get_message(d.name_key))


func _cutscenes() -> void:
	_lines.append("\n## Zwischensequenzen (16:9, mindestens 1280 × 720)\n\n| | Datei | Szene |\n|---|---|---|")
	var seen := {}
	for file in ResourceLoader.list_directory("res://data/cutscenes"):
		if not file.ends_with(".tres"):
			continue
		var c: CutsceneData = load("res://data/cutscenes/" + file)
		for p in c.panels:
			if p.image_id != "" and not seen.has(p.image_id):
				seen[p.image_id] = true
				_row(ArtLookup.cutscene(p.image_id) != null, "%s%s.png" % [ArtLookup.CUTSCENES.trim_prefix("res://"), p.image_id], c.id)


func _row(have: bool, path: String, name: String) -> void:
	_all += 1
	_have += 1 if have else 0
	_lines.append("| %s | `%s` | %s |" % ["✅" if have else "–", path, name])
