@tool
# One boss skill from the shared toolbox. Which values matter depends on `kind`:
#   SUMMON  summon_unit x summon_count right behind the boss on its path
#   SLAM    attack x power to every defender within radius
#   SHIELD  absorbs power x max HP of damage for duration seconds
#   LEAP    breaks free from a blocker / queue and jumps power tiles ahead
#   ENRAGE  +power attack and +power/2 move speed for duration seconds
class_name BossAbility
extends Resource

@export var kind: int = Enums.BossAbilityKind.SLAM
@export var name_key: String = ""
@export var cooldown: float = 12.0
## Seconds after the phase starts before the first use.
@export var first_delay: float = 4.0
@export var power: float = 1.0
@export var radius: float = 1.5
@export var duration: float = 5.0
@export var summon_unit: UnitData
@export var summon_count: int = 2
## SUMMON: the boss waits while this many of its minions are alive (0 = 3 x summon_count).
## A boss waiting in a queue only summons again once all of them are gone.
@export var max_alive: int = 0
