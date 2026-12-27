# Deterministic wave composer for the campaign generator. A map's waves follow a
# sequence of archetypes (swarm, line, air, flank, siege, final / boss); every wave
# gets a budget that grows with the act, the map's position in the act and the
# wave index. Same spec + seed -> same waves.
#
# spec = {
#   "seed": int, "act": 1..3, "step": 0..1 (position of the map in its act),
#   "waves": int, "roster": EnemyRoster or { "melee", "ranged", "flyer", "assassin", "siege": UnitData },
#   "paths": int, "flyer_path": int (-1 = none), "boss": UnitData or null,
#   "escorts": [[UnitData, waves before the last], ...] (optional further bosses, on the main boss's side)
#   "guards": [[UnitData, count, waves before the last], ...] (optional elite squads on top of the budget)
#   "budget": float (optional base override)
# }
# An EnemyRoster also brings elites: from their min_act on they take their share
# of the role budget, costed at COST x UnitData.threat.
class_name WaveGen

const COST := { "melee": 1.0, "ranged": 1.6, "flyer": 1.6, "assassin": 2.0, "siege": 5.0 }
const INTERVAL := { "melee": 1.3, "ranged": 2.2, "flyer": 1.8, "assassin": 2.2, "siege": 5.0 }
const DELAY := { "melee": 0.0, "siege": 1.0, "ranged": 2.0, "flyer": 3.0, "assassin": 4.0 }
const BASE_BUDGET := { 1: 7.0, 2: 12.0, 3: 17.0 }

const ARCHETYPES := {
	"swarm": { "melee": 1.0 },
	"line": { "melee": 0.6, "ranged": 0.4 },
	"air": { "flyer": 0.55, "melee": 0.45 },
	"flank": { "assassin": 0.5, "melee": 0.5 },
	"siege": { "siege": 0.45, "melee": 0.35, "ranged": 0.2 },
	"final": { "melee": 0.35, "ranged": 0.2, "flyer": 0.15, "assassin": 0.15, "siege": 0.15 },
}
const ANNOUNCE := { "air": "WAVE_AIR", "flank": "WAVE_ASSASSINS", "siege": "WAVE_SIEGE", "final": "WAVE_FINAL" }


static func wave_count(act: int, step: float, boss: bool) -> int:
	var r: Vector2i = MapValidator.WAVE_TARGETS.get(act, Vector2i(5, 7))
	if boss:
		return r.y
	return r.x + int(round(step * float(r.y - r.x)))


static func archetype_sequence(n: int, rng: RandomNumberGenerator) -> Array[String]:
	var seq: Array[String] = ["swarm"]
	var pool := ["line", "air", "flank", "siege"]
	while seq.size() < n - 1:
		var round_: Array = pool.duplicate()
		# Fisher-Yates with our rng (Array.shuffle uses the global one).
		for i in range(round_.size() - 1, 0, -1):
			var j := rng.randi_range(0, i)
			var t = round_[i]
			round_[i] = round_[j]
			round_[j] = t
		for a in round_:
			if seq.size() < n - 1:
				seq.append(a)
	if n > 1:
		seq.append("final")
	return seq


static func budget_for(spec: Dictionary, wave_index: int) -> float:
	var base: float = spec.get("budget", BASE_BUDGET.get(int(spec["act"]), 7.0))
	return base * (1.0 + 0.6 * float(spec.get("step", 0.0))) * (1.0 + 0.2 * float(wave_index))


