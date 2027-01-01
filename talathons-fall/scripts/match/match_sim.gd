# Headless match simulation: economy, waves, deploy/retreat, blocking, targeting,
# towers, barracks, abilities, leaks and win/loss. Visuals (scenes/match) only
# observe its signals and read its state, so every rule is testable without a scene.
class_name MatchSim
extends RefCounted

signal unit_spawned(u: SimUnit)
## reason: "died", "leaked", "retreated", "expired", "fled" (boss)
signal unit_removed(u: SimUnit, reason: String)
## attacker: SimUnit or SimBuilding; target: SimUnit or SimBuilding.
signal unit_attacked(attacker: Object, target: Object, amount: float, is_heal: bool)
signal building_added(b: SimBuilding)
signal building_removed(b: SimBuilding)
signal building_upgraded(b: SimBuilding)
signal hero_upgraded(u: SimUnit)
## A hero avoided a melee hit (DODGE).
signal hit_dodged(u: SimUnit)
signal wave_started(index: int)
signal ability_used(source: Object, ability: AbilityData, at: Vector2)
signal lives_changed(lives: int)
signal ended(victory: bool)
signal boss_spawned(u: SimUnit)
signal boss_phase_changed(u: SimUnit, index: int, phase: BossPhase)
signal boss_ability_used(u: SimUnit, ability: BossAbility)
## Story beat during the match (wave event or boss phase); the scene pauses and plays it.
signal story_event(dialog: DialogData)
signal potion_used(hero_id: String, amount: int)
signal guests_left(ids: Array)
## Guests that join mid-match (WaveData.guests_arrive) can be deployed from now on.
signal guests_arrived(ids: Array)
## A hero overloads: started = first wave of it, else a damage pulse on her allies.
signal hero_overload(u: SimUnit, started: bool)
## A unit trait fired (SPLIT, HEAL_AURA, RAISE_DEAD, BERSERK) - for visuals.
signal trait_triggered(u: SimUnit, t: UnitTrait)
## Endless: the boss of a wave fell, the player picks one of these (see choose_blessing).
signal blessing_offered(options: Array[BlessingData])
## A power (or both together) grants its lasting favour: Enums.BlessingPower, -1 = the old alliance.
signal favour_won(power: int)

enum Phase { PREP, RUNNING, ENDED }
enum DeployError { OK, UNKNOWN, FALLEN, ALREADY_DEPLOYED, COOLDOWN, LIMIT, COST, TILE_KIND, OCCUPIED, ENDED, NOT_ALLOWED, MAX_LEVEL }

const BLOCK_CONTACT := 0.5
## Spacing (path distance) at which enemies line up behind a held line.
const QUEUE_GAP := 0.5
## Burn damage is applied in steps of this many seconds.
const BURN_STEP := 0.5
## A burning enemy that dies sets its neighbours on fire.
const BURN_SPREAD_RADIUS := 1.2
const BURN_SPREAD_TIME := 2.0
## Fire spirits of fallen own units (WaveSet.spirit_melee / spirit_ranged).
const MAX_SPIRITS := 6
## Endless: reinforcements wait while this many enemies are on the field.
const ENDLESS_MAX_ALIVE := 100
## Picks of one power that win its favour; both favours = the old alliance.
const FAVOUR_PICKS := 3
const FAVOUR_BLAST_RADIUS := 1.3
## Blast damage as a share of the fallen enemy's max HP.
const FAVOUR_BLAST := 0.15
const ALLIANCE_DAMAGE := 0.2
const BLESSED_BURN_TIME := 3.0
const BLESSED_SHIELD_INTERVAL := 12.0
const TROOP_OFFSETS := [Vector2(0.0, 0.0), Vector2(0.22, -0.22), Vector2(-0.22, 0.22), Vector2(0.22, 0.22)]

var ws: WaveSet
var layout: MapLayout
var rules: TargetRuleSet

var phase: int = Phase.PREP
var time := 0.0
var resource := 0.0
var lives := 3
var prep_left := 0.0
## Index of the last started wave (-1 = none yet).
var wave_index := -1
var next_wave_timer := 0.0
var kills := 0
var leaks := 0
var auto_tower_abilities := false
## Difficulty scaling of every spawned enemy (set by the caller, see EconomyConfig).
var enemy_hp_mult := 1.0
var enemy_attack_mult := 1.0
## Healing potions brought into this match and how many were drunk.
var potions := 0
var potions_used := 0
var potion_heal_ratio := 0.5
## SURVIVE maps: seconds left once the first wave started.
var survive_left := 0.0
var bosses_killed := 0
var spirits_risen := 0
## Enemy unit id -> kills this match (bestiary knowledge).
var killed_types: Dictionary = {}

var units: Array[SimUnit] = []
var buildings: Array[SimBuilding] = []
## hero_id -> { data, stats, hp, max_hp, unit, cooldown_left, abilities, ability_cd }
var heroes: Dictionary = {}
## Building ids the player brought (empty = everything of the faction allowed).
var allowed_buildings: Array[String] = []
## barracks_id -> stat multiplier from troop upgrades.
var troop_mults: Dictionary = {}

var _spawn_queue: Array = []   # [{ "t": float, "unit": UnitData, "path": int }]
var _uid := 0
# Living units per side, rebuilt after somebody came or went. Always a new array: whoever is
# walking through the old one is not disturbed.
var _enemies: Array[SimUnit] = []
var _defenders: Array[SimUnit] = []
var _lists_stale := true

# --- Endless map (the rift) ---
## Blessing id -> level.
var blessings: Dictionary = {}
## Picks per Enums.BlessingPower.
var blessing_picks: Array[int] = [0, 0]
var favours: Array[bool] = [false, false]
var alliance := false
## Options waiting for a choice (empty = none).
var blessing_options: Array[BlessingData] = []
var _blessing_pool: Array[BlessingData] = []
var _blessing_rng := RandomNumberGenerator.new()
## Enums.BlessingEffect -> value; empty in every campaign match.
var _mods: Dictionary = {}
var _ability_count := 0
## Offers that came while another one was still open.
var _offers_due := 0
## Wave of the enemy that broke through last: it never counts as cleared.
var _lost_wave := -1
var _dodge_rng := RandomNumberGenerator.new()
## Heroes whose bonus reaches others, collected once per step.
var _chieftains: Array[SimUnit] = []
var _chillers: Array[SimUnit] = []
var _shield_timer := 0.0
var _endless_waves: Array[WaveData] = []
var _endless_seed := 0
var _endless_roster: EnemyRoster
var _endless_memories: Array[UnitData] = []


# hero_entries: [{ "id", "data": HeroData, "stats": Dictionary, "hp": int, "abilities": Array }]
func setup(p_ws: WaveSet, hero_entries: Array, p_rules: TargetRuleSet = null) -> void:
	ws = p_ws
	layout = ws.layout
	rules = p_rules if p_rules != null else TargetRuleSet.make_default()
	resource = float(ws.start_resource)
	_dodge_rng.seed = hash([ws.id, "dodge"])
	lives = ws.lives
	prep_left = ws.prep_time
	survive_left = ws.survive_seconds
	for e in hero_entries:
		var stats: Dictionary = e["stats"]
		var abilities: Array = e.get("abilities", [])
		var cds: Array[float] = []
		for a in abilities:
			cds.append(0.0 if a.charge_kills > 0 else a.cooldown * 0.5)
		heroes[e["id"]] = {
			"data": e["data"], "stats": stats, "max_hp": int(stats["max_hp"]),
			"hp": clampi(int(e.get("hp", stats["max_hp"])), 0, int(stats["max_hp"])),
			"unit": null, "cooldown_left": 0.0, "abilities": abilities, "ability_cd": cds,
			"guest": bool(e.get("guest", false)), "gone": false, "away": false, "stacks": 0, "charge": 0,
		}
	for w in ws.waves:
		for id in w.guests_arrive:
			if heroes.has(id) and heroes[id]["guest"]:
				heroes[id]["away"] = true


## Endless maps: call right after setup().
func setup_endless(roster: EnemyRoster, pool: Array, seed: int) -> void:
	_endless_roster = roster
	_endless_memories = ws.endless_bosses
	_blessing_pool.assign(pool)
	_endless_seed = seed
	_blessing_rng.seed = hash([seed, "blessings"])


