# Headless rules test for MatchSim: target-rule matrix, blocking, targeting per
# class, leaks/lives, retreat + HP persistence, economy, towers, barracks, summons.
extends TestSuite

const DT := 0.05

var _sims: Array[MatchSim] = []


func _run() -> void:
	tag = "MATCH"
	_test_rule_matrix()
	_test_blocking_capacity()
	_test_flyer_ignores_block()
	_test_enemy_targeting()
	_test_melee_cannot_hit_flyer()
	_test_leaks_and_defeat()
	_test_retreat_keeps_hp()
	_test_deploy_rules()
	_test_kill_bonus_and_regen()
	_test_waves_and_victory()
	_test_barracks_respawn()
	_test_tower_ability()
	_test_summon_blocks()
	_test_queue_behind_hero()
	_test_queue_releases_on_death()
	_test_troops_let_surplus_pass()
	_test_tower_upgrade()
	_test_barracks_upgrade()
	_test_demolish()
	_test_iso_grid()
	_test_boss_leak_is_defeat()
	_test_boss_phases()
	_test_boss_slam_leap_enrage()
	_test_victory_conditions()
	_test_story_events()
	_test_potions()
	_test_tutorial_runner()
	_test_guest_heroes()
	_test_traits_split_regen_berserk()
	_test_traits_heal_armor_burn()
	_test_traits_stealth_raise()
	_test_dive()
	_test_lifesteal()
	_test_growth_and_overload()
	_test_boss_transformation()
	_test_no_stalemates()
	_test_blood_rage()
	_test_dracul_form()
	_test_boss_escorts()
	_test_enemy_strength()
	_test_fire_spirits()
	_test_player_fire()
	_test_guests_arrive()
	_test_fallen_are_freed()
	_test_clock()
	_test_line_ahead()
	_test_unit_lists()
	_test_hero_stages()
	_test_stage_bonuses()
	_test_yskaria()
	for s in _sims:
		s.dispose()


# --- builders ---------------------------------------------------------------
func _layout() -> MapLayout:
	var l := MapLayout.new()
	l.size = Vector2i(12, 5)
	var p := MapPath.new()
	for x in 12:
		p.cells.append(Vector2i(x, 2))
	l.paths.append(p)
	l.deploy_path_cells = [Vector2i(5, 2), Vector2i(8, 2)] as Array[Vector2i]
	l.deploy_edge_cells = [Vector2i(5, 1), Vector2i(5, 3), Vector2i(9, 1)] as Array[Vector2i]
	l.build_slots = [Vector2i(3, 1), Vector2i(7, 3)] as Array[Vector2i]
	l.hero_limit = 2
	return l


func _ws(waves: Array[WaveData] = []) -> WaveSet:
	var w := WaveSet.new()
	w.id = "test"
	w.layout = _layout()
	w.waves = waves
	w.prep_time = 100000.0   # tests drive waves explicitly
	w.start_resource = 50
	return w


func _unit(tc: int, hp := 300, atk := 50, speed := 1.0, reach := 0.8, ranged := false) -> UnitData:
	var u := UnitData.new()
	u.id = "u_%d" % tc
	u.target_class = tc
	u.max_hp = hp
	u.attack = atk
	u.defense = 0
	u.move_speed = speed
	u.attack_range = reach
	u.is_ranged = ranged
	u.bounty = 2
	return u


func _hero(id: String, placement: int, block := 2, atk := 100, hp := 1000) -> Dictionary:
	var h := HeroData.new()
	h.id = id
	h.placement = placement
	h.block = block
	h.attack = atk
	h.max_hp = hp
	h.defense = 0
	h.deploy_cost = 10
	h.redeploy_cooldown = 20.0
	if placement == Enums.Placement.EDGE:
		h.range_pattern = [Vector2i(0, 0), Vector2i(0, 1), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, 1), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 2), Vector2i(1, 2), Vector2i(-1, 2)] as Array[Vector2i]
	var stats := Progression.hero_stats(h, 1, Enums.TransformState.NONE, {})
	return { "id": id, "data": h, "stats": stats, "hp": stats["max_hp"], "abilities": [] }


func _sim(ws: WaveSet, heroes: Array = []) -> MatchSim:
	var s := MatchSim.new()
	s.setup(ws, heroes)
	_sims.append(s)
	return s


func _run_for(s: MatchSim, seconds: float) -> void:
	var t := 0.0
	while t < seconds and s.phase != MatchSim.Phase.ENDED:
		s.step(DT)
		t += DT


# --- tests ------------------------------------------------------------------
func _test_rule_matrix() -> void:
	expect(TargetRuleSet.make_default().missing_classes().is_empty(), "default rule set incomplete")
	expect(ContentDB.target_rules.missing_classes().is_empty(), "data/rules/target_rules.tres incomplete: %s" % str(ContentDB.target_rules.missing_classes()))
	var seen := {}
	for r in ContentDB.target_rules.rules:
		expect(not seen.has(r.target_class), "duplicate rule for class %d" % r.target_class)
		seen[r.target_class] = true
	var flyer := ContentDB.target_rules.rule_for(Enums.TargetClass.FLYER)
	expect(flyer != null and not flyer.can_be_blocked and not flyer.hittable_by_melee, "flyer rule wrong")


func _test_blocking_capacity() -> void:
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 2, 0)])
	var hero := s.deploy_hero("w", Vector2i(5, 2))
	expect(hero != null, "melee hero deploy failed")
	var imp := _unit(Enums.TargetClass.MELEE, 300, 0)
	for i in 3:
		var e := s.spawn_enemy(imp)
		e.progress = 4.4 - i * 0.3
		e.pos = MatchSim.path_point(e.path, e.progress)
	_run_for(s, 1.5)
	expect_eq(hero.blocking.size(), 2, "hero with block 2 should hold two enemies")
	_run_for(s, 8.0)
	expect_eq(s.leaks, 0, "nobody walks past a living hero")
	expect_eq(hero.blocking.size(), 2, "blocked enemies stay blocked")
	var queued := s.alive_enemies().filter(func(e): return e.queued_at == hero)
	expect_eq(queued.size(), 1, "third enemy waits in the queue")
	s.retreat(hero)
	var freed := 0
	for e in s.alive_enemies():
		if e.blocked_by == null and e.queued_at == null:
			freed += 1
	expect_eq(freed, 3, "retreat must release blocked and queued enemies")
	_run_for(s, 10.0)
	expect_eq(s.leaks, 3, "released enemies walk on")


func _test_flyer_ignores_block() -> void:
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 3, 0)])
	var hero := s.deploy_hero("w", Vector2i(5, 2))
	var e := s.spawn_enemy(_unit(Enums.TargetClass.FLYER))
	e.progress = 4.8
	_run_for(s, 0.5)
	expect(e.blocked_by == null and hero.blocking.is_empty(), "flyer must not be blocked")


func _test_enemy_targeting() -> void:
	var rules := TargetRuleSet.make_default()
	var blocker := SimUnit.new()
	blocker.side = Enums.Side.PLAYER
	blocker.pos = Vector2(5, 2)
	blocker.block_capacity = 1
	var edge := SimUnit.new()
	edge.side = Enums.Side.PLAYER
	edge.pos = Vector2(5, 1)
	var bld := SimBuilding.new()
	bld.cell = Vector2i(4, 1)

	var melee := _enemy_at(Enums.TargetClass.MELEE, Vector2(5, 2), 0.8)
	expect(Targeting.enemy_target(melee, rules, [blocker, edge], [bld]) == null, "unblocked melee must not attack")
	melee.blocked_by = blocker
	expect(Targeting.enemy_target(melee, rules, [blocker, edge], [bld]) == blocker, "blocked melee attacks its blocker")

	var ranged := _enemy_at(Enums.TargetClass.RANGED, Vector2(5, 2.4), 2.5)
	expect(Targeting.enemy_target(ranged, rules, [edge], []) == edge, "ranged attacks any defender in range")

	var assassin := _enemy_at(Enums.TargetClass.ASSASSIN, Vector2(5, 1.6), 1.2)
	blocker.blocking.append(melee)
	expect(Targeting.enemy_target(assassin, rules, [blocker, edge], []) == edge, "assassin prefers unprotected (non-blocking) targets")

	var siege := _enemy_at(Enums.TargetClass.SIEGE, Vector2(4, 2), 1.5)
	expect(Targeting.enemy_target(siege, rules, [blocker, edge], [bld]) == bld, "siege attacks buildings first")
	blocker.blocking.clear()
	melee.blocked_by = null


func _enemy_at(tc: int, p: Vector2, reach: float) -> SimUnit:
	var e := SimUnit.new()
	e.side = Enums.Side.ENEMY
	e.target_class = tc
	e.pos = p
	e.attack_range = reach
	return e


func _test_melee_cannot_hit_flyer() -> void:
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 2, 100), _hero("a", Enums.Placement.EDGE, 0, 100)])
	var melee := s.deploy_hero("w", Vector2i(5, 2))
	var flyer := s.spawn_enemy(_unit(Enums.TargetClass.FLYER, 5000, 0, 0.0))
	flyer.progress = 5.0
	flyer.pos = Vector2(5, 2)
	expect(Targeting.defender_target(melee, s.alive_enemies(), s.rules) == null, "melee hero must not target a flyer")
	var archer := s.deploy_hero("a", Vector2i(5, 1))
	expect(Targeting.defender_target(archer, s.alive_enemies(), s.rules) == flyer, "ranged hero must target the flyer")


func _test_leaks_and_defeat() -> void:
	var wave := WaveData.new()
	var g := SpawnGroup.new()
	g.unit = _unit(Enums.TargetClass.MELEE, 100, 0, 4.0)
	g.count = 3
	g.interval = 0.2
	wave.groups.append(g)
	var s := _sim(_ws([wave] as Array[WaveData]))
	s.call_next_wave()
	var result := [null]
	s.ended.connect(func(v): result[0] = v)
	_run_for(s, 10.0)
	expect_eq(s.leaks, 3, "three leaks expected")
	expect_eq(s.lives, 0, "lives should drop to 0")
	expect(result[0] == false, "three leaks must end in defeat")


func _test_retreat_keeps_hp() -> void:
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 2, 0, 1000)])
	var r0 := s.resource
	var hero := s.deploy_hero("w", Vector2i(5, 2))
	expect(is_equal_approx(s.resource, r0 - 10.0), "deploy should cost 10")
	hero.hp = 420.0
	var before := s.resource
	var refund := s.retreat(hero)
	expect_eq(refund, 3, "35 % of 10 rounds down to 3")
	expect(is_equal_approx(s.resource, before + 3.0), "refund added to resource")
	expect_eq(s.heroes["w"]["hp"], 420, "hero HP kept after retreat")
	expect_eq(s.can_deploy_hero("w", Vector2i(5, 2)), MatchSim.DeployError.COOLDOWN, "redeploy cooldown active")
	_run_for(s, 20.1)
	var again := s.deploy_hero("w", Vector2i(5, 2))
	expect(again != null and is_equal_approx(again.hp, 420.0), "redeployed hero keeps damaged HP")
	expect_eq(s.result()["hero_hp"]["w"], 420, "result reports live HP")
	again.hp = 0.0
	s._kill(again)
	expect_eq(s.can_deploy_hero("w", Vector2i(5, 2)), MatchSim.DeployError.FALLEN, "fallen hero cannot redeploy")
	expect_eq(s.result()["hero_hp"]["w"], 0, "fallen hero reports 0 HP")


