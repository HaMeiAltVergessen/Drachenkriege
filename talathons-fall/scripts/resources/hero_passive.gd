@tool
# The passive bonus a hero gains on stage 3 of a match upgrade (MatchSim.upgrade_hero).
# Which values matter depends on `kind`:
#   BURN         hits burn the target for `value` of the attack per second over `duration` s
#   BLOCK        holds `value` more enemies
#   BOUNTY       +`value` match resource per enemy the hero kills
#   DODGE        chance `value` to avoid a melee hit entirely
#   EXECUTE      +`value` damage against enemies below the HP ratio `limit`
#   COMPOSURE    overloads `value` waves later
#   BLOODTHIRST  heals `value` of the max HP per enemy the hero kills
#   CHIEFTAIN    allies within `radius` attack `value` harder
#   HUNGER       +`value` attack per enemy the hero kills, up to `limit`, while on the field
#   BIG_GAME     +`value` damage against bosses and elites (UnitData.threat from `limit` on)
#   STAGGER      every `value`-th blow stuns the target for `duration` s
#   CHILL        enemies within `radius` move `value` slower
#   ZEAL         healed allies attack `value` harder for `duration` s
#   WHITE_HEAT   +`value` damage against burning enemies
#   WIDE_BLAST   splash of the normal attack +`value`
#   WEAK_SPOT    every `value`-th blow deals double damage
#   LAST_OATH    below the HP ratio `limit`: attacks `value` faster
#   TOUGH        below the HP ratio `limit`: takes `value` less damage
#   WARMTH       healing goes on for `duration` s, `value` of it on top in total
class_name HeroPassive
extends Resource

@export var id: String = ""
@export var name_key: String = ""
@export var desc_key: String = ""
## Enums.PassiveKind
@export var kind: int = Enums.PassiveKind.BURN
@export var value: float = 0.0
@export var duration: float = 0.0
@export var radius: float = 0.0
@export var limit: float = 0.0
