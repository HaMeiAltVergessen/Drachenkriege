# Display component for a unit: a standing figure (real art, ASSETS.md) or a round
# medallion token (placeholder) with tweened motion (walk bob, attack lunge, hit flash, death fade), facing from the
# movement vector, HP bar and side-coloured ring. When the data provides
# SpriteFrames it plays those instead of the tweened token.
class_name UnitVisual
extends Node2D

const TOKEN_SIZE := 72.0
const LIFT := 30.0            # token centre above the ground point
const BOB_SPEED := 11.0
const BOB_HEIGHT := 3.5
const LUNGE_DIST := 14.0
const LUNGE_TIME := 0.16
const FLASH_TIME := 0.22
## Standing figures: width of the picture on the map, where the feet are in it (share of the
## width above the lower edge) and the height of a person. Fixed by art_source/blender/render.py.
const FIGURE_SIZE := 128.0
const FOOT := 96.0 / 512.0
const FIGURE_HEIGHT := 96.0

## White shapes for everything flat around a unit, coloured when drawn. One picture for all of
## them keeps a unit at two draw calls. Cells of 128 px: disc, ring with fill, thin ring, plain.
const MARKS := preload("res://assets/ui/unit_marks.svg")
const MARK_RADIUS := 58.0
const DISC := 0
const RING := 1
const THIN_RING := 2

static var _material: ShaderMaterial

var ring_color := Color.WHITE
var size_mult := 1.0
var hp_ratio := 1.0
var show_hp := true
var moving := false
## 0..1 extra arc (ability charge / cooldown), < 0 = hidden.
var charge := -1.0
var selected := false
## Heroes: stage bought in the match, shown as golden pips from stage 2 on.
var stage := 1
## A hero's form is running, and it has its own picture (so no tint is needed).
var shaped := false
var own_form := false

var _body: Node2D
var _sprite: Sprite2D
var _anim: AnimatedSprite2D
var _t := 0.0
var _standing := false
var _lunging := false


func setup(texture: Texture2D, frames: SpriteFrames, ring: Color, mult := 1.0, standing := false) -> void:
	ring_color = ring
	size_mult = mult
	_standing = standing and texture != null and frames == null
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	_body = Node2D.new()
	_body.position = _rest()
	add_child(_body)
	if frames != null:
		_anim = AnimatedSprite2D.new()
		_anim.sprite_frames = frames
		_body.add_child(_anim)
		_play("idle")
	else:
		_sprite = Sprite2D.new()
		_sprite.texture = texture if texture != null else _fallback_texture()
		_place_sprite()
		_sprite.scale = _sprite_scale()
		_body.add_child(_sprite)
	queue_redraw()


func is_standing() -> bool:
	return _standing


# Where the body rests: a token floats above the ground point, a figure stands on it.
func _rest() -> Vector2:
	return Vector2.ZERO if _standing else Vector2(0, -LIFT * size_mult)


# Mask and pivot of the picture. Figures turn and scale around their feet.
func _place_sprite() -> void:
	_sprite.material = null if _standing else _token_material()
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS if _standing else CanvasItem.TEXTURE_FILTER_LINEAR
	var tex := _sprite.texture
	_sprite.offset = Vector2(0, tex.get_width() * FOOT - tex.get_height() * 0.5) if _standing else Vector2.ZERO


# Tokens are square (tools/square_tokens.gd): the longer side fills the token size.
func _sprite_scale() -> Vector2:
	var tex := _sprite.texture
	if _standing:
		return Vector2.ONE * (FIGURE_SIZE * size_mult / maxf(1.0, tex.get_width()))
	return Vector2.ONE * (TOKEN_SIZE * size_mult / maxf(1.0, float(maxi(tex.get_width(), tex.get_height()))))


static func _token_material() -> ShaderMaterial:
	if _material == null:
		_material = ShaderMaterial.new()
		_material.shader = load("res://assets/shaders/token_mask.gdshader")
	return _material


static func _fallback_texture() -> Texture2D:
	var img := Image.create(8, 8, false, Image.FORMAT_RGBA8)
	img.fill(Color(0.5, 0.5, 0.5))
	return ImageTexture.create_from_image(img)


func _process(delta: float) -> void:
	_t += delta
	if _body == null or _lunging:
		return
	var bob := -absf(sin(_t * BOB_SPEED)) * BOB_HEIGHT if moving else 0.0
	_body.position = _rest() + Vector2(0, bob)
	if _anim != null:
		_play("walk" if moving else "idle")


func set_facing(dx: float) -> void:
	if absf(dx) < 0.01:
		return
	if _sprite != null:
		_sprite.flip_h = dx < 0.0
	if _anim != null:
		_anim.flip_h = dx < 0.0


func set_hp(ratio: float) -> void:
	if not is_equal_approx(ratio, hp_ratio):
		hp_ratio = clampf(ratio, 0.0, 1.0)
		queue_redraw()


func set_charge(v: float) -> void:
	if not is_equal_approx(v, charge):
		charge = v
		queue_redraw()


# States: stealthed units are translucent, burning ones glow orange, overloaded heroes violet.
# rage 0..1 = fire blood boiling (red); form = the dragon has broken out.
func set_status(stealthed: bool, burning: bool, overloaded := false, rage := 0.0, form := false, spirit := false) -> void:
	var node: CanvasItem = _anim if _anim != null else _sprite
	if node == null:
		return
	var c := Color(1.0, 0.62, 0.35) if burning else (Color(0.9, 0.55, 1.0) if overloaded else Color.WHITE.lerp(Color(1.35, 0.55, 0.45), clampf(rage, 0.0, 1.0)))
	if form:
		var pulse := 0.5 + 0.5 * sin(_t * 9.0)
		c = Color.WHITE.lerp(Color(1.12, 1.22, 1.35), pulse) if own_form else Color(1.5, 0.85, 0.5).lerp(Color(1.9, 0.6, 0.35), pulse)
	if spirit:   # fire spirit: a flickering ember of the fallen
		c = Color(1.6, 0.95, 0.5).lerp(Color(1.7, 0.6, 0.3), 0.5 + 0.5 * sin(_t * 12.0))
	c.a = 0.4 if stealthed else (0.7 if spirit else 1.0)
	node.modulate = c


