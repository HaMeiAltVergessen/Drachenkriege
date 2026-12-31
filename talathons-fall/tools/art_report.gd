# Lists every picture the game looks for by name (ArtLookup), most relevant first: who makes it,
# then when the player meets it, then how often. The order comes from the game data and, for the
# key images, from the tables in ARTBOOK.md 2.0.
# Run: --headless --path . --script res://tools/art_report.gd   -> docs/ART_LIST.md
extends SceneTree

const STAGES := ["Demo: Prolog und Zirael Akt 1", "Zirael Akt 2 und 3", "Gol'dagath", "Azar", "Epilog und Schwellenwelt"]
const FACTIONS := ["zireal", "goldagath", "azar"]
## Units with a painted portrait (ARTBOOK.md 1.8); all heroes have one as well.
const NAMED := ["myr_ascharam", "hrk_harkim", "hrk_boss_prince", "gol_boss_blutsonne", "drc_dragon_woman",
	"hrk_boss_sahir", "gol_boss_regin", "gol_boss_feuerkopf"]
const OHMEAR := "st_ohmear"
const TILE_SHEETS := ["zireal", "goldagath", "azar", "fog"]
const PAINTED_SHEET_WIDTH := 1536   # placeholders are smaller
const LAST := 4

var _lines: PackedStringArray = []
var _have := 0
var _all := 0
var _stage := {}      # art id -> first stage
var _maps := {}       # art id -> number of maps it is fought on
var _spoken := {}     # art id -> number of dialog lines
var _borrowers := {}  # key image -> number of pictures that borrow it
var _images := {}     # key image -> true
var _models := {}     # art id -> HeroData or UnitData
var _blender_faces := ""
var _de: Translation


func _initialize() -> void:
	_de = load("res://localization/text.de.translation")
	_blender_faces = FileAccess.get_file_as_string(ProjectSettings.globalize_path("res://").path_join("../art_source/blender/blender_faces.txt"))
	_collect()

	_lines.append("\n# 1. Sebastian: Nano Banana")
	_lines.append("\nVon oben nach unten. Fertige Prompts für die fehlenden Porträts stehen in `ARTBOOK.md` §1.8b. Rohbilder nach `art_source/raw/`, Zuschnitt über `tools/import_art.gd`.")
	_portraits()
	_key_images()
	_table("Kontinentkarten", FACTIONS.size(), "Vorbild")
	for id in FACTIONS:
		_row(_state(ArtLookup.MAPS + id), ArtLookup.MAPS + id, _de.get_message("FACTION_%s_NAME" % id.to_upper()), "`art_source/raw/zirael/Zirael.jpg`")
	_lines.append("\n## Zuletzt, noch ohne festen Dateinamen\n\n- etwa 16 Bilder für Key Art und Poster (M15, `ARTBOOK.md` §3)")

	_lines.append("\n# 2. Claude: Blender")
	for stage in STAGES.size():
		_blender(stage)
	_lines.append("\n## Zuletzt, noch ohne Anschluss im Spiel\n\n- 16 Gegenstände, Wappen, App-Symbol, Wortmarke (Welle 5)")

	var head := "# Bilderliste, nach Relevanz sortiert\n\nErzeugt von `tools/art_report.gd`, nicht von Hand ändern. Vorhanden: **%d von %d**.\nReihenfolge: wann man etwas im Spiel zum ersten Mal sieht, danach wie oft. Pfade und Zusätze (`_portrait`, `_form`, `_2`) stehen in `ASSETS.md`.\n\n✅ vorhanden · 🔧 Ersatz aus Blender, das gemalte Bild fehlt noch · – fehlt\n" % [_have, _all]
	var f := FileAccess.open("res://docs/ART_LIST.md", FileAccess.WRITE)
	f.store_string(head + "\n".join(_lines) + "\n")
	f.close()
	print("ART_REPORT_DONE %d / %d" % [_have, _all])
	quit()


# --- Where things appear ---------------------------------------------------

