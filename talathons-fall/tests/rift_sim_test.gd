# The bot plays the endless map with a mixed team: every run must end, and the depth must
# grow with the ritual. Report: --steps=0,1,2 --seeds=n --team=0..2
extends "res://tests/content_sim_test.gd"

const LIMIT := 3600.0
const TEAMS := [
	["gol_fala", "zir_etrusial", "zir_bladesinger", "aza_azagor", "aza_shanyi", "gol_arnora"],
	["zir_warden", "gol_grom", "aza_kevthar", "zir_archer", "zir_mender", "aza_nadarin"],
	["zir_myth", "gol_illya", "aza_ardavan", "aza_azagor", "aza_shanyi", "zir_archer"],
]
const BUILDINGS := ["zir_ballista", "aza_fire_bowl", "gol_barracks_clan", "zir_barracks_spear"]


func _run() -> void:
	tag = "RIFT_SIM"
	var steps := [0, 2]
	var seeds := 1
	var teams := [0]
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--steps="):
			steps = Array(a.trim_prefix("--steps=").split(",")).map(func(s): return int(s))
		elif a.begins_with("--seeds="):
			seeds = int(a.trim_prefix("--seeds="))
		elif a.begins_with("--team="):
			teams = [int(a.trim_prefix("--team="))]
	var mean := {}
	for t in teams:
		for s in steps:
			var sum := 0.0
			for seed in seeds:
				var r := _rift(TEAMS[t], s, 100 + seed)
				sum += r["waves"]
				print("  team %d ascension %d seed %d: wave %d in %.1f min, kills %d, max %d enemies, blessings %d%s" % [t, s, seed, r["waves"],
					r["time"] / 60.0, r["kills"], r["max"], r["picks"], ("  ALLIANCE" if r["alliance"] else "") + "  leaked: " + ", ".join(PackedStringArray(r["leaks"]))])
				expect(r["ended"], "the run ends")
			mean[s] = sum / seeds
	if mean.has(0) and mean.has(2):
		expect(mean[2] > mean[0], "ascended heroes get deeper (%.0f, %.0f)" % [mean[0], mean[2]])


func _rift(team: Array, ascension: int, seed: int) -> Dictionary:
	var ws := ContentDB.rift
	var entries := []
	for id in team:
		var h := ContentDB.get_hero(id)
		var steps := mini(ascension, Enums.HeroTier.MYTH - h.tier)
		var abilities := []
		for a in [h.ability, h.ability_noble]:
			if a != null:
				abilities.append(Progression.ascended_ability(a, steps))
		if steps > 0 and h.tier + steps == Enums.HeroTier.MYTH:
			abilities.append(h.ability_myth)
		entries.append({ "id": id, "data": h, "abilities": abilities,
			"stats": Progression.hero_stats(h, 5, Enums.TransformState.NOBLE, ACT_GEAR[3], steps) })
	var sim := MatchSim.new()
	sim.setup(ws, entries, ContentDB.target_rules)
	sim.setup_endless(ContentDB.get_roster("myrkur"), ContentDB.blessings.values(), seed)
	sim.auto_tower_abilities = true
	for b in ContentDB.barracks:
		sim.troop_mults[b] = 1.5
	var leaks := []
	sim.unit_removed.connect(func(u, why):
		if why == "leaked":
			leaks.append("%s w%d" % [u.data.id, u.wave + 1]))
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	sim.blessing_offered.connect(func(o): sim.choose_blessing(o[rng.randi_range(0, o.size() - 1)]))
	var builds := BUILDINGS.map(func(id): return ContentDB.get_building(id))
	_built.clear()
	_idle.clear()
	var t := 0.0
	var think := 0.0
	var most := 0
	while sim.phase != MatchSim.Phase.ENDED and t < LIMIT:
		think -= DT
		if think <= 0.0:
			think = BOT_INTERVAL
			_bot(sim, ws, builds)
			most = maxi(most, sim.alive_enemies().size())
		sim.step(DT)
		t += DT
	var r := sim.result()
	var out := { "waves": r["waves_cleared"], "time": t, "kills": r["kills"], "max": most, "ended": sim.phase == MatchSim.Phase.ENDED,
		"picks": sim.blessing_picks[0] + sim.blessing_picks[1], "alliance": sim.alliance, "leaks": leaks }
	sim.dispose()
	return out
