# Runtime state of one unit inside MatchSim (hero, troop, summon or enemy).
# Pure data + tiny helpers; all rules live in MatchSim so they stay testable.
class_name SimUnit
extends RefCounted

enum Kind { HERO, TROOP, SUMMON, ENEMY }

var uid := 0
## Wave (0-based) this enemy came with; minions belong to the wave in progress.
var wave := 0
var kind: int = Kind.ENEMY
var side: int = Enums.Side.ENEMY
## HeroData for heroes, UnitData otherwise.
var data: Resource
var hero_id := ""
var target_class: int = Enums.TargetClass.MELEE

var max_hp := 100.0
var hp := 100.0
var attack := 10.0
var defense := 0.0
var attack_interval := 1.0
var attack_range := 0.8
## Heroes: reach as tile offsets; empty = use attack_range.
var range_pattern: Array[Vector2i] = []
var is_ranged := false
var heals := false
var priority: int = Enums.TargetPriority.BLOCKED_THEN_FIRST

var block_capacity := 0
var block_weight := 1
var blocking: Array[SimUnit] = []
var blocked_by: SimUnit = null
## Heroes: enemies beyond the capacity queue up instead of walking past.
var holds_line := false
## Enemy waiting in the queue behind this full line-holder.
var queued_at: SimUnit = null
## Enemies that stop to shoot: seconds spent standing so far.
var standing := 0.0

## Grid-space position (float); `cell` is the home tile for defenders.
var pos := Vector2.ZERO
## Where it stood one rule step ago (MatchWorld draws the way in between).
var prev_pos := Vector2.ZERO
var cell := Vector2i.ZERO
var path: MapPath
var progress := 0.0
var move_speed := 1.0

var cooldown := 0.0
var alive := true
var stun_left := 0.0
var buff_mult := 1.0
var buff_left := 0.0
## Seconds left for summons (-1 = permanent).
var lifetime := -1.0
var leak_damage := 1
var bounty := 0
## Barracks this troop belongs to.
var home: SimBuilding = null

# --- Bosses ---
## Index into UnitData.boss_phases (-1 = no boss skills).
var boss_phase := -1
## Cooldown left per ability of the current phase.
var boss_cds: Array[float] = []
## Damage absorbed before HP (SHIELD).
var shield_hp := 0.0
var shield_left := 0.0
## Move speed multiplier (ENRAGE) and its timer.
var speed_mult := 1.0
var speed_left := 0.0
## Boss that summoned this unit (0 = none), see BossAbility.max_alive.
var summoner_uid := 0
## Seconds in which blockers cannot catch this unit (after LEAP).
var block_immune_left := 0.0


## Name of the current boss form ("" = data.name_key), see BossPhase.form_name_key.
var form_name_key := ""

# --- Heroes ---
## Lasting attack multiplier (DIVE stacks, growth per wave).
var power_mult := 1.0
var waves_on_field := 0
var overload_cd := 0.0
## Fire blood: attack bonus at 0 HP (heroes and own troops).
var blood_rage := 0.0
## FORM ability while it lasts.
var form: AbilityData = null
var form_left := 0.0

## Bought in the match (1..3); lost with a retreat or death. `passive` is set on stage 3 only.
var stage := 1
var passive: HeroPassive = null
## Match resource paid for the stages (part of it comes back on a retreat).
var stage_paid := 0
## Normal attacks on stage 3 and enemies killed there.
var blows := 0
var stage_kills := 0
## Attack bonus from a chieftain next to this unit (set every step).
var lead_bonus := 0.0
## ZEAL: attack bonus after being healed. WARMTH: healing per second.
var zeal_bonus := 0.0
var zeal_left := 0.0
var warm_rate := 0.0
var warm_left := 0.0

# --- Traits ---
## UnitData.traits (shared, read-only) and a cooldown per trait.
var traits: Array[UnitTrait] = []
var trait_cds: Array[float] = []
## Burning (from a BURN attacker): damage per second and seconds left.
var burn_dps := 0.0
var burn_left := 0.0
var burn_tick := 0.0
## STEALTH units stay hidden from towers until revealed.
var revealed := false
var berserk := false
## Raised by RAISE_DEAD (cannot be raised again).
var raised := false
## Fire spirit of a fallen own unit (see MatchSim._leave_spirit).
var spirit := false


func get_trait(kind: int) -> UnitTrait:
	for t in traits:
		if t.kind == kind:
			return t
	return null


func has_trait(kind: int) -> bool:
	return get_trait(kind) != null


func stealthed() -> bool:
	return not revealed and blocked_by == null and has_trait(Enums.TraitKind.STEALTH)


func is_boss() -> bool:
	return kind == Kind.ENEMY and data is UnitData and (data as UnitData).is_boss


func display_name_key() -> String:
	return form_name_key if form_name_key != "" else data.name_key


func overloaded() -> bool:
	if kind != Kind.HERO:
		return false
	var h: HeroData = data
	return h.overload_waves > 0 and waves_on_field >= h.overload_waves + int(boon(Enums.PassiveKind.COMPOSURE))


func is_player() -> bool:
	return side == Enums.Side.PLAYER


func can_block() -> bool:
	return is_player() and block_capacity > 0


func used_capacity() -> int:
	var n := 0
	for e in blocking:
		n += e.block_weight
	return n


## Room for this enemy? A free line-holder takes on anyone, however heavy: otherwise the
## enemy would queue forever in front of a hero who can never block it.
func can_take(e: SimUnit) -> bool:
	return free_capacity() >= e.block_weight or (holds_line and blocking.is_empty())


func free_capacity() -> int:
	return block_capacity - used_capacity()


func remaining_distance() -> float:
	return path.length() - progress if path != null else 0.0


## Value of the stage-3 bonus if it is of this kind, otherwise 0.
func boon(passive_kind: int) -> float:
	return passive.value if passive != null and passive.kind == passive_kind else 0.0


func effective_attack() -> float:
	return attack * buff_mult * power_mult * (1.0 + rage_bonus()) * (1.0 + (form.power if form != null else 0.0)) \
		* (1.0 + lead_bonus + zeal_bonus + hunger_bonus())


## HUNGER: attack bonus from the enemies killed on stage 3.
func hunger_bonus() -> float:
	var per_kill := boon(Enums.PassiveKind.HUNGER)
	return minf(passive.limit, per_kill * stage_kills) if per_kill > 0.0 else 0.0


## Attack bonus from the missing HP right now.
func rage_bonus() -> float:
	return blood_rage * (1.0 - clampf(hp_ratio(), 0.0, 1.0))


func hp_ratio() -> float:
	return hp / max_hp if max_hp > 0.0 else 0.0
