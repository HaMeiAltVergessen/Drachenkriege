# Campaign content generator (M7): the 24 shared map layouts + prologue layout,
# the Zirael prologue (tutorial) and the campaigns of Zirael (below), Gol'dagath
# (campaign_gol.gd) and Azar (campaign_aza.gd): waves by WaveGen, story structure in campaign_story*.gd. On an empty project run this script, then
# gen_enemies.gd (it needs the heroes), then this one again (it needs the bosses).
# Like gen_placeholder_content.gd it never overwrites existing files (-- --force
# does); a few explicit, logged patches fill in fields that are still empty.
#   godot --headless --path . --script res://tools/gen_campaign.gd [-- --force]
extends SceneTree

const Placeholder := preload("res://tools/gen_placeholder_content.gd")
const MAPS := "res://data/maps/%s.tres"
const WAVES := "res://data/waves/%s.tres"
const UNITS := "res://data/units/%s.tres"
const DIALOGS := "res://data/dialogs/%s.tres"
const CUTSCENES := "res://data/cutscenes/%s.tres"

## Zirael, act by act. Story beats: STORY.md. Map fields:
##   id, layout, roster (default: the act's), boss, survive (seconds), guests + guest_level,
##   escorts ([[boss, waves before the last], ...]), absent, limit, tileset,
##   difficulty (number of enemies), strength (their HP and attack, the main balance lever),
##   hero (reward) + hero_transform, level, energy
## The maps zir_a1_01-03 come from gen_placeholder_content.gd and are only patched.
const LORIN := ["zir_myth"]
const ZIR_ACTS := [
	{ "id": "zir_act1", "act": 1, "first": 3, "count": 9, "gold": Vector2i(70, 12), "start": 14,
		"loot": "loot_act1", "roster": "", "color": Color(0.16, 0.14, 0.12), "picture": "zireal", "maps": [
		{ "id": "zir_a1_04", "layout": "layout_a1_04", "guests": ["zir_etrusial"], "guest_level": 1 },
		{ "id": "zir_a1_05", "layout": "layout_a1_05", "difficulty": 0.65, "guests": ["zir_etrusial"], "guest_level": 1, "hero": "zir_etrusial" },
		{ "id": "zir_a1_06", "layout": "layout_a1_06" },
		{ "id": "zir_a1_07", "layout": "layout_a1_07" },
		{ "id": "zir_a1_08", "layout": "layout_a1_08" },
		{ "id": "zir_a1_09", "layout": "layout_a1_09", "boss": "myr_light_herald", "hero": "zir_bladesinger", "difficulty": 0.85, "level": true },
	] },
	{ "id": "zir_act2", "act": 2, "first": 0, "count": 8, "gold": Vector2i(150, 15), "start": 18,
		"loot": "loot_act2", "roster": "goldagath", "color": Color(0.13, 0.17, 0.21), "maps": [
		{ "id": "zir_a2_01", "layout": "layout_a2_01", "strength": 1.4 },
		{ "id": "zir_a2_02", "layout": "layout_a2_02", "strength": 1.5, "roster": "myrkur", "guests": LORIN, "guest_level": 3, "tileset": "fog" },
		{ "id": "zir_a2_03", "layout": "layout_a2_03", "strength": 1.1, "tileset": "goldagath" },
		{ "id": "zir_a2_04", "layout": "layout_a2_04", "strength": 1.3, "tileset": "goldagath", "hero": "zir_liliana" },
		{ "id": "zir_a2_05", "layout": "layout_a2_05", "strength": 1.4, "tileset": "goldagath", "survive": 180.0 },
		{ "id": "zir_a2_06", "layout": "layout_a2_06", "strength": 1.2, "tileset": "goldagath", "boss": "gol_boss_feuerkopf", "difficulty": 0.85 },
		{ "id": "zir_a2_07", "layout": "layout_a2_07", "tileset": "goldagath" },
		{ "id": "zir_a2_08", "layout": "layout_a2_08", "roster": "dragon", "tileset": "goldagath", "boss": "drc_dragon_woman",
			"guests": LORIN, "guest_level": 3, "level": true },
	] },
	{ "id": "zir_act3_noble", "act": 3, "first": 0, "count": 7, "gold": Vector2i(260, 20), "start": 22,
		"loot": "loot_act3", "roster": "goldagath", "color": Color(0.22, 0.20, 0.13), "tileset": "goldagath",
		"limit": 5, "energy": 3, "maps": [
		{ "id": "zir_a3n_01", "layout": "layout_a3_01", "strength": 1.3, "absent": ["zir_liliana", "zir_myth"] },
		{ "id": "zir_a3n_02", "layout": "layout_a3_02", "strength": 1.1, "roster": "dragon", "boss": "drc_leviathan", "absent": ["zir_liliana", "zir_myth"] },
		{ "id": "zir_a3n_03", "layout": "layout_a3_03", "strength": 1.4, "absent": ["zir_liliana", "zir_myth"] },
		{ "id": "zir_a3n_04", "layout": "layout_a3_04", "boss": "gol_boss_grom", "level": true, "absent": ["zir_liliana", "zir_myth"] },
		{ "id": "zir_a3n_05", "layout": "layout_a3_05", "strength": 1.8, "roster": "myrkur", "survive": 210.0, "absent": ["zir_liliana", "zir_myth"] },
		{ "id": "zir_a3n_06", "layout": "layout_a3_06", "strength": 1.3, "roster": "myrkur", "boss": "myr_boss_etrusial", "difficulty": 0.85,
			"absent": ["zir_liliana", "zir_myth", "zir_etrusial"] },
		{ "id": "zir_a3n_07", "layout": "layout_a3_07", "roster": "dragon", "boss": "drc_boss_lorin", "energy": 2, "limit": 6,
			"hero": "zir_myth", "hero_transform": Enums.TransformState.NOBLE, "absent": ["zir_liliana", "zir_myth", "zir_etrusial"] },
	] },
	{ "id": "zir_act3_corrupt", "act": 3, "first": 0, "count": 7, "gold": Vector2i(260, 20), "start": 22,
		"loot": "loot_act3", "roster": "myrkur", "color": Color(0.22, 0.12, 0.10), "tileset": "goldagath",
		"limit": 6, "energy": 3, "guests": LORIN, "guest_level": 4, "absent": ["zir_bladesinger"], "maps": [
		{ "id": "zir_a3c_01", "layout": "layout_a3_01", "strength": 1.4, "roster": "zireal" },
		{ "id": "zir_a3c_02", "layout": "layout_a3_02", "strength": 1.8, "survive": 210.0 },
		{ "id": "zir_a3c_03", "layout": "layout_a3_03", "strength": 1.4, "roster": "goldagath" },
		{ "id": "zir_a3c_04", "layout": "layout_a3_04", "strength": 1.3, "roster": "zireal", "boss": "zir_boss_egon", "level": true },
		{ "id": "zir_a3c_05", "layout": "layout_a3_05", "strength": 1.6 },
		{ "id": "zir_a3c_06", "layout": "layout_a3_06", "strength": 1.6, "guest_level": 5 },
		{ "id": "zir_a3c_07", "layout": "layout_a3_07", "strength": 1.6, "boss": "myr_ascharam", "energy": 2, "guest_level": 5, "hero": "zir_myth" },
	] },
]
## Places on the painted map of Zirael (pixels of art_source/raw/zirael/Zirael.jpg). The flashbacks lead
## from the Westwald through the Falkengebirge, the present plays in and around Lassau.
const ZIR_MAP_CUT := Rect2(200, 400, 1848, 1136)   # = MAPS in import_art.gd
const ZIR_PLACES := {
	"zir_a1_01": Vector2(740, 860), "zir_a1_02": Vector2(985, 895), "zir_a1_03": Vector2(930, 745),
	"zir_a1_04": Vector2(1090, 690), "zir_a1_05": Vector2(1370, 720), "zir_a1_06": Vector2(1110, 895),
	"zir_a1_07": Vector2(1350, 985), "zir_a1_08": Vector2(1510, 940), "zir_a1_09": Vector2(1240, 850),
	"zir_citadel": Vector2(1235, 985), "zir_warcamp": Vector2(1400, 1150), "zir_armory": Vector2(470, 990),
	"zir_war_table": Vector2(1450, 885),
}
## City -> base conversations (texts and conditions: campaign_story.gd).
const ZIR_HUB := {
	"zir_citadel": ["zir_hub_warden_1", "zir_hub_lassau_2"], "zir_warcamp": ["zir_hub_camp_1", "zir_hub_camp_2"],
	"zir_armory": ["zir_hub_samron_1", "zir_hub_samron_2"], "zir_war_table": ["zir_hub_senate_1", "zir_hub_senate_2"],
}

