@tool
# An active ability, shared by heroes (cooldown) and towers (charge time).
# All effects are data: kind + power + radius + duration (+ summon fields).
class_name AbilityData
extends Resource

@export var id: String = ""
@export var name_key: String = ""
@export var desc_key: String = ""
## Enums.AbilityKind
@export var kind: int = Enums.AbilityKind.STRIKE
## STRIKE/HEAL: multiplier of the user's attack. BUFF_ATTACK: +fraction (0.5 = +50 %).
@export var power: float = 2.0
## Area in tiles around the user (STRIKE with 0 hits only the current target).
@export var radius: float = 1.5
## Seconds (buff, stun, summon lifetime).
@export var duration: float = 5.0
## Hero cooldown / tower charge time in seconds.
@export var cooldown: float = 20.0
@export var summon_unit: UnitData
@export var summon_count: int = 0

@export_group("Special")
## STRIKE: share of the dealt damage the user gets back as HP (soul blade).
@export_range(0.0, 1.0) var lifesteal: float = 0.0
## STRIKE: sets everyone it hits on fire (see HeroData.burn_power).
@export var burn_power: float = 0.0
@export var burn_time: float = 0.0
## DIVE: every use adds +power attack for the rest of the match (up to max_stacks) ...
@export var max_stacks: int = 5
## ... and costs this share of the user's max HP (never kills). STRIKE can have a price too.
@export_range(0.0, 1.0) var self_cost: float = 0.0
## Charged by this many kills while the hero stands on the field, instead of by time (0 = time).
## FORM: for `duration` seconds +power attack, `radius` splash and `lifesteal` on every hit.
@export var charge_kills: int = 0
