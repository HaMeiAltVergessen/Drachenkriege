# Plays every real WaveSet headless with a simple scripted defence: the heroes, story
# level, gear and transformations a player has on that map (guests and absent heroes
# included), towers/barracks on every slot as the resource allows. Guards against broken content; prints outcomes as a rough
# balance probe. Only the first map must be winnable by this naive bot.
extends TestSuite

const DT := 1.0 / 30.0
const MAX_TIME := 900.0
## The bot decides this often (seconds), roughly like a player.
const BOT_INTERVAL := 0.4

## Build count per slot in the current run.
var _built := {}
## Hero id -> seconds without a target.
var _idle := {}
## "--difficulty=easy|hard" (default normal). Only on normal a loss of the first maps fails.
var _difficulty: int = Enums.Difficulty.NORMAL
var _enemy := PackedFloat64Array()


func _run() -> void:
	tag = "CONTENT_SIM"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--difficulty="):
			_difficulty = { "easy": Enums.Difficulty.EASY, "hard": Enums.Difficulty.HARD }.get(a.trim_prefix("--difficulty="), Enums.Difficulty.NORMAL)
		elif a.begins_with("--enemy="):   # "--enemy=1.4,1.3": other enemy HP and attack (while balancing)
			_enemy = a.trim_prefix("--enemy=").split_floats(",")
	_economy_costs()
	if "--probes" in OS.get_cmdline_user_args():
		_roster_probes()
		return
	var part := _shard()
	# "--only=id,id": just these maps (while balancing)
	var only_maps: PackedStringArray = []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--only="):
			only_maps = a.trim_prefix("--only=").split(",")
	var n := -1
	for id in ContentDB.wavesets:
		if not only_maps.is_empty() and id not in only_maps:
			continue
		n += 1
		if n % part.y != part.x:
			continue
		var ws: WaveSet = ContentDB.wavesets[id]
		expect(ws.layout != null, "%s has a layout" % id)
		if ws.layout == null:
			continue
		var r := _play(ws)
		var stars := Progression.stars_for(r["lives"], ws.lives) if r["victory"] else 0
		print("  %s: %s %s  lives %d/%d  kills %d  leaks %d  t=%ds  (hero level %d)  gold %d mat %d heal %d" % [id, "WIN " if r["victory"] else "LOSS",
			"★".repeat(stars) + "☆".repeat(3 - stars), r["lives"], ws.lives, r["kills"], r["leaks"], int(r["time"]), r["level"], int(ws.reward_gold * ContentDB.economy.reward_mult_for(_difficulty)), ws.reward_material, r["heal"]]
			+ ("  spirits %d" % r["spirits"] if ws.spirit_melee != null else "") + ("  leaked: %s" % str(r["leaked"]) if not r["leaked"].is_empty() else ""))
		if not r["victory"]:
			print("    WARN balance: the reference bot loses %s - check difficulty / layout" % id)
		expect(r["time"] < MAX_TIME, "%s finishes" % id)
		if id in ["zir_a1_01", "gol_a1_01", "aza_a1_01"]:
			expect(r["victory"], "first map must be winnable by the naive bot")
	if part.x != 0 or not only_maps.is_empty():
		return
	# A new player owns only the starter hero: map 1 must be winnable with it + buildings.
	for id in ["zir_a1_01", "gol_a1_01", "aza_a1_01"]:
		var ws := ContentDB.get_waveset(id)
		var start := _play(ws, ContentDB.get_faction(ws.faction_id).starter_hero_id)
		print("  %s (starter only): %s  lives %d  kills %d  leaks %d" % [id, "WIN" if start["victory"] else "LOSS", start["lives"], start["kills"], start["leaks"]])
		expect(start["victory"], "%s must be winnable with only the starter hero" % id)
	if part.y == 1:
		_roster_probes()