# ---------------------------------------------------------------------------
# Main loop
# ---------------------------------------------------------------------------
func step(dt: float) -> void:
	if phase == Phase.ENDED or dt <= 0.0:
		return
	time += dt
	for u in units:
		u.prev_pos = u.pos
	resource = minf(float(ws.resource_cap), resource + ws.resource_regen * (1.0 + mod(Enums.BlessingEffect.REGEN)) * dt)
	if phase == Phase.RUNNING:
		survive_left = maxf(0.0, survive_left - dt)
	_tick_waves(dt)
	_tick_spawns()
	_tick_heroes(dt)
	_tick_blessings(dt)
	_tick_buildings(dt)
	_tick_units(dt)
	_cleanup()
	_check_end()


func resource_int() -> int:
	return int(floor(resource))


## Read only (shared).
func alive_enemies() -> Array[SimUnit]:
	if _lists_stale:
		_rebuild_lists()
	return _enemies


## Read only (shared).
func alive_defenders() -> Array[SimUnit]:
	if _lists_stale:
		_rebuild_lists()
	return _defenders


func _rebuild_lists() -> void:
	_enemies = [] as Array[SimUnit]
	_defenders = [] as Array[SimUnit]
	for u in units:
		if not u.alive:
			continue
		if u.side == Enums.Side.ENEMY:
			_enemies.append(u)
		else:
			_defenders.append(u)
	_lists_stale = false


## Endless maps always have one more.
func total_waves() -> int:
	return wave_index + 2 if ws.endless else ws.waves.size()


func wave(i: int) -> WaveData:
	if not ws.endless:
		return ws.waves[i]
	while _endless_waves.size() <= i:
		_endless_waves.append(EndlessGen.build(layout, _endless_roster, _endless_memories, _endless_seed, _endless_waves.size()))
	return _endless_waves[i]


## Waves in a row of which nobody is left. Calling waves early does not count them as done.
func waves_cleared() -> int:
	var n := wave_index + 1
	for s in _spawn_queue:
		n = mini(n, s["wave"])
	for u in units:
		if u.alive and u.side == Enums.Side.ENEMY:
			n = mini(n, u.wave)
	return mini(n, _lost_wave) if _lost_wave >= 0 else n


# ---------------------------------------------------------------------------
# Waves
# ---------------------------------------------------------------------------
func call_next_wave() -> bool:
	if phase == Phase.ENDED:
		return false
	if phase == Phase.PREP:
		_start_wave(0)
		return true
	if wave_index + 1 < total_waves():
		_start_wave(wave_index + 1)
		return true
	return false


func _tick_waves(dt: float) -> void:
	if phase == Phase.PREP:
		prep_left -= dt
		if prep_left <= 0.0:
			_start_wave(0)
		return
	if wave_index + 1 < total_waves():
		next_wave_timer -= dt
		if next_wave_timer <= 0.0:
			_start_wave(wave_index + 1)


func _start_wave(i: int) -> void:
	phase = Phase.RUNNING
	prep_left = 0.0
	wave_index = i
	if i >= total_waves():
		return
	var w := wave(i)
	for g in w.groups:
		if g.unit == null:
			continue
		for k in g.count:
			_spawn_queue.append({ "t": time + g.delay + g.interval * k, "unit": g.unit, "path": g.path_index, "wave": i })
	_spawn_queue.sort_custom(func(a, b): return a["t"] < b["t"])
	next_wave_timer = w.duration() + w.next_delay
	_grow_heroes()
	wave_started.emit(i)
	if w.guests_leave:
		dismiss_guests()
	_welcome_guests(w.guests_arrive)
	if w.event_dialog != null:
		story_event.emit(w.event_dialog)


# Guest heroes leave for good (their card stays greyed out).
func dismiss_guests() -> void:
	var ids := []
	for id in heroes:
		var slot: Dictionary = heroes[id]
		if not slot["guest"] or slot["gone"]:
			continue
		slot["gone"] = true
		if slot["unit"] != null:
			_remove(slot["unit"], "retreated")
		ids.append(id)
	if not ids.is_empty():
		guests_left.emit(ids)


# Guests that were fighting elsewhere arrive. They bring their deploy cost along, so the
# rescue never fails for lack of resource.
func _welcome_guests(who: Array[String]) -> void:
	var ids := []
	for id in who:
		if heroes.has(id) and heroes[id]["away"]:
			heroes[id]["away"] = false
			resource = minf(float(ws.resource_cap), resource + (heroes[id]["data"] as HeroData).deploy_cost)
			ids.append(id)
	if not ids.is_empty():
		guests_arrived.emit(ids)


func _tick_spawns() -> void:
	while not _spawn_queue.is_empty() and _spawn_queue[0]["t"] <= time:
		if ws.endless and alive_enemies().size() >= ENDLESS_MAX_ALIVE:
			return
		var s: Dictionary = _spawn_queue.pop_front()
		spawn_enemy(s["unit"], s["path"], s["wave"])


# from_wave -1 = the wave in progress (minions, split and raised enemies).
func spawn_enemy(data: UnitData, path_index := 0, from_wave := -1) -> SimUnit:
	if layout.paths.is_empty():
		return null
	var u := _make_unit(data, SimUnit.Kind.ENEMY, Enums.Side.ENEMY, 1.0)
	u.max_hp *= enemy_hp_mult * ws.enemy_strength
	u.hp = u.max_hp
	u.attack *= enemy_attack_mult * ws.enemy_strength
	u.wave = from_wave if from_wave >= 0 else maxi(0, wave_index)
	if ws.endless:
		u.max_hp *= EndlessGen.hp_mult(u.wave) * EndlessGen.boss_factor(data, u.wave)
		u.hp = u.max_hp
		u.attack *= EndlessGen.attack_mult(u.wave)
	u.path = layout.paths[clampi(path_index, 0, layout.paths.size() - 1)]
	u.progress = 0.0
	u.pos = Vector2(u.path.cells[0]) if not u.path.cells.is_empty() else Vector2.ZERO
	u.move_speed = data.move_speed
	u.leak_damage = data.leak_damage
	u.bounty = data.bounty
	_add_unit(u)
	if u.is_boss():
		boss_spawned.emit(u)
		if not data.boss_phases.is_empty():
			_enter_boss_phase(u, 0)
	return u


# ---------------------------------------------------------------------------
# Heroes: deploy / retreat / abilities
# ---------------------------------------------------------------------------
func hero_limit() -> int:
	return ws.hero_limit()


func deployed_hero_count() -> int:
	var n := 0
	for id in heroes:
		if heroes[id]["unit"] != null:
			n += 1
	return n


func hero_cost(id: String) -> int:
	return int(ceil((heroes[id]["data"] as HeroData).deploy_cost * (1.0 - mod(Enums.BlessingEffect.DEPLOY)))) if heroes.has(id) else 0


func can_deploy_hero(id: String, c: Vector2i) -> int:
	if phase == Phase.ENDED:
		return DeployError.ENDED
	if not heroes.has(id):
		return DeployError.UNKNOWN
	var slot: Dictionary = heroes[id]
	var h: HeroData = slot["data"]
	if slot["hp"] <= 0 or slot["gone"] or slot["away"]:
		return DeployError.FALLEN
	if slot["unit"] != null:
		return DeployError.ALREADY_DEPLOYED
	if slot["cooldown_left"] > 0.0:
		return DeployError.COOLDOWN
	if deployed_hero_count() >= hero_limit():
		return DeployError.LIMIT
	var kind := layout.kind_at(c)
	var need := Enums.TileKind.DEPLOY_PATH if h.placement == Enums.Placement.PATH else Enums.TileKind.DEPLOY_EDGE
	if kind != need:
		return DeployError.TILE_KIND
	if hero_at(c) != null:
		return DeployError.OCCUPIED
	if resource_int() < hero_cost(id):
		return DeployError.COST
	return DeployError.OK


func deploy_hero(id: String, c: Vector2i) -> SimUnit:
	if can_deploy_hero(id, c) != DeployError.OK:
		return null
	var slot: Dictionary = heroes[id]
	var h: HeroData = slot["data"]
	var st: Dictionary = slot["stats"]
	resource -= hero_cost(id)
	var u := SimUnit.new()
	u.kind = SimUnit.Kind.HERO
	u.side = Enums.Side.PLAYER
	u.data = h
	u.hero_id = id
	u.max_hp = float(st["max_hp"])
	u.hp = float(slot["hp"])
	u.attack = float(st["attack"])
	u.defense = float(st["defense"])
	u.attack_interval = float(st["attack_interval"])
	u.range_pattern = h.range_pattern
	u.is_ranged = h.placement == Enums.Placement.EDGE
	u.heals = h.heals
	u.priority = h.target_priority
	u.block_capacity = int(st["block"]) if h.placement == Enums.Placement.PATH else 0
	u.holds_line = h.holds_line and u.block_capacity > 0
	u.cell = c
	u.pos = Vector2(c)
	u.blood_rage = h.blood_rage
	u.power_mult = _dive_mult(slot)   # DIVE stacks outlast a retreat
	slot["unit"] = u
	_add_unit(u)
	return u