var force := false
var created := 0
var kept := 0
var patched := 0


func _initialize() -> void:
	force = "--force" in OS.get_cmdline_user_args()
	var errors := _gen_layouts()
	_gen_bosses()
	_gen_zirael_heroes()
	_gen_faction(CampaignGol)
	_gen_faction(CampaignAza)
	# Maps first, the faction last: it references them (and fails to load while any is missing).
	var prologue := _gen_prologue()
	_gen_loot()
	_patch_first_maps()
	var maps := {}   # act id -> Array[WaveSet]
	for act in ZIR_ACTS + CampaignGol.ACTS + CampaignAza.ACTS:
		maps[act["id"]] = _gen_act(act)
	_fill_story(prologue)
	_patch_faction("zireal", ZIR_ACTS, ZIR_HUB, maps, prologue)
	_place_zirael()
	_patch_faction("goldagath", CampaignGol.ACTS, CampaignGol.HUB, maps)
	_patch_faction("azar", CampaignAza.ACTS, CampaignAza.HUB, maps)
	_save(CampaignStory.build_cutscene("epilogue", "epilogue"), CUTSCENES % "epilogue")
	_unlock("zireal", "goldagath")
	_unlock("goldagath", "azar")
	_gen_tilesets()
	print("GEN_CAMPAIGN_DONE created=%d kept=%d patched=%d layout_errors=%d" % [created, kept, patched, errors])
	quit(1 if errors > 0 else 0)


func _save(res: Resource, path: String) -> Resource:
	if FileAccess.file_exists(path) and not force:
		kept += 1
		return load(path)
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	res.take_over_path(path)
	var err := ResourceSaver.save(res, path)
	if err != OK:
		push_error("save failed %s: %d" % [path, err])
	created += 1
	return res


# Saves a change to an existing resource (only used for fill-in patches).
func _patch(res: Resource, why: String) -> void:
	ResourceSaver.save(res, res.resource_path)
	patched += 1
	print("  patched %s: %s" % [res.resource_path, why])


func _tex(path: String) -> Texture2D:
	return load(path) if ResourceLoader.exists(path) else null


# ---------------------------------------------------------------------------
# Layouts
# ---------------------------------------------------------------------------
static func build_layout(spec: Dictionary) -> MapLayout:
	var l := MapLayout.new()
	l.id = spec["id"]
	l.name_key = "MAP_%s_NAME" % l.id.to_upper()
	l.size = spec["size"]
	l.hero_limit = spec.get("limit", 4)
	var path_cells := {}
	for pts in spec["paths"]:
		var p := MapPath.new()
		for i in pts.size():
			var c: Vector2i = pts[i]
			if i == 0:
				p.cells.append(c)
			else:
				var prev: Vector2i = p.cells[p.cells.size() - 1]
				var step := Vector2i(signi(c.x - prev.x), signi(c.y - prev.y))
				while prev != c:
					prev += step
					p.cells.append(prev)
		for c in p.cells:
			path_cells[c] = true
		l.paths.append(p)
	for c in spec["dpath"]:
		l.deploy_path_cells.append(c)
	for c in spec["builds"]:
		l.build_slots.append(c)
	for c in spec.get("blocked", []):
		l.blocked_cells.append(c)
	# Edge tiles: free neighbours of the deploy path tiles (+ explicit extras).
	var taken := {}
	for c in l.build_slots:
		taken[c] = true
	for c in l.blocked_cells:
		taken[c] = true
	var edges: Array[Vector2i] = []
	for c in l.deploy_path_cells:
		for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			var n: Vector2i = c + d
			if l.in_bounds(n) and not path_cells.has(n) and not taken.has(n) and n not in edges:
				edges.append(n)
	for c in spec.get("edge", []):
		if c not in edges:
			edges.append(c)
	l.deploy_edge_cells = edges
	return l


