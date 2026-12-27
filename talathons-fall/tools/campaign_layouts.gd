# Hand-designed map geometry for the campaign generator (tools/gen_campaign.gd).
# Faction-neutral and shared by every campaign. Coordinates are tiles (x right,
# y down on the grid = iso diagonals on screen). Paths are corner lists; straight
# orthogonal runs are filled in between. Edge tiles are derived from the deploy
# path tiles (their free neighbours) unless listed explicitly.
#
# Per layout:
#   id, size, limit (hero_limit)
#   paths     [[corner, ...], ...]
#   dpath     deploy tiles on a path (melee heroes block here)
#   builds    tower / barracks slots
#   edge      optional extra edge tiles
#   blocked   optional obstacles / decoration
#   flyer     optional index of a flyer-only route
#   idea      design note (for the editor, not shown in game)
class_name CampaignLayouts


static func v(x: int, y: int) -> Vector2i:
	return Vector2i(x, y)


static func all() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	out.append_array(prologue())
	out.append_array(act1())
	out.append_array(act2())
	out.append_array(act3())
	out.append_array(endgame())
	return out


static func prologue() -> Array[Dictionary]:
	return [
		{ "id": "layout_p_00", "size": v(14, 8), "limit": 3,
		  "idea": "Tutorial: one bend, few tiles, nothing to get lost in.",
		  "paths": [[v(0, 3), v(6, 3), v(6, 5), v(13, 5)]],
		  "dpath": [v(3, 3), v(6, 4), v(9, 5), v(11, 5)],
		  "builds": [v(4, 1), v(8, 3), v(10, 7)] },
	]


# The endless map (M13). The flyers' route comes last, EndlessGen relies on it.
static func endgame() -> Array[Dictionary]:
	return [
		{ "id": "layout_s_01", "size": v(18, 12), "limit": 6,
		  "idea": "Die Schwellenwelt: two long roads out of the rift that only merge right before the exit, flyers cut between them.",
		  "paths": [[v(0, 2), v(8, 2), v(8, 5), v(13, 5), v(13, 7), v(17, 7)], [v(0, 10), v(9, 10), v(9, 7), v(17, 7)],
			[v(0, 6), v(14, 6), v(14, 7), v(17, 7)]],
		  "flyer": 2,
		  "dpath": [v(4, 2), v(8, 4), v(12, 5), v(4, 10), v(9, 8), v(12, 7), v(15, 7)],
		  "builds": [v(6, 4), v(10, 3), v(3, 4), v(3, 8), v(7, 8), v(11, 9), v(15, 5), v(15, 9)] },
	]