func hero_at(c: Vector2i) -> SimUnit:
	for id in heroes:
		var u: SimUnit = heroes[id]["unit"]
		if u != null and u.cell == c:
			return u
	return null


# --- Stages: bought for a hero on the field, like tower levels ---
func hero_stage_cost(u: SimUnit) -> int:
	if u == null or u.stage > Progression.STAGE_COST.size():
		return 0
	return int(round(hero_cost(u.hero_id) * Progression.STAGE_COST[u.stage - 1]))


func can_upgrade_hero(u: SimUnit) -> int:
	if phase == Phase.ENDED:
		return DeployError.ENDED
	if u == null or not u.alive or u.kind != SimUnit.Kind.HERO:
		return DeployError.UNKNOWN
	if u.stage > Progression.STAGE_COST.size():
		return DeployError.MAX_LEVEL
	if resource_int() < hero_stage_cost(u):
		return DeployError.COST
	return DeployError.OK


# Buys the next stage: HP and attack grow (HP ratio kept), stage 3 adds the hero's bonus.
func upgrade_hero(u: SimUnit) -> bool:
	if can_upgrade_hero(u) != DeployError.OK:
		return false
	var cost := hero_stage_cost(u)
	resource -= cost
	u.stage_paid += cost
	var f := Progression.STAGE_STATS[u.stage] / Progression.STAGE_STATS[u.stage - 1]
	u.stage += 1
	u.max_hp *= f
	u.hp *= f
	u.attack *= f
	if u.stage > Progression.STAGE_COST.size():
		u.passive = (u.data as HeroData).passive
		u.block_capacity += int(u.boon(Enums.PassiveKind.BLOCK))
	hero_upgraded.emit(u)
	return true


# What a retreat returns: the refund share of everything paid for this hero.
func retreat_refund(u: SimUnit) -> int:
	return int(floor((hero_cost(u.hero_id) + u.stage_paid) * ws.retreat_refund_ratio))


# HP without the stages: the HP ratio leaves the field, not the bought HP.
func _base_hp(u: SimUnit) -> int:
	if u.stage <= 1:
		return int(ceil(u.hp))
	return clampi(int(ceil(u.hp_ratio() * float(heroes[u.hero_id]["max_hp"]) - 0.001)), 1, int(heroes[u.hero_id]["max_hp"]))


# Pull a hero back: keeps HP, refunds part of the cost, starts the redeploy cooldown.
func retreat(u: SimUnit) -> int:
	if u == null or not u.alive or u.kind != SimUnit.Kind.HERO or phase == Phase.ENDED:
		return 0
	var slot: Dictionary = heroes[u.hero_id]
	var h: HeroData = slot["data"]
	var refund := retreat_refund(u)
	resource = minf(float(ws.resource_cap), resource + refund)
	slot["hp"] = _base_hp(u)
	slot["cooldown_left"] = h.redeploy_cooldown
	_remove(u, "retreated")
	return refund


func hero_ability_ready(id: String, index := 0) -> bool:
	if not heroes.has(id):
		return false
	var slot: Dictionary = heroes[id]
	if slot["unit"] == null or index >= slot["abilities"].size() or slot["ability_cd"][index] > 0.0:
		return false
	var ab: AbilityData = slot["abilities"][index]
	if ab.charge_kills > 0 and int(slot["charge"]) < ab.charge_kills:
		return false
	return ab.kind != Enums.AbilityKind.DIVE or int(slot["stacks"]) < ab.max_stacks


func trigger_hero_ability(id: String, index := 0) -> bool:
	if phase == Phase.ENDED or not hero_ability_ready(id, index):
		return false
	var slot: Dictionary = heroes[id]
	var u: SimUnit = slot["unit"]
	var ab: AbilityData = slot["abilities"][index]
	var target := Targeting.defender_target(u, alive_enemies(), rules)
	if ab.kind == Enums.AbilityKind.STRIKE and ab.radius <= 0.0 and target == null:
		return false   # a single-target strike waits for a target
	slot["ability_cd"][index] = 0.0 if ab.charge_kills > 0 else ab.cooldown
	if ab.charge_kills > 0:
		slot["charge"] = 0
	else:
		_favour_recharge(slot, index)
	_apply_ability(u, ab, u.pos, u.effective_attack(), target)
	return true


# Every kill feeds the heroes on the field whose ability charges by kills (Illya's dragon).
# A running form does not feed itself.
func _charge_by_kill() -> void:
	for id in heroes:
		var slot: Dictionary = heroes[id]
		var u: SimUnit = slot["unit"]
		if u == null or u.form != null:
			continue
		for ab in slot["abilities"]:
			if ab.charge_kills > 0:
				slot["charge"] = mini(ab.charge_kills, int(slot["charge"]) + 1)


# Heroes that grow while they stay on the field (Liliana).
func _grow_heroes() -> void:
	for id in heroes:
		var u: SimUnit = heroes[id]["unit"]
		if u == null:
			continue
		var h: HeroData = u.data
		if h.wave_growth <= 0.0:
			continue
		var before := u.overloaded()
		u.waves_on_field += 1
		u.power_mult = 1.0 + minf(h.wave_growth_max, h.wave_growth * u.waves_on_field)
		if u.overloaded() and not before:
			u.overload_cd = h.overload_interval
			hero_overload.emit(u, true)


# Overloaded magic also hits the own side. Troops may die, heroes keep 1 HP.
func _tick_overload(u: SimUnit, dt: float) -> void:
	u.overload_cd -= dt
	if u.overload_cd > 0.0:
		return
	var h: HeroData = u.data
	u.overload_cd = h.overload_interval
	hero_overload.emit(u, false)
	for a in alive_defenders():
		if a == u or a.pos.distance_to(u.pos) > h.overload_radius:
			continue
		var amount := Targeting.damage(u.effective_attack() * h.overload_power, a.defense)
		if a.kind == SimUnit.Kind.HERO:
			amount = minf(amount, a.hp - 1.0)
		if amount <= 0.0:
			continue
		a.hp -= amount
		unit_attacked.emit(null, a, amount, false)
		if a.hp <= 0.0:
			_kill(a)


func _dive_mult(slot: Dictionary) -> float:
	for ab in slot["abilities"]:
		if ab.kind == Enums.AbilityKind.DIVE:
			return 1.0 + ab.power * float(slot["stacks"])
	return 1.0


func _tick_heroes(dt: float) -> void:
	for id in heroes:
		var slot: Dictionary = heroes[id]
		slot["cooldown_left"] = maxf(0.0, slot["cooldown_left"] - dt * (1.0 + 2.0 * mod(Enums.BlessingEffect.DEPLOY)))
		var cds: Array = slot["ability_cd"]
		for i in cds.size():
			cds[i] = maxf(0.0, cds[i] - dt * (1.0 + mod(Enums.BlessingEffect.COOLDOWN)))
		var u: SimUnit = slot["unit"]
		if u != null and u.overloaded() and phase == Phase.RUNNING:
			_tick_overload(u, dt)


# ---------------------------------------------------------------------------
# Buildings: towers + barracks
# ---------------------------------------------------------------------------
func building_cost(data: Resource) -> int:
	return int(data.cost)


func can_build(data: Resource, c: Vector2i) -> int:
	if phase == Phase.ENDED:
		return DeployError.ENDED
	if data == null:
		return DeployError.UNKNOWN
	if not allowed_buildings.is_empty() and data.id not in allowed_buildings:
		return DeployError.NOT_ALLOWED
	if layout.kind_at(c) != Enums.TileKind.BUILD_SLOT:
		return DeployError.TILE_KIND
	if building_at(c) != null:
		return DeployError.OCCUPIED
	if resource_int() < building_cost(data):
		return DeployError.COST
	return DeployError.OK


func build(data: Resource, c: Vector2i) -> SimBuilding:
	if can_build(data, c) != DeployError.OK:
		return null
	resource -= building_cost(data)
	var b := SimBuilding.new()
	_uid += 1
	b.uid = _uid
	b.data = data
	b.is_tower = data is TowerData
	b.cell = c
	b.max_hp = float(data.max_hp)
	b.hp = b.max_hp
	buildings.append(b)
	building_added.emit(b)
	if not b.is_tower:
		b.rally = layout.nearest_path_cell(c)
		b.troop_mult = float(troop_mults.get(data.id, 1.0))
		for i in (data as BarracksData).squad_size:
			_spawn_troop(b, i)
	return b


