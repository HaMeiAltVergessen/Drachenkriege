# Plays every real WaveSet headless with a simple scripted defence (all non-myth
# heroes of the faction at story level 1, towers/barracks on every slot as the
# resource allows). Guards against broken content; prints outcomes as a rough
# balance probe. Only the first map must be winnable by this naive bot.
extends TestSuite

const DT := 1.0 / 30.0
const MAX_TIME := 900.0


func _run() -> void:
	tag = "CONTENT_SIM"
	for id in ContentDB.wavesets:
		var ws: WaveSet = ContentDB.wavesets[id]
		expect(ws.layout != null, "%s has a layout" % id)
		if ws.layout == null:
			continue
		var r := _play(ws)
		print("  %s: %s  lives %d/%d  kills %d  leaks %d  t=%ds  (hero level %d)" % [id, "WIN" if r["victory"] else "LOSS",
			r["lives"], ws.lives, r["kills"], r["leaks"], int(r["time"]), r["level"]] + ("  leaked: %s" % str(r["leaked"]) if not r["leaked"].is_empty() else ""))
		expect(r["time"] < MAX_TIME, "%s finishes" % id)
		if id == "zir_a1_01":
			expect(r["victory"], "first map must be winnable by the naive bot")
	# A new player owns only the starter hero: map 1 must be winnable with it + buildings.
	var start := _play(ContentDB.get_waveset("zir_a1_01"), ContentDB.get_faction("zireal").starter_hero_id)
	print("  zir_a1_01 (starter only): %s  lives %d  kills %d  leaks %d" % ["WIN" if start["victory"] else "LOSS", start["lives"], start["kills"], start["leaks"]])
	expect(start["victory"], "first map must be winnable with only the starter hero")


func _play(ws: WaveSet, only := "") -> Dictionary:
	# Story level the player has on this map = 1 + level-raising maps before it.
	var level := 1
	var owned_later: Array[String] = []
	for m in ContentDB.get_faction(ws.faction_id).all_maps():
		if m == ws:
			break
		if m.raises_hero_level:
			level += 1
	for m in ContentDB.wavesets.values():
		if m.reward_hero_id != "" and (m == ws or ContentDB.get_faction(ws.faction_id).all_maps().find(m) > ContentDB.get_faction(ws.faction_id).all_maps().find(ws)):
			owned_later.append(m.reward_hero_id)
	var entries := []
	for h in ContentDB.heroes_of(ws.faction_id):
		if h.tier == Enums.HeroTier.MYTH or h.id in owned_later or (only != "" and h.id != only):
			continue
		var st := Progression.hero_stats(h, level, 0, {})
		entries.append({ "id": h.id, "data": h, "stats": st, "hp": st["max_hp"], "abilities": [h.ability] if h.ability != null else [] })
	var sim := MatchSim.new()
	sim.setup(ws, entries, ContentDB.target_rules)
	sim.auto_tower_abilities = true
	var leaked := {}
	sim.unit_removed.connect(func(u, why):
		if why == "leaked":
			leaked[u.data.id] = int(leaked.get(u.data.id, 0)) + 1)
	var f := ContentDB.get_faction(ws.faction_id)
	var builds: Array = []
	builds.append_array(f.towers)
	builds.append_array(f.barracks)
	var t := 0.0
	while sim.phase != MatchSim.Phase.ENDED and t < MAX_TIME:
		_bot(sim, ws, builds)
		sim.step(DT)
		t += DT
	var r := sim.result()
	r["lives"] = sim.lives
	r["time"] = t
	r["level"] = level
	r["leaked"] = leaked
	sim.dispose()
	return r


func _bot(sim: MatchSim, ws: WaveSet, builds: Array) -> void:
	# Blockers first (path heroes), then edge heroes; buildings only once all heroes stand.
	var order: Array = sim.heroes.keys()
	order.sort_custom(func(a, b): return sim.heroes[a]["data"].placement < sim.heroes[b]["data"].placement)
	var waiting := false
	for id in order:
		var h: HeroData = sim.heroes[id]["data"]
		if sim.heroes[id]["unit"] != null:
			if sim.hero_ability_ready(id):
				sim.trigger_hero_ability(id)
			continue
		var cells: Array[Vector2i] = (ws.layout.deploy_path_cells if h.placement == Enums.Placement.PATH else ws.layout.deploy_edge_cells).duplicate()
		if h.placement == Enums.Placement.PATH:
			# like a player: block where the most routes share the tile
			cells.sort_custom(func(a, b): return _routes_through(ws.layout, a) > _routes_through(ws.layout, b))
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
	for c in ws.layout.build_slots:
		var data: Resource = builds[i % builds.size()]
		i += 1
		if sim.can_build(data, c) == MatchSim.DeployError.OK:
			sim.build(data, c)
	# spare resource goes into upgrades, towers first
	for b in sim.buildings:
		if b.is_tower and sim.can_upgrade(b) == MatchSim.DeployError.OK:
			sim.upgrade(b)
	for b in sim.buildings:
		if not b.is_tower and sim.can_upgrade(b) == MatchSim.DeployError.OK:
			sim.upgrade(b)


func _routes_through(l: MapLayout, c: Vector2i) -> int:
	var n := 0
	for p in l.paths:
		if c in p.cells:
			n += 1
	return n