# Act 1 (9 maps): layout_a1_01..03 already exist (hand-made in M2) and are kept.
static func act1() -> Array[Dictionary]:
	return [
		{ "id": "layout_a1_04", "size": v(16, 9), "limit": 4,
		  "idea": "Der Abgrund: a straight bridge over the abyss, edge tiles only at the pillars.",
		  "paths": [[v(0, 4), v(15, 4)]],
		  "dpath": [v(4, 4), v(8, 4), v(12, 4)],
		  "builds": [v(2, 2), v(6, 6), v(10, 2), v(14, 6)],
		  "blocked": [v(5, 2), v(6, 2), v(7, 2), v(9, 6), v(10, 6), v(11, 6), v(5, 6), v(9, 2), v(11, 2)] },
		{ "id": "layout_a1_05", "size": v(16, 11), "limit": 5,
		  "idea": "Aus der Dunkelheit: two long tunnels that only meet right before the light - hold both or the exit.",
		  "paths": [[v(0, 2), v(7, 2), v(7, 5), v(15, 5)], [v(0, 8), v(12, 8), v(12, 5), v(15, 5)]],
		  "dpath": [v(4, 2), v(7, 4), v(5, 8), v(10, 8), v(13, 5)],
		  "builds": [v(5, 4), v(9, 3), v(9, 6), v(14, 7), v(3, 6), v(10, 4)] },
		{ "id": "layout_a1_06", "size": v(14, 10), "limit": 5,
		  "idea": "Die Akademie: long serpentine through the training yard, towers in the middle reach two lanes.",
		  "paths": [[v(0, 1), v(11, 1), v(11, 4), v(2, 4), v(2, 7), v(13, 7)]],
		  "dpath": [v(6, 1), v(11, 3), v(6, 4), v(2, 6), v(8, 7)],
		  "builds": [v(6, 2), v(9, 3), v(5, 5), v(9, 6), v(12, 5)] },
		{ "id": "layout_a1_07", "size": v(16, 11), "limit": 5,
		  "idea": "Die Gassen: three alleys meet at the market square.",
		  "paths": [[v(0, 1), v(7, 1), v(7, 5), v(15, 5)], [v(0, 5), v(15, 5)], [v(0, 9), v(7, 9), v(7, 5), v(15, 5)]],
		  "dpath": [v(4, 1), v(4, 5), v(4, 9), v(10, 5), v(13, 5)],
		  "builds": [v(6, 3), v(8, 3), v(6, 7), v(8, 7), v(11, 3)] },
		{ "id": "layout_a1_08", "size": v(18, 10), "limit": 5,
		  "idea": "Das Feldlager: two lanes cross in the middle of the camp.",
		  "paths": [[v(0, 2), v(9, 2), v(9, 7), v(17, 7)], [v(0, 7), v(6, 7), v(6, 4), v(13, 4), v(13, 2), v(17, 2)]],
		  "dpath": [v(4, 2), v(9, 4), v(13, 7), v(3, 7), v(13, 3), v(6, 5)],
		  "builds": [v(7, 3), v(11, 3), v(11, 5), v(4, 5), v(15, 5), v(2, 4)] },
		{ "id": "layout_a1_09", "size": v(18, 12), "limit": 6,
		  "idea": "Der Kopf in der Truhe (act boss): two roads merge, flyers come straight down the middle.",
		  "paths": [[v(0, 2), v(8, 2), v(8, 6), v(17, 6)], [v(0, 10), v(8, 10), v(8, 6), v(17, 6)], [v(0, 6), v(17, 6)]],
		  "flyer": 2,
		  "dpath": [v(4, 2), v(4, 10), v(8, 4), v(8, 8), v(11, 6), v(14, 6)],
		  "builds": [v(6, 4), v(10, 4), v(6, 8), v(10, 8), v(13, 4), v(16, 8)] },
	]