func _gen_layouts() -> int:
	var errors := 0
	for spec in CampaignLayouts.all():
		var l := build_layout(spec)
		var r := MapValidator.validate_layout(l)
		for e in r["errors"]:
			printerr("  %s: %s" % [l.id, e])
			errors += 1
		for w in r["warnings"]:
			print("  %s (warn): %s" % [l.id, w])
		if r["errors"].is_empty():
			_save(l, MAPS % l.id)
	return errors


# ---------------------------------------------------------------------------
# Bosses (phases from the M7 toolbox)
# ---------------------------------------------------------------------------
func _ability(kind: int, name_key: String, cd: float, first: float, power: float, radius := 1.5, duration := 5.0) -> BossAbility:
	var a := BossAbility.new()
	a.kind = kind
	a.name_key = name_key
	a.cooldown = cd
	a.first_delay = first
	a.power = power
	a.radius = radius
	a.duration = duration
	return a


func _phase(threshold: float, abilities: Array, announce := "") -> BossPhase:
	var p := BossPhase.new()
	p.hp_threshold = threshold
	for a in abilities:
		p.abilities.append(a)
	p.announce_key = announce
	return p


func _gen_bosses() -> void:
	var K := Enums.BossAbilityKind
	var imp: UnitData = load(UNITS % "drc_imp")
	var wraith: UnitData = load(UNITS % "myr_wraith")

	# Act-1 mid boss (zir_a1_03, existing unit): fill in phases if none yet.
	var lord: UnitData = load(UNITS % "drc_demon_lord")
	if lord.boss_phases.is_empty():
		var summon := _ability(K.SUMMON, "BOSS_SKILL_SUMMON", 15.0, 3.0, 1.0)
		summon.summon_unit = imp
		summon.summon_count = 3
		lord.boss_phases = [
			_phase(1.0, [_ability(K.SLAM, "BOSS_SKILL_SLAM", 12.0, 5.0, 1.2, 1.6)]),
			_phase(0.5, [summon, _ability(K.ENRAGE, "BOSS_SKILL_ENRAGE", 18.0, 2.0, 0.4, 0.0, 6.0)], "BOSS_PHASE_RAGE"),
		] as Array[BossPhase]
		_patch(lord, "boss phases")

	# Act-1 boss (zir_a1_09): Myrkur's bright face, placeholder until M8.
	var herald := UnitData.new()
	herald.id = "myr_light_herald"
	herald.name_key = "UNIT_MYR_LIGHT_HERALD_NAME"
	herald.faction_id = "myrkur"
	herald.target_class = Enums.TargetClass.MELEE
	herald.max_hp = 5000
	herald.attack = 160
	herald.defense = 35
	herald.attack_interval = 1.8
	herald.move_speed = 0.35
	herald.attack_range = 0.9
	herald.block_weight = 3
	herald.leak_damage = 3
	herald.bounty = 12
	herald.is_boss = true
	herald.visual_scale = 1.6
	herald.token = _tex("res://assets/units/enemies/hex_priest_face.png")
	var escorts := _ability(K.SUMMON, "BOSS_SKILL_SUMMON", 14.0, 4.0, 1.0)
	escorts.summon_unit = wraith
	escorts.summon_count = 2
	herald.boss_phases = [
		_phase(1.0, [_ability(K.SHIELD, "BOSS_SKILL_SHIELD", 16.0, 6.0, 0.25, 0.0, 6.0), escorts]),
		_phase(0.5, [_ability(K.LEAP, "BOSS_SKILL_LEAP", 14.0, 2.0, 1.5),
			_ability(K.ENRAGE, "BOSS_SKILL_ENRAGE", 20.0, 3.0, 0.5, 0.0, 8.0)], "BOSS_PHASE_HERALD"),
	] as Array[BossPhase]
	_save(herald, UNITS % herald.id)


# ---------------------------------------------------------------------------
# Zirael heroes of M9: two legends, and Lorin learns to dive
# ---------------------------------------------------------------------------
func _hero_ability(id: String, kind: int, power: float, radius: float, cooldown: float, opt := {}) -> AbilityData:
	var a := AbilityData.new()
	a.id = id
	a.name_key = "ABILITY_%s_NAME" % id.to_upper()
	a.desc_key = "ABILITY_%s_DESC" % id.to_upper()
	a.kind = kind
	a.power = power
	a.radius = radius
	a.duration = 0.0
	a.cooldown = cooldown
	for k in opt:
		a.set(k, opt[k])
	return _save(a, "res://data/abilities/%s.tres" % id)


func _pattern(reach: int, square := false) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for x in range(-reach, reach + 1):
		for y in range(-reach, reach + 1):
			if square or absi(x) + absi(y) <= reach:
				out.append(Vector2i(x, y))
	return out


# fields: HeroData property -> value
func _hero(id: String, fields: Dictionary) -> HeroData:
	var h := HeroData.new()
	h.id = id
	h.name_key = "HERO_%s_NAME" % id.to_upper()
	h.faction_id = "zireal"
	h.ability_noble = load("res://data/abilities/radiant_blessing.tres")
	h.ability_corrupt = load("res://data/abilities/consuming_ember.tres")
	for k in fields:
		h.set(k, fields[k])
	h.portrait = h.token
	return _save(h, "res://data/heroes/%s.tres" % id)


