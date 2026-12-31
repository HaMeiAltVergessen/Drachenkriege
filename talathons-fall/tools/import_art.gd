# Cuts the painted pictures in ../art_source/raw/ to size and puts them where ArtLookup finds them:
#   --headless --path . --script res://tools/import_art.gd            (only what is missing)
#   ... -- --force                                                    (all of them again)
#   ... -- --force --only=zir_warden                                  (targets containing this text)
# Then run --headless --import once. The raw pictures are never changed.
extends SceneTree

const RAW := "../art_source/raw/"
const PORTRAIT := 512
const PANEL := Vector2i(1280, 720)

## Target below assets/units/ -> [raw picture, left, top, size], all three as a part of its width.
const PORTRAITS := {
	"heroes/zir_myth_portrait": ["Lorin.jpeg", 0.18, 0.08, 0.56],
	"heroes/zir_myth_portrait_child": ["Lorin_Kind.jpeg", 0.21, 0.05, 0.58],
	"heroes/zir_warden_portrait": ["Gemini_Generated_Image_a2921a0754e0d0ce.jpeg", 0.18, 0.02, 0.62],
	"heroes/zir_warden_portrait_rune": ["Thorgrimm.jpeg", 0.07, 0.02, 0.86],
	"heroes/zir_bladesinger_portrait": ["Egon_Streiter.jpeg", 0.05, 0.04, 0.90],
	"heroes/zir_bladesinger_portrait_maimed": ["Egon.jpeg", 0.10, 0.04, 0.86],
	"heroes/zir_liliana_portrait": ["Liliana.jpeg", 0.12, 0.02, 0.74],
	"heroes/zir_liliana_portrait_winter": ["Liliana_north.jpeg", 0.12, 0.02, 0.80],
	"heroes/zir_etrusial_portrait": ["etrusial.jpeg", 0.20, 0.05, 0.60],
	"heroes/zir_mender_portrait": ["yskaria.jpeg", 0.18, 0.04, 0.64],
	"heroes/gol_arnora_portrait": ["arnora.jpeg", 0.18, 0.05, 0.62],
	"heroes/gol_illya_portrait": ["Illya.jpeg", 0.14, 0.07, 0.64],
	"heroes/gol_grom_portrait": ["Grom.jpeg", 0.20, 0.05, 0.64],
	"heroes/gol_reithur_portrait": ["Reithur.jpeg", 0.17, 0.04, 0.64],
	"heroes/gol_iskor_portrait": ["Iskor.jpeg", 0.22, 0.04, 0.64],
	"heroes/gol_fala_portrait": ["Fala.jpeg", 0.17, 0.06, 0.62],
	"heroes/aza_ardavan_portrait": ["ardavan.jpeg", 0.19, 0.03, 0.62],
	"heroes/aza_ibraham_portrait": ["Ibrahim.jpeg", 0.20, 0.04, 0.62],
	"heroes/aza_azagor_portrait": ["schamane.jpeg", 0.14, 0.03, 0.74],
	"heroes/aza_shanyi_portrait": ["shanyi.jpeg", 0.20, 0.05, 0.62],
	"heroes/aza_kevthar_portrait": ["kevthar.jpeg", 0.18, 0.05, 0.62],
	"heroes/aza_nadarin_portrait": ["nadarin.jpeg", 0.20, 0.04, 0.60],
	"enemies/myr_ascharam_portrait": ["Ascharam.jpeg", 0.13, 0.0, 0.74],
	"enemies/gol_boss_blutsonne_portrait": ["blutsonne.jpeg", 0.11, 0.0, 0.78],
	"enemies/hrk_harkim_portrait": ["harkim.jpeg", 0.17, 0.05, 0.62],
	"enemies/drc_makgorax_portrait": ["makgorax.jpeg", 0.355, 0.035, 0.275],
	"heroes/zir_archer_portrait": ["kessa.jpeg", 0.20, 0.05, 0.62],
	"heroes/gol_thora_portrait": ["thora.jpeg", 0.20, 0.05, 0.64],
	"heroes/st_ohmear_portrait": ["st ohmear.jpeg", 0.22, 0.07, 0.56],
	"enemies/drc_dragon_woman_portrait": ["frau vom insef.jpeg", 0.18, 0.05, 0.64],
	"enemies/gol_boss_feuerkopf_portrait": ["feuerkopf.jpeg", 0.20, 0.05, 0.64],
	"enemies/gol_boss_regin_portrait": ["regin skorrison.jpeg", 0.18, 0.05, 0.64],
	"enemies/hrk_boss_prince_portrait": ["der prince.jpeg", 0.26, 0.04, 0.66],
}

