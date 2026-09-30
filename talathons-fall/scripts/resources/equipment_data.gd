@tool
# An equippable item template. Each owned instance rolls its own values
# inside the min/max ranges (see GameState.grant_item).
class_name EquipmentData
extends Resource

const STATS := ["hp", "attack", "defense", "haste"]

@export var id: String = ""
@export var name_key: String = ""
## Enums.EquipSlot
@export var slot: int = Enums.EquipSlot.WEAPON
## Enums.Rarity
@export var rarity: int = Enums.Rarity.COMMON
@export var hp_min: int = 0
@export var hp_max: int = 0
@export var attack_min: int = 0
@export var attack_max: int = 0
@export var defense_min: int = 0
@export var defense_max: int = 0
## Attack speed in percent.
@export var haste_min: int = 0
@export var haste_max: int = 0
@export var icon: Texture2D


func stat_range(stat: String) -> Vector2i:
	return Vector2i(int(get(stat + "_min")), int(get(stat + "_max")))


# Deterministic for a given rng state (tests pass a seeded rng).
func roll(rng: RandomNumberGenerator) -> Dictionary:
	var out := {}
	for s in STATS:
		var r := stat_range(s)
		out[s] = rng.randi_range(mini(r.x, r.y), maxi(r.x, r.y)) if r != Vector2i.ZERO else 0
	return out