func _gen_zirael_heroes() -> void:
	var A := Enums.AbilityKind
	_hero("zir_etrusial", {
		"tier": Enums.HeroTier.LEGEND, "hero_class": Enums.HeroClass.MELEE, "placement": Enums.Placement.PATH,
		"max_hp": 1150, "attack": 190, "defense": 35, "attack_interval": 1.15, "block": 1, "deploy_cost": 15,
		"range_pattern": _pattern(1, true),
		"ability": _hero_ability("soul_blade", A.STRIKE, 4.0, 0.0, 16.0, { "lifesteal": 0.5 }) })
	_hero("zir_liliana", {
		"tier": Enums.HeroTier.LEGEND, "hero_class": Enums.HeroClass.RANGED, "placement": Enums.Placement.EDGE,
		"max_hp": 650, "attack": 80, "defense": 10, "attack_interval": 1.6, "block": 0, "deploy_cost": 16,
		"range_pattern": _pattern(3), "splash_radius": 1.1,
		"wave_growth": 0.12, "wave_growth_max": 0.96, "overload_waves": 6, "overload_power": 0.35,
		"overload_radius": 1.6, "overload_interval": 4.0,
		"token": _tex("res://assets/units/heroes/seraphine_face.png"),
		"ability": _hero_ability("arcane_discharge", A.STRIKE, 2.2, 2.5, 24.0) })
	var dive := _hero_ability("dive", A.DIVE, 0.25, 0.0, 14.0, { "max_stacks": 5, "self_cost": 0.12 })
	var myth: HeroData = load("res://data/heroes/zir_myth.tres")
	if myth.ability == null or myth.ability.id != "dive":
		myth.ability = dive
		_patch(myth, "ability dive")


# ---------------------------------------------------------------------------
# Gol'dagath and Azar: heroes, buildings, items and the faction itself. C is the script
# with the numbers (campaign_gol.gd, campaign_aza.gd).
# ---------------------------------------------------------------------------
func _gen_faction(C: GDScript) -> void:
	var fid: String = C.FACTION["id"]
	var consts := C.get_script_constant_map()
	var barracks := []
	for id in C.BARRACKS:
		var s: Dictionary = C.BARRACKS[id]
		var u := _own_unit(s["unit"], fid, s["stats"])
		if s.has("burn"):
			var burn := UnitTrait.new()
			burn.kind = Enums.TraitKind.BURN
			burn.value = s["burn"][0]
			burn.duration = s["burn"][1]
			u.traits.append(burn)
		var b := BarracksData.new()
		b.id = id
		b.name_key = "BARRACKS_%s_NAME" % id.to_upper()
		b.faction_id = fid
		b.unit = _save(u, UNITS % u.id)
		b.cost = s["cost"]
		b.max_hp = s["max_hp"]
		b.respawn_time = s["respawn_time"]
		b.squad_size = 2
		Placeholder.add_barracks_levels(b)
		barracks.append(_save(b, "res://data/barracks/%s.tres" % id))
	for id in consts.get("SPIRITS", {}):
		_save(_own_unit(id, fid, C.SPIRITS[id]), UNITS % id)
	for a in C.ABILITIES:
		var opt: Dictionary = a[5].duplicate() if a.size() > 5 else {}
		if opt.has("summon_unit"):
			opt["summon_unit"] = load(UNITS % opt["summon_unit"])
		_hero_ability(a[0], a[1], a[2], a[3], a[4], opt)
	for id in C.HEROES:
		var f: Dictionary = C.HEROES[id].duplicate()
		f["faction_id"] = fid
		f["ability"] = load("res://data/abilities/%s.tres" % f["ability"])
		f["range_pattern"] = _pattern(f["reach"][0], f["reach"][1])
		f.erase("reach")
		_hero(id, f)
	for id in consts.get("COPIES", {}):
		var h: HeroData = load("res://data/heroes/%s.tres" % C.COPIES[id]).duplicate()
		h.id = id
		h.faction_id = fid
		_save(h, "res://data/heroes/%s.tres" % id)
	var towers := []
	for id in C.TOWERS:
		var t := TowerData.new()
		t.id = id
		t.name_key = "TOWER_%s_NAME" % id.to_upper()
		t.faction_id = fid
		for k in C.TOWERS[id]:
			t.set(k, C.TOWERS[id][k])
		t.ability = load("res://data/abilities/%s.tres" % C.TOWERS[id]["ability"])
		Placeholder.add_tower_levels(t)
		towers.append(_save(t, "res://data/towers/%s.tres" % id))
	for id in C.ITEMS:
		var e := EquipmentData.new()
		e.id = id
		e.name_key = "ITEM_%s_NAME" % id.to_upper()
		for k in C.ITEMS[id]:
			e.set(k, C.ITEMS[id][k])
		_save(e, "res://data/items/%s.tres" % id)
	var g := FactionData.new()
	g.id = fid
	g.name_key = "FACTION_%s_NAME" % fid.to_upper()
	g.color = C.FACTION["color"]
	g.material_id = "mat_" + fid
	g.material_name_key = "MATERIAL_%s_NAME" % fid.to_upper()
	g.starter_hero_id = C.FACTION["starter"]
	g.tileset = _tileset(fid)
	for spec in C.ACTS:
		var act := ActData.new()
		act.id = spec["id"]
		act.name_key = "ACT_%s_NAME" % act.id.to_upper()
		act.act_number = spec["act"]
		act.variant = spec.get("variant", Enums.ActVariant.NONE)
		g.acts.append(act)
	for spec in C.CITIES:
		var c := CityData.new()
		c.id = spec[0]
		c.name_key = "CITY_%s_NAME" % c.id.to_upper()
		c.map_pos = spec[1]
		c.services.assign(spec[2])
		g.cities.append(c)
	g.towers.assign(towers)
	g.barracks.assign(barracks)
	_save(g, "res://data/factions/%s.tres" % fid)


func _own_unit(id: String, fid: String, stats: Dictionary) -> UnitData:
	var u := UnitData.new()
	u.id = id
	u.name_key = "UNIT_%s_NAME" % id.to_upper()
	u.desc_key = "UNIT_%s_DESC" % id.to_upper()
	u.faction_id = fid
	u.target_class = Enums.TargetClass.MELEE
	for k in stats:
		u.set(k, stats[k])
	return u


func _tileset(skin: String) -> TileSet:
	var path := "res://assets/tiles/%s_iso_tileset.tres" % skin
	return load(path) if ResourceLoader.exists(path) else null