func _test_deploy_rules() -> void:
	var ws := _ws()
	var s := _sim(ws, [_hero("w", Enums.Placement.PATH), _hero("a", Enums.Placement.EDGE, 0), _hero("x", Enums.Placement.PATH)])
	expect_eq(s.can_deploy_hero("w", Vector2i(5, 1)), MatchSim.DeployError.TILE_KIND, "path hero on edge tile")
	expect_eq(s.can_deploy_hero("a", Vector2i(5, 2)), MatchSim.DeployError.TILE_KIND, "edge hero on path tile")
	expect_eq(s.can_deploy_hero("w", Vector2i(0, 0)), MatchSim.DeployError.TILE_KIND, "plain ground not deployable")
	s.deploy_hero("w", Vector2i(5, 2))
	expect_eq(s.can_deploy_hero("x", Vector2i(5, 2)), MatchSim.DeployError.OCCUPIED, "tile occupied")
	s.deploy_hero("a", Vector2i(5, 1))
	expect_eq(s.can_deploy_hero("x", Vector2i(8, 2)), MatchSim.DeployError.LIMIT, "hero_limit 2 enforced")
	s.resource = 0.0
	s.retreat(s.heroes["a"]["unit"])
	s.resource = 0.0
	expect_eq(s.can_deploy_hero("x", Vector2i(8, 2)), MatchSim.DeployError.COST, "not enough resource")


func _test_kill_bonus_and_regen() -> void:
	var ws := _ws()
	ws.start_resource = 0
	ws.resource_regen = 2.0
	var s := MatchSim.new()
	s.setup(ws, [])
	s.step(1.0)
	expect(is_equal_approx(s.resource, 2.0), "regen 2/s")
	var e := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 10))
	e.hp = 0.0
	s._kill(e)
	expect(is_equal_approx(s.resource, 4.0), "kill bonus = bounty 2")
	ws.resource_cap = 5
	s.step(10.0)
	expect(is_equal_approx(s.resource, 5.0), "resource capped")


func _test_waves_and_victory() -> void:
	var waves: Array[WaveData] = []
	for i in 2:
		var w := WaveData.new()
		var g := SpawnGroup.new()
		g.unit = _unit(Enums.TargetClass.MELEE, 50, 0, 1.0)
		g.count = 2
		g.interval = 0.5
		w.groups.append(g)
		w.next_delay = 3.0
		waves.append(w)
	var ws := _ws(waves)
	ws.prep_time = 5.0
	var s := _sim(ws, [_hero("w", Enums.Placement.PATH, 3, 400)])
	expect_eq(s.phase, MatchSim.Phase.PREP, "starts in prep")
	s.step(1.0)
	s.deploy_hero("w", Vector2i(5, 2))
	var started: Array[int] = []
	s.wave_started.connect(func(i): started.append(i))
	_run_for(s, 4.5)
	expect_eq(started, [0] as Array[int], "wave 0 after 5 s prep")
	expect(s.call_next_wave(), "calling the next wave early works")
	expect_eq(s.wave_index, 1, "second wave started early")
	var won := [false]
	s.ended.connect(func(v): won[0] = v)
	_run_for(s, 30.0)
	expect(won[0], "defended map must be won")
	expect_eq(s.kills, 4, "all four enemies killed")
	expect(s.result()["victory"], "result victory flag")


func _test_barracks_respawn() -> void:
	var s := _sim(_ws())
	var troop := _unit(Enums.TargetClass.MELEE, 200, 20)
	var bd := BarracksData.new()
	bd.id = "b"
	bd.unit = troop
	bd.squad_size = 2
	bd.respawn_time = 3.0
	bd.cost = 10
	var b := s.build(bd, Vector2i(3, 1))
	expect(b != null, "barracks built")
	expect_eq(b.rally, Vector2i(3, 2), "rally point is the nearest path tile")
	expect_eq(b.squad.size(), 2, "squad spawned")
	var t: SimUnit = b.squad[0]
	t.hp = 0.0
	s._kill(t)
	expect_eq(b.squad.size(), 1, "one troop down")
	_run_for(s, 3.2)
	expect_eq(b.squad.size(), 2, "free respawn after cooldown")
	expect_eq(s.can_build(bd, Vector2i(3, 1)), MatchSim.DeployError.OCCUPIED, "slot occupied")
	expect_eq(s.can_build(bd, Vector2i(5, 2)), MatchSim.DeployError.TILE_KIND, "only on build slots")


func _test_tower_ability() -> void:
	var s := _sim(_ws())
	var ab := AbilityData.new()
	ab.kind = Enums.AbilityKind.STUN
	ab.radius = 2.0
	ab.duration = 2.0
	ab.cooldown = 1.0
	var td := TowerData.new()
	td.id = "t"
	td.cost = 5
	td.attack = 1
	td.attack_range = 3.0
	td.ability = ab
	var b := s.build(td, Vector2i(7, 3))
	var e := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100000, 0, 0.5))
	e.progress = 7.0
	e.pos = Vector2(7, 2)
	expect(not s.trigger_tower_ability(b), "ability not ready at start")
	_run_for(s, 1.05)
	expect(b.ability_ready(), "charged after cooldown")
	expect(s.trigger_tower_ability(b), "manual trigger works")
	expect(e.stun_left > 0.0 and b.charge == 0.0, "stun applied, charge reset")
	s.auto_tower_abilities = true
	_run_for(s, 1.1)
	expect(b.charge < 1.0, "auto mode fires by itself")


func _test_summon_blocks() -> void:
	var ws := _ws()
	var summon := _unit(Enums.TargetClass.MELEE, 100, 10)
	var ab := AbilityData.new()
	ab.kind = Enums.AbilityKind.SUMMON
	ab.summon_unit = summon
	ab.summon_count = 2
	ab.duration = 5.0
	ab.cooldown = 10.0
	var entry := _hero("c", Enums.Placement.EDGE, 0, 10)
	entry["abilities"] = [ab]
	var s := _sim(ws, [entry])
	s.deploy_hero("c", Vector2i(9, 1))
	s.heroes["c"]["ability_cd"][0] = 0.0
	expect(s.trigger_hero_ability("c"), "summon ability fires")
	var summons := s.alive_defenders().filter(func(u): return u.kind == SimUnit.Kind.SUMMON)
	expect_eq(summons.size(), 2, "two summons")
	expect(summons[0].can_block(), "summons count as blockers")
	_run_for(s, 5.1)
	expect_eq(s.alive_defenders().filter(func(u): return u.kind == SimUnit.Kind.SUMMON).size(), 0, "summons expire")


func _test_iso_grid() -> void:
	var g := IsoGrid.new()
	for p in [Vector2(0, 0), Vector2(3, 5), Vector2(2.5, -1.25)]:
		expect(g.to_grid(g.to_world(p)).distance_to(p) < 0.001, "iso round trip %s" % str(p))
	expect_eq(g.to_world(Vector2(1, 0)), Vector2(64, 32), "x axis goes down-right")
	expect_eq(g.to_cell(g.to_world(Vector2(4, 7))), Vector2i(4, 7), "to_cell")

func _line_up(s: MatchSim, data: UnitData, n: int, front: float, gap := 0.3) -> Array[SimUnit]:
	var out: Array[SimUnit] = []
	for i in n:
		var e := s.spawn_enemy(data)
		e.progress = front - i * gap
		e.pos = MatchSim.path_point(e.path, e.progress)
		out.append(e)
	return out


func _test_queue_behind_hero() -> void:
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 1, 0, 100000)])
	var hero := s.deploy_hero("w", Vector2i(5, 2))
	var line := _line_up(s, _unit(Enums.TargetClass.MELEE, 300, 10), 3, 4.4, 0.6)
	var flyer := s.spawn_enemy(_unit(Enums.TargetClass.FLYER, 300, 0))
	flyer.progress = 6.0
	_run_for(s, 6.0)
	expect_eq(hero.blocking.size(), 1, "block 1 holds exactly one enemy")
	expect(line[1].queued_at == hero and line[2].queued_at == hero, "the others queue behind the hero")
	expect(line[1].progress > line[2].progress + 0.2, "queue keeps its spacing instead of stacking")
	expect(line[1].progress < hero.pos.x, "queued enemies stay in front of the hero")
	expect_eq(s.leaks, 1, "only the flyer passes")
	expect(not flyer.alive, "flyer leaked")
	expect(hero.hp >= hero.max_hp - 10.0 * 6.0 / 1.0 - 1.0, "queued melee enemies do not attack")
	# blocked enemy dies -> front-most queued one takes the slot
	line[0].hp = 0.0
	s._kill(line[0])
	_run_for(s, 1.5)
	expect(line[1].blocked_by == hero, "front-most queued enemy moves up into the block")
	expect(line[2].queued_at == hero, "the rest keeps waiting")


func _test_queue_releases_on_death() -> void:
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 1, 0, 1000)])
	var hero := s.deploy_hero("w", Vector2i(5, 2))
	var line := _line_up(s, _unit(Enums.TargetClass.MELEE, 300, 0), 3, 4.4, 0.6)
	_run_for(s, 4.0)
	expect_eq(s.leaks, 0, "held while alive")
	hero.hp = 0.0
	s._kill(hero)
	_run_for(s, 12.0)
	expect_eq(s.leaks, 3, "queue walks on once the hero is dead")
	expect(line.all(func(e): return e.queued_at == null), "queue references cleared")


func _test_troops_let_surplus_pass() -> void:
	var s := _sim(_ws())
	var troop := _unit(Enums.TargetClass.MELEE, 100000, 0)
	troop.block_capacity = 1
	var bd := BarracksData.new()
	bd.id = "b"
	bd.unit = troop
	bd.squad_size = 1
	bd.cost = 5
	var b := s.build(bd, Vector2i(7, 3))
	expect(not b.squad[0].holds_line, "troops do not hold the line by default")
	_line_up(s, _unit(Enums.TargetClass.MELEE, 300, 0), 2, 6.0, 0.6)
	_run_for(s, 12.0)
	expect_eq(s.leaks, 1, "a troop with block 1 lets the surplus walk past")