func _collect() -> void:
	for dir in ["heroes", "units"]:
		for d in _load_all(dir):
			if ArtLookup.unit_ids(d).size() == 1:
				_models[d.id] = d
	for i in FACTIONS.size():
		var f: FactionData = load("res://data/factions/%s.tres" % FACTIONS[i])
		var first: int = [0, 2, 3][i]
		var late: int = [1, 2, 3][i]
		_meet(f.starter_hero_id, first)
		_meet(f.tileset.resource_path.get_file().trim_suffix("_tileset.tres"), first)
		for b in f.barracks:
			_walk(b, first, {}, {})
		for c in f.cities:
			_walk(c, late, {}, {})
		if f.prologue != null:
			_map(f.prologue, first)
		for a in f.acts:
			var stage := first if a.act_number == 1 else late
			_walk(a.intro, stage, {}, {})
			_walk(a.outro, stage, {}, {})
			for m in a.maps:
				_map(m, stage)
		for h in _load_all("heroes"):
			if h.faction_id == f.id and h.recruitable:
				_meet(_art_id(h), first)
	_map(load("res://data/rift/rift.tres"), LAST)
	for d in _load_all("cutscenes"):
		if d.id in ["epilogue", "ritual_intro"]:
			_walk(d, LAST, {}, {})
		for p in d.panels:
			if p.image_id != "" and p.art_from == "":
				_images[p.image_id] = true
			elif p.image_id != "":
				if not _borrowers.has(p.art_from):
					_borrowers[p.art_from] = {}
				_borrowers[p.art_from][p.image_id] = true
	# Helpers called by a hero's ability come with the hero.
	for h in _load_all("heroes"):
		_walk(h, _stage.get(_art_id(h), LAST), {}, {})


func _map(ws: WaveSet, stage: int) -> void:
	var units := {}
	_walk(ws, stage, {}, units)
	_meet(ws.reward_hero_id, stage)
	if ws.tileset != null:
		_meet(ws.tileset.resource_path.get_file().trim_suffix("_tileset.tres"), stage)
	for id in units:
		_maps[id] = _maps.get(id, 0) + 1


## Follows every resource below r and notes units, heroes and speakers on the way.
func _walk(r: Resource, stage: int, seen: Dictionary, units: Dictionary) -> void:
	if r == null or r.get_script() == null or seen.has(r):
		return
	seen[r] = true
	if r is UnitData or r is HeroData:
		_meet(_art_id(r), stage)
		units[_art_id(r)] = true
	elif r is DialogLine:
		var id := ArtLookup.id_of_key(r.speaker_name_key)
		if id != "":
			_spoken[id] = _spoken.get(id, 0) + 1
			_meet(id + "_portrait", stage)
	for p in r.get_property_list():
		if not (p.usage & PROPERTY_USAGE_SCRIPT_VARIABLE):
			continue
		var v: Variant = r.get(p.name)
		if v is Resource:
			_walk(v, stage, seen, units)
		elif v is Array:
			for e in v:
				if e is Resource:
					_walk(e, stage, seen, units)


func _meet(id: String, stage: int) -> void:
	if id != "":
		_stage[id] = mini(_stage.get(id, LAST), stage)


## Variants and heroes who fight in two campaigns share one picture.
func _art_id(d: Resource) -> String:
	return ArtLookup.unit_ids(d)[-1]


func _load_all(dir: String) -> Array[Resource]:
	var out: Array[Resource] = []
	for file in ResourceLoader.list_directory("res://data/" + dir):
		if file.ends_with(".tres"):
			out.append(load("res://data/%s/%s" % [dir, file]))
	return out


# --- Nano Banana -----------------------------------------------------------

func _portraits() -> void:
	var ids: Array = NAMED + [OHMEAR]
	for id in _models:
		if _models[id] is HeroData:
			ids.append(id)
	_lines.append("\n## Porträts (%d Stück, 1:1)" % ids.size())
	for stage in STAGES.size():
		var here := ids.filter(func(id): return _portrait_stage(id) == stage)
		if here.is_empty():
			continue
		_sort(here, _spoken)
		_table(STAGES[stage], here.size(), "Sprechzeilen im Spiel")
		for id in here:
			var hero: bool = id == OHMEAR or _models[id] is HeroData
			var base: String = (ArtLookup.HEROES if hero else ArtLookup.ENEMIES) + id + "_portrait"
			var label: String = "St. Ohmear" if id == OHMEAR else _label(_models[id])
			_row(_portrait_state(base), base, label, str(_spoken.get(id, 0)))


func _portrait_stage(id: String) -> int:
	return mini(_stage.get(id, LAST), _stage.get(id + "_portrait", LAST))


func _portrait_state(base: String) -> String:
	if ArtLookup.find(base) == null:
		return "–"
	return "🔧" if _blender_faces.contains(base.trim_prefix("res://assets/").trim_suffix("_portrait")) else "✅"