# ---------------------------------------------------------------------------
# Dialog / cutscene helpers
# ---------------------------------------------------------------------------
# lines: [[speaker_key, text_key, portrait_path or ""], ...]
func _dialog(id: String, lines: Array) -> DialogData:
	var d := DialogData.new()
	d.id = id
	for l in lines:
		var dl := DialogLine.new()
		dl.speaker_name_key = l[0]
		dl.text_key = l[1]
		dl.portrait = _tex(l[2]) if l.size() > 2 and l[2] != "" else null
		d.lines.append(dl)
	return _save(d, DIALOGS % id)


# panels: [[image_id, title_key, color, dialog or null], ...]
func _cutscene(id: String, panels: Array, music := "") -> CutsceneData:
	var c := CutsceneData.new()
	c.id = id
	c.music_key = music
	for p in panels:
		var cp := CutscenePanel.new()
		cp.image_id = p[0]
		cp.title_key = p[1]
		cp.color = p[2]
		cp.dialog = p[3]
		c.panels.append(cp)
	return _save(c, CUTSCENES % id)


func _step(text: String, until: int, focus := Enums.TutorialFocus.NONE, focus_id := "",
		show := Enums.TutorialShow.AFTER_PREVIOUS, value := 0.0) -> TutorialStep:
	var s := TutorialStep.new()
	s.text_key = text
	s.until = until
	s.focus = focus
	s.focus_id = focus_id
	s.show_when = show
	s.show_value = value
	return s


func _wave(groups: Array, next_delay := 18.0, announce := "") -> WaveData:
	var w := WaveData.new()
	for g in groups:
		var s := SpawnGroup.new()
		s.unit = g[0]
		s.count = g[1]
		s.interval = g[2]
		s.delay = g[3] if g.size() > 3 else 0.0
		s.path_index = g[4] if g.size() > 4 else 0
		w.groups.append(s)
	w.next_delay = next_delay
	w.announce_key = announce
	return w


# ---------------------------------------------------------------------------
# Prologue: Reich der Nebel (tutorial, Lorin as a guest)
# ---------------------------------------------------------------------------
func _gen_prologue() -> WaveSet:
	var fog := Color(0.30, 0.32, 0.31)
	var memory := Color(0.16, 0.22, 0.32)
	var lorin_tex := ""
	var myth: HeroData = load("res://data/heroes/zir_myth.tres")
	if myth != null and myth.token != null:
		lorin_tex = myth.token.resource_path
	var intro := _cutscene("zir_p_00_intro", [
		["cs_zir_p_00_1", "MAP_ZIR_P_00_NAME", fog, _dialog("zir_p_00_intro_1", [
			["SPEAKER_NARRATOR", "CS_ZIR_P_00_1_1"],
			["HERO_ZIR_MYTH_NAME", "CS_ZIR_P_00_1_2", lorin_tex]])],
		["cs_zir_p_00_2", "", memory, _dialog("zir_p_00_intro_2", [
			["HERO_ZIR_MYTH_NAME", "CS_ZIR_P_00_2_1", lorin_tex],
			["SPEAKER_NARRATOR", "CS_ZIR_P_00_2_2"]])],
		["cs_zir_p_00_3", "", Color(0.28, 0.20, 0.16), _dialog("zir_p_00_intro_3", [
			["HERO_ZIR_MYTH_NAME", "CS_ZIR_P_00_3_1", lorin_tex],
			["HERO_ZIR_MYTH_NAME", "CS_ZIR_P_00_3_2", lorin_tex]])],
		["cs_zir_p_00_4", "", fog, _dialog("zir_p_00_intro_4", [
			["SPEAKER_NARRATOR", "CS_ZIR_P_00_4_1"],
			["HERO_ZIR_MYTH_NAME", "CS_ZIR_P_00_4_2", lorin_tex]])],
	], "main_theme")
	var seal := _dialog("zir_p_00_seal", [
		["HERO_ZIR_MYTH_NAME", "DIALOG_ZIR_P_00_SEAL_1", lorin_tex],
		["SPEAKER_NARRATOR", "DIALOG_ZIR_P_00_SEAL_2"],
		["HERO_ZIR_MYTH_NAME", "DIALOG_ZIR_P_00_SEAL_3", lorin_tex]])

	var imp: UnitData = load(UNITS % "drc_imp")
	var hex: UnitData = load(UNITS % "myr_hexer")
	var gar: UnitData = load(UNITS % "myr_gargoyle")
	var ws := WaveSet.new()
	ws.id = "zir_p_00"
	ws.name_key = "MAP_ZIR_P_00_NAME"
	ws.subtitle_key = "MAP_ZIR_P_00_SUB"
	ws.faction_id = "zireal"
	ws.act = 0
	ws.layout = load(MAPS % "layout_p_00")
	ws.intro = intro
	ws.prep_time = 600.0   # the tutorial asks the player to start the waves
	ws.start_resource = 30
	ws.resource_regen = 1.2
	ws.guest_heroes = [myth] as Array[HeroData]
	ws.guest_level = 5
	var w2 := _wave([[imp, 5, 1.6]], 20.0)
	w2.guests_leave = true
	w2.event_dialog = seal
	ws.waves = [
		_wave([[imp, 4, 2.2]], 22.0),
		_wave([[imp, 5, 1.8], [hex, 1, 2.0, 4.0]], 20.0),
		w2,
		_wave([[imp, 5, 1.8], [gar, 2, 2.5, 3.0]], 20.0, "WAVE_AIR"),
		_wave([[imp, 6, 1.6], [hex, 2, 2.5, 3.0]], 0.0, "WAVE_FINAL"),
	] as Array[WaveData]
	var U := Enums.TutorialUntil
	var F := Enums.TutorialFocus
	var S := Enums.TutorialShow
	ws.tutorial = [
		_step("TUT_P00_1", U.ACK),
		_step("TUT_P00_2", U.DEPLOY_HERO, F.HERO_CARD, "zir_myth"),
		_step("TUT_P00_3", U.DEPLOY_HERO, F.HERO_CARD, "zir_warden"),
		_step("TUT_P00_4", U.BUILD, F.BUILDING_CARD),
		_step("TUT_P00_5", U.START_WAVES, F.NEXT_WAVE),
		_step("TUT_P00_6", U.ACK, F.NONE, "", S.BLOCK),
		_step("TUT_P00_7", U.ABILITY, F.SELECTION, "", S.WAVE, 1.0),
		_step("TUT_P00_8", U.UPGRADE, F.SELECTION),
		_step("TUT_P00_9", U.ACK, F.NONE, "", S.WAVE, 2.0),
		_step("TUT_P00_10", U.RETREAT, F.SELECTION),
		_step("TUT_P00_11", U.ACK),
	] as Array[TutorialStep]
	ws.reward_gold = 40
	ws.reward_material = 0
	ws.loot_table = null
	return _save(ws, WAVES % ws.id)