# New shape of the same unit: other picture (null = keep) and size, with a flash.
func set_form(texture: Texture2D, mult: float, standing := false) -> void:
	if _sprite == null:
		return
	if texture != null:
		_sprite.texture = texture
		_standing = standing
		_place_sprite()
	size_mult = mult
	create_tween().tween_property(_sprite, "scale", _sprite_scale(), 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	flash(Color(1.6, 1.8, 2.2))
	queue_redraw()


func set_stage(v: int) -> void:
	stage = v
	queue_redraw()


func set_selected(v: bool) -> void:
	selected = v
	queue_redraw()


func lunge(toward: Vector2) -> void:
	if _body == null or _lunging:
		return
	if _anim != null and _anim.sprite_frames.has_animation("attack"):
		_anim.play("attack")
	var dir := (toward - global_position).normalized() * LUNGE_DIST
	var base := _rest()
	_lunging = true
	var tw := create_tween()
	tw.tween_property(_body, "position", base + dir, LUNGE_TIME * 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	tw.tween_property(_body, "position", base, LUNGE_TIME * 0.5).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.tween_callback(func(): _lunging = false)


func flash(color := Color(1.8, 0.55, 0.55)) -> void:
	if _body == null:
		return
	_body.modulate = color
	create_tween().tween_property(_body, "modulate", Color.WHITE, FLASH_TIME)


# Fade + shrink, then free. `reason` "leaked" slides forward instead.
func die(reason := "died") -> void:
	show_hp = false
	charge = -1.0
	queue_redraw()
	var tw := create_tween().set_parallel(true)
	tw.tween_property(self, "modulate:a", 0.0, 0.35)
	if reason in ["retreated", "fled"]:
		tw.tween_property(self, "position:y", position.y - 40.0, 0.35)
	else:
		tw.tween_property(self, "scale", Vector2(0.6, 0.6), 0.35)
	tw.chain().tween_callback(queue_free)


func _play(anim_name: String) -> void:
	if _anim != null and _anim.sprite_frames.has_animation(anim_name) and _anim.animation != anim_name:
		_anim.play(anim_name)


func _draw() -> void:
	var r := TOKEN_SIZE * 0.5 * size_mult
	# ground shadow (iso ellipse)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.5))
	_mark(DISC, Vector2.ZERO, r * 0.8, Color(0, 0, 0, 0.35))
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _standing:
		_draw_standing()
		return
	var center := Vector2(0, -LIFT * size_mult)
	if selected:
		draw_arc(center, r + 7.0, 0.0, TAU, 48, Color(1, 1, 1, 0.9), 3.0)
	_mark(THIN_RING, center, r + 1.5, ring_color)
	if charge >= 0.0:
		draw_arc(center, r + 5.0, -PI * 0.5, -PI * 0.5 + TAU * clampf(charge, 0.0, 1.0), 32, Color(0.55, 0.85, 1.0), 3.0)
	_draw_hp(center.y - r - 12.0)


# Ring, selection and charge lie flat on the ground, the figure stands in them.
func _draw_standing() -> void:
	var r := 30.0 * size_mult
	draw_set_transform(Vector2.ZERO, 0.0, Vector2(1.0, 0.5))
	_mark(RING, Vector2.ZERO, r, ring_color)
	if selected:
		draw_arc(Vector2.ZERO, r + 8.0, 0.0, TAU, 48, Color(1, 1, 1, 0.9), 4.0)
	if charge >= 0.0:
		draw_arc(Vector2.ZERO, r + 5.0, -PI * 0.5, -PI * 0.5 + TAU * clampf(charge, 0.0, 1.0), 32, Color(0.55, 0.85, 1.0), 5.0)
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	_draw_hp(-FIGURE_HEIGHT * size_mult - 12.0)


func _draw_hp(top: float) -> void:
	if stage > 1 and show_hp:
		for i in Progression.STAGE_STATS.size():
			var at := Vector2((i - 1) * 14.0, top - 9.0)
			_mark(DISC, at, 5.5, Color(0, 0, 0, 0.75))
			_mark(DISC, at, 4.0, Color(1.0, 0.85, 0.3) if i < stage else Color(0.35, 0.35, 0.4))
	if show_hp and hp_ratio < 0.999:
		var w := 56.0 * size_mult
		_bar(Rect2(-w * 0.5 - 1, top - 1, w + 2, 8), Color(0, 0, 0, 0.7))
		var col := Color(0.35, 0.85, 0.35) if hp_ratio > 0.5 else (Color(0.95, 0.8, 0.25) if hp_ratio > 0.25 else Color(0.95, 0.3, 0.25))
		_bar(Rect2(-w * 0.5, top, w * hp_ratio, 6), col)


func _mark(cell: int, center: Vector2, radius: float, color: Color) -> void:
	var half := radius * 64.0 / MARK_RADIUS
	draw_texture_rect_region(MARKS, Rect2(center - Vector2(half, half), Vector2(half, half) * 2.0), Rect2(cell * 128.0, 0, 128, 128), color)


func _bar(rect: Rect2, color: Color) -> void:
	draw_texture_rect_region(MARKS, rect, Rect2(432, 48, 32, 32), color)