static func build(spec: Dictionary) -> Array[WaveData]:
	var rng := RandomNumberGenerator.new()
	rng.seed = int(spec.get("seed", 1))
	var n: int = spec["waves"]
	var seq := archetype_sequence(n, rng)
	var out: Array[WaveData] = []
	var act: int = spec["act"]
	var boss: UnitData = spec.get("boss")
	for i in n:
		var kind := seq[i]
		if kind == "siege" and i < 3:
			kind = "line"   # siege units only once the player has a defence standing
		var w := WaveData.new()
		var budget := budget_for(spec, i)
		var weights: Dictionary = ARCHETYPES[kind]
		if boss != null and i == n - 1:
			budget *= 0.6   # escorts only, the boss is the threat
			w.groups.append(_group(boss, 1, 1.0, 2.0, _main_path(spec, rng)))
			w.announce_key = "WAVE_BOSS_GENERIC"
		else:
			w.announce_key = ANNOUNCE.get(kind, "")
		for e in spec.get("escorts", []):
			if i == n - 1 - int(e[1]):
				budget *= 0.7
				w.groups.append(_group(e[0], 1, 1.0, 2.0, _main_path(spec, rng)))
				w.announce_key = "WAVE_BOSS_GENERIC"
		for e in spec.get("guards", []):
			if i == n - 1 - int(e[2]):
				w.groups.append(_group(e[0], int(e[1]), 3.0, 6.0, _main_path(spec, rng)))
				if w.announce_key != "WAVE_BOSS_GENERIC":
					w.announce_key = "WAVE_GUARDS"
		for role in weights:
			var share: float = budget * float(weights[role])
			for pick in _units_for(spec["roster"], role, act, share):
				_add_groups(w, spec, rng, role, pick[0], pick[1])
		w.next_delay = 0.0 if i == n - 1 else 16.0 + 2.0 * float(act)
		out.append(w)
	return out


# [[UnitData, budget share], ...] for one role: the base unit plus the elites of this act.
static func _units_for(roster, role: String, act: int, share: float) -> Array:
	var out := []
	if roster is EnemyRoster:
		var rest := share
		for e in (roster as EnemyRoster).elites_for(role, act):
			var part := share * e.share
			out.append([e.unit, part])
			rest -= part
		var base := (roster as EnemyRoster).base(role)
		if base != null:
			out.push_front([base, maxf(0.0, rest)])
	else:
		var unit: UnitData = roster.get(role)
		if unit != null:
			out.append([unit, share])
	return out


static func _add_groups(w: WaveData, spec: Dictionary, rng: RandomNumberGenerator, role: String, unit: UnitData, share: float) -> void:
	var cost: float = COST[role] * maxf(0.1, unit.threat)
	if share < cost * 0.6:
		return
	var count := maxi(1, int(round(share / cost)))
	var interval: float = INTERVAL[role] * sqrt(maxf(1.0, unit.threat)) / (1.0 + 0.3 * float(spec.get("step", 0.0)))
	var delay: float = DELAY[role]
	if role == "flyer" and int(spec.get("flyer_path", -1)) >= 0:
		w.groups.append(_group(unit, count, interval, delay, int(spec["flyer_path"])))
	elif count >= 4 and _ground_paths(spec).size() > 1:
		# split bigger groups over two routes
		var a := _main_path(spec, rng)
		var b := _other_path(spec, rng, a)
		w.groups.append(_group(unit, count - count / 2, interval, delay, a))
		w.groups.append(_group(unit, count / 2, interval, delay + 0.5, b))
	else:
		w.groups.append(_group(unit, count, interval, delay, _main_path(spec, rng)))


static func _group(unit: UnitData, count: int, interval: float, delay: float, path: int) -> SpawnGroup:
	var g := SpawnGroup.new()
	g.unit = unit
	g.count = count
	g.interval = snappedf(interval, 0.1)
	g.delay = delay
	g.path_index = path
	return g


static func _ground_paths(spec: Dictionary) -> Array[int]:
	var out: Array[int] = []
	for i in int(spec.get("paths", 1)):
		if i != int(spec.get("flyer_path", -1)):
			out.append(i)
	return out


static func _main_path(spec: Dictionary, rng: RandomNumberGenerator) -> int:
	var ground := _ground_paths(spec)
	return ground[rng.randi_range(0, ground.size() - 1)] if not ground.is_empty() else 0


static func _other_path(spec: Dictionary, rng: RandomNumberGenerator, not_this: int) -> int:
	var ground := _ground_paths(spec)
	ground.erase(not_this)
	return ground[rng.randi_range(0, ground.size() - 1)] if not ground.is_empty() else not_this