# Acts, story scenes and base conversations of one campaign, where still missing.
func _patch_faction(fid: String, acts: Array, hub: Dictionary, new_maps: Dictionary, prologue: WaveSet = null) -> void:
	var z: FactionData = load("res://data/factions/%s.tres" % fid)
	if z == null:
		printerr("%s.tres does not load" % fid)
		return
	var why := []
	if z.prologue == null and prologue != null:
		z.prologue = prologue
		why.append("prologue")
	for spec in acts:
		var act: ActData = null
		for a in z.acts:
			if a.id == spec["id"]:
				act = a
		# drop broken references (maps deleted for regeneration)
		for i in range(act.maps.size() - 1, -1, -1):
			if act.maps[i] == null:
				act.maps.remove_at(i)
		var known := act.maps.map(func(m): return m.id)
		for ws in new_maps[spec["id"]]:
			if ws.id not in known:
				act.maps.append(ws)
				why.append(ws.id)
		act.maps.sort_custom(func(a, b): return a.id < b.id)
		for part in ["intro", "outro"]:
			var id := "%s_%s" % [act.id, part]
			if act.get(part) == null and CampaignStory.has_cutscene(id):
				act.set(part, _story(id))
				why.append(id)
		if act.map_color != spec["color"]:
			act.map_color = spec["color"]
			why.append(act.id + " colour")
	for c in z.cities:
		for id in hub.get(c.id, []):
			var d: DialogData = _save(CampaignStory.build_dialog(id), DIALOGS % id)
			if d not in c.dialogs:
				c.dialogs.append(d)
				why.append(id)
	if not why.is_empty():
		_patch(z, ", ".join(PackedStringArray(why)))


# Always written, the table is the only source of these positions.
func _place_zirael() -> void:
	var z: FactionData = load("res://data/factions/zireal.tres")
	var moved := false
	for ws in z.act(1).maps:
		var p := _on_map(ws.id)
		if not ws.station_pos.is_equal_approx(p):
			ws.station_pos = p
			_patch(ws, "station")
	for c in z.cities:
		if not c.map_pos.is_equal_approx(_on_map(c.id)):
			c.map_pos = _on_map(c.id)
			moved = true
	for spec in ZIR_ACTS:
		if spec.has("picture"):
			var act: ActData = z.acts.filter(func(a): return a.id == spec["id"])[0]
			if act.map_texture == null:
				act.map_texture = ArtLookup.map(spec["picture"])
				moved = moved or act.map_texture != null
	if moved:
		_patch(z, "places")


func _on_map(id: String) -> Vector2:
	return ((ZIR_PLACES[id] - ZIR_MAP_CUT.position) / ZIR_MAP_CUT.size).snapped(Vector2(0.001, 0.001))


func _unlock(fid: String, next: String) -> void:
	var f: FactionData = load("res://data/factions/%s.tres" % fid)
	if f.unlocks_faction_id == "":
		f.unlocks_faction_id = next
		_patch(f, "unlocks " + next)


func _story(id: String) -> CutsceneData:
	return _save(CampaignStory.build_cutscene(id), CUTSCENES % id)


# Intro / outro of a map from the story structure, where still empty.
func _fill_story(ws: WaveSet) -> void:
	var why := []
	for part in ["intro", "outro"]:
		var id := "%s_%s" % [ws.id, part]
		if ws.get(part) == null and CampaignStory.has_cutscene(id):
			ws.set(part, _story(id))
			why.append(part)
	if not why.is_empty():
		_patch(ws, ", ".join(PackedStringArray(why)))


# ---------------------------------------------------------------------------
# Loot of acts 2 and 3 (same items, better odds)
# ---------------------------------------------------------------------------
func _gen_loot() -> void:
	var ids := ["iron_blade", "leather_coat", "swift_amulet", "runed_spear", "chain_mail", "ember_charm",
		"wrath_edge", "dragon_scale", "zireal_sigil", "talathons_claw"]
	_loot_tables(ids, "loot")
	# The north and the south find their own things.
	for spec in [["loot_gol", CampaignGol.REPLACES], ["loot_aza", CampaignAza.REPLACES]]:
		var own := ids.duplicate()
		for id in spec[1]:
			own[own.find(spec[1][id])] = id
		_loot_tables(own, spec[0])


func _loot_tables(ids: Array, prefix: String) -> void:
	for spec in [
		["_act1", [6, 6, 6, 3, 3, 3, 1, 1, 1, 0.2], 2, 0.6],
		["_act1_boss", [0, 0, 0, 3, 3, 3, 1, 1, 1, 0.2], 3, 1.0],
		["_act2", [2, 2, 2, 3, 3, 3, 0.6, 0.6, 0.6, 0.1], 2, 0.8],
		["_act2_boss", [0, 0, 0, 3, 3, 3, 2, 2, 2, 0.4], 3, 1.0],
		["_act3", [0, 0, 0, 3, 3, 3, 1.5, 1.5, 1.5, 0.3], 2, 0.9],
		["_act3_boss", [0, 0, 0, 1, 1, 1, 3, 3, 3, 1], 3, 1.0],
	]:
		var t := LootTable.new()
		t.id = prefix + spec[0]
		for i in ids.size():
			if spec[1][i] > 0:
				t.items.append(load("res://data/items/%s.tres" % ids[i]))
				t.weights.append(float(spec[1][i]))
		t.rolls = spec[2]
		t.drop_chance = spec[3]
		_save(t, "res://data/loot/%s.tres" % t.id)


