# Where a painted map lies inside its control. Positions are given in the picture (0..1), so
# cities and stations stay on their place whatever the shape of the screen.
class_name MapFrame

## Never enlarged further than this, to keep the brush strokes sharp.
const MAX_ZOOM := 1.25


## Rect of the whole picture in an area. It always covers the area; with points it is moved and
## scaled so that all of them are visible, at least pad (left/right, top, bottom) from the edge.
## max_zoom 0 shows as much of the picture as possible.
static func rect(picture: Vector2, area: Vector2, points: Array[Vector2] = [], pad := Vector3.ZERO, max_zoom := MAX_ZOOM) -> Rect2:
	var zoom := maxf(area.x / picture.x, area.y / picture.y)
	if points.is_empty():
		return Rect2((area - picture * zoom) * 0.5, picture * zoom)
	var box := Rect2(points[0], Vector2.ZERO)
	for p in points:
		box = box.expand(p)
	box = Rect2(box.position * picture, box.size * picture)
	var room := Vector2(area.x - 2.0 * pad.x, area.y - pad.y - pad.z).max(Vector2.ONE)
	zoom = maxf(zoom, minf(max_zoom, minf(room.x / maxf(1.0, box.size.x), room.y / maxf(1.0, box.size.y))))
	var center := Vector2(area.x * 0.5, pad.y + room.y * 0.5)
	return Rect2((center - box.get_center() * zoom).clamp(area - picture * zoom, Vector2.ZERO), picture * zoom)


static func place(p: Vector2, frame: Rect2) -> Vector2:
	return frame.position + p * frame.size