func _test_tower_upgrade() -> void:
	var s := _sim(_ws())
	var ab := AbilityData.new()
	ab.kind = Enums.AbilityKind.STRIKE
	ab.power = 1.0
	ab.cooldown = 1.0
	var td := TowerData.new()
	td.id = "t"
	td.cost = 5
	td.attack = 100
	td.attack_interval = 1.0
	td.attack_range = 3.0
	td.ability = ab
	for pair in [[10, 150, 0.8], [20, 200, 0.6]]:
		var lv := TowerLevel.new()
		lv.cost = pair[0]
		lv.attack = pair[1]
		lv.attack_interval = pair[2]
		td.upgrades.append(lv)
	var b := s.build(td, Vector2i(7, 3))
	expect_eq(b.level, 1, "built at level 1")
	expect_eq(b.max_level(), 3, "two upgrades = three levels")
	s.resource = 15.0
	expect(s.upgrade(b), "upgrade to level 2")
	expect_eq(s.resource_int(), 5, "upgrade cost paid")
	expect(b.level == 2 and b.attack() == 150.0 and is_equal_approx(b.attack_interval(), 0.8), "level 2 stats")
	expect_eq(s.can_upgrade(b), MatchSim.DeployError.COST, "not enough resource for level 3")
	s.resource = 30.0
	expect(s.upgrade(b), "upgrade to level 3")
	expect_eq(s.can_upgrade(b), MatchSim.DeployError.MAX_LEVEL, "maxed at level 3")
	var e := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100000, 0, 0.0))
	e.progress = 7.0
	e.pos = Vector2(7, 2)
	b.charge = 1.0
	b.cooldown = 99.0
	var before := e.hp
	s.trigger_tower_ability(b)
	expect_eq(before - e.hp, 200.0, "tower ability uses the upgraded attack")
	b.cooldown = 0.0
	s.step(0.01)
	expect(is_equal_approx(b.cooldown, 0.6), "upgraded attack interval used")


func _test_barracks_upgrade() -> void:
	var s := _sim(_ws())
	var bd := BarracksData.new()
	bd.id = "b"
	bd.unit = _unit(Enums.TargetClass.MELEE, 200, 20)
	bd.squad_size = 2
	bd.respawn_time = 1.0
	bd.cost = 5
	var lv := BarracksLevel.new()
	lv.cost = 5
	lv.troop_mult = 1.5
	bd.upgrades.append(lv)
	var b := s.build(bd, Vector2i(3, 1))
	var t: SimUnit = b.squad[0]
	t.hp = 100.0
	expect(s.upgrade(b), "barracks upgrade")
	expect(t.max_hp == 300.0 and t.hp == 150.0 and t.attack == 30.0, "existing troops scale, HP ratio kept")
	s._kill(t)
	_run_for(s, 1.1)
	var fresh: SimUnit = b.squad[b.squad.size() - 1]
	expect(fresh != t and fresh.max_hp == 300.0, "respawned troops use the upgraded level")


func _test_demolish() -> void:
	var s := _sim(_ws())
	s.resource = 50.0
	var cell := Vector2i(3, 1)
	var bd := BarracksData.new()
	bd.id = "b"
	bd.unit = _unit(Enums.TargetClass.MELEE, 200, 20)
	bd.squad_size = 2
	bd.respawn_time = 1.0
	bd.cost = 10
	var lv := BarracksLevel.new()
	lv.cost = 8
	bd.upgrades.append(lv)
	var b := s.build(bd, cell)
	expect_eq(s.demolish_refund(b), 3, "35 % of 10 rounds down to 3")
	expect(s.upgrade(b), "upgraded before demolishing")
	var foe := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 5000, 1, 1.0), 0)
	_run_for(s, 6.0)
	expect(foe.blocked_by != null and foe.blocked_by.home == b, "a troop holds the enemy")
	var squad := b.squad.duplicate()
	var before := s.resource
	expect_eq(s.demolish(b), 6, "35 % of building and upgrade")
	expect(is_equal_approx(s.resource, before + 6.0), "refund added to resource")
	expect(squad.all(func(u): return not u.alive), "troops leave with their barracks")
	expect(foe.blocked_by == null, "the held enemy walks on")
	expect_eq(s.demolish(b), 0, "no second refund")
	expect_eq(s.can_build(bd, cell), MatchSim.DeployError.OK, "slot is free at once")
	var again := s.build(bd, cell)
	expect(again != null and again.level == 1, "a new building starts at level 1")
	_run_for(s, 2.0)
	expect_eq(s.alive_defenders().size(), 2, "only the new squad is on the field")
	s.demolish(again)
	_run_for(s, 2.0)
	expect(s.alive_defenders().is_empty() and s.buildings.is_empty(), "nothing respawns")


# --- M7: bosses, victory conditions, story events, potions -------------------
func _boss(phases: Array[BossPhase], hp := 2000, speed := 1.0) -> UnitData:
	var u := _unit(Enums.TargetClass.MELEE, hp, 40, speed)
	u.id = "boss"
	u.is_boss = true
	u.boss_phases = phases
	return u


func _phase(threshold: float, abilities: Array[BossAbility]) -> BossPhase:
	var p := BossPhase.new()
	p.hp_threshold = threshold
	p.abilities = abilities
	return p


func _ability(kind: int, cd := 1.0, first := 0.0, power := 1.0) -> BossAbility:
	var a := BossAbility.new()
	a.kind = kind
	a.cooldown = cd
	a.first_delay = first
	a.power = power
	return a


func _test_boss_leak_is_defeat() -> void:
	var s := _sim(_ws())
	s.phase = MatchSim.Phase.RUNNING
	s.wave_index = 0
	var b := s.spawn_enemy(_boss([] as Array[BossPhase], 2000, 6.0))
	b.leak_damage = 1
	_run_for(s, 5.0)
	expect_eq(s.phase, MatchSim.Phase.ENDED, "boss leak ends the match")
	expect(not s.result()["victory"], "boss leak = defeat even with lives left before")


func _test_boss_phases() -> void:
	var minion := _unit(Enums.TargetClass.MELEE, 50, 5, 0.0)
	minion.id = "minion"
	var summon := _ability(Enums.BossAbilityKind.SUMMON, 100.0, 0.0)
	summon.summon_unit = minion
	summon.summon_count = 2
	var shield := _ability(Enums.BossAbilityKind.SHIELD, 100.0, 0.0, 0.5)
	shield.duration = 50.0
	var phases: Array[BossPhase] = [_phase(1.0, [summon] as Array[BossAbility]), _phase(0.5, [shield] as Array[BossAbility])]
	var s := _sim(_ws())
	s.phase = MatchSim.Phase.RUNNING
	var changes := []
	s.boss_phase_changed.connect(func(_u, i, _p): changes.append(i))
	var b := s.spawn_enemy(_boss(phases, 2000, 0.0))
	expect_eq(b.boss_phase, 0, "boss starts in phase 0")
	s.step(DT)
	var minions := s.alive_enemies().filter(func(e): return e.data == minion)
	expect_eq(minions.size(), 2, "SUMMON spawns the minions")
	expect(minions[0].progress <= b.progress, "minions appear behind the boss")
	b.hp = b.max_hp * 0.4
	s.step(DT)
	expect_eq(b.boss_phase, 1, "phase 2 at 50 % HP")
	expect_eq(changes, [0, 1], "phase signals")
	expect(b.shield_hp > 0.0, "SHIELD in phase 2")
	var hp_before := b.hp
	s._hit(null, b, 100.0)
	expect_eq(b.hp, hp_before, "shield absorbs damage first")


func _test_boss_slam_leap_enrage() -> void:
	# SLAM hits defenders in radius.
	var slam := _ability(Enums.BossAbilityKind.SLAM, 100.0, 0.0, 2.0)
	slam.radius = 2.0
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 2, 0)])
	s.phase = MatchSim.Phase.RUNNING
	var hero := s.deploy_hero("w", Vector2i(5, 2))
	var b := s.spawn_enemy(_boss([_phase(1.0, [slam] as Array[BossAbility])] as Array[BossPhase], 2000, 0.0))
	b.progress = 4.0
	b.pos = Vector2(4, 2)
	var hp0 := hero.hp
	s.step(DT)
	expect(hero.hp < hp0, "SLAM damages the nearby hero")

	# LEAP breaks the block and jumps ahead; only when blocked.
	var leap := _ability(Enums.BossAbilityKind.LEAP, 100.0, 0.0, 2.0)
	var s2 := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 3, 0)])
	s2.phase = MatchSim.Phase.RUNNING
	s2.deploy_hero("w", Vector2i(5, 2))
	var b2 := s2.spawn_enemy(_boss([_phase(1.0, [leap] as Array[BossAbility])] as Array[BossPhase], 2000, 1.0))
	_run_for(s2, 7.0)
	expect(b2.progress > 6.0, "LEAP carries the boss past the blocker (progress %.2f)" % b2.progress)

	# ENRAGE raises attack and speed for a while.
	var rage := _ability(Enums.BossAbilityKind.ENRAGE, 100.0, 0.0, 1.0)
	rage.duration = 1.0
	var s3 := _sim(_ws())
	s3.phase = MatchSim.Phase.RUNNING
	var b3 := s3.spawn_enemy(_boss([_phase(1.0, [rage] as Array[BossAbility])] as Array[BossPhase], 2000, 0.1))
	s3.step(DT)
	expect(b3.buff_mult > 1.0 and b3.speed_mult > 1.0, "ENRAGE buffs")
	_run_for(s3, 1.5)
	expect_eq(b3.speed_mult, 1.0, "ENRAGE wears off")


func _test_victory_conditions() -> void:
	# KILL_BOSS: winning as soon as the boss falls, even with waves left.
	var w1 := WaveData.new()
	var g := SpawnGroup.new()
	g.unit = _boss([] as Array[BossPhase], 100, 0.1)
	g.count = 1
	w1.groups.append(g)
	var w2 := WaveData.new()
	var g2 := SpawnGroup.new()
	g2.unit = _unit(Enums.TargetClass.MELEE, 100, 1, 0.1)
	g2.count = 5
	w2.groups.append(g2)
	var ws := _ws([w1, w2] as Array[WaveData])
	ws.victory = Enums.Victory.KILL_BOSS
	var s := _sim(ws)
	s.call_next_wave()
	s.step(DT)
	expect(s.alive_bosses().size() == 1, "boss on the field")
	s._kill(s.alive_bosses()[0])
	s.step(DT)
	expect(s.phase == MatchSim.Phase.ENDED and s.result()["victory"], "KILL_BOSS wins when the boss dies")

	# SURVIVE: win after the timer even with enemies alive.
	var ws2 := _ws([w2] as Array[WaveData])
	ws2.victory = Enums.Victory.SURVIVE
	ws2.survive_seconds = 2.0
	var s2 := _sim(ws2)
	s2.call_next_wave()
	_run_for(s2, 1.0)
	expect(s2.phase != MatchSim.Phase.ENDED, "not won before the timer")
	_run_for(s2, 1.5)
	expect(s2.phase == MatchSim.Phase.ENDED and s2.result()["victory"], "SURVIVE wins after the timer")