# ---------------------------------------------------------------------------
# One act of a campaign
# ---------------------------------------------------------------------------
func _gen_act(act: Dictionary) -> Array[WaveSet]:
	var out: Array[WaveSet] = []
	for i in act["maps"].size():
		var spec: Dictionary = act.duplicate()
		spec.merge(act["maps"][i], true)   # map fields win over the act's defaults
		var missing: Array = ([spec["boss"]] if spec.has("boss") else []) + spec.get("escorts", []).map(func(e): return e[0]) + spec.get("guards", []).map(func(e): return e[0])
		missing = missing.filter(func(id): return not ResourceLoader.exists(UNITS % id))
		if not missing.is_empty():
			print("  %s waits for %s: run gen_enemies.gd, then this generator again" % [spec["id"], str(missing)])
			continue
		var ws := _save(_build_map(spec, act["first"] + i), WAVES % spec["id"]) as WaveSet
		_patch_guests(ws, spec)
		_fill_story(ws)
		out.append(ws)
	return out


func _build_map(spec: Dictionary, idx: int) -> WaveSet:
	var act: int = spec["act"]
	var step := float(idx) / float(int(spec["count"]) - 1)
	var layout: MapLayout = load(MAPS % spec["layout"])
	var boss: UnitData = load(UNITS % spec["boss"]) if spec.has("boss") else null
	var roster_id: String = spec["roster"]
	var roster: Variant = load("res://data/rosters/%s.tres" % roster_id) if roster_id != "" else {
		"melee": load(UNITS % "drc_imp"), "ranged": load(UNITS % "myr_hexer"),
		"flyer": load(UNITS % "myr_gargoyle"), "assassin": load(UNITS % "myr_wraith"),
		"siege": load(UNITS % "myr_colossus"),
	}
	var ws := WaveSet.new()
	ws.id = spec["id"]
	ws.name_key = "MAP_%s_NAME" % ws.id.to_upper()
	ws.subtitle_key = "MAP_%s_SUB" % ws.id.to_upper()
	ws.faction_id = spec.get("faction", "zireal")
	ws.enemy_faction_id = roster_id if roster_id != "" else "myrkur"
	ws.act = act
	ws.layout = layout
	ws.hero_limit_override = spec.get("limit", -1)
	ws.waves = WaveGen.build({
		"seed": hash(ws.id), "act": act, "step": step,
		"waves": WaveGen.wave_count(act, step, boss != null), "roster": roster,
		"paths": layout.paths.size(), "flyer_path": _flyer_path(spec["layout"]), "boss": boss,
		"escorts": spec.get("escorts", []).map(func(e): return [load(UNITS % e[0]), e[1]]),
		"guards": spec.get("guards", []).map(func(e): return [load(UNITS % e[0]), e[1], e[2]]),
		"budget": WaveGen.BASE_BUDGET[act] * float(spec.get("difficulty", 1.0)),
	})
	if spec.has("tileset"):
		ws.tileset = load("res://assets/tiles/%s_iso_tileset.tres" % spec["tileset"])
	ws.start_resource = spec["start"]
	ws.resource_regen = 1.0
	var gold: Vector2i = spec["gold"]
	ws.reward_gold = gold.x + gold.y * idx
	ws.reward_material = act + idx / 3
	ws.reward_energy = spec.get("energy", 0)
	ws.loot_table = load("res://data/loot/%s.tres" % spec["loot"])
	if spec.has("survive"):
		ws.victory = Enums.Victory.SURVIVE
		ws.survive_seconds = spec["survive"]
	if boss != null:
		ws.is_boss = true
		ws.victory = Enums.Victory.KILL_BOSS
		ws.music_key = "boss"
		ws.start_resource += 6
		ws.reward_gold = int(ws.reward_gold * 1.5)
		ws.reward_material += 2
		ws.loot_table = load("res://data/loot/%s_boss.tres" % spec["loot"])
	ws.raises_hero_level = spec.get("level", false)
	ws.reward_hero_id = spec.get("hero", "")
	ws.reward_hero_transform = spec.get("hero_transform", Enums.TransformState.NONE)
	ws.absent_heroes.assign(spec.get("absent", []))
	ws.enemy_strength = spec.get("strength", 1.0)
	if spec.has("spirits"):
		ws.spirit_melee = load(UNITS % spec["spirits"][0])
		ws.spirit_ranged = load(UNITS % spec["spirits"][1])
	return ws


# Guests and the hero that joins; also fills them into maps from before M9.
func _patch_guests(ws: WaveSet, spec: Dictionary) -> void:
	var why := []
	if ws.guest_heroes.is_empty() and spec.has("guests"):
		for id in spec["guests"]:
			ws.guest_heroes.append(load("res://data/heroes/%s.tres" % id))
		ws.guest_level = spec["guest_level"]
		why.append("guests")
	if spec.has("hint") and ws.tutorial.is_empty():
		ws.tutorial.append(_step(spec["hint"], Enums.TutorialUntil.ACK, Enums.TutorialFocus.NONE, "", Enums.TutorialShow.WAVE, 0.0))
		why.append("hint")
	if spec.get("secret", false) and not ws.secret_arrival:
		ws.secret_arrival = true
		why.append("secret arrival")
	if spec.has("arrive") and not ws.waves.any(func(w): return not w.guests_arrive.is_empty()):
		var a: Array = spec["arrive"]
		var w: WaveData = ws.waves[ws.waves.size() - 1 - int(a[1])]
		w.guests_arrive.assign([a[0]])
		w.event_dialog = _save(CampaignStory.build_dialog(a[2]), DIALOGS % a[2])
		why.append(a[0] + " arrives")
	if ws.enemy_strength == 1.0 and spec.get("strength", 1.0) != 1.0:
		ws.enemy_strength = spec["strength"]   # maps from before M10
		why.append("strength %.1f" % ws.enemy_strength)
	if ws.reward_hero_id == "" and spec.get("hero", "") != "":
		ws.reward_hero_id = spec["hero"]
		why.append("reward hero")
	if ws.id == "zir_a1_04" and not ws.waves.any(func(w): return w.guests_leave):
		var w: WaveData = ws.waves[ws.waves.size() / 2]   # the bridge breaks mid-match
		w.guests_leave = true
		w.event_dialog = _save(CampaignStory.build_dialog("zir_a1_04_fall"), DIALOGS % "zir_a1_04_fall")
		why.append("Etrusial falls")
	if not why.is_empty():
		_patch(ws, ", ".join(PackedStringArray(why)))