## Target below assets/ -> [raw picture, left edge, top edge, width] in pixels, always 16:9.
## Taken from the top: several pictures carry an invented signature along the lower edge.
const PANELS := {
	"cutscenes/cs_zir_p_00_1": ["Reich der Nebel.png", 32, 0, 1280],
	"cutscenes/cs_zir_p_00_4": ["Tal von isora.png", 32, 0, 1280],
	"cutscenes/cs_zir_p_00_5": ["Scolarium .png", 32, 0, 1280],
	"cutscenes/cs_zir_a1_05_1": ["makgorax.jpeg", 0, 0, 2688],
	"cutscenes/cs_zir_a1_07_1": ["Lassau.png", 0, 0, 1280],
	"cutscenes/cs_zir_a1_09_3": ["Lassau2.png", 0, 0, 1280],
	"cutscenes/cs_gol_a1_intro": ["DIe Spalte.png", 32, 0, 1280],
	"cutscenes/cs_gol_a1_02_1": ["schwarzes Wasser.png", 64, 0, 1216],
	"cutscenes/cs_gol_a1_03_1": ["Halle der Feuer.png", 32, 0, 1280],
	"cutscenes/cs_gol_a1_05_1": ["Isned.png", 32, 0, 1280],
	"cutscenes/cs_gol_a1_07_1": ["Vatnsborg.png", 32, 0, 1280],
	"cutscenes/cs_aza_a1_intro": ["Azar.png", 64, 0, 1216],
	"cutscenes/cs_aza_a1_01_1": ["Azar2.png", 0, 0, 1280],
	"ui/main_menu": ["CoverTest.jpeg", 0, 130, 1664],
}

## Target below assets/ -> [raw picture, cut in pixels], size as in the raw picture. Map positions
## (CityData.map_pos, WaveSet.station_pos) are parts of this cut: change it and they move.
const MAPS := {
	"ui/map_zireal": ["zirael/Zirael.jpg", Rect2i(200, 400, 1848, 1136)],
}

var _force := false
var _only := ""


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		_force = _force or a == "--force"
		if a.begins_with("--only="):
			_only = a.trim_prefix("--only=")
	var n := 0
	for to in PORTRAITS:
		var p: Array = PORTRAITS[to]
		n += int(_cut(p[0], "units/%s.png" % to, func(w: int) -> Rect2i:
			return Rect2i(roundi(p[1] * w), roundi(p[2] * w), roundi(p[3] * w), roundi(p[3] * w)), Vector2i(PORTRAIT, PORTRAIT)))
	for to in PANELS:
		var p: Array = PANELS[to]
		n += int(_cut(p[0], to + ".webp", func(_w: int) -> Rect2i:
			return Rect2i(p[1], p[2], p[3], p[3] * 9 / 16), PANEL))
	for to in MAPS:
		var m: Array = MAPS[to]
		n += int(_cut(m[0], to + ".webp", func(_w: int) -> Rect2i: return m[1], m[1].size))
	print("IMPORT_ART_DONE %d pictures written" % n)
	quit()


func _cut(from: String, to: String, region: Callable, size: Vector2i) -> bool:
	var target := ProjectSettings.globalize_path("res://assets/" + to)
	if (_only != "" and not to.contains(_only)) or (FileAccess.file_exists(target) and not _force):
		return false
	var bytes := FileAccess.get_file_as_bytes(ProjectSettings.globalize_path("res://").path_join(RAW + from))
	var img := Image.new()
	# not by extension: Nano Banana names its files as it likes
	var err := ERR_FILE_NOT_FOUND
	if not bytes.is_empty():
		err = img.load_jpg_from_buffer(bytes) if bytes[0] == 0xFF else img.load_png_from_buffer(bytes)
	if err != OK:
		push_error("Cannot read %s" % from)
		return false
	var r: Rect2i = region.call(img.get_width())
	if not Rect2i(Vector2i.ZERO, img.get_size()).encloses(r):
		push_error("%s: cut %s leaves the picture %s" % [to, r, img.get_size()])
		return false
	img = img.get_region(r)
	img.convert(Image.FORMAT_RGB8)
	img.resize(size.x, size.y, Image.INTERPOLATE_LANCZOS)
	DirAccess.make_dir_recursive_absolute(target.get_base_dir())
	err = img.save_png(target) if to.ends_with(".png") else img.save_webp(target, true, 0.92)
	if err != OK:
		push_error("Cannot write %s" % target)
	return err == OK
