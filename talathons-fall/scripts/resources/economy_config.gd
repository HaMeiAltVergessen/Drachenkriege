@tool
# Meta-economy tuning values in one inspector-editable resource
# (data/rules/economy.tres). All numbers are placeholders for playtest balancing.
class_name EconomyConfig
extends Resource

@export var start_gold: int = 150

@export_group("Healing")
## Gold per missing HP point (before tier multiplier).
@export var heal_gold_per_hp: float = 0.08
## Multiplier per Enums.HeroTier (Champion, Legend, Myth).
@export var heal_tier_mult: Array[float] = [1.0, 1.5, 2.5]
## Free regeneration in the base: fraction of max HP per real-time hour (also offline).
@export var regen_ratio_per_hour: float = 0.10

@export_group("Idle")
@export var idle_cap_hours: float = 8.0
@export var idle_gold_base_per_hour: float = 30.0
## Extra gold per hour for every map the player has cleared.
@export var idle_gold_per_clear: float = 6.0

@export_group("Troops")
@export var troop_upgrade_gold_base: int = 60
@export var troop_upgrade_material: int = 1
@export var troop_max_level: int = 5
## +HP/+ATK per troop level.
@export var troop_bonus_per_level: float = 0.10

@export_group("Heroes")
## Energy needed for Veredelung / Verderbnis.
@export var transform_cost: int = 5

@export_group("Endgame")
## Price of the ritual by current tier (Champion -> Legend, Legend -> Myth). Material: the hero's faction.
@export var ascend_crystals: Array[int] = [180, 480]
@export var ascend_gold: Array[int] = [2000, 6000]
@export var ascend_material: Array[int] = [10, 25]
## Void crystals per cleared wave of the rift; one step more from every depth on.
@export var rift_depths: Array[int] = [1, 10, 20]
## Gold per boss wave: base + per wave.
@export var rift_boss_gold: int = 60
@export var rift_boss_gold_per_wave: int = 6

@export_group("Rewards")
## Gold fraction on repeat clears.
@export var repeat_gold_ratio: float = 0.5
## Material fraction on repeat clears.
@export var repeat_material_ratio: float = 0.5

@export_group("Difficulty")
## Per Enums.Difficulty (Easy, Normal, Hard): enemy HP / attack and reward multipliers.
@export var enemy_hp_mult: Array[float] = [0.7, 1.0, 1.35]
@export var enemy_attack_mult: Array[float] = [0.75, 1.0, 1.25]
@export var reward_mult: Array[float] = [1.0, 1.0, 1.25]

@export_group("Potions")
## Fraction of max HP a healing potion restores (base and match).
@export var potion_heal_ratio: float = 0.5
@export var potion_price_gold: int = 40
## Potions that can be taken into one match.
@export var potion_loadout_max: int = 2


## Crystals for clearing wave n (1-based).
func rift_crystals(n: int) -> int:
	return rift_depths.filter(func(d): return n >= d).size()


func heal_mult(tier: int) -> float:
	return _at(heal_tier_mult, tier)


func hp_mult(difficulty: int) -> float:
	return _at(enemy_hp_mult, difficulty)


func attack_mult(difficulty: int) -> float:
	return _at(enemy_attack_mult, difficulty)


func reward_mult_for(difficulty: int) -> float:
	return _at(reward_mult, difficulty)


static func _at(arr: Array[float], i: int) -> float:
	return arr[i] if i >= 0 and i < arr.size() else 1.0
