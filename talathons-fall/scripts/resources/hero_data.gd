@tool
# A hero template. Tier == rarity. Persistent state (HP, items, transform) lives in GameState.
class_name HeroData
extends Resource

@export var id: String = ""
@export var name_key: String = ""
@export var faction_id: String = ""
## Enums.HeroTier
@export var tier: int = Enums.HeroTier.CHAMPION
## Enums.HeroClass
@export var hero_class: int = Enums.HeroClass.MELEE
## Enums.Placement — path tiles (blocks there) or edge tiles (never blocks).
@export var placement: int = Enums.Placement.PATH
@export var max_hp: int = 1000
@export var attack: int = 80
@export var defense: int = 40
@export var attack_interval: float = 1.2
## How many enemy weight units this hero holds. 0 = never blocks.
@export var block: int = 2
## While alive nobody walks past: enemies beyond the block capacity queue up behind.
@export var holds_line: bool = true
## Attack reach as tile offsets from the hero's own tile.
@export var range_pattern: Array[Vector2i] = [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]
## Supports with heals == true use `attack` as healing on allies instead of damage.
@export var heals: bool = false
## Enums.TargetPriority
@export var target_priority: int = Enums.TargetPriority.BLOCKED_THEN_FIRST
@export var deploy_cost: int = 10
@export var redeploy_cooldown: float = 20.0
@export var ability: AbilityData
## Extra ability after Veredelung / Verderbnis (optional).
@export var ability_noble: AbilityData
@export var ability_corrupt: AbilityData

@export_group("Meta")
## Safety valve: after a match this hero never returns below this HP fraction (starter hero).
@export_range(0.0, 1.0) var min_return_hp_ratio: float = 0.0
## Can be bought in the base (champions). Story heroes and myths are false.
@export var recruitable: bool = false
@export var recruit_gold: int = 0
@export var recruit_material: int = 0

@export_group("Visuals")
@export var token: Texture2D
@export var portrait: Texture2D
@export var sprite_frames: SpriteFrames


func blocks() -> bool:
	return placement == Enums.Placement.PATH and block > 0
