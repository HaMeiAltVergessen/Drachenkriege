@tool
# A blessing of the rift: Eldur or Galdur strengthens the own side for the rest of the run.
# Every further pick of the same blessing raises its level.
class_name BlessingData
extends Resource

@export var id: String = ""
@export var name_key: String = ""
## Text with one %d for the value of the level (percent).
@export var desc_key: String = ""
## Enums.BlessingPower
@export var power: int = Enums.BlessingPower.ELDUR
## Enums.BlessingEffect
@export var effect: int = Enums.BlessingEffect.ATTACK
## Total value per level as a share (0.2 = 20 %).
@export var values: Array[float] = [0.1, 0.2, 0.3]


func max_level() -> int:
	return values.size()


func value(level: int) -> float:
	return values[clampi(level, 1, values.size()) - 1] if level > 0 and not values.is_empty() else 0.0