static func act2() -> Array[Dictionary]:
	return [
		{ "id": "layout_a2_01", "size": v(18, 10), "limit": 5,
		  "idea": "Marsch nach Norden: one long road winding over the passes.",
		  "paths": [[v(0, 8), v(4, 8), v(4, 2), v(9, 2), v(9, 8), v(14, 8), v(14, 2), v(17, 2)]],
		  "dpath": [v(2, 8), v(4, 5), v(7, 2), v(9, 5), v(12, 8), v(14, 5)],
		  "builds": [v(6, 4), v(6, 6), v(11, 4), v(11, 6), v(16, 4), v(2, 5)] },
		{ "id": "layout_a2_02", "size": v(16, 12), "limit": 6,
		  "idea": "Reich der Nebel: the road forks around a fog lake and joins again.",
		  "paths": [[v(0, 6), v(4, 6), v(4, 2), v(11, 2), v(11, 6), v(15, 6)], [v(0, 6), v(4, 6), v(4, 10), v(11, 10), v(11, 6), v(15, 6)]],
		  "dpath": [v(2, 6), v(4, 4), v(4, 8), v(8, 2), v(8, 10), v(13, 6)],
		  "builds": [v(7, 4), v(7, 8), v(9, 6), v(6, 6), v(13, 4), v(13, 8)],
		  "blocked": [v(7, 6), v(8, 5), v(8, 7)] },
		{ "id": "layout_a2_03", "size": v(18, 11), "limit": 6,
		  "idea": "Slod hima drauja: three lanes that never meet - every hero counts.",
		  "paths": [[v(0, 1), v(17, 1)], [v(0, 5), v(17, 5)], [v(0, 9), v(17, 9)]],
		  "dpath": [v(5, 1), v(12, 1), v(5, 5), v(12, 5), v(5, 9), v(12, 9)],
		  "builds": [v(8, 3), v(8, 7), v(14, 3), v(14, 7), v(3, 3), v(3, 7)] },
		{ "id": "layout_a2_04", "size": v(16, 12), "limit": 5,
		  "idea": "Grenzfluss: the road bends along the river, flyers cut straight across.",
		  "paths": [[v(0, 3), v(7, 3), v(7, 9), v(15, 9)], [v(0, 6), v(15, 6)]],
		  "flyer": 1,
		  "dpath": [v(3, 3), v(7, 5), v(7, 8), v(11, 9), v(13, 9)],
		  "builds": [v(5, 5), v(9, 4), v(9, 8), v(12, 7), v(3, 8), v(13, 4)] },
		{ "id": "layout_a2_05", "size": v(20, 10), "limit": 6,
		  "idea": "Heerstrasse: a long main road, side roads join from north and south.",
		  "paths": [[v(0, 5), v(19, 5)], [v(6, 0), v(6, 5), v(19, 5)], [v(12, 9), v(12, 5), v(19, 5)]],
		  "dpath": [v(3, 5), v(6, 3), v(9, 5), v(12, 7), v(15, 5), v(17, 5)],
		  "builds": [v(4, 3), v(8, 3), v(10, 7), v(14, 7), v(16, 3), v(8, 7)] },
		{ "id": "layout_a2_06", "size": v(18, 12), "limit": 6,
		  "idea": "Der grosse Eiswall: a spiral into the fortress, the gate is in the centre.",
		  "paths": [[v(0, 1), v(17, 1), v(17, 10), v(2, 10), v(2, 4), v(13, 4), v(13, 7), v(6, 7)]],
		  "dpath": [v(8, 1), v(17, 5), v(9, 10), v(2, 7), v(9, 4), v(13, 6)],
		  "edge": [v(7, 0), v(9, 0), v(7, 2), v(9, 2), v(8, 5), v(10, 5)],
		  "builds": [v(8, 2), v(15, 3), v(15, 8), v(4, 8), v(10, 6), v(11, 9)] },
		{ "id": "layout_a2_07", "size": v(16, 12), "limit": 6,
		  "idea": "Die Holzstadt: two streets cross between the houses.",
		  "paths": [[v(0, 2), v(10, 2), v(10, 9), v(15, 9)], [v(0, 9), v(5, 9), v(5, 5), v(15, 5)]],
		  "dpath": [v(3, 2), v(10, 4), v(10, 7), v(5, 7), v(13, 5), v(13, 9), v(2, 9)],
		  "builds": [v(7, 3), v(7, 7), v(12, 3), v(12, 7), v(3, 6)] },
		{ "id": "layout_a2_08", "size": v(18, 12), "limit": 6,
		  "idea": "Act-2 boss arena: three roads, the middle one is the dragon's.",
		  "paths": [[v(0, 2), v(9, 2), v(9, 6), v(17, 6)], [v(0, 10), v(9, 10), v(9, 6), v(17, 6)], [v(0, 6), v(17, 6)]],
		  "flyer": 2,
		  "dpath": [v(5, 2), v(5, 10), v(5, 6), v(9, 4), v(9, 8), v(13, 6), v(15, 6)],
		  "builds": [v(7, 4), v(7, 8), v(11, 4), v(11, 8), v(3, 4), v(3, 8), v(15, 4)] },
	]