func building_at(c: Vector2i) -> SimBuilding:
	for b in buildings:
		if b.alive and b.cell == c:
			return b
	return null


func upgrade_cost(b: SimBuilding) -> int:
	var up := b.next_upgrade() if b != null else null
	return int(up.cost) if up != null else 0


func can_upgrade(b: SimBuilding) -> int:
	if phase == Phase.ENDED:
		return DeployError.ENDED
	if b == null or not b.alive:
		return DeployError.UNKNOWN
	if b.next_upgrade() == null:
		return DeployError.MAX_LEVEL
	if resource_int() < upgrade_cost(b):
		return DeployError.COST
	return DeployError.OK


# Buys the next level. Barracks troops scale up at once (HP ratio kept).
func upgrade(b: SimBuilding) -> bool:
	if can_upgrade(b) != DeployError.OK:
		return false
	resource -= upgrade_cost(b)
	var old_mult := b.level_troop_mult()
	b.level += 1
	if not b.is_tower:
		var f := b.level_troop_mult() / old_mult
		for u in b.squad:
			u.max_hp *= f
			u.hp *= f
			u.attack *= f
	building_upgraded.emit(b)
	return true


# What tearing the building down returns: the retreat share of everything paid for it.
func demolish_refund(b: SimBuilding) -> int:
	var paid := building_cost(b.data)
	for i in b.level - 1:
		paid += int(b.data.upgrades[i].cost)
	return int(floor(paid * ws.retreat_refund_ratio))


# Tear an own building down: frees the slot at once, its troops leave with it (otherwise
# building and tearing down again would pile up squads).
func demolish(b: SimBuilding) -> int:
	if b == null or not b.alive or phase == Phase.ENDED:
		return 0
	var refund := demolish_refund(b)
	resource = minf(float(ws.resource_cap), resource + refund)
	_destroy_building(b)
	for u in b.squad.duplicate():
		_remove(u, "retreated")
	return refund


func trigger_tower_ability(b: SimBuilding) -> bool:
	if phase == Phase.ENDED or b == null or not b.alive or not b.ability_ready():
		return false
	var t: TowerData = b.data
	var target := Targeting.tower_target(b.pos(), t.attack_range, t.can_hit_flyers, t.target_priority, alive_enemies())
	b.charge = 0.0
	var center := target.pos if target != null else b.pos()
	_apply_ability(b, t.ability, center, b.attack(), target)
	return true


func _spawn_troop(b: SimBuilding, slot_index: int) -> SimUnit:
	var bd: BarracksData = b.data
	if bd.unit == null:
		return null
	var u := _make_unit(bd.unit, SimUnit.Kind.TROOP, Enums.Side.PLAYER, b.troop_mult * b.level_troop_mult())
	u.home = b
	u.cell = b.rally
	u.pos = Vector2(b.rally) + TROOP_OFFSETS[slot_index % TROOP_OFFSETS.size()]
	b.squad.append(u)
	_add_unit(u)
	return u


func _tick_buildings(dt: float) -> void:
	var enemies := alive_enemies()
	for b in buildings:
		if not b.alive:
			continue
		if b.is_tower:
			var t: TowerData = b.data
			if t.ability != null and t.ability.cooldown > 0.0:
				b.charge = minf(1.0, b.charge + dt * (1.0 + mod(Enums.BlessingEffect.COOLDOWN)) / t.ability.cooldown)
				if auto_tower_abilities and b.charge >= 1.0 and not enemies.is_empty():
					trigger_tower_ability(b)
			b.cooldown -= dt
			if b.cooldown > 0.0:
				continue
			var target := Targeting.tower_target(b.pos(), t.attack_range, t.can_hit_flyers, t.target_priority, enemies)
			if target == null:
				continue
			b.cooldown = b.attack_interval() / (1.0 + 0.5 * mod(Enums.BlessingEffect.TOWERS))
			_hit(b, target, b.attack())
			if t.splash_radius > 0.0:
				for e in enemies:
					if e != target and e.alive and not e.stealthed() and e.pos.distance_to(target.pos) <= t.splash_radius:
						_hit(b, e, b.attack() * 0.5)
		else:
			var bd: BarracksData = b.data
			for i in range(b.respawn.size() - 1, -1, -1):
				b.respawn[i] -= dt
				if b.respawn[i] <= 0.0:
					b.respawn.remove_at(i)
					_spawn_troop(b, b.squad.size())
			# keep respawn bookkeeping bounded to the squad size
			while b.squad.size() + b.respawn.size() > bd.squad_size and not b.respawn.is_empty():
				b.respawn.pop_back()


# ---------------------------------------------------------------------------
# Units: blocking, movement, attacks
# ---------------------------------------------------------------------------
func _tick_units(dt: float) -> void:
	for u in units:
		if not u.alive:
			continue
		u.stun_left = maxf(0.0, u.stun_left - dt)
		if u.buff_left > 0.0:
			u.buff_left -= dt
			if u.buff_left <= 0.0:
				u.buff_mult = 1.0
		if u.form != null:
			u.form_left -= dt
			if u.form_left <= 0.0:
				u.form = null
		if u.speed_left > 0.0:
			u.speed_left -= dt
			if u.speed_left <= 0.0:
				u.speed_mult = 1.0
		if u.shield_left > 0.0:
			u.shield_left -= dt
			if u.shield_left <= 0.0:
				u.shield_hp = 0.0
		u.block_immune_left = maxf(0.0, u.block_immune_left - dt)
		if u.lifetime > 0.0:
			u.lifetime -= dt
			if u.lifetime <= 0.0:
				_remove(u, "expired")
		u.cooldown = maxf(0.0, u.cooldown - dt)
		if u.zeal_left > 0.0:
			u.zeal_left -= dt
			if u.zeal_left <= 0.0:
				u.zeal_bonus = 0.0
		if u.warm_left > 0.0:
			u.hp = minf(u.max_hp, u.hp + u.warm_rate * minf(dt, u.warm_left))
			u.warm_left -= dt

	_tick_passives()
	_tick_traits(dt)

	# Bosses after the loop: their skills may spawn units.
	for b in alive_bosses():
		if b.boss_phase >= 0:
			_tick_boss(b, dt)

	_assign_blocks()

	var defenders := alive_defenders()
	var live_buildings: Array[SimBuilding] = []
	for b in buildings:
		if b.alive:
			live_buildings.append(b)
	var enemies := alive_enemies()

	for e in enemies:
		if not e.alive or e.stun_left > 0.0:
			continue
		var rule := rules.rule_for(e.target_class)
		var target := Targeting.enemy_target(e, rules, defenders, live_buildings)
		var stop := e.blocked_by != null or e.queued_at != null
		if not stop and target != null and rule != null and rule.stops_to_attack \
				and (rule.stand_time <= 0.0 or e.standing < rule.stand_time):
			e.standing += dt
			stop = true
		if not stop:
			_move(e, dt)
			if not e.alive:
				continue
		if target != null and e.cooldown <= 0.0:
			e.cooldown = e.attack_interval
			_hit(e, target, e.effective_attack())

	for u in defenders:
		if not u.alive or u.stun_left > 0.0 or u.cooldown > 0.0:
			continue
		if u.heals:
			var ally := Targeting.heal_target(u, alive_defenders())
			if ally != null:
				u.cooldown = u.attack_interval
				_heal(u, ally, u.effective_attack())
			continue
		var t := Targeting.defender_target(u, alive_enemies(), rules)
		if t != null:
			u.cooldown = u.attack_interval
			var form := u.form
			var mult := 1.0
			if u.passive != null:
				u.blows += 1
				mult = _blow_mult(u)
				if u.passive.kind == Enums.PassiveKind.LAST_OATH and u.hp_ratio() < u.passive.limit:
					u.cooldown /= 1.0 + u.passive.value
			var dealt := _hit(u, t, u.effective_attack(), mult)
			if u.passive != null and u.passive.kind == Enums.PassiveKind.STAGGER and t.alive and u.blows % int(u.passive.value) == 0:
				t.stun_left = maxf(t.stun_left, u.passive.duration)
			var splash: float = u.data.splash_radius if u.kind == SimUnit.Kind.HERO else 0.0
			splash *= 1.0 + u.boon(Enums.PassiveKind.WIDE_BLAST)
			if form != null:
				splash = maxf(splash, form.radius)
			if splash > 0.0:
				for e in alive_enemies():
					if e != t and not e.stealthed() and e.pos.distance_to(t.pos) <= splash:
						dealt += _hit(u, e, u.effective_attack() * 0.5)
			if form != null and form.lifesteal > 0.0 and u.alive:
				_heal(u, u, dealt * form.lifesteal)


