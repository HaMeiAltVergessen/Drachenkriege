# Placeholder continent: a procedural landmass in the faction colour; child
# buttons with a "map_pos" meta (0..1) are laid out on top of it as cities.
class_name ContinentMap
extends Control

var faction: FactionData


func _ready() -> void:
	resized.connect(_layout)
	_layout.call_deferred()


func _layout() -> void:
	for ch in get_children():
		if ch is Control and ch.has_meta("map_pos"):
			var p: Vector2 = ch.get_meta("map_pos")
			ch.position = p * size - ch.size * 0.5
	queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color(0.07, 0.10, 0.16))
	var col := faction.color if faction != null else Color(0.6, 0.6, 0.6)
	var land := PackedVector2Array()
	var center := size * 0.5
	for i in 48:
		var a := TAU * i / 48.0
		var r := 0.42 + 0.05 * sin(a * 3.0) + 0.03 * sin(a * 7.0 + 1.3)
		land.append(center + Vector2(cos(a) * size.x * r, sin(a) * size.y * r))
	draw_colored_polygon(land, col.darkened(0.55))
	land.append(land[0])
	draw_polyline(land, col.darkened(0.2), 3.0)
	# roads between cities
	var pts: Array[Vector2] = []
	for ch in get_children():
		if ch is Control and ch.has_meta("map_pos"):
			pts.append(ch.get_meta("map_pos") * size)
	for i in range(1, pts.size()):
		draw_dashed_line(pts[i - 1], pts[i], col.darkened(0.1), 3.0, 10.0)