# Act 3: the same 7 layouts serve both variants (Darkness / Chaos).
static func act3() -> Array[Dictionary]:
	return [
		{ "id": "layout_a3_01", "size": v(18, 12), "limit": 7,
		  "idea": "Four entrances fold into two lanes.",
		  "paths": [[v(0, 1), v(6, 1), v(6, 5), v(17, 5)], [v(0, 5), v(17, 5)], [v(0, 10), v(6, 10), v(6, 7), v(17, 7)], [v(0, 7), v(17, 7)]],
		  "dpath": [v(3, 1), v(3, 5), v(3, 7), v(3, 10), v(10, 5), v(10, 7), v(14, 5), v(14, 7)],
		  "builds": [v(8, 3), v(8, 9), v(12, 6), v(8, 6), v(15, 3), v(15, 9)] },
		{ "id": "layout_a3_02", "size": v(20, 12), "limit": 7,
		  "idea": "Long serpentine; flyers dive straight through all three rows.",
		  "paths": [[v(0, 1), v(18, 1), v(18, 5), v(1, 5), v(1, 9), v(19, 9)], [v(10, 0), v(10, 11)]],
		  "flyer": 1,
		  "dpath": [v(6, 1), v(12, 1), v(18, 3), v(12, 5), v(4, 5), v(1, 7), v(8, 9), v(15, 9)],
		  "builds": [v(8, 3), v(12, 3), v(4, 7), v(12, 7), v(8, 7), v(17, 7), v(3, 3)] },
		{ "id": "layout_a3_03", "size": v(18, 12), "limit": 7,
		  "idea": "Three roads merge into one long final stretch.",
		  "paths": [[v(0, 1), v(8, 1), v(8, 6), v(17, 6)], [v(0, 6), v(17, 6)], [v(0, 11), v(8, 11), v(8, 6), v(17, 6)]],
		  "dpath": [v(4, 1), v(4, 6), v(4, 11), v(8, 3), v(8, 9), v(11, 6), v(14, 6), v(16, 6)],
		  "builds": [v(6, 3), v(10, 3), v(6, 9), v(10, 9), v(13, 4), v(13, 8), v(16, 4)] },
		{ "id": "layout_a3_04", "size": v(18, 12), "limit": 7,
		  "idea": "Crossroads: east-west and north-south meet, a third road hooks around.",
		  "paths": [[v(0, 6), v(17, 6)], [v(9, 0), v(9, 11)], [v(0, 1), v(4, 1), v(4, 10), v(17, 10)]],
		  "dpath": [v(2, 6), v(6, 6), v(12, 6), v(15, 6), v(9, 3), v(9, 8), v(4, 3), v(13, 10)],
		  "builds": [v(7, 4), v(11, 4), v(7, 8), v(11, 8), v(2, 3), v(15, 8), v(6, 2)] },
		{ "id": "layout_a3_05", "size": v(20, 12), "limit": 7,
		  "idea": "Spiral into the heart of the enemy - long, but every tower sees two rings.",
		  "paths": [[v(0, 0), v(19, 0), v(19, 11), v(0, 11), v(0, 3), v(16, 3), v(16, 8), v(4, 8), v(4, 6), v(12, 6)]],
		  "dpath": [v(10, 0), v(19, 5), v(10, 11), v(0, 7), v(8, 3), v(16, 6), v(10, 8), v(8, 6)],
		  "builds": [v(5, 1), v(14, 1), v(18, 9), v(2, 9), v(12, 10), v(14, 5), v(6, 7)] },
		{ "id": "layout_a3_06", "size": v(20, 12), "limit": 7,
		  "idea": "Two lanes swap sides twice, flyers take the straight line.",
		  "paths": [[v(0, 2), v(10, 2), v(10, 9), v(19, 9)], [v(0, 9), v(6, 9), v(6, 5), v(14, 5), v(14, 2), v(19, 2)], [v(0, 5), v(19, 5)]],
		  "flyer": 2,
		  "dpath": [v(4, 2), v(10, 3), v(10, 7), v(15, 9), v(3, 9), v(6, 7), v(12, 5), v(16, 2)],
		  "builds": [v(8, 4), v(12, 3), v(8, 7), v(12, 7), v(17, 4), v(17, 7), v(3, 6)] },
		{ "id": "layout_a3_07", "size": v(20, 13), "limit": 8,
		  "idea": "Campaign finale: three roads into one, room for the whole army.",
		  "paths": [[v(0, 2), v(10, 2), v(10, 6), v(19, 6)], [v(0, 10), v(10, 10), v(10, 6), v(19, 6)], [v(0, 6), v(19, 6)]],
		  "flyer": 2,
		  "dpath": [v(5, 2), v(5, 6), v(5, 10), v(10, 4), v(10, 8), v(13, 6), v(16, 6), v(18, 6)],
		  "builds": [v(8, 4), v(8, 8), v(12, 4), v(12, 8), v(3, 4), v(3, 8), v(15, 4), v(15, 8)] },
	]