func _test_story_events() -> void:
	var d := DialogData.new()
	d.id = "evt"
	var w := WaveData.new()
	w.event_dialog = d
	var s := _sim(_ws([w] as Array[WaveData]))
	var got := []
	s.story_event.connect(func(dd): got.append(dd.id))
	s.call_next_wave()
	expect_eq(got, ["evt"], "wave event dialog emitted")
	var ph := _phase(1.0, [] as Array[BossAbility])
	var d2 := DialogData.new()
	d2.id = "phase"
	ph.dialog = d2
	s.spawn_enemy(_boss([ph] as Array[BossPhase]))
	expect_eq(got, ["evt", "phase"], "boss phase dialog emitted")


func _test_potions() -> void:
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 2, 0, 1000), _hero("x", Enums.Placement.PATH, 2, 0, 1000)])
	s.potions = 1
	s.potion_heal_ratio = 0.5
	expect(not s.can_use_potion("w"), "no potion on a full-HP hero")
	var hero := s.deploy_hero("w", Vector2i(5, 2))
	hero.hp = 200.0
	expect(s.use_potion("w"), "potion on a wounded deployed hero")
	expect_eq(hero.hp, 700.0, "heals 50 % of max HP")
	s.heroes["x"]["hp"] = 100
	expect(not s.use_potion("x"), "only the brought potions")
	s.potions = 2
	expect(s.use_potion("x"), "potion on a wounded hero in reserve")
	expect_eq(s.heroes["x"]["hp"], 600, "reserve HP healed")
	s.potions = 3
	s.heroes["x"]["hp"] = 0
	expect(not s.can_use_potion("x"), "fallen heroes cannot drink")
	expect_eq(s.result()["potions_used"], 2, "used potions reported")


func _step(show: int, until: int, value := 0.0) -> TutorialStep:
	var st := TutorialStep.new()
	st.show_when = show
	st.until = until
	st.show_value = value
	return st


func _test_tutorial_runner() -> void:
	var w := WaveData.new()
	var g := SpawnGroup.new()
	g.unit = _unit(Enums.TargetClass.MELEE, 5000, 0, 2.0)
	g.count = 1
	w.groups.append(g)
	var s := _sim(_ws([w, WaveData.new()] as Array[WaveData]), [_hero("w", Enums.Placement.PATH, 2, 0)])
	var t := TutorialRunner.new()
	t.setup([
		_step(Enums.TutorialShow.AFTER_PREVIOUS, Enums.TutorialUntil.ACK),
		_step(Enums.TutorialShow.AFTER_PREVIOUS, Enums.TutorialUntil.DEPLOY_HERO),
		_step(Enums.TutorialShow.AFTER_PREVIOUS, Enums.TutorialUntil.START_WAVES),
		_step(Enums.TutorialShow.BLOCK, Enums.TutorialUntil.ACK),
		_step(Enums.TutorialShow.WAVE, Enums.TutorialUntil.ACK, 1.0),
	] as Array[TutorialStep])
	var shown := []
	t.step_shown.connect(func(st): shown.append(st))
	var finished := [false]
	t.finished.connect(func(): finished[0] = true)
	t.update(s)
	expect_eq(shown.size(), 1, "first hint shows at once")
	expect(t.wants_pause(), "ACK hint pauses the match")
	t.notify(Enums.TutorialUntil.DEPLOY_HERO)
	expect_eq(t.index, 0, "wrong action does not complete an ACK hint")
	t.acknowledge()
	t.update(s)
	expect(not t.wants_pause(), "action hints do not pause")
	t.notify(Enums.TutorialUntil.BUILD)
	expect_eq(t.index, 1, "only the requested action completes")
	s.deploy_hero("w", Vector2i(5, 2))
	t.notify(Enums.TutorialUntil.DEPLOY_HERO)
	t.update(s)
	s.call_next_wave()
	t.notify(Enums.TutorialUntil.START_WAVES)
	t.update(s)
	expect(t.current == null, "block hint waits for the first block")
	_run_for(s, 4.0)
	t.update(s)
	expect(t.current != null and t.current.show_when == Enums.TutorialShow.BLOCK, "block hint after the first block")
	t.acknowledge()
	t.update(s)
	expect(t.current == null, "wave hint waits for wave 2")
	s.call_next_wave()
	t.update(s)
	expect(t.current != null, "wave hint at wave 2")
	t.acknowledge()
	expect(finished[0] and not t.active(), "tutorial finished")

	var t2 := TutorialRunner.new()
	t2.setup([_step(Enums.TutorialShow.AFTER_PREVIOUS, Enums.TutorialUntil.ACK)] as Array[TutorialStep])
	t2.update(s)
	t2.skip_all()
	expect(not t2.active() and not t2.wants_pause(), "skip ends the tutorial")


func _test_guest_heroes() -> void:
	var guest := _hero("lorin", Enums.Placement.PATH, 3, 500)
	guest["guest"] = true
	var w0 := WaveData.new()
	var w1 := WaveData.new()
	w1.guests_leave = true
	var s := _sim(_ws([w0, w1] as Array[WaveData]), [guest, _hero("w", Enums.Placement.PATH, 2, 0)])
	var left := []
	s.guests_left.connect(func(ids): left.append_array(ids))
	expect(s.deploy_hero("lorin", Vector2i(5, 2)) != null, "guest can be deployed")
	s.call_next_wave()
	expect(s.heroes["lorin"]["unit"] != null, "guest stays during wave 1")
	s.call_next_wave()
	expect(s.heroes["lorin"]["unit"] == null, "guest leaves when its wave starts")
	expect_eq(left, ["lorin"], "guests_left signal")
	expect_eq(s.can_deploy_hero("lorin", Vector2i(8, 2)), MatchSim.DeployError.FALLEN, "guest cannot come back")
	expect(s.deploy_hero("w", Vector2i(8, 2)) != null, "own heroes unaffected")
	# Guests never write HP into the save.
	GameState.start_new_game("zireal")
	var mx := GameState.hero_max_hp("zir_myth")
	GameState.apply_match_result(ContentDB.get_waveset("zir_a1_01"), { "victory": false, "hero_hp": { "zir_myth": 1 } })
	expect(not GameState.is_owned("zir_myth") and not GameState.hero_hp.has("zir_myth"), "guest HP ignored (max %d)" % mx)


# --- unit traits ----------------------------------------------------------------
func _trait(kind: int, value := 0.0) -> UnitTrait:
	var t := UnitTrait.new()
	t.kind = kind
	t.value = value
	return t


func _test_tower(s: MatchSim, atk := 100, reach := 3.0) -> SimBuilding:
	var td := TowerData.new()
	td.id = "t"
	td.cost = 5
	td.attack = atk
	td.attack_interval = 1.0
	td.attack_range = reach
	return s.build(td, Vector2i(7, 3))


func _test_traits_split_regen_berserk() -> void:
	# SPLIT: two children where the parent fell.
	var child := _unit(Enums.TargetClass.MELEE, 50, 0, 0.0)
	child.id = "child"
	var parent := _unit(Enums.TargetClass.MELEE, 100, 0, 0.0)
	var split := _trait(Enums.TraitKind.SPLIT)
	split.spawn = child
	split.count = 2
	parent.traits = [split] as Array[UnitTrait]
	var s := _sim(_ws())
	var fired := []
	s.trait_triggered.connect(func(_u, t): fired.append(t.kind))
	var p := s.spawn_enemy(parent)
	p.progress = 6.0
	p.pos = MatchSim.path_point(p.path, 6.0)
	s._hit(null, p, 1000.0)
	var kids := s.alive_enemies().filter(func(e): return e.data == child)
	expect_eq(kids.size(), 2, "SPLIT spawns two children")
	expect(kids[0].progress > 5.0, "children appear where the parent fell")
	expect(Enums.TraitKind.SPLIT in fired, "SPLIT signal")
	# REGEN
	var r := _unit(Enums.TargetClass.MELEE, 100, 0, 0.0)
	r.traits = [_trait(Enums.TraitKind.REGEN, 10.0)] as Array[UnitTrait]
	var ru := s.spawn_enemy(r)
	ru.hp = 50.0
	_run_for(s, 1.0)
	expect(ru.hp >= 59.0 and ru.hp <= 61.0, "REGEN 10 HP/s (got %.1f)" % ru.hp)
	# BERSERK below 50 %
	var bz := _unit(Enums.TargetClass.MELEE, 100, 40, 1.0)
	var bt := _trait(Enums.TraitKind.BERSERK, 0.5)
	bt.power = 0.5
	bz.traits = [bt] as Array[UnitTrait]
	var bu := s.spawn_enemy(bz)
	s.step(DT)
	expect(not bu.berserk, "no berserk at full HP")
	bu.hp = 40.0
	s.step(DT)
	expect(bu.berserk and is_equal_approx(bu.attack, 60.0) and is_equal_approx(bu.move_speed, 1.25), "BERSERK +50 %% attack, +25 %% speed")


func _test_traits_heal_armor_burn() -> void:
	# HEAL_AURA heals a wounded ally in range.
	var healer := _unit(Enums.TargetClass.MELEE, 100, 0, 0.0)
	var aura := _trait(Enums.TraitKind.HEAL_AURA, 20.0)
	aura.radius = 2.0
	aura.interval = 2.0
	healer.traits = [aura] as Array[UnitTrait]
	var s := _sim(_ws())
	var h := s.spawn_enemy(healer)
	var ally := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100, 0, 0.0))
	ally.hp = 50.0
	_run_for(s, 1.1)
	expect_eq(ally.hp, 70.0, "HEAL_AURA heals 20 after its first charge")
	_run_for(s, 1.0)
	expect_eq(ally.hp, 70.0, "HEAL_AURA waits for its interval")
	# ARMORED: towers deal half damage, units full.
	var armored := _unit(Enums.TargetClass.MELEE, 1000, 0, 0.0)
	armored.traits = [_trait(Enums.TraitKind.ARMORED, 0.5)] as Array[UnitTrait]
	var a := s.spawn_enemy(armored)
	var tower := _test_tower(s, 100)
	s._hit(tower, a, 100.0)
	expect_eq(a.hp, 950.0, "ARMORED halves tower damage")
	s._hit(h, a, 100.0)
	expect_eq(a.hp, 850.0, "ARMORED does not reduce unit damage")
	# BURN: the burner's hits leave damage over time.
	var burner := _unit(Enums.TargetClass.MELEE, 100, 1, 0.0)
	var burn := _trait(Enums.TraitKind.BURN, 10.0)
	burn.duration = 2.0
	burner.traits = [burn] as Array[UnitTrait]
	var bu := s.spawn_enemy(burner)
	var s2 := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 2, 0, 1000)])
	var hero := s2.deploy_hero("w", Vector2i(5, 2))
	var b2 := s2.spawn_enemy(burner)
	s2._hit(b2, hero, 0.0)
	var hp0 := hero.hp
	expect(hero.burn_left > 0.0, "BURN applied on hit")
	b2.alive = false   # only the burn should hurt now
	_run_for(s2, 2.5)
	expect(hp0 - hero.hp >= 19.0 and hp0 - hero.hp <= 21.0, "BURN 10/s for 2 s (lost %.1f)" % (hp0 - hero.hp))
	expect_eq(hero.burn_left <= 0.0, true, "burn wears off")
	bu.alive = false


