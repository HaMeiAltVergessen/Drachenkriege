@tool
# One unit trait from the shared toolbox (enemies mostly, but data is team-neutral).
# Which values matter depends on `kind`:
#   SPLIT       on death: `count` x `spawn` appear where the unit fell
#   HEAL_AURA   every `interval` s: heals allies within `radius` by `value` HP
#   REGEN       regenerates `value` HP per second
#   ARMORED     takes `value` (0..1) less damage from towers
#   BURN        its hits set the target on fire: `value` damage/s for `duration` s
#   RAISE_DEAD  an allied (non-boss) unit dying within `radius` rises again as `spawn`
#               (or a copy at half HP when empty); cooldown `interval`
#   STEALTH     towers cannot target it until it is blocked, takes damage or strikes
#   BERSERK     below `value` HP ratio: +`power` attack and +`power`/2 move speed (once)
class_name UnitTrait
extends Resource

@export var kind: int = Enums.TraitKind.REGEN
@export var value: float = 5.0
@export var power: float = 0.5
@export var radius: float = 1.5
@export var interval: float = 4.0
@export var duration: float = 3.0
@export var spawn: UnitData
@export var count: int = 2
