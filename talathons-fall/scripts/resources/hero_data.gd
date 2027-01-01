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
## Own ability of a hero the ritual has raised to a myth (real myths have none).
@export var ability_myth: AbilityData
## Bonus on stage 3, bought in the match.
@export var passive: HeroPassive

@export_group("Growth")
## Fire blood: +attack at 0 HP, growing with the missing HP (0.8 = up to +80 %).
@export var blood_rage: float = 0.0
## Splash of the normal attack in tiles (half damage around the target), 0 = none.
@export var splash_radius: float = 0.0
## Fire: hits burn the target for this share of the attack per second ...
@export var burn_power: float = 0.0
## ... over this many seconds. Burning enemies spread it when they die and cannot be raised.
@export var burn_time: float = 0.0
## +attack per wave started while the hero stands on the field, up to wave_growth_max.
@export var wave_growth: float = 0.0
@export var wave_growth_max: float = 1.0
## From this many waves on the field she overloads and hurts allies nearby (0 = never).
## A retreat resets growth and overload.
@export var overload_waves: int = 0
## Damage per pulse as a share of the attack value.
@export var overload_power: float = 0.2
@export var overload_radius: float = 1.5
@export var overload_interval: float = 4.0

@export_group("Meta")
## Safety valve: after a match this hero never returns below this HP fraction (starter hero).
@export_range(0.0, 1.0) var min_return_hp_ratio: float = 0.0
## Can be bought in the base (champions). Story heroes and myths are false.
@export var recruitable: bool = false
@export var recruit_gold: int = 0
@export var recruit_material: int = 0

@export_group("Visuals")
## Sound of the attacks (blade, blunt, arrow, magic, fire); "" = derived, see Score.hit.
@export var sfx: String = ""
@export var token: Texture2D
@export var portrait: Texture2D
@export var sprite_frames: SpriteFrames


func blocks() -> bool:
	return placement == Enums.Placement.PATH and block > 0