# Story fields + decided changes on the existing maps 1-3 of act 1.
func _patch_first_maps() -> void:
	for id in ["zir_a1_01", "zir_a1_02", "zir_a1_03"]:
		var ws: WaveSet = load(WAVES % id)
		var why := []
		if ws.subtitle_key == "":
			ws.subtitle_key = "MAP_%s_SUB" % id.to_upper()
			why.append("subtitle")
		if id != "zir_a1_03" and ws.raises_hero_level:
			ws.raises_hero_level = false   # story levels come from act bosses
			why.append("no level-up")
		if id == "zir_a1_03" and ws.reward_hero_id == "zir_bladesinger":
			ws.reward_hero_id = ""   # Egon joins after zir_a1_09 (as in the novel)
			why.append("Egon moved to zir_a1_09")
		if ws.pre_dialog != null:
			ws.pre_dialog = null   # replaced by the intro cutscene
			why.append("no legacy dialog")
		if not why.is_empty():
			_patch(ws, ", ".join(PackedStringArray(why)))
		_fill_story(ws)


func _flyer_path(layout_id: String) -> int:
	for spec in CampaignLayouts.all():
		if spec["id"] == layout_id:
			return int(spec.get("flyer", -1))
	return -1


# ---------------------------------------------------------------------------
# Campaign tilesets (placeholder colours per world, ARTBOOK.md 1.3). Same atlas
# layout as the placeholder tileset: ground, path, deploy path (gold rim),
# deploy edge (blue rim), build slot (white rim), blocked. Two passes: the PNG
# must be imported before the TileSet can reference it (run --import, then again).
# ---------------------------------------------------------------------------
const TILE := Vector2i(128, 64)
const RIM_GOLD := Color(0.95, 0.78, 0.30)
const RIM_BLUE := Color(0.40, 0.65, 0.95)
const RIM_WHITE := Color(0.92, 0.92, 0.95)
const SKINS := {
	"zireal": [Color(0.47, 0.40, 0.28), Color(0.76, 0.66, 0.47), Color(0.52, 0.50, 0.47), Color(0.22, 0.18, 0.13)],
	"goldagath": [Color(0.15, 0.18, 0.22), Color(0.62, 0.65, 0.68), Color(0.36, 0.36, 0.40), Color(0.06, 0.07, 0.09)],
	"azar": [Color(0.24, 0.19, 0.17), Color(0.62, 0.36, 0.24), Color(0.40, 0.36, 0.33), Color(0.10, 0.08, 0.07)],
	"fog": [Color(0.32, 0.35, 0.32), Color(0.58, 0.59, 0.55), Color(0.45, 0.46, 0.45), Color(0.18, 0.19, 0.18)],
}


func _gen_tilesets() -> void:
	var made := {}
	for skin in SKINS:
		var pal: Array = SKINS[skin]
		var ground: Color = pal[0]
		var path: Color = pal[1]
		var tiles := [
			[ground, ground.darkened(0.2), false],
			[path, path.darkened(0.18), false],
			[path.lightened(0.05), RIM_GOLD, true],
			[ground, RIM_BLUE, true],
			[pal[2], RIM_WHITE, true],
			[pal[3], pal[3].darkened(0.35), false],
		]
		var png := "res://assets/tiles/%s_iso.png" % skin
		if not FileAccess.file_exists(png) or force:
			var img := Image.create(TILE.x * tiles.size(), TILE.y, false, Image.FORMAT_RGBA8)
			img.fill(Color(0, 0, 0, 0))
			for i in tiles.size():
				_draw_diamond(img, i * TILE.x, tiles[i][0], tiles[i][1], tiles[i][2])
			DirAccess.make_dir_recursive_absolute("res://assets/tiles")
			img.save_png(ProjectSettings.globalize_path(png))
			print("  wrote %s (run --import, then this generator again)" % png)
			continue
		if not ResourceLoader.exists(png):
			continue
		# The size comes from the sheet: painted ones (art_source) have larger tiles and several rows.
		var tex: Texture2D = load(png)
		var cell := Vector2i(tex.get_width() / tiles.size(), tex.get_width() / tiles.size() / 2)
		var ts := TileSet.new()
		ts.tile_shape = TileSet.TILE_SHAPE_ISOMETRIC
		ts.tile_layout = TileSet.TILE_LAYOUT_DIAMOND_DOWN
		ts.tile_size = cell
		var src := TileSetAtlasSource.new()
		src.texture = tex
		src.texture_region_size = cell
		for row in tex.get_height() / cell.y:
			for i in tiles.size():
				src.create_tile(Vector2i(i, row))
		ts.add_source(src, 0)
		made[skin] = _save(ts, "res://assets/tiles/%s_iso_tileset.tres" % skin)
	if made.has("zireal"):
		var z: FactionData = load("res://data/factions/zireal.tres")
		if z.tileset == null:
			z.tileset = made["zireal"]
			_patch(z, "tileset")
	if made.has("fog"):
		var p: WaveSet = load(WAVES % "zir_p_00")
		if p.tileset == null:
			p.tileset = made["fog"]
			_patch(p, "fog tileset")


func _draw_diamond(img: Image, ox: int, fill: Color, edge: Color, rim: bool) -> void:
	var hw := TILE.x / 2.0
	var hh := TILE.y / 2.0
	for y in TILE.y:
		for x in TILE.x:
			var d := absf(x + 0.5 - hw) / hw + absf(y + 0.5 - hh) / hh
			if d > 1.0:
				continue
			var c: Color = fill
			if (rim and d > 0.90) or (not rim and d > 0.96):
				c = edge
			else:
				var n := sin((ox + x) * 12.9898 + y * 78.233) * 43758.5453
				n = n - floor(n)
				c = c.lightened((n - 0.5) * 0.06)
			img.set_pixel(ox + x, y, c)