## Order and headings are those of ARTBOOK.md 2.0.
func _key_images() -> void:
	_lines.append("\n## Schlüsselbilder der Zwischensequenzen (%d Stück, 16:9, mindestens 1280 × 720)" % _images.size())
	_lines.append("\nPrompts in derselben Reihenfolge in `ARTBOOK.md` §2.0. Die letzte Spalte zählt, wie viele weitere Bilder sich einen Ausschnitt leihen.")
	var book := FileAccess.get_file_as_string("res://ARTBOOK.md")
	var part := book.get_slice("### 2.0 ", 1).get_slice("### 2.1 ", 0)
	var groups := {}
	var title := ""
	for line in part.split("\n"):
		if line.begins_with("**") and line.contains("** ("):
			title = line.get_slice("**", 1)
			groups[title] = []
		elif line.begins_with("| `cs_"):
			var id := line.get_slice("`", 1)
			if not _images.has(id):
				push_error("ARTBOOK.md 2.0 lists %s, which is no key image" % id)
				continue
			groups[title].append(id)
			_images.erase(id)
	if not _images.is_empty():
		push_error("Missing in ARTBOOK.md 2.0: %s" % ", ".join(_images.keys()))
		groups["Ohne Eintrag im Artbook"] = _images.keys()
	for g in groups:
		_table(g, groups[g].size(), "Leihgaben")
		for id in groups[g]:
			_row(_state(ArtLookup.CUTSCENES + id), ArtLookup.CUTSCENES + id, "", str(_borrowers.get(id, {}).size()))


# --- Blender ---------------------------------------------------------------

func _blender(stage: int) -> void:
	_lines.append("\n## " + STAGES[stage])
	var sheets := TILE_SHEETS.filter(func(s): return _stage.get(s + "_iso", LAST) == stage)
	var buildings: Array = (_load_all("towers") + _load_all("barracks")).filter(func(b): return FACTIONS.has(b.faction_id) and [0, 2, 3][FACTIONS.find(b.faction_id)] == stage)
	if not sheets.is_empty() or not buildings.is_empty():
		_table("Kacheln und Gebäude", sheets.size() + buildings.size() * 3, "Art")
	for s in sheets:
		var sheet := "res://assets/tiles/%s_iso" % s
		_row("✅" if ArtLookup.find(sheet).get_width() >= PAINTED_SHEET_WIDTH else "–", sheet, "", "Kachelblatt")
	for b in buildings:
		for level in [1, 2, 3]:
			var path: String = ArtLookup.BUILDINGS + b.id + ("" if level == 1 else "_%d" % level)
			_row(_state(path), path, _label(b), "Stufe %d" % level)

	var ids := _models.keys().filter(func(id): return _stage.get(id, LAST) == stage)
	var heroes := ids.filter(func(id): return _models[id] is HeroData)
	var units := ids.filter(func(id): return _models[id] is UnitData)
	_sort(heroes, _spoken)
	_sort(units, _maps)
	if not heroes.is_empty():
		_table("Helden", heroes.size(), "Sprechzeilen im Spiel")
	for id in heroes:
		_row(_state(ArtLookup.HEROES + id), ArtLookup.HEROES + id, _label(_models[id]), str(_spoken.get(id, 0)))
	if units.is_empty():
		return
	var rows: Array = []
	for id in units:
		var d: UnitData = _models[id]
		var maps: int = _maps.get(id, 0)
		var note := ("Truppe" if maps == 0 else str(maps)) + (", Boss" if d.is_boss else "")
		rows.append([d, "", note])
		if d.boss_phases.any(func(p): return p.form_name_key != ""):
			rows.append([d, "_form", "Verwandlung"])
		if not NAMED.has(id):
			rows.append([d, "_portrait", "Gesicht"])
	_table("Gegner und Truppen (%d Modelle)" % units.size(), rows.size(), "Karten")
	for r in rows:
		_row("✅" if _unit_art(r[0].id, r[1]) else "–", ArtLookup.ENEMIES + r[0].id + r[1], _label(r[0]), r[2])


func _unit_art(id: String, suffix: String) -> bool:
	return ArtLookup.find(ArtLookup.ENEMIES + id + suffix) != null or ArtLookup.find(ArtLookup.TROOPS + id + suffix) != null


# --- Output ----------------------------------------------------------------

## Highest count first, equal ones by name so the list stays stable.
func _sort(ids: Array, count: Dictionary) -> void:
	ids.sort_custom(func(a, b):
		var x: int = count.get(a, 0)
		var y: int = count.get(b, 0)
		return x > y if x != y else a < b)


func _label(d: Resource) -> String:
	return _de.get_message(d.name_key)


func _state(base: String) -> String:
	return "✅" if ArtLookup.find(base) != null else "–"


func _table(title: String, count: int, column: String) -> void:
	_lines.append("\n### %s (%d)\n\n| | Datei | Name | %s |\n|---|---|---|---|" % [title, count, column])


func _row(state: String, base: String, label: String, note: String) -> void:
	_all += 1
	_have += 1 if state == "✅" else 0
	_lines.append("| %s | `%s.png` | %s | %s |" % [state, base.trim_prefix("res://"), label, note])