func _test_traits_stealth_raise() -> void:
	# STEALTH: a tower ignores it until it is hit or blocked.
	var sneaky := _unit(Enums.TargetClass.MELEE, 1000, 0, 0.0)
	sneaky.traits = [_trait(Enums.TraitKind.STEALTH)] as Array[UnitTrait]
	var s := _sim(_ws())
	var tower := _test_tower(s, 100)
	var e := s.spawn_enemy(sneaky)
	e.progress = 7.0
	e.pos = Vector2(7, 2)
	_run_for(s, 1.5)
	expect_eq(e.hp, 1000.0, "tower cannot see a stealthed enemy")
	s._hit(null, e, 1.0)
	expect(not e.stealthed(), "damage reveals")
	_run_for(s, 1.5)
	expect(e.hp < 999.0, "tower fires once revealed")
	expect(tower.alive, "tower alive")
	var e2 := s.spawn_enemy(sneaky)
	s._hit(e2, tower, 0.0)
	expect(not e2.stealthed(), "striking reveals")
	# RAISE_DEAD: an ally dying near the necromancer rises again (once per cooldown).
	var necro := _unit(Enums.TargetClass.RANGED, 300, 0, 0.0)
	var raise := _trait(Enums.TraitKind.RAISE_DEAD)
	raise.radius = 3.0
	raise.interval = 10.0
	necro.traits = [raise] as Array[UnitTrait]
	var grunt := _unit(Enums.TargetClass.MELEE, 100, 0, 0.0)
	grunt.id = "grunt"
	var s2 := _sim(_ws())
	s2.spawn_enemy(necro)
	var g1 := s2.spawn_enemy(grunt)
	var g2 := s2.spawn_enemy(grunt)
	s2._hit(null, g1, 1000.0)
	var risen := s2.alive_enemies().filter(func(x): return x.raised)
	expect_eq(risen.size(), 1, "RAISE_DEAD raises the fallen")
	expect(risen.size() == 1 and is_equal_approx(risen[0].hp, 50.0) and risen[0].bounty == 0, "risen copy: half HP, no bounty")
	s2._hit(null, g2, 1000.0)
	expect_eq(s2.alive_enemies().filter(func(x): return x.raised).size(), 1, "cooldown: second death stays dead")
	s2._hit(null, risen[0], 1000.0)
	expect_eq(s2.alive_enemies().filter(func(x): return x.raised).size(), 0, "the risen do not rise twice")


# --- M9 systems -----------------------------------------------------------------
func _hero_ability(kind: int, power: float) -> AbilityData:
	var a := AbilityData.new()
	a.id = "a_%d" % kind
	a.kind = kind
	a.power = power
	a.radius = 0.0
	a.cooldown = 1.0
	return a


func _test_dive() -> void:
	var dive := _hero_ability(Enums.AbilityKind.DIVE, 0.25)
	dive.max_stacks = 5
	dive.self_cost = 0.12
	var e := _hero("w", Enums.Placement.PATH, 2, 100, 1000)
	e["abilities"] = [dive]
	var s := _sim(_ws(), [e])
	var u := s.deploy_hero("w", Vector2i(5, 2))
	s.phase = MatchSim.Phase.RUNNING
	s.heroes["w"]["ability_cd"][0] = 0.0   # skills start half charged
	expect(s.trigger_hero_ability("w"), "first dive")
	expect(is_equal_approx(u.effective_attack(), 125.0), "+25 % per stack")
	expect(is_equal_approx(u.hp, 880.0), "a dive costs 12 % of max HP")
	s.heroes["w"]["ability_cd"][0] = 0.0
	s.trigger_hero_ability("w")
	expect(is_equal_approx(u.effective_attack(), 150.0), "stacks add up")
	s.retreat(u)
	s.heroes["w"]["cooldown_left"] = 0.0
	s.resource = 50.0
	u = s.deploy_hero("w", Vector2i(5, 2))
	expect(u != null and is_equal_approx(u.effective_attack(), 150.0), "stacks last for the whole map")
	for i in 3:
		s.heroes["w"]["ability_cd"][0] = 0.0
		u.hp = 50.0
		expect(s.trigger_hero_ability("w"), "dive %d" % (i + 3))
		expect(is_equal_approx(u.hp, 1.0), "a dive never kills")
	s.heroes["w"]["ability_cd"][0] = 0.0
	expect(not s.hero_ability_ready("w"), "at most 5 stacks")
	expect(is_equal_approx(u.effective_attack(), 225.0), "full depth")


func _test_lifesteal() -> void:
	var blade := _hero_ability(Enums.AbilityKind.STRIKE, 4.0)
	blade.lifesteal = 0.5
	var e := _hero("w", Enums.Placement.PATH, 2, 100, 1000)
	e["abilities"] = [blade]
	var s := _sim(_ws(), [e])
	var u := s.deploy_hero("w", Vector2i(5, 2))
	s.phase = MatchSim.Phase.RUNNING
	s.heroes["w"]["ability_cd"][0] = 0.0   # skills start half charged
	u.hp = 300.0
	expect(not s.trigger_hero_ability("w"), "no target, no strike")
	expect(s.hero_ability_ready("w"), "and no cooldown spent")
	var foe := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 5000, 0, 0.0))
	foe.pos = Vector2(5, 2)
	expect(s.trigger_hero_ability("w"), "strike with a target")
	expect(is_equal_approx(foe.hp, 4600.0), "four times the attack")
	expect(is_equal_approx(u.hp, 500.0), "half of the damage heals")


func _test_growth_and_overload() -> void:
	var e := _hero("lili", Enums.Placement.EDGE, 0, 100, 1000)
	var h: HeroData = e["data"]
	h.wave_growth = 0.1
	h.wave_growth_max = 0.25
	h.overload_waves = 2
	h.overload_power = 0.5
	h.overload_radius = 1.5
	h.overload_interval = 1.0
	var waves: Array[WaveData] = []
	for i in 5:
		waves.append(WaveData.new())
	var s := _sim(_ws(waves), [e, _hero("w", Enums.Placement.PATH, 2, 0, 1000)])
	var started := []
	s.hero_overload.connect(func(_u, first): if first: started.append(1))
	var u := s.deploy_hero("lili", Vector2i(5, 1))
	var ally := s.deploy_hero("w", Vector2i(5, 2))
	s.call_next_wave()
	expect(is_equal_approx(u.effective_attack(), 110.0), "+10 % per wave")
	expect(not u.overloaded(), "not yet overloaded")
	s.call_next_wave()
	expect(u.overloaded() and started.size() == 1, "overloaded after two waves, reported once")
	s.call_next_wave()
	expect(is_equal_approx(u.effective_attack(), 125.0), "growth is capped")
	ally.hp = 100.0
	s._tick_overload(u, 5.0)
	expect(ally.hp < 100.0, "overload hurts allies nearby")
	for i in 5:
		s._tick_overload(u, 5.0)
	expect(ally.alive and is_equal_approx(ally.hp, 1.0), "but never kills a hero")
	expect(is_equal_approx(u.hp, u.max_hp), "she does not hurt herself")
	s.retreat(u)
	s.heroes["lili"]["cooldown_left"] = 0.0
	s.resource = 50.0
	u = s.deploy_hero("lili", Vector2i(5, 1))
	expect(u != null and is_equal_approx(u.effective_attack(), 100.0) and not u.overloaded(), "a retreat resets everything")


func _test_boss_transformation() -> void:
	var second := _phase(0.5, [] as Array[BossAbility])
	second.form_name_key = "UNIT_DRC_LEVIATHAN_NAME"
	var data := _boss([_phase(1.0, [] as Array[BossAbility]), second] as Array[BossPhase], 1000, 0.0)
	data.flees = true
	var ws := _ws([WaveData.new()] as Array[WaveData])
	ws.victory = Enums.Victory.KILL_BOSS
	var s := _sim(ws)
	s.call_next_wave()
	var reasons := []
	s.unit_removed.connect(func(_u, why): reasons.append(why))
	var b := s.spawn_enemy(data)
	expect_eq(b.display_name_key(), data.name_key, "first form keeps its name")
	b.hp = 400.0
	s.step(DT)
	expect_eq(b.display_name_key(), "UNIT_DRC_LEVIATHAN_NAME", "second form has a new name")
	s._hit(null, b, 9999.0)
	expect_eq(reasons, ["fled"], "the boss flees instead of dying")
	s.step(DT)
	expect(s.phase == MatchSim.Phase.ENDED and s.result()["victory"], "a fled boss counts as defeated")


func _test_no_stalemates() -> void:
	# A shooter stands for a while, then advances into the blocker while shooting.
	var s := _sim(_ws(), [_hero("w", Enums.Placement.PATH, 2, 0, 100000)])
	var hero := s.deploy_hero("w", Vector2i(8, 2))
	s.phase = MatchSim.Phase.RUNNING
	var shooter := s.spawn_enemy(_unit(Enums.TargetClass.RANGED, 300, 10, 1.0, 3.0, true))
	_run_for(s, 14.0)
	expect(shooter.progress > 4.5 and shooter.progress < 5.5, "stops at its range first (%.1f)" % shooter.progress)
	_run_for(s, 14.0)
	expect(shooter.blocked_by == hero, "then walks into the line")
	# A boss stops summoning while enough of its minions live.
	var minion := _unit(Enums.TargetClass.MELEE, 5000, 0, 0.0)
	var summon := _ability(Enums.BossAbilityKind.SUMMON, 1.0, 0.0)
	summon.summon_unit = minion
	summon.summon_count = 2
	s = _sim(_ws())
	s.phase = MatchSim.Phase.RUNNING
	s.spawn_enemy(_boss([_phase(1.0, [summon] as Array[BossAbility])] as Array[BossPhase], 5000, 0.0))
	_run_for(s, 20.0)
	expect_eq(s.alive_enemies().size(), 7, "one boss and at most three summons at a time")
	# Waiting in the queue behind a full line it calls no more until its minions are gone.
	s = _sim(_ws(), [_hero("w", Enums.Placement.PATH, 1, 0, 100000)])
	hero = s.deploy_hero("w", Vector2i(5, 2))
	s.phase = MatchSim.Phase.RUNNING
	var front := s.spawn_enemy(minion)
	front.progress = 4.6
	_run_for(s, 0.5)
	var boss := s.spawn_enemy(_boss([_phase(1.0, [summon] as Array[BossAbility])] as Array[BossPhase], 5000, 0.0))
	boss.progress = 4.4
	boss.pos = MatchSim.path_point(boss.path, boss.progress)
	_run_for(s, 10.0)
	expect(hero != null and front.blocked_by == hero and boss.queued_at == hero, "the boss waits behind its minion")
	expect_eq(s.alive_enemies().size(), 4, "a waiting boss does not feed the line")
	# A hero with little block still engages a heavy enemy instead of holding it off forever.
	var heavy := _unit(Enums.TargetClass.MELEE, 300, 10)
	heavy.block_weight = 3
	s = _sim(_ws(), [_hero("w", Enums.Placement.PATH, 1, 100, 100000)])
	hero = s.deploy_hero("w", Vector2i(5, 2))
	s.phase = MatchSim.Phase.RUNNING
	var first := s.spawn_enemy(heavy)
	var second := s.spawn_enemy(heavy)
	first.progress = 0.6
	_run_for(s, 5.0)
	expect(first.blocked_by == hero and second.blocked_by == null, "one heavy enemy at a time")
	_run_for(s, 15.0)
	expect(not first.alive and not second.alive and s.leaks == 0, "both are fought, none leaks")


