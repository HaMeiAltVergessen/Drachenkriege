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

static var _cache := {}   # path without extension -> Texture2D or null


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


## Portrait for dialogs and the hero screen: <id>_portrait, else the token.
static func portrait(data: Resource) -> Texture2D:
	var t := unit(data, "_portrait")
	return t if t != null else unit(data)


static func speaker(name_key: String) -> Texture2D:
	var id := id_of_key(name_key)
	if id == "":
		return null
	for dir in [HEROES, ENEMIES, TROOPS]:
		for suffix in ["_portrait", ""]:
			var t := find(dir + id + suffix)
			if t != null:
				return t
	return null


## <id>_<level>, falling back to lower levels, then <id> (= level 1).
static func building(data: Resource, level := 1) -> Texture2D:
	for lv in range(level, 1, -1):
		var t := find("%s%s_%d" % [BUILDINGS, data.id, lv])
		if t != null:
			return t
	return find(BUILDINGS + data.id)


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