# Bonuses that reach others: who leads and who chills right now.
func _tick_passives() -> void:
	var led := not _chieftains.is_empty()
	_chieftains.clear()
	_chillers.clear()
	for id in heroes:
		var u: SimUnit = heroes[id]["unit"]
		if u == null or u.passive == null:
			continue
		if u.passive.kind == Enums.PassiveKind.CHIEFTAIN:
			_chieftains.append(u)
		elif u.passive.kind == Enums.PassiveKind.CHILL:
			_chillers.append(u)
	if not led and _chieftains.is_empty():
		return
	for a in alive_defenders():
		a.lead_bonus = 0.0
		for c in _chieftains:
			if a != c and a.pos.distance_to(c.pos) <= c.passive.radius:
				a.lead_bonus = maxf(a.lead_bonus, c.passive.value)


func _chill_mult(e: SimUnit) -> float:
	for c in _chillers:
		if c.alive and e.pos.distance_to(c.pos) <= c.passive.radius:
			return 1.0 - c.passive.value
	return 1.0


# Blocking + queueing. A blocker with free capacity stops enemies in contact.
# A full line-holder (hero) lets nobody past: enemies in contact, and enemies
# closing up behind them on the same path, wait in a queue until it dies,
# retreats or frees capacity. Other blockers let the surplus walk past.
func _assign_blocks() -> void:
	var blockers: Array[SimUnit] = []
	for u in units:
		if u.alive and u.can_block():
			blockers.append(u)
	var enemies: Array[SimUnit] = []
	for e in units:
		if not e.alive or e.side != Enums.Side.ENEMY:
			continue
		if e.queued_at != null and (not e.queued_at.alive or e.queued_at.can_take(e)):
			e.queued_at = null
		if e.blocked_by == null:
			enemies.append(e)
	if blockers.is_empty():
		return
	var line := {}   # see _line_ahead
	for f in alive_enemies():
		if f.blocked_by != null or f.queued_at != null:
			_join_line(line, f)
	# front-most first: it takes a freed slot, and queues chain backwards in one pass
	enemies.sort_custom(func(a: SimUnit, b: SimUnit): return a.progress > b.progress)
	for e in enemies:
		var rule := rules.rule_for(e.target_class)
		if (rule != null and not rule.can_be_blocked) or e.block_immune_left > 0.0:
			continue
		var holder: SimUnit = null
		for b in blockers:
			if b.pos.distance_to(e.pos) > BLOCK_CONTACT:
				continue
			if b.can_take(e):
				e.queued_at = null
				e.blocked_by = b
				b.blocking.append(e)
				_join_line(line, e)
				break
			if b.holds_line and holder == null:
				holder = b
		if e.blocked_by != null or e.queued_at != null:
			continue
		if holder == null:
			holder = _line_ahead(line, e)
		e.queued_at = holder
		if holder != null:
			_join_line(line, e)


# Held and waiting enemies by path and stretch of QUEUE_GAP, so that nobody has to search all units.
func _join_line(line: Dictionary, f: SimUnit) -> void:
	var stretches: Dictionary = line.get_or_add(f.path, {})
	stretches.get_or_add(int(floor(f.progress / QUEUE_GAP)), []).append(f)


# The line-holder whose queue `e` runs into: a held or waiting enemy just ahead on the same path.
# Of several the one that came first counts.
func _line_ahead(line: Dictionary, e: SimUnit) -> SimUnit:
	if e.path == null or not line.has(e.path):
		return null
	var stretches: Dictionary = line[e.path]
	var at := int(floor(e.progress / QUEUE_GAP))
	var first: SimUnit = null
	var found: SimUnit = null
	for i in [at, at + 1]:
		for f: SimUnit in stretches.get(i, []):
			var gap := f.progress - e.progress
			if f == e or gap < 0.0 or gap >= QUEUE_GAP or (first != null and f.uid > first.uid):
				continue
			var holder: SimUnit = f.queued_at if f.queued_at != null else f.blocked_by
			if holder != null and holder.holds_line and not holder.can_take(e):
				first = f
				found = holder
	return found


func _move(e: SimUnit, dt: float) -> void:
	if e.path == null or e.path.cells.size() < 2:
		return
	e.progress += e.move_speed * e.speed_mult * (1.0 if _chillers.is_empty() else _chill_mult(e)) * dt
	if e.progress >= e.path.length():
		leaks += 1
		# A boss breaking through ends the match at once.
		lives = 0 if e.is_boss() else maxi(0, lives - e.leak_damage)
		if lives <= 0:
			_lost_wave = e.wave if _lost_wave < 0 else mini(_lost_wave, e.wave)
		lives_changed.emit(lives)
		_remove(e, "leaked")
		return
	e.pos = path_point(e.path, e.progress)


static func path_point(p: MapPath, d: float) -> Vector2:
	var i := clampi(int(floor(d)), 0, p.cells.size() - 2)
	var t := clampf(d - float(i), 0.0, 1.0)
	return Vector2(p.cells[i]).lerp(Vector2(p.cells[i + 1]), t)


# Returns the damage dealt.
# WEAK_SPOT: every n-th normal attack of the hero counts double.
func _blow_mult(u: SimUnit) -> float:
	return 2.0 if u.passive.kind == Enums.PassiveKind.WEAK_SPOT and u.blows % int(u.passive.value) == 0 else 1.0


# Stage-3 damage bonus of a hero against this enemy.
func _passive_mult(p: HeroPassive, target: SimUnit) -> float:
	var on := false
	match p.kind:
		Enums.PassiveKind.EXECUTE:
			on = target.hp_ratio() < p.limit
		Enums.PassiveKind.BIG_GAME:
			on = target.is_boss() or (target.data as UnitData).threat >= p.limit
		Enums.PassiveKind.WHITE_HEAT:
			on = target.burn_left > 0.0
	return 1.0 + p.value if on else 1.0


# mult: extra factor on the damage that gets through (WEAK_SPOT).
func _hit(attacker: Object, target: Object, atk: float, mult := 1.0) -> float:
	if target == null or not target.alive:
		return 0.0
	if target is SimUnit and target.passive != null and attacker is SimUnit and not attacker.is_ranged \
			and _dodge_rng.randf() < target.boon(Enums.PassiveKind.DODGE):
		attacker.revealed = true
		hit_dodged.emit(target)
		return 0.0
	var blessed := not _mods.is_empty() and _is_own(attacker)
	if blessed:
		atk = _blessed_attack(attacker, atk)
	var amount := Targeting.damage(atk, float(target.defense) if target is SimUnit else 0.0) * mult
	if target is SimUnit:
		if attacker is SimUnit and attacker.passive != null:
			amount *= _passive_mult(attacker.passive, target)
		if target.passive != null and target.passive.kind == Enums.PassiveKind.TOUGH and target.hp_ratio() < target.passive.limit:
			amount *= 1.0 - target.passive.value
		target.revealed = true
		var armor: UnitTrait = target.get_trait(Enums.TraitKind.ARMORED)
		if armor != null and attacker is SimBuilding:
			amount *= clampf(1.0 - armor.value, 0.0, 1.0)
	if attacker is SimUnit:
		attacker.revealed = true   # striking breaks stealth
		var burn: UnitTrait = attacker.get_trait(Enums.TraitKind.BURN)
		if burn != null:
			_ignite(target, burn.value, burn.duration)
		elif attacker.kind == SimUnit.Kind.HERO:
			_ignite(target, atk * (attacker.data as HeroData).burn_power, (attacker.data as HeroData).burn_time)
			if attacker.passive != null and attacker.passive.kind == Enums.PassiveKind.BURN:
				_ignite(target, atk * attacker.passive.value, attacker.passive.duration)
	elif attacker is SimBuilding and attacker.is_tower:
		_ignite(target, atk * (attacker.data as TowerData).burn_power, (attacker.data as TowerData).burn_time)
	if blessed:
		_ignite(target, atk * mod(Enums.BlessingEffect.BURN_HITS), BLESSED_BURN_TIME)
	if target is SimUnit and target.shield_hp > 0.0:
		var absorbed := minf(target.shield_hp, amount)
		target.shield_hp -= absorbed
		amount -= absorbed
	target.hp -= amount
	unit_attacked.emit(attacker, target, amount, false)
	if target.hp <= 0.0:
		if target is SimUnit:
			_kill(target)
			if attacker is SimUnit and attacker.passive != null and attacker.alive:
				_credit_kill(attacker)
		else:
			_destroy_building(target)
	if blessed and attacker is SimUnit and attacker.alive and mod(Enums.BlessingEffect.LIFESTEAL) > 0.0:
		_heal(attacker, attacker, amount * mod(Enums.BlessingEffect.LIFESTEAL))
	return amount