func _test_blood_rage() -> void:
	var e := _hero("i", Enums.Placement.PATH)
	e["data"].blood_rage = 0.8
	var s := _sim(_ws(), [e, _hero("n", Enums.Placement.PATH)])
	s.resource = 99.0
	var u := s.deploy_hero("i", Vector2i(5, 2))
	expect(is_equal_approx(u.effective_attack(), 100.0), "no bonus at full HP")
	u.hp = u.max_hp * 0.5
	expect(is_equal_approx(u.effective_attack(), 140.0), "half HP: half of the bonus")
	u.hp = u.max_hp
	expect(is_equal_approx(u.effective_attack(), 100.0), "healing cools the blood")
	var plain := s.deploy_hero("n", Vector2i(8, 2))
	plain.hp = 1.0
	expect(is_equal_approx(plain.effective_attack(), 100.0), "other heroes have no fire blood")
	# troops share the rule, the same unit as an enemy does not
	var d := _unit(Enums.TargetClass.MELEE, 400, 50)
	d.blood_rage = 0.4
	var foe := s.spawn_enemy(d)
	foe.hp = 1.0
	expect(is_equal_approx(foe.effective_attack(), 50.0), "enemies have no fire blood")
	var b := BarracksData.new()
	b.id = "b"
	b.unit = d
	b.squad_size = 1
	b.max_hp = 500
	expect(s.build(b, Vector2i(3, 1)) != null, "barracks built")
	s.phase = MatchSim.Phase.RUNNING
	s.step(DT)
	var troops := s.alive_defenders().filter(func(x): return x.kind == SimUnit.Kind.TROOP)
	expect(not troops.is_empty() and is_equal_approx(troops[0].blood_rage, 0.4), "own troops carry it")


func _test_dracul_form() -> void:
	var a := AbilityData.new()
	a.id = "dracul"
	a.kind = Enums.AbilityKind.FORM
	a.power = 1.0
	a.radius = 1.5
	a.duration = 3.0
	a.lifesteal = 0.5
	a.charge_kills = 2
	var e := _hero("i", Enums.Placement.PATH, 3, 100)
	e["abilities"] = [a]
	# a wave that never arrives keeps the match running
	var later := WaveData.new()
	var g := SpawnGroup.new()
	g.unit = _unit(Enums.TargetClass.MELEE)
	g.count = 1
	g.delay = 99999.0
	later.groups.append(g)
	var s := _sim(_ws([later] as Array[WaveData]), [e])
	s.call_next_wave()
	s.resource = 99.0
	s.phase = MatchSim.Phase.RUNNING
	var early := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 10, 0))
	s._hit(null, early, 999.0)
	var u := s.deploy_hero("i", Vector2i(5, 2))
	expect(not s.hero_ability_ready("i", 0), "starts empty, kills before she stood here do not count")
	_run_for(s, 20.0)
	expect(not s.hero_ability_ready("i", 0), "time does not charge it")
	for i in 2:
		s._hit(null, s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 10, 0)), 999.0)
	expect(s.hero_ability_ready("i", 0), "two kills charge it")
	s.trigger_hero_ability("i", 0)
	expect(u.form == a and is_equal_approx(u.effective_attack(), 200.0), "the dragon breaks out")
	expect(not s.hero_ability_ready("i", 0) and int(s.heroes["i"]["charge"]) == 0, "charge is used up")
	u.hp = 500.0
	var first := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 5000, 0))
	var second := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 5000, 0))
	first.progress = 4.4
	second.progress = 4.3
	_run_for(s, 1.5)
	expect(first.hp < 5000.0 and second.hp < 5000.0, "every hit also hits the neighbours")
	expect(u.hp > 500.0, "every hit heals")
	s._hit(null, s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 10, 0)), 999.0)
	expect_eq(int(s.heroes["i"]["charge"]), 0, "kills during the form do not charge it")
	_run_for(s, 2.0)
	expect(u.form == null and u.effective_attack() < 101.0, "then it is over")


func _test_boss_escorts() -> void:
	# Two bosses in different waves: only the last one ends the map.
	var friend := _boss([_phase(1.0, [] as Array[BossAbility])] as Array[BossPhase], 1000, 0.0)
	var main := _boss([_phase(1.0, [] as Array[BossAbility])] as Array[BossPhase], 1000, 0.0)
	var waves: Array[WaveData] = []
	for d in [friend, main]:
		var g := SpawnGroup.new()
		g.unit = d
		g.count = 1
		var w := WaveData.new()
		w.groups.append(g)
		w.next_delay = 1000.0
		waves.append(w)
	var ws := _ws(waves)
	ws.victory = Enums.Victory.KILL_BOSS
	var s := _sim(ws)
	s.call_next_wave()
	_run_for(s, 1.0)
	expect_eq(s.alive_bosses().size(), 1, "the friend comes first")
	s._hit(null, s.alive_bosses()[0], 99999.0)
	_run_for(s, 1.0)
	expect(s.phase != MatchSim.Phase.ENDED, "a boss of a later wave is still to come")
	s.call_next_wave()
	_run_for(s, 1.0)
	s._hit(null, s.alive_bosses()[0], 99999.0)
	_run_for(s, 1.0)
	expect(s.phase == MatchSim.Phase.ENDED and s.result()["victory"], "the last boss ends the map")
	# Both at the same time.
	s = _sim(ws)
	s.call_next_wave()
	s.call_next_wave()
	_run_for(s, 1.0)
	expect_eq(s.alive_bosses().size(), 2, "both bosses on the field")
	s._hit(null, s.alive_bosses()[0], 99999.0)
	_run_for(s, 1.0)
	expect(s.phase != MatchSim.Phase.ENDED, "one of two bosses is not enough")


func _test_enemy_strength() -> void:
	var ws := _ws()
	ws.enemy_strength = 1.5
	var s := _sim(ws, [_hero("h", Enums.Placement.PATH)])
	s.enemy_hp_mult = 2.0
	var u := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100, 10))
	expect(is_equal_approx(u.max_hp, 300.0) and is_equal_approx(u.hp, 300.0), "map strength multiplies with the difficulty")
	expect(is_equal_approx(u.effective_attack(), 15.0), "attack grows with the map strength")
	expect(is_equal_approx(s.deploy_hero("h", Vector2i(5, 2)).effective_attack(), 100.0), "own heroes are not affected")


# --- M11: fire spirits, player fire, guests who arrive mid-match -----------------
# A running match whose only wave never arrives.
func _open_match(entries: Array, ws: WaveSet = null) -> MatchSim:
	var later := WaveData.new()
	var g := SpawnGroup.new()
	g.unit = _unit(Enums.TargetClass.MELEE)
	g.count = 1
	g.delay = 99999.0
	later.groups.append(g)
	if ws == null:
		ws = _ws([later] as Array[WaveData])
	var s := _sim(ws, entries)
	s.call_next_wave()
	s.resource = 99.0
	return s


func _spirits(s: MatchSim) -> Array:
	return s.units.filter(func(u): return u.alive and u.spirit)


func _test_fire_spirits() -> void:
	var melee := _unit(Enums.TargetClass.MELEE, 200, 30)
	var ranged := _unit(Enums.TargetClass.RANGED, 100, 30)
	ranged.is_ranged = true
	ranged.block_capacity = 0
	var entries := [_hero("p", Enums.Placement.PATH), _hero("e", Enums.Placement.EDGE, 0), _hero("r", Enums.Placement.PATH)]
	var s := _open_match(entries)
	s.ws.spirit_melee = melee
	s.ws.spirit_ranged = ranged
	s.ws.spirit_time = 2.0
	s.ws.spirit_growth = 0.0
	var p := s.deploy_hero("p", Vector2i(5, 2))
	s.retreat(s.deploy_hero("r", Vector2i(8, 2)))
	expect(_spirits(s).is_empty(), "a retreat leaves no spirit")
	s._hit(null, p, 99999.0)
	var got := _spirits(s)
	expect_eq(got.size(), 1, "a fallen hero leaves a spirit")
	expect(got[0].data == melee and got[0].can_block() and got[0].pos == Vector2(5, 2), "on the path it blocks where he fell")
	expect_eq(s.heroes["p"]["hp"], 0, "the hero himself stays fallen")
	s._hit(null, got[0], 99999.0)
	expect(_spirits(s).is_empty(), "a spirit leaves no spirit")
	var edge: Vector2i = s.layout.deploy_edge_cells[0]
	s._hit(null, s.deploy_hero("e", edge), 99999.0)
	got = _spirits(s)
	expect(got.size() == 1 and got[0].data == ranged and not got[0].can_block(), "at the edge it shoots")
	_run_for(s, 2.2)
	expect(_spirits(s).is_empty(), "it burns out")
	for i in MatchSim.MAX_SPIRITS + 3:
		var t := s._make_unit(melee, SimUnit.Kind.TROOP, Enums.Side.PLAYER, 1.0)
		s._add_unit(t)
		s._kill(t)
	expect_eq(_spirits(s).size(), MatchSim.MAX_SPIRITS, "never more than the cap")
	s._kill(s.spawn_enemy(_unit(Enums.TargetClass.MELEE)))
	expect_eq(_spirits(s).size(), MatchSim.MAX_SPIRITS, "enemies leave none")
	var plain := _open_match([_hero("p", Enums.Placement.PATH)])
	plain._hit(null, plain.deploy_hero("p", Vector2i(5, 2)), 99999.0)
	expect_eq(plain.alive_defenders().size(), 0, "other campaigns have no spirits")


