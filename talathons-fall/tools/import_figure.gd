# Cuts a figure that Nano Banana painted over (template: art_source/render.sh <figure> --big) out of its magenta
# ground and fits it to the Blender picture: same height, same feet.
#   --headless --path . --script res://tools/import_figure.gd -- <raw picture> <unit> [--game]
#   e.g. -- figuren/yskaria.png heroes/zir_mender
# Writes ../art_source/.out/uebermalt/<id>.png to compare; --game replaces the picture in assets/units/.
extends SceneTree

const RAW := "../art_source/raw/"
const OUT := "../art_source/.out/uebermalt/"
const SIZE := 512
const WORK := 1024
## Colour distance to the ground: below NEAR = ground, above FAR = figure, between = soft edge.
const NEAR := 0.16
const FAR := 0.42


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		push_error("usage: -- <raw picture> <unit> [--game]")
		quit(1)
		return
	var root := ProjectSettings.globalize_path("res://")
	var img := _load(args[0] if args[0].is_absolute_path() else root.path_join(RAW + args[0]))
	var game := root.path_join("assets/units/%s.png" % args[1])
	var model := _load(game)
	if img == null or model == null:
		quit(1)
		return
	img = _fit(_cut_out(img), _solid(model))
	var target := game if "--game" in args else root.path_join(OUT + args[1].get_file() + ".png")
	DirAccess.make_dir_recursive_absolute(target.get_base_dir())
	var err := img.save_png(target)
	print("IMPORT_FIGURE_%s %s" % ["DONE" if err == OK else "FAILED", target.simplify_path()])
	quit(0 if err == OK else 1)


# Not by extension: Nano Banana names its files as it likes.
func _load(path: String) -> Image:
	var bytes := FileAccess.get_file_as_bytes(path)
	var img := Image.new()
	if bytes.is_empty() or (img.load_jpg_from_buffer(bytes) if bytes[0] == 0xFF else img.load_png_from_buffer(bytes)) != OK:
		push_error("Cannot read %s" % path)
		return null
	return img


func _cut_out(img: Image) -> Image:
	img.convert(Image.FORMAT_RGBA8)
	img.resize(WORK, roundi(float(WORK) * img.get_height() / img.get_width()), Image.INTERPOLATE_LANCZOS)
	var ground := (img.get_pixel(4, 4) + img.get_pixel(WORK - 5, 4)) * 0.5
	for y in img.get_height():
		for x in WORK:
			var c := img.get_pixel(x, y)
			var a := smoothstep(NEAR, FAR, Vector3(c.r - ground.r, c.g - ground.g, c.b - ground.b).length())
			if a <= 0.02:
				img.set_pixel(x, y, Color(0, 0, 0, 0))
			elif a < 1.0:   # take the ground out of the soft edge
				var pure := (c - ground * (1.0 - a)) / a
				img.set_pixel(x, y, Color(clampf(pure.r, 0, 1), clampf(pure.g, 0, 1), clampf(pure.b, 0, 1), a))
	return img


# The figure without outline and glow, which only the finished picture has.
func _solid(img: Image) -> Rect2i:
	var mask := img.duplicate() as Image
	mask.convert(Image.FORMAT_RGBA8)
	for y in mask.get_height():
		for x in mask.get_width():
			if mask.get_pixel(x, y).a < 0.95:
				mask.set_pixel(x, y, Color(0, 0, 0, 0))
	return mask.get_used_rect()


func _fit(img: Image, want: Rect2i) -> Image:
	var have := _solid(img)
	var part := img.get_region(have)
	var scale := float(want.size.y) / have.size.y
	part.resize(roundi(have.size.x * scale), want.size.y, Image.INTERPOLATE_LANCZOS)
	var out := Image.create_empty(SIZE, SIZE, false, Image.FORMAT_RGBA8)
	var left := want.position.x + (want.size.x - part.get_width()) / 2
	out.blit_rect(part, Rect2i(Vector2i.ZERO, part.get_size()), Vector2i(left, want.position.y))
	return out