# Bonuses for the one who struck the last blow (fire earns nothing).
func _credit_kill(u: SimUnit) -> void:
	u.stage_kills += 1
	match u.passive.kind:
		Enums.PassiveKind.BOUNTY:
			resource = minf(float(ws.resource_cap), resource + u.passive.value)
		Enums.PassiveKind.BLOODTHIRST:
			_heal(u, u, u.max_hp * u.passive.value)


# Sets a unit or building on fire (dps ignores defense); the hotter fire wins.
func _ignite(target: Object, dps: float, time_left: float) -> void:
	if dps <= 0.0 or time_left <= 0.0:
		return
	if target is SimUnit and target.side == Enums.Side.ENEMY:
		dps *= 1.0 + mod(Enums.BlessingEffect.BURN_POWER)
	target.burn_dps = maxf(target.burn_dps, dps)
	target.burn_left = maxf(target.burn_left, time_left)


func _heal(source: Object, target: SimUnit, amount: float) -> void:
	var healed := minf(amount, target.max_hp - target.hp)
	if healed <= 0.0:
		return
	target.hp += healed
	unit_attacked.emit(source, target, healed, true)
	var p: HeroPassive = source.passive if source is SimUnit else null
	if p == null:
		return
	if p.kind == Enums.PassiveKind.ZEAL:
		target.zeal_bonus = p.value
		target.zeal_left = p.duration
	elif p.kind == Enums.PassiveKind.WARMTH:
		target.warm_rate = maxf(target.warm_rate if target.warm_left > 0.0 else 0.0, amount * p.value / p.duration)
		target.warm_left = p.duration


func _kill(u: SimUnit) -> void:
	if not u.alive:
		return
	if u.side == Enums.Side.ENEMY:
		kills += 1
		_charge_by_kill()
		var tid: String = (u.data as UnitData).id
		killed_types[tid] = int(killed_types.get(tid, 0)) + 1
		if u.is_boss():
			bosses_killed += 1
		resource = minf(float(ws.resource_cap), resource + u.bounty * ws.kill_bonus_mult * (1.0 + mod(Enums.BlessingEffect.BOUNTY)))
		_on_enemy_death(u)
	elif u.kind == SimUnit.Kind.HERO:
		heroes[u.hero_id]["hp"] = 0
	_remove(u, "fled" if u.is_boss() and (u.data as UnitData).flees else "died")
	if ws.endless and u.is_boss():
		_offer_blessing(u.wave)
	if u.side == Enums.Side.PLAYER:
		_leave_spirit(u)


# Azar: a fallen own unit leaves a fire spirit that fights on for a few seconds, as a
# blocker on the path or as a shooter at its edge. Spirits leave nothing behind.
func _leave_spirit(u: SimUnit) -> void:
	if u.spirit or phase == Phase.ENDED:
		return
	var data := ws.spirit_ranged if u.is_ranged else ws.spirit_melee
	if data == null or units.filter(func(x): return x.alive and x.spirit).size() >= MAX_SPIRITS:
		return
	var s := _make_unit(data, SimUnit.Kind.SUMMON, Enums.Side.PLAYER, 1.0 + ws.spirit_growth * u.max_hp / 1000.0)
	s.spirit = true
	s.cell = u.cell
	s.pos = u.pos
	s.lifetime = ws.spirit_time
	spirits_risen += 1
	_add_unit(s)


func _destroy_building(b: SimBuilding) -> void:
	if not b.alive:
		return
	b.alive = false
	b.respawn.clear()
	building_removed.emit(b)


func _remove(u: SimUnit, reason: String) -> void:
	if not u.alive:
		return
	u.alive = false
	_lists_stale = true
	for e in u.blocking:
		if e.blocked_by == u:
			e.blocked_by = null
	u.blocking.clear()
	if u.blocked_by != null:
		u.blocked_by.blocking.erase(u)
		u.blocked_by = null
	u.queued_at = null
	if u.holds_line:
		for e in units:
			if e.queued_at == u:
				e.queued_at = null
	if u.kind == SimUnit.Kind.HERO:
		heroes[u.hero_id]["unit"] = null
	if u.home != null:
		u.home.squad.erase(u)
		if u.home.alive and reason == "died":
			u.home.respawn.append((u.home.data as BarracksData).respawn_time)
	unit_removed.emit(u, reason)


func _cleanup() -> void:
	for i in range(units.size() - 1, -1, -1):
		if not units[i].alive:
			units.remove_at(i)
	for i in range(buildings.size() - 1, -1, -1):
		if not buildings[i].alive:
			buildings.remove_at(i)


func _check_end() -> void:
	if phase == Phase.ENDED:
		return
	if lives <= 0:
		_end(false)
		return
	if phase != Phase.RUNNING:
		return
	match ws.victory:
		Enums.Victory.SURVIVE:
			if survive_left <= 0.0:
				_end(true)
				return
		Enums.Victory.KILL_BOSS:
			if bosses_killed > 0 and not _boss_pending():
				_end(true)
				return
	if wave_index >= total_waves() - 1 and _spawn_queue.is_empty() and alive_enemies().is_empty():
		_end(true)


# A boss is still on the field, in the spawn queue or part of a later wave.
func _boss_pending() -> bool:
	for e in alive_enemies():
		if e.is_boss():
			return true
	for s in _spawn_queue:
		if (s["unit"] as UnitData).is_boss:
			return true
	for i in range(wave_index + 1, total_waves()):
		for g in wave(i).groups:
			if g.unit != null and g.unit.is_boss:
				return true
	return false


## The alive enemy closest to grid position p within radius (for tap selection).
func enemy_near(p: Vector2, radius := 0.6) -> SimUnit:
	var best: SimUnit = null
	var best_d := radius
	for e in alive_enemies():
		var d := e.pos.distance_to(p)
		if d <= best_d:
			best_d = d
			best = e
	return best


func alive_bosses() -> Array[SimUnit]:
	var out: Array[SimUnit] = []
	for e in alive_enemies():
		if e.is_boss():
			out.append(e)
	return out


func _end(victory: bool) -> void:
	phase = Phase.ENDED
	ended.emit(victory)


# HP of every hero in the loadout after the match (deployed heroes keep their live HP).
func result() -> Dictionary:
	var hp := {}
	for id in heroes:
		var slot: Dictionary = heroes[id]
		var u: SimUnit = slot["unit"]
		hp[id] = _base_hp(u) if u != null and u.alive else int(slot["hp"])
	return { "victory": phase == Phase.ENDED and lives > 0, "hero_hp": hp, "kills": kills, "leaks": leaks,
		"lives": lives, "potions_used": potions_used, "waves_cleared": waves_cleared(), "killed_types": killed_types.keys() }


# Breaks the reference cycles (blocker <-> blocked, barracks <-> squad) so the
# RefCounted state is freed. Call when the match scene is left.
func dispose() -> void:
	for u in units:
		u.blocking.clear()
		u.blocked_by = null
		u.queued_at = null
		u.home = null
	for b in buildings:
		b.squad.clear()
	for id in heroes:
		heroes[id]["unit"] = null
	units.clear()
	_lists_stale = true
	_enemies = [] as Array[SimUnit]
	_defenders = [] as Array[SimUnit]
	buildings.clear()
	_spawn_queue.clear()


