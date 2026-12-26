@tool
# The enemy line-up of one opposing force (Myrkur, the dragon, an enemy army ...).
# The wave generator draws its base units per role and swaps in elites by act;
# bosses are picked per act. Loaded by ContentDB from data/rosters/.
class_name EnemyRoster
extends Resource

const ROLES := ["melee", "ranged", "flyer", "assassin", "siege"]
const ROLE_CLASS := {
	"melee": Enums.TargetClass.MELEE, "ranged": Enums.TargetClass.RANGED, "flyer": Enums.TargetClass.FLYER,
	"assassin": Enums.TargetClass.ASSASSIN, "siege": Enums.TargetClass.SIEGE,
}

## Usually the faction id of its units ("myrkur", "dragon", "goldagath", "zireal", "harkim").
@export var id: String = ""
@export var name_key: String = ""
@export var color: Color = Color(0.5, 0.5, 0.5)
@export var melee: UnitData
@export var ranged: UnitData
@export var flyer: UnitData
@export var assassin: UnitData
@export var siege: UnitData
@export var elites: Array[RosterElite] = []
## Bosses, roughly in act order (boss_for() clamps).
@export var bosses: Array[UnitData] = []
## Units that only appear through traits or boss skills (SPLIT children, summons).
@export var summons: Array[UnitData] = []


func base(role: String) -> UnitData:
	return get(role) if role in ROLES else null


func elites_for(role: String, act: int) -> Array[RosterElite]:
	var out: Array[RosterElite] = []
	for e in elites:
		if e.role == role and e.unit != null and act >= e.min_act:
			out.append(e)
	return out


func boss_for(act: int) -> UnitData:
	if bosses.is_empty():
		return null
	return bosses[clampi(act - 1, 0, bosses.size() - 1)]


## Every unit of this roster (base, elites, bosses), without duplicates.
func all_units() -> Array[UnitData]:
	var out: Array[UnitData] = []
	for r in ROLES:
		var u := base(r)
		if u != null and u not in out:
			out.append(u)
	for e in elites:
		if e.unit != null and e.unit not in out:
			out.append(e.unit)
	for b in bosses + summons:
		if b != null and b not in out:
			out.append(b)
	return out


## Target classes not covered by a base unit.
func missing_classes() -> Array[int]:
	var out: Array[int] = []
	for r in ROLES:
		var u := base(r)
		if u == null or u.target_class != ROLE_CLASS[r]:
			out.append(ROLE_CLASS[r])
	return out