func _test_player_fire() -> void:
	var e := _hero("f", Enums.Placement.PATH)
	e["data"].burn_power = 0.5
	e["data"].burn_time = 3.0
	var s := _open_match([e])
	var u := s.deploy_hero("f", Vector2i(5, 2))
	var foe := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 5000, 0))
	s._hit(u, foe, 100.0)
	expect(is_equal_approx(foe.burn_dps, 50.0) and is_equal_approx(foe.burn_left, 3.0), "hits set fire to the enemy")
	var before := foe.hp
	for i in 30:
		s._tick_burn(foe, 0.1)
	expect(is_equal_approx(before - foe.hp, 150.0), "burns for its share of the attack (%.1f)" % (before - foe.hp))
	expect(foe.burn_dps == 0.0, "then it is out")
	# towers
	var t := TowerData.new()
	t.id = "bowl"
	t.burn_power = 1.0
	t.burn_time = 2.0
	var b := s.build(t, s.layout.build_slots[0])
	s._hit(b, foe, 20.0)
	expect(is_equal_approx(foe.burn_dps, 20.0), "towers burn too")
	# abilities, with a price for the caster
	var ab := AbilityData.new()
	ab.kind = Enums.AbilityKind.STRIKE
	ab.radius = 30.0
	ab.power = 1.0
	ab.burn_power = 2.0
	ab.burn_time = 4.0
	ab.self_cost = 0.25
	u.hp = u.max_hp
	s._apply_ability(u, ab, u.pos, 100.0, null)
	expect(is_equal_approx(foe.burn_dps, 200.0), "an ability can set fire")
	expect(is_equal_approx(u.hp, u.max_hp * 0.75), "and cost the caster HP")
	# spreading: only when the burning enemy dies, only to its neighbours
	s._kill(foe)
	var a := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100, 0))
	var near := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 1000, 0))
	var far := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 1000, 0))
	a.pos = Vector2(4, 2)
	near.pos = Vector2(4.8, 2)
	far.pos = Vector2(9, 2)
	s._ignite(a, 400.0, 0.5)
	s._tick_burn(a, 0.5)
	expect(not a.alive, "fire kills")
	expect(near.burn_dps > 0.0 and far.burn_dps == 0.0, "and jumps to the neighbours")
	# ashes cannot be raised
	var caller := _unit(Enums.TargetClass.MELEE, 1000, 0)
	var raise := UnitTrait.new()
	raise.kind = Enums.TraitKind.RAISE_DEAD
	raise.radius = 50.0
	raise.interval = 0.0
	caller.traits = [raise] as Array[UnitTrait]
	var s2 := _open_match([])
	s2.spawn_enemy(caller)
	var burning := s2.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100, 0))
	s2._ignite(burning, 10.0, 5.0)
	s2._kill(burning)
	expect_eq(s2.alive_enemies().size(), 1, "the burning dead stay dead")
	s2._kill(s2.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100, 0)))
	expect_eq(s2.alive_enemies().size(), 2, "the others are raised")


func _test_guests_arrive() -> void:
	var early := _hero("a", Enums.Placement.PATH)
	var late := _hero("l", Enums.Placement.PATH)
	early["guest"] = true
	late["guest"] = true
	var waves: Array[WaveData] = []
	for i in 2:
		var w := WaveData.new()
		var g := SpawnGroup.new()
		g.unit = _unit(Enums.TargetClass.MELEE)
		g.count = 1
		g.delay = 9999.0
		w.groups.append(g)
		waves.append(w)
	waves[1].guests_arrive = ["l"] as Array[String]
	var s := _open_match([early, late], _ws(waves))
	var came := []
	s.guests_arrived.connect(func(ids): came.append_array(ids))
	expect(s.deploy_hero("a", Vector2i(5, 2)) != null, "the other guest is there from the start")
	expect_eq(s.can_deploy_hero("l", Vector2i(8, 2)), MatchSim.DeployError.FALLEN, "he is still on his way")
	s.resource = 0.0
	s.call_next_wave()
	expect_eq(came, ["l"], "he arrives with his wave")
	expect(s.deploy_hero("l", Vector2i(8, 2)) != null, "and can be deployed at once, even without resource")


# Two opponents that both fall must not keep each other in memory.
func _test_fallen_are_freed() -> void:
	var s := _open_match([_hero("a", Enums.Placement.PATH)])
	var hero: SimUnit = s.deploy_hero("a", Vector2i(5, 2))
	var foe := s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100000))
	foe.progress = 5.0
	foe.pos = MatchSim.path_point(foe.path, 5.0)
	for i in 100:
		s.step(DT)
	expect(foe.hp < foe.max_hp and hero.hp < hero.max_hp, "both have struck")
	var refs := [weakref(hero), weakref(foe)]
	s._kill(foe)
	s._kill(hero)
	s.step(DT)
	hero = null
	foe = null
	expect(refs[0].get_ref() == null and refs[1].get_ref() == null, "the fallen are freed")


func _test_clock() -> void:
	for fps in [30, 60, 144]:
		var c := SimClock.new()
		var steps := 0
		for i in fps * 10:
			c.add(1.0 / fps)
			while c.take():
				steps += 1
		expect(absi(steps - 300) <= 1, "30 steps a second at %d FPS (got %d in 10 s)" % [fps, steps])
	var fast := SimClock.new()
	var n := 0
	fast.add(5.0, 2.0)
	while fast.take():
		n += 1
	expect_eq(n, 6, "a hitch of five seconds costs six steps at 2x, not 300")
	fast.add(0.01)
	expect(absf(fast.alpha() - 0.3) < 0.01, "alpha is the share of the next step")


# The quick search must find exactly what a look at every unit finds.
func _test_line_ahead() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var hits := 0
	for run in 40:
		var ws := _ws()
		ws.layout.deploy_path_cells.append(Vector2i(4, 2))
		var s := _open_match([_hero("a", Enums.Placement.PATH), _hero("b", Enums.Placement.PATH)], ws)
		var heroes := [s.deploy_hero("a", Vector2i(4, 2)), s.deploy_hero("b", Vector2i(5, 2))]
		for h in heroes:
			h.holds_line = true
			h.block_capacity = 1
			var held := s.spawn_enemy(_unit(Enums.TargetClass.MELEE))
			held.progress = float(h.cell.x)
			held.blocked_by = h
			h.blocking.append(held)
		for i in 20:
			var e := s.spawn_enemy(_unit(Enums.TargetClass.MELEE))
			e.progress = snappedf(rng.randf_range(2.0, 6.0), 0.125)
			if rng.randf() < 0.4:
				e.queued_at = heroes[rng.randi() % 2]
		var line := {}
		for f in s.alive_enemies():
			if f.blocked_by != null or f.queued_at != null:
				s._join_line(line, f)
		for e in s.alive_enemies():
			var want: SimUnit = null
			for f in s.units:
				var gap := f.progress - e.progress
				if f == e or f.side != Enums.Side.ENEMY or f.path != e.path or gap < 0.0 or gap >= MatchSim.QUEUE_GAP:
					continue
				var holder := f.queued_at if f.queued_at != null else f.blocked_by
				if holder != null and holder.holds_line and not holder.can_take(e):
					want = holder
					break
			hits += int(want != null)
			if s._line_ahead(line, e) != want:
				expect(false, "same line-holder as the full search (run %d)" % run)
				return
	expect(hits > 100, "the comparison met enough queues (%d)" % hits)


func _test_unit_lists() -> void:
	var s := _open_match([])
	var a := s.spawn_enemy(_unit(Enums.TargetClass.MELEE))
	var before := s.alive_enemies()
	s.spawn_enemy(_unit(Enums.TargetClass.MELEE))
	expect_eq(before.size(), 1, "a list somebody is walking through stays as it was")
	expect_eq(s.alive_enemies().size(), 2, "the next one knows the newcomer")
	s._remove(a, "died")
	expect_eq(s.alive_enemies().size(), 1, "and who is gone")


# --- stages of the heroes ---------------------------------------------------
func _test_hero_stages() -> void:
	var s := _open_match([_hero("w", Enums.Placement.PATH, 2, 100, 1000)])
	var u := s.deploy_hero("w", Vector2i(5, 2))
	u.hp = 500.0
	var heard := []
	s.hero_upgraded.connect(func(x): heard.append(x.stage))
	expect_eq(s.hero_stage_cost(u), 8, "stage 2 costs 80 % of the deploy cost")
	s.resource = 7.0
	expect_eq(s.can_upgrade_hero(u), MatchSim.DeployError.COST, "too expensive")
	expect(not s.upgrade_hero(u) and u.stage == 1, "nothing happens without the resource")
	s.resource = 50.0
	expect(s.upgrade_hero(u), "stage 2")
	expect(is_equal_approx(u.max_hp, 1200.0) and is_equal_approx(u.attack, 120.0), "+20 %")
	expect(is_equal_approx(u.hp, 600.0), "HP ratio kept")
	expect_eq(s.resource_int(), 42, "paid")
	expect_eq(s.hero_stage_cost(u), 12, "stage 3 costs 120 %")
	expect(s.upgrade_hero(u), "stage 3")
	expect(is_equal_approx(u.max_hp, 1400.0) and is_equal_approx(u.attack, 140.0) and is_equal_approx(u.hp, 700.0), "+40 %")
	expect_eq(s.can_upgrade_hero(u), MatchSim.DeployError.MAX_LEVEL, "three stages")
	expect_eq(heard, [2, 3], "reported")
	expect_eq(int(s.result()["hero_hp"]["w"]), 500, "the bought HP stays in the match")
	s.resource = 0.0
	expect_eq(s.retreat(u), int(floor((10 + 8 + 12) * s.ws.retreat_refund_ratio)), "refund of everything paid")
	expect_eq(int(s.heroes["w"]["hp"]), 500, "back to the HP without stages")
	s.heroes["w"]["cooldown_left"] = 0.0
	s.resource = 99.0
	u = s.deploy_hero("w", Vector2i(5, 2))
	expect(u.stage == 1 and is_equal_approx(u.max_hp, 1000.0) and u.stage_paid == 0, "a retreat costs the stages")
	s.upgrade_hero(u)
	s._hit(null, u, 99999.0)
	expect_eq(int(s.heroes["w"]["hp"]), 0, "the fallen stay fallen")
	expect_eq(s.can_upgrade_hero(u), MatchSim.DeployError.UNKNOWN, "no stages for the dead")


# A real hero on the field with this stage, and the match around it.
func _staged(id: String, stage: int, others: Array = []) -> Array:
	var h := ContentDB.get_hero(id)
	var st := Progression.hero_stats(h, 1, Enums.TransformState.NONE, {})
	var s := _open_match([{ "id": id, "data": h, "stats": st, "hp": st["max_hp"], "abilities": [h.ability] }] + others)
	var u := s.deploy_hero(id, Vector2i(5, 2) if h.placement == Enums.Placement.PATH else Vector2i(5, 1))
	while u.stage < stage:
		s.resource = 99.0
		s.upgrade_hero(u)
	s.resource = 20.0
	return [s, u]


func _dummy(s: MatchSim, at := Vector2(5, 2), hp := 100000, threat := 1.0, atk := 0) -> SimUnit:
	var d := _unit(Enums.TargetClass.MELEE, hp, atk, 0.0)
	d.threat = threat
	var e := s.spawn_enemy(d)
	e.progress = at.x
	e.pos = at
	return e


