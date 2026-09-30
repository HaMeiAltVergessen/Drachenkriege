# Runtime state of a tower or barracks inside MatchSim.
class_name SimBuilding
extends RefCounted

var uid := 0
## TowerData or BarracksData.
var data: Resource
var is_tower := true
var cell := Vector2i.ZERO
var max_hp := 100.0
var hp := 100.0
var alive := true

# Tower
var cooldown := 0.0
## Ability charge 0..1.
var charge := 0.0
var last_target: Object = null

# Barracks
var rally := Vector2i.ZERO
var squad: Array[SimUnit] = []
## One countdown per fallen squad member.
var respawn: Array[float] = []
var troop_mult := 1.0


func pos() -> Vector2:
	return Vector2(cell)


func ability() -> AbilityData:
	return data.ability if is_tower else null


func ability_ready() -> bool:
	return is_tower and data.ability != null and charge >= 1.0
