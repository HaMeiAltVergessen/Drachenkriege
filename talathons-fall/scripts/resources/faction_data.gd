@tool
# A faction: campaign (acts), base cities, material, buildings and colours.
# Myrkur is enemy-only (playable == false).
class_name FactionData
extends Resource

@export var id: String = ""
@export var name_key: String = ""
@export var playable: bool = true
@export var color: Color = Color(0.8, 0.8, 0.8)
## Look of this campaign's maps (the shared layouts are reskinned with it).
@export var tileset: TileSet
## Currency id of this faction's material (e.g. "mat_zireal").
@export var material_id: String = ""
@export var material_name_key: String = ""
@export var starter_hero_id: String = ""
## Campaign unlocked when this faction picks its act-3 side ("" = none).
@export var unlocks_faction_id: String = ""
@export var acts: Array[ActData] = []
## Tutorial map played right after a new game (outside the acts, replayable).
@export var prologue: WaveSet
@export var cities: Array[CityData] = []
@export var towers: Array[TowerData] = []
@export var barracks: Array[BarracksData] = []


func act(number: int, variant := Enums.ActVariant.NONE) -> ActData:
	for a in acts:
		if a.act_number == number and (number < 3 or a.variant == variant):
			return a
	return null


func all_maps() -> Array[WaveSet]:
	var out: Array[WaveSet] = []
	for a in acts:
		out.append_array(a.maps)
	return out
