# Renders a MapLayout: iso TileMapLayer for the ground + an overlay layer for
# path arrows, spawn/exit markers and cell highlights (deploy targets, ranges).
class_name MapView
extends Node2D

const PLACEHOLDER_TILESET := "res://assets/tiles/placeholder_iso_tileset.tres"
## Atlas column per Enums.TileKind (placeholder tileset layout).
const KIND_ATLAS := {
	Enums.TileKind.GROUND: 0, Enums.TileKind.PATH: 1, Enums.TileKind.DEPLOY_PATH: 2,
	Enums.TileKind.DEPLOY_EDGE: 3, Enums.TileKind.BUILD_SLOT: 4, Enums.TileKind.BLOCKED: 5,
}

var layout: MapLayout
var grid: IsoGrid
var ground: TileMapLayer
var overlay: MapOverlay


## skin: campaign tileset (WaveSet / FactionData); else the layout's own, else the placeholder.
func build(p_layout: MapLayout, skin: TileSet = null) -> void:
	layout = p_layout
	ground = TileMapLayer.new()
	if skin == null:
		skin = layout.tileset
	ground.tile_set = skin if skin != null else load(PLACEHOLDER_TILESET)
	# Painted sheets are drawn larger than a field so they stay sharp when zoomed in.
	ground.scale = Vector2(IsoGrid.TILE_SIZE) / Vector2(ground.tile_set.tile_size)
	ground.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(ground)
	var rows := variants(ground.tile_set)
	for x in layout.size.x:
		for y in layout.size.y:
			var c := Vector2i(x, y)
			ground.set_cell(c, 0, Vector2i(KIND_ATLAS.get(layout.kind_at(c), 0), variant_at(c, rows)))
	grid = IsoGrid.from_tilemap(ground)
	overlay = MapOverlay.new()
	overlay.view = self
	add_child(overlay)


## Rows of the atlas: each holds all six kinds in another variant.
static func variants(ts: TileSet) -> int:
	return maxi(1, (ts.get_source(0) as TileSetAtlasSource).get_atlas_grid_size().y)


## Always the same variant for a cell, without a visible pattern.
static func variant_at(c: Vector2i, rows: int) -> int:
	var n := (c.x * 73856093) ^ (c.y * 19349663)   # hash(c) itself repeats with the grid
	n = ((n ^ (n >> 13)) * 1274126177) & 0x7fffffff
	return (n ^ (n >> 16)) % rows


# World-space bounds of the whole map (for camera limits).
func world_rect() -> Rect2:
	var r := Rect2(grid.to_world(Vector2.ZERO), Vector2.ZERO)
	for c in [Vector2(-0.5, -0.5), Vector2(layout.size.x - 0.5, -0.5), Vector2(-0.5, layout.size.y - 0.5), Vector2(layout.size) - Vector2(0.5, 0.5)]:
		r = r.expand(grid.to_world(c))
	return r


func highlight(cells: Dictionary) -> void:
	overlay.highlights = cells
	overlay.queue_redraw()


func clear_highlight() -> void:
	highlight({})