# Runs the same probe on stage 2 and 3: probe(sim, hero) -> number.
func _both(id: String, probe: Callable, others: Array = []) -> Array:
	var out := []
	for stage in [2, 3]:
		var m := _staged(id, stage, others)
		out.append(probe.call(m[0], m[1]))
	return out


func _ratio(got: Array, want2: float, want3: float, what: String) -> void:
	expect(absf(got[0] - want2) < 0.001 and absf(got[1] - want3) < 0.001, "%s: got %s, wanted %s / %s" % [what, str(got), want2, want3])


func _test_stage_bonuses() -> void:
	# every hero carries a bonus, every kind is used
	var kinds := {}
	for h in ContentDB.heroes.values():
		expect(h.passive != null, "%s has a stage bonus" % h.id)
		if h.passive != null:
			kinds[h.passive.kind] = true
	expect_eq(kinds.size(), Enums.PassiveKind.size(), "every kind of bonus has a hero")
	for pair in [["zir_etrusial", "aza_etrusial"], ["zir_liliana", "aza_liliana"]]:
		expect_eq(ContentDB.get_hero(pair[0]).passive, ContentDB.get_hero(pair[1]).passive, "one person, one bonus")

	for id in ["zir_mender", "zir_myth"]:   # fire
		var share := 0.12 if id == "zir_mender" else 0.2
		_ratio(_both(id, func(s, u):
			var e := _dummy(s)
			s._hit(u, e, 100.0)
			return e.burn_dps if e.burn_left > 2.9 else 0.0), 0.0, 100.0 * share, "burn of " + id)
	_ratio(_both("zir_warden", func(_s, u): return u.block_capacity), 3, 4, "Thorgrimm holds one more")
	_ratio(_both("zir_archer", func(s, u):
		var e := _dummy(s, Vector2(5, 2), 10)
		s._hit(u, e, 500.0)
		return s.resource - 20.0), 2, 3, "Kessa's head money")   # bounty 2
	# Egon: melee hits only, about one in five
	for stage in [2, 3]:
		var m := _staged("zir_bladesinger", stage)
		var s: MatchSim = m[0]
		var melee := _dummy(s)
		var shooter := s.spawn_enemy(_unit(Enums.TargetClass.RANGED, 100, 0, 0.0, 3.0, true))
		var missed := [0]
		s.hit_dodged.connect(func(_u): missed[0] += 1)
		for i in 1000:
			m[1].hp = m[1].max_hp
			s._hit(melee, m[1], 50.0)
		var near: int = missed[0]
		for i in 200:
			m[1].hp = m[1].max_hp
			s._hit(shooter, m[1], 50.0)
		expect(near == 0 if stage == 2 else near > 150 and near < 250, "Egon dodges a fifth (stage %d: %d of 1000)" % [stage, near])
		expect_eq(missed[0], near, "but no shots")
	var wounded := func(ratio: float): return func(s, u):
		var e := _dummy(s)
		var full: float = s._hit(u, e, 100.0)
		e.hp = e.max_hp * ratio
		return s._hit(u, e, 100.0) / full
	_ratio(_both("zir_etrusial", wounded.call(0.25)), 1.0, 1.5, "Etrusial executes")
	_ratio(_both("zir_etrusial", wounded.call(0.35)), 1.0, 1.0, "but only the nearly dead")
	_ratio(_both("zir_liliana", func(_s, u):
		u.waves_on_field = 7
		var at7: bool = u.overloaded()
		u.waves_on_field = 8
		return 7.0 if at7 else (8.0 if u.overloaded() else 0.0)), 7, 8, "Liliana overloads later")
	_ratio(_both("gol_illya", func(s, u):
		u.hp = u.max_hp * 0.5
		s._hit(u, _dummy(s, Vector2(5, 2), 10), 500.0)
		return u.hp_ratio()), 0.5, 0.55, "Illya's bloodthirst")
	_ratio(_both("gol_grom", func(s, u):
		var near: SimUnit = s.deploy_hero("ally", Vector2i(5, 1))
		var base: float = near.effective_attack()
		var own: float = u.effective_attack()
		s._tick_passives()
		expect(is_equal_approx(u.effective_attack(), own), "a chieftain does not lead himself")
		var led: float = near.effective_attack() / base
		near.pos = Vector2(9, 1)
		s._tick_passives()
		expect(is_equal_approx(near.effective_attack(), base), "only next to him")
		near.pos = Vector2(5, 1)
		s._tick_passives()
		s.retreat(u)
		s._tick_passives()
		expect(is_equal_approx(near.effective_attack(), base), "gone with him")
		return led, [_hero("ally", Enums.Placement.EDGE, 0)]), 1.0, 1.15, "Grom leads")
	for kills in [1, 30]:
		_ratio(_both("gol_fala", func(s, u):
			var base: float = u.effective_attack()
			for i in kills:
				s._hit(u, _dummy(s, Vector2(5, 2), 10), 500.0)
			return u.effective_attack() / base), 1.0, 1.03 if kills == 1 else 1.45, "Grimm's hunger after %d" % kills)
	for threat in [1.0, 2.0]:
		_ratio(_both("gol_iskor", func(s, u): return s._hit(u, _dummy(s, Vector2(5, 2), 100000, threat), 100.0) / 100.0),
			1.0, 1.3 if threat >= 2.0 else 1.0, "Iskor hunts elites (threat %.0f)" % threat)
	_ratio(_both("gol_iskor", func(s, u):
		return s._hit(u, s.spawn_enemy(_boss([] as Array[BossPhase], 100000)), 100.0) / 100.0), 1.0, 1.3, "and bosses")
	_ratio(_both("gol_reithur", func(s, u):
		var e := _dummy(s)
		var stuns := 0
		for i in 10:
			u.cooldown = 0.0
			e.stun_left = 0.0
			s._tick_units(0.01)
			stuns += 1 if e.stun_left > 0.9 else 0
		return stuns), 0, 2, "Reithur stuns with every fifth blow")
	_ratio(_both("gol_arnora", func(s, _u):
		var e: SimUnit = s.spawn_enemy(_unit(Enums.TargetClass.MELEE, 100000, 0, 1.0))
		e.progress = 4.0
		e.pos = Vector2(4, 2)
		s._tick_passives()
		s._move(e, 0.1)
		var near: float = (e.progress - 4.0) / 0.1
		e.progress = 9.0
		e.pos = Vector2(9, 2)
		s._move(e, 0.1)
		expect(absf(e.progress - 9.1) < 0.001, "only near her")
		return near), 1.0, 0.85, "Arnora's icy air")
	_ratio(_both("gol_thora", func(s, u):
		var ally: SimUnit = s.deploy_hero("ally", Vector2i(5, 2))
		var base: float = ally.effective_attack()
		ally.hp = 500.0
		s._heal(u, ally, 10.0)
		var up: float = ally.effective_attack() / base
		u.stun_left = 99.0
		_run_for(s, 3.2)
		expect(is_equal_approx(ally.effective_attack(), base), "for three seconds")
		return up, [_hero("ally", Enums.Placement.PATH)]), 1.0, 1.15, "Thora's blood of the ancestors")
	_ratio(_both("aza_ardavan", func(s, u):
		var e := _dummy(s)
		var cold: float = s._hit(u, e, 100.0)   # this blow sets it on fire
		return s._hit(u, e, 100.0) / cold), 1.0, 1.25, "Ardavan against the burning")
	var reach: float = ContentDB.get_hero("aza_azagor").splash_radius
	_ratio(_both("aza_azagor", func(s, u):
		_dummy(s, Vector2(6, 2))
		var far := _dummy(s, Vector2(6.0 - reach * 1.3, 2))
		var target := Targeting.defender_target(u, s.alive_enemies(), s.rules)
		var other: SimUnit = far if target != far else s.alive_enemies()[0]
		u.cooldown = 0.0
		s._tick_units(0.01)
		return 1.0 if other.hp < other.max_hp else 0.0), 0.0, 1.0, "Azagor's wider blast")
	_ratio(_both("aza_nadarin", func(s, u):
		var e := _dummy(s)
		var dealt := []
		for i in 4:
			var before: float = e.hp
			u.cooldown = 0.0
			s._tick_units(0.01)
			dealt.append(before - e.hp)
		return dealt[3] / dealt[0]), 1.0, 2.0, "Nadarin's fourth throw")
	for ratio in [0.3, 0.9]:
		_ratio(_both("aza_kevthar", func(s, u):
			_dummy(s)
			u.hp = u.max_hp * ratio
			u.cooldown = 0.0
			s._tick_units(0.01)
			return u.attack_interval / u.cooldown), 1.0, 1.4 if ratio < 0.4 else 1.0, "Kevthar's last oath at %.0f %%" % (ratio * 100.0))
		_ratio(_both("aza_ibraham", func(s, u):
			var e := _dummy(s)
			u.hp = u.max_hp * ratio
			return s._hit(e, u, 200.0) / Targeting.damage(200.0, u.defense)), 1.0, 0.7 if ratio < 0.5 else 1.0, "Ibraham is tough at %.0f %%" % (ratio * 100.0))
	_ratio(_both("aza_shanyi", func(s, u):
		var ally: SimUnit = s.deploy_hero("ally", Vector2i(5, 2))
		ally.hp = 100.0
		u.stun_left = 99.0
		s._heal(u, ally, 100.0)
		_run_for(s, 5.0)
		return (ally.hp - 100.0) / 100.0, [_hero("ally", Enums.Placement.PATH)]), 1.0, 1.3, "Shanyi's warmth")


# The priestess fights on the path now; her flame heals as much as it did from the edge.
func _test_yskaria() -> void:
	var m := _staged("zir_mender", 1, [_hero("ally", Enums.Placement.EDGE, 0)])
	var s: MatchSim = m[0]
	var u: SimUnit = m[1]
	expect(u != null and not u.heals and u.block_capacity == 2, "on the path, holds two")
	var foes := [_dummy(s), _dummy(s), _dummy(s, Vector2(5.4, 2))]
	s._assign_blocks()
	expect_eq(u.blocking.size(), 2, "two are held")
	u.cooldown = 0.0
	s._tick_units(0.01)
	expect(foes.all(func(e): return e.hp < e.max_hp), "wide blows hit the neighbours too")
	var ally := s.deploy_hero("ally", Vector2i(5, 1))
	ally.hp = 100.0
	s.heroes["zir_mender"]["ability_cd"][0] = 0.0
	expect(s.trigger_hero_ability("zir_mender"), "mending flame")
	expect(absf(ally.hp - 100.0 - 70.0 * 2.5) < 2.0, "heals as before (%.0f)" % (ally.hp - 100.0))
	expect(absf(95.0 * ContentDB.get_hero("zir_mender").ability_myth.power - 70.0 * 4.0) < 2.0, "and so does the lantern")
