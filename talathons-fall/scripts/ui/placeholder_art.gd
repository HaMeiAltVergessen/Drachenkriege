# Procedural placeholder tokens for units and heroes without art: a disc in the
# faction colour with a white class glyph. Generated at runtime and cached, so a
# new roster is readable at once; a file found by ArtLookup or .token replaces it.
class_name PlaceholderArt

enum Glyph { SWORD, BOW, WING, DAGGER, SIEGE, CROWN, CROSS }

const SIZE := 96
static var _cache := {}


## The file named after the id, else the data's own token, else a generated one (HeroData or UnitData).
static func token_of(data: Resource) -> Texture2D:
	if data == null:
		return null
	var art := ArtLookup.unit(data)
	if art != null:
		return art
	if data.get("token") != null:
		return data.token
	return token(_faction_color(str(data.get("faction_id"))), glyph_of(data))


## Face for cards, lists and dialogs: portrait file, else the figure, else the token (HeroData or UnitData).
static func face_of(data: Resource) -> Texture2D:
	var art := ArtLookup.portrait(data) if data != null else null
	if art != null:
		return art
	if data != null and data.get("portrait") != null:
		return data.portrait
	return token_of(data)


static func glyph_of(data: Resource) -> int:
	if data is HeroData:
		match (data as HeroData).hero_class:
			Enums.HeroClass.RANGED: return Glyph.BOW
			Enums.HeroClass.SUPPORT: return Glyph.CROSS
		return Glyph.SWORD
	if data is UnitData:
		var u := data as UnitData
		if u.is_boss:
			return Glyph.CROWN
		match u.target_class:
			Enums.TargetClass.RANGED: return Glyph.BOW
			Enums.TargetClass.FLYER: return Glyph.WING
			Enums.TargetClass.ASSASSIN: return Glyph.DAGGER
			Enums.TargetClass.SIEGE: return Glyph.SIEGE
	return Glyph.SWORD


static func token(color: Color, glyph: int) -> Texture2D:
	var key := "%s_%d" % [color.to_html(false), glyph]
	if _cache.has(key):
		return _cache[key]
	var img := Image.create(SIZE, SIZE, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var c := Vector2(SIZE, SIZE) * 0.5
	var r := SIZE * 0.5 - 1.0
	for y in SIZE:
		for x in SIZE:
			var d := Vector2(x + 0.5, y + 0.5).distance_to(c) / r
			if d <= 1.0:
				# soft radial shading so the disc reads as a medallion
				img.set_pixel(x, y, color.darkened(0.15 + 0.35 * d).lightened(0.25 * (1.0 - d) * (1.0 - d)))
	var w := Color(1, 1, 1, 0.92)
	match glyph:
		Glyph.SWORD:
			_rect(img, 45, 18, 6, 50, w)
			_rect(img, 33, 62, 30, 6, w)
			_rect(img, 45, 68, 6, 12, w)
		Glyph.BOW:
			for a in range(-70, 71, 2):
				var p := c + Vector2(-8, 0) + Vector2.from_angle(deg_to_rad(a)) * 28.0
				_rect(img, int(p.x) - 2, int(p.y) - 2, 5, 5, w)
			_rect(img, 34, 22, 3, 52, w)
			_rect(img, 34, 46, 34, 4, w)
		Glyph.WING:
			for i in 26:
				_rect(img, 22 + i, 34 + i / 2, 4, 4, w)
				_rect(img, 70 - i, 34 + i / 2, 4, 4, w)
			_rect(img, 46, 30, 4, 34, w)
		Glyph.DAGGER:
			for i in 30:
				_rect(img, 47 - i / 6, 20 + i, 2 + i / 3, 1, w)
			_rect(img, 38, 50, 20, 5, w)
			_rect(img, 45, 55, 6, 16, w)
		Glyph.SIEGE:
			_rect(img, 28, 40, 40, 32, w)
			for i in 4:
				_rect(img, 28 + i * 11, 30, 7, 10, w)
		Glyph.CROWN:
			_rect(img, 26, 54, 44, 14, w)
			for i in 3:
				for k in 18:
					_rect(img, 28 + i * 16 + k / 3, 54 - k, 12 - (k / 3) * 2, 1, w)
		Glyph.CROSS:
			_rect(img, 43, 22, 10, 52, w)
			_rect(img, 24, 40, 48, 10, w)
	var tex := ImageTexture.create_from_image(img)
	_cache[key] = tex
	return tex


static func _rect(img: Image, x: int, y: int, w: int, h: int, col: Color) -> void:
	img.fill_rect(Rect2i(x, y, maxi(1, w), maxi(1, h)).intersection(Rect2i(0, 0, SIZE, SIZE)), col)


static func _faction_color(fid: String) -> Color:
	var f := ContentDB.get_faction(fid) if ContentDB != null else null
	if f != null:
		return f.color
	var r := ContentDB.get_roster(fid) if ContentDB != null else null
	return r.color if r != null else Color(0.45, 0.45, 0.5)