# ---------------------------------------------------------------------------
# Abilities
# ---------------------------------------------------------------------------
func _apply_ability(source: Object, ab: AbilityData, center: Vector2, atk: float, target: SimUnit) -> void:
	ability_used.emit(source, ab, center)
	match ab.kind:
		Enums.AbilityKind.STRIKE:
			var dealt := 0.0
			if ab.radius <= 0.0:
				if target != null:
					_ignite(target, atk * ab.burn_power, ab.burn_time)
					dealt = _hit(source, target, atk * ab.power)
			else:
				for e in alive_enemies():
					if e.pos.distance_to(center) <= ab.radius:
						_ignite(e, atk * ab.burn_power, ab.burn_time)
						dealt += _hit(source, e, atk * ab.power)
			if ab.lifesteal > 0.0 and source is SimUnit and source.alive:
				_heal(source, source, dealt * ab.lifesteal)
			if ab.self_cost > 0.0 and source is SimUnit:
				source.hp = maxf(1.0, source.hp - source.max_hp * ab.self_cost)
		Enums.AbilityKind.DIVE:
			if source is SimUnit and source.kind == SimUnit.Kind.HERO:
				var slot: Dictionary = heroes[source.hero_id]
				slot["stacks"] = mini(ab.max_stacks, int(slot["stacks"]) + 1)
				source.power_mult = _dive_mult(slot)
				source.hp = maxf(1.0, source.hp - source.max_hp * ab.self_cost)
		Enums.AbilityKind.FORM:
			if source is SimUnit:
				source.form = ab
				source.form_left = ab.duration
				if ab.self_cost > 0.0:
					source.hp = maxf(1.0, source.hp - source.max_hp * ab.self_cost)
		Enums.AbilityKind.HEAL:
			for a in alive_defenders():
				if a.pos.distance_to(center) <= ab.radius:
					_heal(source, a, atk * ab.power)
		Enums.AbilityKind.BUFF_ATTACK:
			for a in alive_defenders():
				if a.pos.distance_to(center) <= ab.radius:
					a.buff_mult = 1.0 + ab.power
					a.buff_left = ab.duration
		Enums.AbilityKind.STUN:
			for e in alive_enemies():
				if e.pos.distance_to(center) <= ab.radius:
					e.stun_left = maxf(e.stun_left, ab.duration)
		Enums.AbilityKind.SUMMON:
			if ab.summon_unit == null:
				return
			var from := Vector2i(roundi(center.x), roundi(center.y))
			var rally := layout.nearest_path_cell(from)
			# a hero's followers grow with him (level, gear)
			var mult := 1.0
			if source is SimUnit and source.kind == SimUnit.Kind.HERO:
				mult = source.max_hp / maxf(1.0, float((source.data as HeroData).max_hp))
			for i in ab.summon_count:
				var s := _make_unit(ab.summon_unit, SimUnit.Kind.SUMMON, Enums.Side.PLAYER, mult)
				s.cell = rally
				s.pos = Vector2(rally) + TROOP_OFFSETS[i % TROOP_OFFSETS.size()]
				s.lifetime = ab.duration
				_add_unit(s)


# ---------------------------------------------------------------------------
# Bosses: phases + skill toolbox
# ---------------------------------------------------------------------------
func _enter_boss_phase(u: SimUnit, index: int) -> void:
	var phases: Array[BossPhase] = (u.data as UnitData).boss_phases
	var ph: BossPhase = phases[index]
	u.boss_phase = index
	u.boss_cds.clear()
	for ab in ph.abilities:
		u.boss_cds.append(ab.first_delay)
	if ph.form_name_key != "":
		u.form_name_key = ph.form_name_key
	boss_phase_changed.emit(u, index, ph)
	if ph.dialog != null:
		story_event.emit(ph.dialog)


func _tick_boss(u: SimUnit, dt: float) -> void:
	var phases: Array[BossPhase] = (u.data as UnitData).boss_phases
	# Heavy hits may skip a phase; always land in the deepest one reached.
	var next := u.boss_phase
	while next + 1 < phases.size() and u.hp_ratio() <= phases[next + 1].hp_threshold:
		next += 1
	if next != u.boss_phase:
		_enter_boss_phase(u, next)
	if u.stun_left > 0.0:
		return
	var ph: BossPhase = phases[u.boss_phase]
	for i in ph.abilities.size():
		u.boss_cds[i] -= dt
		if u.boss_cds[i] > 0.0:
			continue
		var ab: BossAbility = ph.abilities[i]
		if _cast_boss_ability(u, ab):
			u.boss_cds[i] = ab.cooldown
			boss_ability_used.emit(u, ab)
			if not u.alive:
				return


# Returns false when the skill has no use right now (it then stays ready).
func _cast_boss_ability(u: SimUnit, ab: BossAbility) -> bool:
	match ab.kind:
		Enums.BossAbilityKind.SUMMON:
			if ab.summon_unit == null:
				return false
			var cap := ab.max_alive if ab.max_alive > 0 else ab.summon_count * 3
			# Light minions take every slot that frees up, so a boss waiting in the queue
			# would feed the line forever: it calls new ones only when the last are gone.
			if u.queued_at != null:
				cap = 1
			if alive_enemies().filter(func(e): return e.summoner_uid == u.uid).size() >= cap:
				return false
			var idx := maxi(0, layout.paths.find(u.path))
			for k in ab.summon_count:
				var s := spawn_enemy(ab.summon_unit, idx)
				if s == null:
					continue
				s.summoner_uid = u.uid
				s.progress = maxf(0.0, u.progress - 0.35 * float(k + 1))
				s.pos = path_point(s.path, s.progress)
			return true
		Enums.BossAbilityKind.SLAM:
			var hit := false
			for d in alive_defenders():
				if d.pos.distance_to(u.pos) <= ab.radius:
					_hit(u, d, u.effective_attack() * ab.power)
					hit = true
			return hit
		Enums.BossAbilityKind.SHIELD:
			u.shield_hp = u.max_hp * ab.power
			u.shield_left = ab.duration
			return true
		Enums.BossAbilityKind.LEAP:
			if u.blocked_by == null and u.queued_at == null:
				return false
			if u.blocked_by != null:
				u.blocked_by.blocking.erase(u)
				u.blocked_by = null
			u.queued_at = null
			u.progress = minf(u.path.length() - 0.01, u.progress + ab.power)
			u.pos = path_point(u.path, u.progress)
			u.block_immune_left = 0.6
			return true
		Enums.BossAbilityKind.ENRAGE:
			u.buff_mult = 1.0 + ab.power
			u.buff_left = ab.duration
			u.speed_mult = 1.0 + ab.power * 0.5
			u.speed_left = ab.duration
			return true
	return false


# ---------------------------------------------------------------------------
# Unit traits
# ---------------------------------------------------------------------------
func _tick_traits(dt: float) -> void:
	# A copy: burning may kill, and deaths may spawn (SPLIT / RAISE_DEAD).
	for u in units.duplicate():
		if not u.alive:
			continue
		_tick_burn(u, dt)
		if not u.alive or u.traits.is_empty():
			continue
		if u.blocked_by != null:
			u.revealed = true
		for i in u.traits.size():
			var t: UnitTrait = u.traits[i]
			u.trait_cds[i] = maxf(0.0, u.trait_cds[i] - dt)
			match t.kind:
				Enums.TraitKind.REGEN:
					u.hp = minf(u.max_hp, u.hp + t.value * dt)
				Enums.TraitKind.HEAL_AURA:
					if u.trait_cds[i] <= 0.0 and u.stun_left <= 0.0:
						u.trait_cds[i] = t.interval if _heal_aura(u, t) else 0.5
				Enums.TraitKind.BERSERK:
					if not u.berserk and u.hp_ratio() <= t.value:
						u.berserk = true
						u.attack *= 1.0 + t.power
						u.move_speed *= 1.0 + t.power * 0.5
						trait_triggered.emit(u, t)
	for b in buildings:
		if b.alive:
			_tick_burn(b, dt)


# target: SimUnit or SimBuilding (both carry burn_dps / burn_left / burn_tick).
func _tick_burn(target: Object, dt: float) -> void:
	if target.burn_left <= 0.0:
		return
	target.burn_left -= dt
	target.burn_tick += dt
	if target.burn_tick < BURN_STEP and target.burn_left > 0.0:
		return
	var amount: float = target.burn_dps * target.burn_tick
	target.burn_tick = 0.0
	target.hp -= amount
	unit_attacked.emit(null, target, amount, false)
	if target.hp <= 0.0:
		if target is SimUnit:
			_kill(target)   # still counts as burning (burn_dps > 0)
		else:
			_destroy_building(target)
	if target.burn_left <= 0.0:
		target.burn_dps = 0.0


func _heal_aura(u: SimUnit, t: UnitTrait) -> bool:
	var healed := false
	for a in units:
		if a == u or not a.alive or a.side != u.side or a.hp >= a.max_hp:
			continue
		if a.pos.distance_to(u.pos) <= t.radius:
			_heal(u, a, t.value)
			healed = true
	if healed:
		trait_triggered.emit(u, t)
	return healed


