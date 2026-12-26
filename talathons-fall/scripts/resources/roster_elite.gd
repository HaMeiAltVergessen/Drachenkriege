@tool
# An elite variant in an EnemyRoster: from `min_act` on, it takes `share` of its
# role's wave budget (costed at the role price x UnitData.threat).
class_name RosterElite
extends Resource

## "melee", "ranged", "flyer", "assassin" or "siege" (WaveGen roles).
@export var role: String = "melee"
@export var unit: UnitData
@export_range(1, 3) var min_act: int = 2
@export_range(0.0, 1.0) var share: float = 0.35
