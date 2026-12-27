# Waves of the endless map (the rift): the same seed always gives the same waves.
# Every BOSS_EVERY waves a boss leads; in between the archetypes of WaveGen take turns.
# It gets harder through the strength of the single enemy, not through numbers: those are
# capped, more enemies would also bring more bounty.
class_name EndlessGen

const BOSS_EVERY := 5
## Two bosses at once on every BIG_BOSS_EVERY-th wave from TWIN_FROM on.
const BIG_BOSS_EVERY := 10
const TWIN_FROM := 20
## Growth per wave.
const HP_GROWTH := 1.05
const ATTACK_GROWTH := 1.035
const START_BUDGET := 9.0
const BUDGET_STEP := 1.1
const MAX_BUDGET := 38.0
## Boss HP before growth; every boss is brought close to it, whatever campaign it is from.
const BOSS_HP := 4600.0
## Each of two bosses that come together.
const TWIN_HP := 0.65
## From this wave (1-based) elites of act 2 / act 3 join.
const ELITES := { 2: 6, 3: 14 }
const NEXT_DELAY := 20.0


static func is_boss_wave(i: int) -> bool:
	return (i + 1) % BOSS_EVERY == 0


static func hp_mult(i: int) -> float:
	return pow(HP_GROWTH, float(i))


static func attack_mult(i: int) -> float:
	return pow(ATTACK_GROWTH, float(i))


## Extra HP factor of a unit on top of the growth (evens out the bosses).
static func boss_factor(u: UnitData, i: int) -> float:
	if not u.is_boss:
		return 1.0
	return BOSS_HP / maxf(1.0, float(u.max_hp)) * (TWIN_HP if is_twin_wave(i) else 1.0)


static func is_twin_wave(i: int) -> bool:
	return i + 1 >= TWIN_FROM and (i + 1) % BIG_BOSS_EVERY == 0


## Wave i (0-based). The last path of the layout is the flyers' route.
static func build(layout: MapLayout, roster: EnemyRoster, memories: Array[UnitData], seed: int, i: int) -> WaveData:
	var rng := RandomNumberGenerator.new()
	rng.seed = hash([seed, i])
	var act := 1
	for a in ELITES:
		if i + 1 >= ELITES[a]:
			act = a
	var spec := { "act": act, "step": 0.0, "roster": roster, "paths": layout.paths.size(), "flyer_path": layout.paths.size() - 1 }
	var w := WaveData.new()
	var kind := _kind(seed, i)
	var budget := minf(MAX_BUDGET, START_BUDGET + BUDGET_STEP * float(i))
	if is_boss_wave(i):
		budget *= 0.55
		for b in _bosses(roster, memories, seed, i):
			w.groups.append(WaveGen._group(b, 1, 1.0, 2.0 + 5.0 * w.groups.size(), WaveGen._main_path(spec, rng)))
		w.announce_key = "WAVE_BOSS_GENERIC"
	else:
		w.announce_key = WaveGen.ANNOUNCE.get(kind, "")
	var weights: Dictionary = WaveGen.ARCHETYPES[kind]
	for role in weights:
		for pick in WaveGen._units_for(roster, role, act, budget * float(weights[role])):
			WaveGen._add_groups(w, spec, rng, role, pick[0], pick[1])
	w.next_delay = NEXT_DELAY
	return w


# Each block of five: four archetypes in a drawn order, then the boss with a mixed escort.
static func _kind(seed: int, i: int) -> String:
	if is_boss_wave(i):
		return "final"
	if i == 0:
		return "swarm"
	var block := i / BOSS_EVERY
	var pool := ["swarm", "line", "air", "flank"] if block == 0 else ["line", "air", "flank", "siege"]
	return _shuffled(pool, hash([seed, "kinds", block]))[i % BOSS_EVERY]


# Myrkur's own bosses come first, weakest to strongest; later also what the rift remembers.
static func _bosses(roster: EnemyRoster, memories: Array[UnitData], seed: int, i: int) -> Array[UnitData]:
	var own: Array = roster.bosses.duplicate()
	own.sort_custom(func(a, b): return a.max_hp < b.max_hp)
	var n := i / BOSS_EVERY
	var out: Array[UnitData] = []
	if n < 3 or memories.is_empty():
		out.append(own[n % own.size()])
	else:
		var all := _shuffled(own + memories, hash([seed, "bosses"]))
		out.append(all[(n * 2) % all.size()])
		if is_twin_wave(i):
			out.append(all[(n * 2 + 1) % all.size()])
	return out


static func _shuffled(list: Array, seed: int) -> Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var out := list.duplicate()
	for i in range(out.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var t = out[i]
		out[i] = out[j]
		out[j] = t
	return out
