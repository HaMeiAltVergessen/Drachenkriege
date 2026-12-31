# Finds real art by file name, so a picture only has to be dropped into its folder
# (list of paths: ASSETS.md, what is missing: tools/art_report.gd). A file wins over the
# texture stored in the data, which may still be a placeholder; callers fall back to
# that and then to PlaceholderArt. No autoloads in here: the tools use it as well.
class_name ArtLookup

const EXTENSIONS := ["png", "webp", "jpg"]
const HEROES := "res://assets/units/heroes/"
const ENEMIES := "res://assets/units/enemies/"
const TROOPS := "res://assets/units/troops/"
const BUILDINGS := "res://assets/buildings/"
const CUTSCENES := "res://assets/cutscenes/"
const MAPS := "res://assets/ui/map_"

## Look of a DialogLine that shows no portrait at all (e.g. the children in the flashbacks).
const NO_PORTRAIT := "none"

## Boss id -> hero id: the same person on the other side has the same face.
const SAME_FACE := {
	"zir_boss_thorgrimm": "zir_warden", "zir_boss_captain": "zir_warden", "zir_boss_egon": "zir_bladesinger",
	"zir_boss_lorin": "zir_myth", "drc_boss_lorin": "zir_myth", "drc_boss_lorin_robbed": "zir_myth",
	"myr_boss_etrusial": "zir_etrusial", "myr_boss_fala": "gol_fala", "gol_boss_arnora": "gol_arnora",
	"gol_boss_grom": "gol_grom", "gol_boss_iskor": "gol_iskor", "gol_boss_reithur": "gol_reithur",
	"drc_boss_azagor": "aza_azagor", "hrk_boss_kevthar": "aza_kevthar",
}

## Suffixes of further looks, without a gap.
const VARIANTS := ["_b", "_c", "_d"]

static var _cache := {}   # path without extension -> Texture2D or null


## Lets go of all pictures (what is missing stays known). Whatever is on screen keeps its own.
static func forget() -> void:
	for base in _cache.keys():
		if _cache[base] != null:
			_cache.erase(base)


static func find(base: String) -> Texture2D:
	if not _cache.has(base):
		_cache[base] = null
		for ext in EXTENSIONS:
			if ResourceLoader.exists("%s.%s" % [base, ext]):
				_cache[base] = load("%s.%s" % [base, ext])
				break
	return _cache[base]


## Token of a HeroData or UnitData: <id>, for boss variants also the id they share texts with.
static func unit(data: Resource, suffix := "") -> Texture2D:
	for id in unit_ids(data):
		for dir in ([HEROES] if data is HeroData else [ENEMIES, TROOPS]):
			var t := find(dir + id + suffix)
			if t != null:
				return t
	return null


## All looks of a unit on the field: <id>, <id>_b, <id>_c ... Same kind, same rules, only the picture differs.
static func variants(data: Resource) -> Array[Texture2D]:
	var out: Array[Texture2D] = []
	var first := unit(data)
	if first != null:
		out.append(first)
		for suffix in VARIANTS:
			var t := unit(data, suffix)
			if t == null:
				break
			out.append(t)
	return out


static func unit_ids(data: Resource) -> Array[String]:
	var out: Array[String] = [data.id]
	var shared := id_of_key(data.name_key)
	if shared != "" and shared != data.id:
		out.append(shared)
	return out


## "UNIT_DRC_SURT_NAME" -> "drc_surt", "" for other keys.
static func id_of_key(name_key: String) -> String:
	for prefix in ["HERO_", "UNIT_"]:
		if name_key.begins_with(prefix) and name_key.ends_with("_NAME"):
			return name_key.trim_prefix(prefix).trim_suffix("_NAME").to_lower()
	return ""


## Portrait for dialogs and the hero screen: <id>_portrait, else that of the same person, else the token.
static func portrait(data: Resource) -> Texture2D:
	var t := unit(data, "_portrait")
	if t == null:
		for id in unit_ids(data):
			if t == null and SAME_FACE.has(id):
				t = find(HEROES + SAME_FACE[id] + "_portrait")
	return t if t != null else unit(data)


## look: another portrait of the same person, the usual one if that file is missing.
static func speaker(name_key: String, look := "") -> Texture2D:
	var id := id_of_key(name_key)
	if id == "":
		return null
	var bases: Array[String] = []
	for suffix in (["_portrait_" + look, "_portrait"] if look != "" else ["_portrait"]):
		for dir in [HEROES, ENEMIES, TROOPS]:
			bases.append(dir + id + suffix)
		if SAME_FACE.has(id):
			bases.append(HEROES + SAME_FACE[id] + suffix)
	for dir in [HEROES, ENEMIES, TROOPS]:
		bases.append(dir + id)
	for base in bases:
		var t := find(base)
		if t != null:
			return t
	return null


static func line_portrait(line: DialogLine) -> Texture2D:
	if line.look == NO_PORTRAIT:
		return null
	var t := speaker(line.speaker_name_key, line.look)
	return t if t != null else line.portrait


## <id>_<level>, falling back to lower levels, then <id> (= level 1).
static func building(data: Resource, level := 1) -> Texture2D:
	for lv in range(level, 1, -1):
		var t := find("%s%s_%d" % [BUILDINGS, data.id, lv])
		if t != null:
			return t
	return find(BUILDINGS + data.id)


## Square cut from the foot of the picture for cards: buildings may be any height, cards may not.
static func building_icon(data: Resource) -> Texture2D:
	var t := building(data)
	if t == null or t.get_height() <= t.get_width():
		return t
	var cut := AtlasTexture.new()
	cut.atlas = t
	cut.region = Rect2(0, t.get_height() - t.get_width(), t.get_width(), t.get_width())
	return cut


## Painted map of a faction or an act: assets/ui/map_<id>.
static func map(id: String) -> Texture2D:
	return find(MAPS + id)


static func cutscene(image_id: String) -> Texture2D:
	return find(CUTSCENES + image_id) if image_id != "" else null


## Picture of a panel: its own file, else the cut of the one it borrows (then with .tint), else null.
static func panel(p: CutscenePanel) -> Texture2D:
	var own := cutscene(p.image_id)
	if own != null or p.art_from == "":
		return own
	var source := cutscene(p.art_from)
	if source == null or p.crop == Rect2(0, 0, 1, 1):
		return source
	var cut := AtlasTexture.new()
	cut.atlas = source
	cut.region = Rect2(p.crop.position * source.get_size(), p.crop.size * source.get_size())
	return cut


## Colour for panel(): own pictures stay as painted.
static func panel_tint(p: CutscenePanel) -> Color:
	return p.tint if cutscene(p.image_id) == null and p.art_from != "" and cutscene(p.art_from) != null else Color.WHITE
