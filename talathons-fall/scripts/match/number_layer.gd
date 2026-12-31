# Damage and healing numbers over the units: all of them are drawn by this one node, which
# costs a fraction of a Label each. The oldest give way when there are too many to read.
class_name NumberLayer
extends Node2D

const MAX := 60
const RISE := 48.0
const TIME := 0.6
const SIZE := 28
const OUTLINE := 6

var _items: Array[Dictionary] = []   # { "at", "text", "color", "t" }, oldest first
var _font: Font


func _ready() -> void:
	z_index = 100
	_font = ThemeDB.fallback_font


## at: position on the map (parent space), the lower left corner of the text.
func add(at: Vector2, text: String, color: Color) -> void:
	if _items.size() >= MAX:
		_items.pop_front()
	_items.append({ "at": at, "text": text, "color": color, "t": 0.0 })


func count() -> int:
	return _items.size()


func _process(delta: float) -> void:
	if _items.is_empty():
		return
	for i in _items:
		i["t"] += delta / TIME
	while not _items.is_empty() and _items[0]["t"] >= 1.0:
		_items.pop_front()
	queue_redraw()


# Outlines first: then all numbers share few draw calls.
func _draw() -> void:
	for outline in [true, false]:
		for i in _items:
			var t: float = i["t"]
			var c: Color = Color(0, 0, 0, 0.85) if outline else i["color"]
			c.a *= 1.0 - t * t
			var at: Vector2 = i["at"] - Vector2(0, RISE * (1.0 - (1.0 - t) * (1.0 - t)))
			if outline:
				draw_string_outline(_font, at, i["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, OUTLINE, c)
			else:
				draw_string(_font, at, i["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, SIZE, c)