# What a campaign can spend on (first shard only); tests/economy_report.sh sets it against the income.
func _economy_costs() -> void:
	if _shard().x != 0:
		return
	var eco := ContentDB.economy
	for f in ContentDB.playable_factions():
		var gold := 0
		var mat := 0
		for h in ContentDB.recruitable_heroes(f.id):
			gold += h.recruit_gold
			mat += h.recruit_material
		var steps := eco.troop_max_level * (eco.troop_max_level + 1) / 2 * f.barracks.size()
		print("  costs %s recruit_gold %d recruit_mat %d troops_gold %d troops_mat %d start_gold %d" % [f.id, gold, mat,
			steps * eco.troop_upgrade_gold_base, steps * eco.troop_upgrade_material, eco.start_gold])


# "--shard=i/n": only every n-th map (run_tests.sh runs the parts in parallel).
func _shard() -> Vector2i:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shard="):
			var p := a.trim_prefix("--shard=").split("/")
			return Vector2i(int(p[0]), maxi(1, int(p[1])))
	return Vector2i(0, 1)


## Average gear a player wears in an act (two or three found items per hero).
const ACT_GEAR := {
	0: {}, 1: {},
	2: { "hp": 150, "attack": 20, "defense": 12, "haste": 4 },
	3: { "hp": 300, "attack": 32, "defense": 24, "haste": 8 },
}


# Maps the player has cleared before this one (act 3: only the same side).
func _before(ws: WaveSet) -> Array[WaveSet]:
	var out: Array[WaveSet] = []
	var own := GameState.act_of(ws)
	for a in ContentDB.get_faction(ws.faction_id).acts:
		if own == null:
			break   # the prologue sits outside the acts
		if a == own:
			out.append_array(a.maps.slice(0, a.maps.find(ws)))
			break
		if a.act_number < own.act_number:
			out.append_array(a.maps)
	return out


# Heroes, levels, gear and transformations as a player has them on this map.
func _entries(ws: WaveSet, level: int, only: String, probe: bool) -> Array:
	var before := _before(ws)
	var energy := 0
	var rewarded := {}   # hero id -> already granted here
	for m in ContentDB.wavesets.values():
		if m.reward_hero_id != "":
			rewarded[m.reward_hero_id] = rewarded.get(m.reward_hero_id, false) or m in before
	for m in before:
		energy += m.reward_energy
	var own_act := GameState.act_of(ws)
	var state := Enums.TransformState.NONE
	if own_act != null and own_act.act_number == 3:
		state = Enums.TransformState.NOBLE if own_act.variant == Enums.ActVariant.NOBLE else Enums.TransformState.CORRUPT
	var transforms := energy / ContentDB.economy.transform_cost
	var out := []
	for g in ws.guest_heroes:
		out.append({ "id": g.id, "data": g, "stats": Progression.hero_stats(g, ws.guest_level, 0, {}),
			"abilities": [g.ability], "guest": true })
	var pool := ContentDB.heroes_of(ws.faction_id).filter(func(h):
		return h.tier != Enums.HeroTier.MYTH and h.id not in ws.absent_heroes and not ws.guest_heroes.has(h) \
			and (only == "" or h.id == only) and (probe or rewarded.get(h.id, true)))
	# Starter first, then the legends, then the rest.
	pool.sort_custom(func(a, b): return _rank(a) < _rank(b))
	for h in pool:
		if out.size() >= ws.hero_limit():
			break
		var t: int = state if transforms > 0 else Enums.TransformState.NONE
		transforms -= 1
		var abilities := [h.ability]
		if t != Enums.TransformState.NONE:
			abilities.append(h.ability_noble if t == Enums.TransformState.NOBLE else h.ability_corrupt)
		var st := Progression.hero_stats(h, level, t, ACT_GEAR.get(ws.act, {}))
		out.append({ "id": h.id, "data": h, "stats": st, "hp": st["max_hp"], "abilities": abilities })
	return out


func _rank(h: HeroData) -> int:
	var f := ContentDB.get_faction(h.faction_id)
	if h.id == f.starter_hero_id:
		return 0
	if h.heals:
		return 1
	return 2 if h.tier == Enums.HeroTier.LEGEND else 3