# Death hooks of an enemy: its own SPLIT, and a nearby RAISE_DEAD caller.
func _on_enemy_death(u: SimUnit) -> void:
	var idx := maxi(0, layout.paths.find(u.path))
	var split: UnitTrait = u.get_trait(Enums.TraitKind.SPLIT)
	if split != null and split.spawn != null:
		for k in split.count:
			var s := spawn_enemy(split.spawn, idx)
			if s != null:
				s.progress = maxf(0.0, u.progress - 0.2 * float(k))
				s.pos = path_point(s.path, s.progress)
		trait_triggered.emit(u, split)
	if u.burn_dps > 0.0:
		for e in alive_enemies():
			if e != u and e.pos.distance_to(u.pos) <= BURN_SPREAD_RADIUS:
				e.burn_dps = maxf(e.burn_dps, u.burn_dps)   # already blessed: must not grow with every spread
				e.burn_left = maxf(e.burn_left, BURN_SPREAD_TIME)
	if favours[Enums.BlessingPower.ELDUR]:
		_blast(u)
	if u.is_boss() or u.raised or u.burn_dps > 0.0:   # nobody calls ashes back
		return
	for r in units:
		if r == u or not r.alive or r.side != Enums.Side.ENEMY:
			continue
		for i in r.traits.size():
			var t: UnitTrait = r.traits[i]
			if t.kind != Enums.TraitKind.RAISE_DEAD or r.trait_cds[i] > 0.0 or r.pos.distance_to(u.pos) > t.radius:
				continue
			var risen := spawn_enemy(t.spawn if t.spawn != null else u.data, idx)
			if risen == null:
				return
			risen.raised = true
			risen.progress = u.progress
			risen.pos = path_point(risen.path, risen.progress)
			if t.spawn == null:
				risen.hp = risen.max_hp * 0.5
				risen.bounty = 0
			r.trait_cds[i] = t.interval
			trait_triggered.emit(r, t)
			return


# ---------------------------------------------------------------------------
# Blessings of the rift (Eldur and Galdur). Without a pick nothing here changes a match.
# ---------------------------------------------------------------------------
func mod(effect: int) -> float:
	return _mods.get(effect, 0.0)


func _is_own(x: Object) -> bool:
	return x is SimBuilding or (x is SimUnit and x.side == Enums.Side.PLAYER)


# The last boss of a wave fell: draw three blessings, both powers among them if possible.
func _offer_blessing(from_wave: int) -> void:
	if phase == Phase.ENDED:
		return
	for b in alive_bosses():
		if b.wave == from_wave:
			return
	for s in _spawn_queue:
		if s["wave"] == from_wave and (s["unit"] as UnitData).is_boss:
			return
	if blessing_options.is_empty():
		_draw_blessings()
	else:
		_offers_due += 1


func _draw_blessings() -> void:
	var open: Array[BlessingData] = []
	for b in _blessing_pool:
		if blessing_level(b.id) < b.max_level():
			open.append(b)
	while not open.is_empty() and blessing_options.size() < 3:
		var pick := open[_blessing_rng.randi_range(0, open.size() - 1)]
		if blessing_options.size() == 2 and blessing_options[0].power == blessing_options[1].power:
			var other := open.filter(func(b): return b.power != blessing_options[0].power)
			if not other.is_empty():
				pick = other[_blessing_rng.randi_range(0, other.size() - 1)]
		open.erase(pick)
		blessing_options.append(pick)
	if not blessing_options.is_empty():
		blessing_offered.emit(blessing_options)


func blessing_level(id: String) -> int:
	return int(blessings.get(id, 0))


func choose_blessing(b: BlessingData) -> bool:
	if b not in blessing_options:
		return false
	blessing_options = [] as Array[BlessingData]
	add_blessing(b)
	if _offers_due > 0:
		_offers_due -= 1
		_draw_blessings()
	return true


func add_blessing(b: BlessingData) -> void:
	var level := mini(b.max_level(), blessing_level(b.id) + 1)
	blessings[b.id] = level
	_mods[b.effect] = b.value(level)
	blessing_picks[b.power] += 1
	if blessing_picks[b.power] >= FAVOUR_PICKS and not favours[b.power]:
		favours[b.power] = true
		favour_won.emit(b.power)
		if favours[0] and favours[1]:
			alliance = true
			lives += 1
			lives_changed.emit(lives)
			favour_won.emit(-1)


func _blessed_attack(attacker: Object, atk: float) -> float:
	var bonus := mod(Enums.BlessingEffect.ATTACK)
	if attacker is SimBuilding:
		bonus += mod(Enums.BlessingEffect.TOWERS)
	else:
		bonus += mod(Enums.BlessingEffect.RAGE) * (1.0 - clampf(attacker.hp_ratio(), 0.0, 1.0))
	return atk * (1.0 + bonus) * (1.0 + ALLIANCE_DAMAGE if alliance else 1.0)


func _tick_blessings(dt: float) -> void:
	if _mods.is_empty():
		return
	var heal := mod(Enums.BlessingEffect.HEAL)
	var shield := mod(Enums.BlessingEffect.SHIELD)
	_shield_timer -= dt
	var renew := shield > 0.0 and _shield_timer <= 0.0
	if renew:
		_shield_timer = BLESSED_SHIELD_INTERVAL
	for u in units:
		if not u.alive or u.side != Enums.Side.PLAYER:
			continue
		if heal > 0.0:
			u.hp = minf(u.max_hp, u.hp + u.max_hp * heal * dt / 10.0)   # the value counts per 10 s
		if renew and u.kind == SimUnit.Kind.HERO:
			u.shield_hp = maxf(u.shield_hp, u.max_hp * shield)
			u.shield_left = BLESSED_SHIELD_INTERVAL


# Eldur's favour: fallen enemies explode. No chain: the blast does not set off others.
var _blasting := false
func _blast(u: SimUnit) -> void:
	if _blasting:
		return
	_blasting = true
	for e in alive_enemies():
		if e != u and e.pos.distance_to(u.pos) <= FAVOUR_BLAST_RADIUS:
			_hit(null, e, u.max_hp * FAVOUR_BLAST)
	_blasting = false


# Galdur's favour: every third hero ability is ready again at once.
func _favour_recharge(slot: Dictionary, index: int) -> void:
	if not favours[Enums.BlessingPower.GALDUR]:
		return
	_ability_count += 1
	if _ability_count % 3 == 0:
		slot["ability_cd"][index] = 0.0


# ---------------------------------------------------------------------------
# Potions
# ---------------------------------------------------------------------------
func can_use_potion(hero_id: String) -> bool:
	if phase == Phase.ENDED or potions - potions_used <= 0 or not heroes.has(hero_id):
		return false
	var slot: Dictionary = heroes[hero_id]
	var u: SimUnit = slot["unit"]
	if u != null:
		return u.alive and u.hp < u.max_hp
	return slot["hp"] > 0 and slot["hp"] < slot["max_hp"]   # fallen heroes stay down


func use_potion(hero_id: String) -> bool:
	if not can_use_potion(hero_id):
		return false
	var slot: Dictionary = heroes[hero_id]
	var u: SimUnit = slot["unit"]
	var amount := int(ceil((u.max_hp if u != null else float(slot["max_hp"])) * potion_heal_ratio))
	if u != null:
		_heal(null, u, float(amount))
	else:
		slot["hp"] = mini(int(slot["max_hp"]), int(slot["hp"]) + amount)
	potions_used += 1
	potion_used.emit(hero_id, amount)
	return true


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
func _make_unit(data: UnitData, kind: int, side: int, mult: float) -> SimUnit:
	var u := SimUnit.new()
	u.kind = kind
	u.side = side
	u.data = data
	u.target_class = data.target_class
	u.max_hp = float(data.max_hp) * mult
	u.hp = u.max_hp
	u.attack = float(data.attack) * mult
	u.defense = float(data.defense)
	u.attack_interval = data.attack_interval
	u.attack_range = data.attack_range
	u.is_ranged = data.is_ranged
	u.block_weight = data.block_weight
	u.block_capacity = data.block_capacity if side == Enums.Side.PLAYER else 0
	u.holds_line = data.holds_line and side == Enums.Side.PLAYER
	u.priority = Enums.TargetPriority.BLOCKED_THEN_FIRST
	u.blood_rage = data.blood_rage if side == Enums.Side.PLAYER else 0.0
	u.traits = data.traits
	for t in data.traits:
		u.trait_cds.append(t.interval * 0.5 if t.kind == Enums.TraitKind.HEAL_AURA else 0.0)
	return u


func _add_unit(u: SimUnit) -> void:
	_uid += 1
	u.uid = _uid
	u.prev_pos = u.pos
	units.append(u)
	_lists_stale = true
	unit_spawned.emit(u)
