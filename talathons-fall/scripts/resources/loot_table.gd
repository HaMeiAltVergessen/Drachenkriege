@tool
# Drops after a won map: `rolls` independent draws, each succeeding with
# `drop_chance`, picking an item template weighted by `weights`.
class_name LootTable
extends Resource

@export var id: String = ""
@export var items: Array[EquipmentData] = []
## Parallel to `items`; missing entries count as weight 1.
@export var weights: Array[float] = []
@export var rolls: int = 1
@export_range(0.0, 1.0) var drop_chance: float = 0.6


func roll(rng: RandomNumberGenerator) -> Array[EquipmentData]:
	var out: Array[EquipmentData] = []
	if items.is_empty():
		return out
	var total := 0.0
	for i in items.size():
		total += _weight(i)
	for _r in rolls:
		if rng.randf() > drop_chance:
			continue
		var pick := rng.randf() * total
		for i in items.size():
			pick -= _weight(i)
			if pick <= 0.0:
				out.append(items[i])
				break
	return out


func _weight(i: int) -> float:
	return weights[i] if i < weights.size() else 1.0