func _play(ws: WaveSet, only := "", level_override := 0) -> Dictionary:
	# Story level the player has on this map = 1 + level-raising maps before it.
	var level := level_override
	if level == 0:
		level = Progression.story_level(_before(ws).filter(func(m): return m.raises_hero_level).size())
	var entries := _entries(ws, level, only, level_override > 0)
	var sim := MatchSim.new()
	sim.setup(ws, entries, ContentDB.target_rules)
	sim.auto_tower_abilities = true
	sim.enemy_hp_mult = ContentDB.economy.hp_mult(_difficulty)
	sim.enemy_attack_mult = ContentDB.economy.attack_mult(_difficulty)
	if _enemy.size() == 2:
		sim.enemy_hp_mult = _enemy[0]
		sim.enemy_attack_mult = _enemy[1]
	var leaked := {}
	sim.unit_removed.connect(func(u, why):
		if why == "leaked":
			leaked[u.data.id] = int(leaked.get(u.data.id, 0)) + 1)
	var f := ContentDB.get_faction(ws.faction_id)
	var builds: Array = []
	builds.append_array(f.towers)
	builds.append_array(f.barracks)
	var t := 0.0
	var think := 0.0
	_built.clear()
	_idle.clear()
	while sim.phase != MatchSim.Phase.ENDED and t < MAX_TIME:
		think -= DT
		if think <= 0.0:
			think = BOT_INTERVAL
			_bot(sim, ws, builds)
		if sim.phase == MatchSim.Phase.PREP and ws.prep_time > 120.0 and t > 5.0:
			sim.call_next_wave()   # tutorial maps wait for the player
		sim.step(DT)
		t += DT
	var r := sim.result()
	if sim.phase != MatchSim.Phase.ENDED:
		# Report what keeps the map from ending (stalemates are content bugs).
		var stuck := []
		for e in sim.alive_enemies():
			var tgt := Targeting.enemy_target(e, sim.rules, sim.alive_defenders(), sim.buildings)
			stuck.append("%s@%s prog %.1f/%.0f target %s" % [e.data.id, str(e.pos.snapped(Vector2(0.1, 0.1))), e.progress, e.path.length(),
				(tgt.data.id if tgt != null and tgt.data != null else str(tgt))])
		print("    STUCK: ", stuck)
		print("    DEFENDERS: ", sim.alive_defenders().map(func(d): return "%s@%s hp %d/%d atk %d blocks %d" % [d.data.id, str(d.pos), d.hp, d.max_hp, d.effective_attack(), d.blocking.size()]), " resource ", sim.resource_int())
	r["lives"] = sim.lives
	r["time"] = t
	r["level"] = level
	r["leaked"] = leaked
	r["spirits"] = sim.spirits_risen
	var heal := 0.0
	for e in entries:
		if not e.get("guest", false):
			heal += (float(e["hp"]) - float(r["hero_hp"][e["id"]])) * ContentDB.economy.heal_gold_per_hp * ContentDB.economy.heal_mult(e["data"].tier)
	r["heal"] = int(heal)
	sim.dispose()
	return r


func _bot(sim: MatchSim, ws: WaveSet, builds: Array) -> void:
	# Blockers first (path heroes), then edge heroes; buildings only once all heroes stand.
	var order: Array = sim.heroes.keys()
	order.sort_custom(func(a, b): return sim.heroes[a]["data"].placement < sim.heroes[b]["data"].placement)
	if _air_route(ws) != null:
		# like a player: two blockers, then somebody who can hit flyers, then the rest
		for id in order:
			var h: HeroData = sim.heroes[id]["data"]
			if h.placement == Enums.Placement.EDGE and not h.heals:
				order.erase(id)
				order.insert(mini(2, order.size()), id)
				break
	var waiting := false
	for id in order:
		var h: HeroData = sim.heroes[id]["data"]
		if sim.heroes[id]["unit"] != null:
			if sim.heroes[id]["unit"].overloaded():
				sim.retreat(sim.heroes[id]["unit"])   # like a player: Liliana goes before she burns the line
				continue
			if _idle_too_long(sim, id):
				sim.retreat(sim.heroes[id]["unit"])   # moves up to where the fight is
				continue
			for i in sim.heroes[id]["abilities"].size():
				if sim.hero_ability_ready(id, i):
					sim.trigger_hero_ability(id, i)
			continue
		var cells: Array[Vector2i] = (ws.layout.deploy_path_cells if h.placement == Enums.Placement.PATH else ws.layout.deploy_edge_cells).duplicate()
		if h.placement == Enums.Placement.PATH:
			# like a player: first close open routes, then stand where most routes meet
			var open := _open_routes(sim, ws.layout)
			cells.sort_custom(func(a, b): return _block_score(ws.layout, a, open) > _block_score(ws.layout, b, open))
		else:
			# ranged: stand where the most routes pass within reach, the air route counts most
			cells.sort_custom(func(a, b): return _cover_score(sim, ws, a) > _cover_score(sim, ws, b))
		var placed := false
		var saving := false
		for c in cells:
			var err := sim.can_deploy_hero(id, c)
			if err == MatchSim.DeployError.OK:
				sim.deploy_hero(id, c)
				placed = true
				break
			saving = saving or err == MatchSim.DeployError.COST
		if not placed and saving:
			waiting = true
			break
	if waiting:
		return
	var i := 0
	var air := _air_route(ws)
	for c in ws.layout.build_slots:
		var data: Resource = builds[i % builds.size()]
		i += 1
		if air != null and data is BarracksData and _near(air, c):
			data = builds[i % 2]   # towers guard the air route (barracks cannot hit flyers)
		# A player would not rebuild the same slot forever under a siege unit.
		if int(_built.get(c, 0)) < 2 and sim.can_build(data, c) == MatchSim.DeployError.OK:
			sim.build(data, c)
			_built[c] = int(_built.get(c, 0)) + 1
	# spare resource goes into upgrades, towers first
	for b in sim.buildings:
		if b.is_tower and sim.can_upgrade(b) == MatchSim.DeployError.OK:
			sim.upgrade(b)
	# then the heroes, once every slot is built on and no tower waits for its upgrade, barracks last
	var saving_for := func(b): return b.is_tower and sim.can_upgrade(b) == MatchSim.DeployError.COST
	var free_slot := func(c): return sim.building_at(c) == null and int(_built.get(c, 0)) < 2
	if ws.layout.build_slots.any(free_slot) or sim.buildings.any(saving_for):
		return
	for id in order:
		var u: SimUnit = sim.heroes[id]["unit"]
		if u == null or u.overloaded():
			continue
		if sim.can_upgrade_hero(u) == MatchSim.DeployError.OK:
			sim.upgrade_hero(u)
		elif sim.can_upgrade_hero(u) == MatchSim.DeployError.COST:
			return
	for b in sim.buildings:
		if not b.is_tower and sim.can_upgrade(b) == MatchSim.DeployError.OK:
			sim.upgrade(b)


# The route of this map's flyers (null = none come).
func _air_route(ws: WaveSet) -> MapPath:
	for w in ws.waves:
		for g in w.groups:
			if g.unit.target_class == Enums.TargetClass.FLYER:
				return ws.layout.paths[clampi(g.path_index, 0, ws.layout.paths.size() - 1)]
	return null


func _near(p: MapPath, c: Vector2i) -> bool:
	return p.cells.any(func(pc): return Vector2(pc - c).length() <= 2.0)


# The enemies pile up in front of the blockers: shooters belong next to them.
func _cover_score(sim: MatchSim, ws: WaveSet, c: Vector2i) -> int:
	var air := _air_route(ws)
	var line := 0
	for id in sim.heroes:
		var u: SimUnit = sim.heroes[id]["unit"]
		if u != null and u.holds_line and Vector2(u.cell - c).length() <= 2.0:
			line = maxi(line, 2 if u.blocking.is_empty() else 5)
	return line + _routes_near(ws.layout, c) + (3 if air != null and _near(air, c) else 0)


# Ground routes without a blocking hero.
func _open_routes(sim: MatchSim, l: MapLayout) -> Array[MapPath]:
	var out: Array[MapPath] = []
	for p in l.paths:
		var closed := false
		for id in sim.heroes:
			var u: SimUnit = sim.heroes[id]["unit"]
			closed = closed or (u != null and u.holds_line and u.cell in p.cells)
		if not closed:
			out.append(p)
	return out


func _block_score(l: MapLayout, c: Vector2i, open: Array[MapPath]) -> int:
	var n := 0
	for p in open:
		if c in p.cells:
			n += 1
	return n * 100 + _routes_through(l, c)


# A shooter without a target for a while, although the line is fighting elsewhere.
func _idle_too_long(sim: MatchSim, id: String) -> bool:
	var u: SimUnit = sim.heroes[id]["unit"]
	if u.holds_line or u.stage > 1 or sim.phase != MatchSim.Phase.RUNNING:
		return false
	var busy := Targeting.heal_target(u, sim.alive_defenders()) != null if u.heals \
		else Targeting.defender_target(u, sim.alive_enemies(), sim.rules) != null
	var fighting := sim.alive_defenders().any(func(d): return d.holds_line and not d.blocking.is_empty())
	_idle[id] = 0.0 if busy or not fighting else float(_idle.get(id, 0.0)) + BOT_INTERVAL
	if _idle[id] < 25.0:
		return false
	_idle[id] = 0.0
	return true


func _routes_through(l: MapLayout, c: Vector2i) -> int:
	var n := 0
	for p in l.paths:
		if c in p.cells:
			n += 1
	return n


func _routes_near(l: MapLayout, c: Vector2i) -> int:
	var n := 0
	for p in l.paths:
		for pc in p.cells:
			if Vector2(pc - c).length() <= 2.0:
				n += 1
				break
	return n


# --- roster probes (M8) ---------------------------------------------------------
## Generated, unsaved test maps: every enemy roster on the same act-2 / act-3 layout
## with its elites and boss, against Zirael at the story level of that act. Reports
## outliers between the rosters; only stalemates fail.
const PROBES := [
	{ "act": 2, "layout": "layout_a1_06", "level": 3, "step": 0.3 },
	{ "act": 3, "layout": "layout_a1_06", "level": 4, "step": 0.3 },
]


func _roster_probes() -> void:
	for pr in PROBES:
		var scores := {}
		for rid in ContentDB.rosters:
			var ws := _probe_waveset(ContentDB.get_roster(rid), pr)
			var r := _play(ws, "", int(pr["level"]))
			var planned := 0
			for w in ws.waves:
				for g in w.groups:
					planned += g.count
			# share of the planned enemies defeated (SPLIT / summons may push it above 1)
			var score := minf(1.0, float(r["kills"]) / maxf(1.0, float(planned))) + (0.5 if r["victory"] else 0.0)
			scores[rid] = score
			print("  probe act %d %s: %s  lives %d/%d  kills %d/%d  t=%ds%s" % [pr["act"], rid, "WIN " if r["victory"] else "LOSS",
				r["lives"], ws.lives, r["kills"], planned, int(r["time"]), ("  leaked: %s" % str(r["leaked"])) if not r["leaked"].is_empty() else ""])
			expect(r["time"] < MAX_TIME, "probe act %d %s finishes" % [pr["act"], rid])
		var vals: Array = scores.values()
		vals.sort()
		var median: float = vals[vals.size() / 2]
		for rid in scores:
			if absf(float(scores[rid]) - median) >= 0.25:
				print("    WARN balance: roster %s is an outlier in act %d (score %.2f, median %.2f)" % [rid, pr["act"], scores[rid], median])


func _probe_waveset(roster: EnemyRoster, pr: Dictionary) -> WaveSet:
	var act: int = pr["act"]
	var ws := WaveSet.new()
	ws.id = "probe_%s_a%d" % [roster.id, act]
	ws.faction_id = "zireal"
	ws.enemy_faction_id = roster.id
	ws.act = act
	ws.layout = ContentDB.layouts[pr["layout"]]
	var flyer := -1
	for spec in CampaignLayouts.all():
		if spec["id"] == pr["layout"]:
			flyer = int(spec.get("flyer", -1))
	ws.waves = WaveGen.build({
		"seed": hash(ws.id), "act": act, "step": pr["step"], "waves": WaveGen.wave_count(act, pr["step"], true),
		"roster": roster, "paths": ws.layout.paths.size(), "flyer_path": flyer, "boss": roster.boss_for(act),
	})
	ws.start_resource = 20
	ws.resource_regen = 1.0
	ws.prep_time = 20.0
	return ws
