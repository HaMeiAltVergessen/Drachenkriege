# One-shot generator for the placeholder content (.tres under res://data) and the
# procedural iso tileset. Existing files are NEVER overwritten, so hand edits in the
# Inspector are safe; delete a file (or pass --force) to regenerate it.
#   godot --headless --path . --script res://tools/gen_placeholder_content.gd [-- --force]
extends SceneTree

const TILE := Vector2i(128, 64)
const TILE_COLORS := [
	[Color(0.23, 0.30, 0.22), Color(0.18, 0.24, 0.17)],   # 0 ground
	[Color(0.62, 0.52, 0.36), Color(0.50, 0.42, 0.29)],   # 1 path
	[Color(0.66, 0.55, 0.37), Color(0.95, 0.78, 0.30)],   # 2 deploy path (gold rim)
	[Color(0.27, 0.36, 0.26), Color(0.40, 0.65, 0.95)],   # 3 deploy edge (blue rim)
	[Color(0.40, 0.40, 0.44), Color(0.92, 0.92, 0.95)],   # 4 build slot (white rim)
	[Color(0.14, 0.13, 0.15), Color(0.09, 0.08, 0.10)],   # 5 blocked
]

var force := false
var created := 0
var kept := 0


func _initialize() -> void:
	force = "--force" in OS.get_cmdline_user_args()
	_gen_tileset()
	_save(TargetRuleSet.make_default(), "res://data/rules/target_rules.tres")
	_save(EconomyConfig.new(), "res://data/rules/economy.tres")
	var un := _gen_units()
	var ab := _gen_abilities(un)
	var he := _gen_heroes(ab)
	var bu := _gen_buildings(ab, un)
	var it := _gen_items()
	var lt := _gen_loot(it)
	var ly := _gen_layouts()
	var dl := _gen_dialogs()
	var ws := _gen_wavesets(un, ly, lt, dl)
	_gen_factions(ws, bu, dl)
	print("GEN_DONE created=%d kept=%d" % [created, kept])
	quit(0)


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


func _tex(path: String) -> Texture2D:
	return load(path) if ResourceLoader.exists(path) else null


# ---------------------------------------------------------------------------
func _gen_tileset() -> void:
	var png := "res://assets/tiles/placeholder_iso.png"
	if not FileAccess.file_exists(png) or force:
		var img := Image.create(TILE.x * TILE_COLORS.size(), TILE.y, false, Image.FORMAT_RGBA8)
		img.fill(Color(0, 0, 0, 0))
		for i in TILE_COLORS.size():
			_draw_diamond(img, i * TILE.x, TILE_COLORS[i][0], TILE_COLORS[i][1], i >= 2)
		DirAccess.make_dir_recursive_absolute("res://assets/tiles")
		img.save_png(ProjectSettings.globalize_path(png))
		print("wrote ", png, " (re-run the import, then this generator again for the TileSet)")
	var ts_path := "res://assets/tiles/placeholder_iso_tileset.tres"
	if not ResourceLoader.exists(png):
		return   # texture not imported yet
	var ts := TileSet.new()
	ts.tile_shape = TileSet.TILE_SHAPE_ISOMETRIC
	ts.tile_layout = TileSet.TILE_LAYOUT_DIAMOND_DOWN
	ts.tile_size = TILE
	var src := TileSetAtlasSource.new()
	src.texture = load(png)
	src.texture_region_size = TILE
	for i in TILE_COLORS.size():
		src.create_tile(Vector2i(i, 0))
	ts.add_source(src, 0)
	_save(ts, ts_path)


# Filled 2:1 diamond; `rim` draws a 3 px border in the second colour.
func _draw_diamond(img: Image, ox: int, fill: Color, edge: Color, rim: bool) -> void:
	var hw := TILE.x / 2.0
	var hh := TILE.y / 2.0
	for y in TILE.y:
		for x in TILE.x:
			var d := absf(x + 0.5 - hw) / hw + absf(y + 0.5 - hh) / hh
			if d > 1.0:
				continue
			var c: Color = fill
			if rim and d > 0.90:
				c = edge
			elif not rim and d > 0.96:
				c = edge
			else:
				# subtle noise so large areas do not look flat
				var n := (sin(x * 12.9898 + y * 78.233) * 43758.5453)
				n = n - floor(n)
				c = c.lightened((n - 0.5) * 0.06)
			img.set_pixel(ox + x, y, c)


# ---------------------------------------------------------------------------
func _ability(id: String, kind: int, power: float, radius: float, duration: float, cooldown: float) -> AbilityData:
	var a := AbilityData.new()
	a.id = id
	a.name_key = "ABILITY_%s_NAME" % id.to_upper()
	a.desc_key = "ABILITY_%s_DESC" % id.to_upper()
	a.kind = kind
	a.power = power
	a.radius = radius
	a.duration = duration
	a.cooldown = cooldown
	return a


func _gen_abilities(un: Dictionary) -> Dictionary:
	var K := Enums.AbilityKind
	var out := {}
	var summon := _ability("summon_blades", K.SUMMON, 0.0, 0.0, 12.0, 30.0)
	summon.summon_unit = un["zir_spirit_blade"]
	summon.summon_count = 2
	for a in [
		_ability("shield_bash", K.STUN, 0.0, 1.3, 2.0, 18.0),
		_ability("volley", K.STRIKE, 1.5, 2.0, 0.0, 20.0),
		_ability("mending_light", K.HEAL, 2.5, 2.5, 0.0, 22.0),
		summon,
		_ability("blade_dance", K.STRIKE, 2.5, 1.5, 0.0, 22.0),
		_ability("dragon_oath", K.BUFF_ATTACK, 0.5, 3.0, 10.0, 35.0),
		_ability("radiant_blessing", K.BUFF_ATTACK, 0.4, 2.0, 8.0, 30.0),
		_ability("consuming_ember", K.STRIKE, 2.0, 2.0, 0.0, 30.0),
		_ability("piercing_bolt", K.STRIKE, 5.0, 0.0, 0.0, 15.0),
		_ability("solar_flare", K.STUN, 0.0, 2.0, 2.5, 20.0),
	]:
		out[a.id] = _save(a, "res://data/abilities/%s.tres" % a.id)
	return out


func _unit(id: String, faction: String, tc: int, hp: int, atk: int, def: int, interval: float,
		speed: float, reach: float, ranged: bool, tex: String) -> UnitData:
	var u := UnitData.new()
	u.id = id
	u.name_key = "UNIT_%s_NAME" % id.to_upper()
	u.faction_id = faction
	u.target_class = tc
	u.max_hp = hp
	u.attack = atk
	u.defense = def
	u.attack_interval = interval
	u.move_speed = speed
	u.attack_range = reach
	u.is_ranged = ranged
	u.token = _tex(tex)
	return u


func _gen_units() -> Dictionary:
	var T := Enums.TargetClass
	var E := "res://assets/units/enemies/%s_face.png"
	var P := "res://assets/units/troops/%s_face.png"
	var list := []
	var imp := _unit("myr_imp", "myrkur", T.MELEE, 350, 45, 5, 1.1, 1.0, 0.8, false, E % "imp")
	var hexer := _unit("myr_hexer", "myrkur", T.RANGED, 280, 55, 0, 2.0, 0.8, 2.5, true, E % "hex_priest")
	hexer.bounty = 2
	var garg := _unit("myr_gargoyle", "myrkur", T.FLYER, 300, 40, 10, 1.5, 1.25, 1.5, true, E % "gargoyle")
	garg.bounty = 2
	var wraith := _unit("myr_wraith", "myrkur", T.ASSASSIN, 380, 90, 10, 1.4, 1.3, 1.3, false, E % "wraith")
	wraith.bounty = 2
	var coloss := _unit("myr_colossus", "myrkur", T.SIEGE, 1300, 150, 30, 2.5, 0.5, 1.6, false, E % "bone_colossus")
	coloss.leak_damage = 2
	coloss.block_weight = 2
	coloss.bounty = 4
	coloss.visual_scale = 1.3
	var lord := _unit("myr_demon_lord", "myrkur", T.MELEE, 4500, 180, 40, 2.0, 0.45, 0.9, false, E % "demon_lord")
	lord.leak_damage = 3
	lord.block_weight = 3
	lord.bounty = 10
	lord.is_boss = true
	lord.visual_scale = 1.6
	var foot := _unit("zir_footman", "zireal", T.MELEE, 450, 35, 25, 1.2, 0.0, 0.8, false, P % "crusader")
	var spear := _unit("zir_spearman", "zireal", T.MELEE, 380, 55, 15, 1.3, 0.0, 1.2, false, P % "inquisitor")
	var blade := _unit("zir_spirit_blade", "zireal", T.MELEE, 300, 45, 10, 1.0, 0.0, 0.8, false, P % "the_seraph")
	list = [imp, hexer, garg, wraith, coloss, lord, foot, spear, blade]
	var out := {}
	for u in list:
		out[u.id] = _save(u, "res://data/units/%s.tres" % u.id)
	return out


func _pattern(max_manhattan: int, square := false) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for dx in range(-max_manhattan, max_manhattan + 1):
		for dy in range(-max_manhattan, max_manhattan + 1):
			if square or absi(dx) + absi(dy) <= max_manhattan:
				out.append(Vector2i(dx, dy))
	return out


func _hero(id: String, tier: int, cls: int, placement: int, hp: int, atk: int, def: int, interval: float,
		block: int, cost: int, pattern: Array[Vector2i], ability: AbilityData, tex: String) -> HeroData:
	var h := HeroData.new()
	h.id = id
	h.name_key = "HERO_%s_NAME" % id.to_upper()
	h.faction_id = "zireal"
	h.tier = tier
	h.hero_class = cls
	h.placement = placement
	h.max_hp = hp
	h.attack = atk
	h.defense = def
	h.attack_interval = interval
	h.block = block
	h.deploy_cost = cost
	h.range_pattern = pattern
	h.ability = ability
	h.token = _tex("res://assets/units/heroes/%s_face.png" % tex)
	h.portrait = h.token
	return h


func _gen_heroes(ab: Dictionary) -> Dictionary:
	var T := Enums.HeroTier
	var C := Enums.HeroClass
	var P := Enums.Placement
	var warden := _hero("zir_warden", T.CHAMPION, C.MELEE, P.PATH, 1500, 70, 80, 1.3, 3, 10, _pattern(1), ab["shield_bash"], "gareth")
	warden.min_return_hp_ratio = 0.3
	var archer := _hero("zir_archer", T.CHAMPION, C.RANGED, P.EDGE, 750, 85, 20, 1.0, 0, 9, _pattern(3), ab["volley"], "lyra")
	archer.recruitable = true
	archer.recruit_gold = 250
	archer.recruit_material = 2
	var mender := _hero("zir_mender", T.CHAMPION, C.SUPPORT, P.EDGE, 800, 70, 20, 2.2, 0, 10, _pattern(2), ab["mending_light"], "mira")
	mender.heals = true
	mender.recruitable = true
	mender.recruit_gold = 300
	mender.recruit_material = 3
	var herald := _hero("zir_herald", T.CHAMPION, C.SUPPORT, P.EDGE, 700, 50, 15, 1.5, 0, 12, _pattern(2), ab["summon_blades"], "seraphine")
	herald.recruitable = true
	herald.recruit_gold = 350
	herald.recruit_material = 4
	var singer := _hero("zir_bladesinger", T.LEGEND, C.HYBRID, P.PATH, 1300, 140, 45, 1.0, 2, 16, _pattern(1, true), ab["blade_dance"], "kaelen")
	var myth := _hero("zir_myth", T.MYTH, C.MELEE, P.PATH, 2600, 220, 90, 1.1, 3, 22, _pattern(1, true), ab["dragon_oath"], "auriel")
	var out := {}
	for h in [warden, archer, mender, herald, singer, myth]:
		h.ability_noble = ab["radiant_blessing"]
		h.ability_corrupt = ab["consuming_ember"]
		out[h.id] = _save(h, "res://data/heroes/%s.tres" % h.id)
	return out


func _gen_buildings(ab: Dictionary, un: Dictionary) -> Dictionary:
	var out := {}
	var ballista := TowerData.new()
	ballista.id = "zir_ballista"
	ballista.name_key = "TOWER_ZIR_BALLISTA_NAME"
	ballista.faction_id = "zireal"
	ballista.cost = 12
	ballista.max_hp = 700
	ballista.attack = 90
	ballista.attack_interval = 1.6
	ballista.attack_range = 3.5
	ballista.ability = ab["piercing_bolt"]
	ballista.color = Color(0.80, 0.66, 0.42)
	add_tower_levels(ballista)
	out[ballista.id] = _save(ballista, "res://data/towers/zir_ballista.tres")
	var spire := TowerData.new()
	spire.id = "zir_sun_spire"
	spire.name_key = "TOWER_ZIR_SUN_SPIRE_NAME"
	spire.faction_id = "zireal"
	spire.cost = 14
	spire.max_hp = 600
	spire.attack = 40
	spire.attack_interval = 1.2
	spire.attack_range = 2.6
	spire.splash_radius = 1.0
	spire.ability = ab["solar_flare"]
	spire.color = Color(0.98, 0.85, 0.45)
	add_tower_levels(spire)
	out[spire.id] = _save(spire, "res://data/towers/zir_sun_spire.tres")
	for pair in [["zir_barracks_footman", "zir_footman", 10, 900, 12.0], ["zir_barracks_spear", "zir_spearman", 12, 800, 14.0]]:
		var b := BarracksData.new()
		b.id = pair[0]
		b.name_key = "BARRACKS_%s_NAME" % pair[0].to_upper()
		b.faction_id = "zireal"
		b.unit = un[pair[1]]
		b.cost = pair[2]
		b.max_hp = pair[3]
		b.respawn_time = pair[4]
		b.squad_size = 2
		add_barracks_levels(b)
		out[b.id] = _save(b, "res://data/barracks/%s.tres" % b.id)
	return out


# Placeholder upgrade curve: level 2 and 3, each ~+35 % damage and -15 % interval.
static func add_tower_levels(t: TowerData) -> void:
	t.upgrades.clear()
	for i in [1, 2]:
		var lv := TowerLevel.new()
		lv.cost = roundi(t.cost * (0.4 + 0.4 * i))
		lv.attack = roundi(t.attack * pow(1.35, i))
		lv.attack_interval = snappedf(t.attack_interval * pow(0.85, i), 0.01)
		t.upgrades.append(lv)


# Placeholder upgrade curve for barracks: troops x1.3 and x1.65.
static func add_barracks_levels(b: BarracksData) -> void:
	b.upgrades.clear()
	for i in [1, 2]:
		var lv := BarracksLevel.new()
		lv.cost = roundi(b.cost * (0.4 + 0.4 * i))
		lv.troop_mult = 1.0 + 0.325 * i
		b.upgrades.append(lv)


func _item(id: String, slot: int, rarity: int, r: Dictionary) -> EquipmentData:
	var e := EquipmentData.new()
	e.id = id
	e.name_key = "ITEM_%s_NAME" % id.to_upper()
	e.slot = slot
	e.rarity = rarity
	for s in r:
		e.set(s + "_min", r[s][0])
		e.set(s + "_max", r[s][1])
	return e


func _gen_items() -> Dictionary:
	var S := Enums.EquipSlot
	var R := Enums.Rarity
	var out := {}
	for e in [
		_item("iron_blade", S.WEAPON, R.COMMON, { "attack": [8, 14] }),
		_item("runed_spear", S.WEAPON, R.RARE, { "attack": [16, 24], "haste": [0, 5] }),
		_item("wrath_edge", S.WEAPON, R.EPIC, { "attack": [26, 36], "haste": [5, 10] }),
		_item("talathons_claw", S.WEAPON, R.LEGENDARY, { "attack": [40, 55], "haste": [8, 15] }),
		_item("leather_coat", S.ARMOR, R.COMMON, { "hp": [80, 140], "defense": [5, 10] }),
		_item("chain_mail", S.ARMOR, R.RARE, { "hp": [160, 240], "defense": [12, 20] }),
		_item("dragon_scale", S.ARMOR, R.EPIC, { "hp": [280, 380], "defense": [22, 32] }),
		_item("swift_amulet", S.TALISMAN, R.COMMON, { "haste": [4, 8] }),
		_item("ember_charm", S.TALISMAN, R.RARE, { "attack": [6, 10], "haste": [5, 10] }),
		_item("zireal_sigil", S.TALISMAN, R.EPIC, { "hp": [100, 160], "attack": [10, 16], "haste": [8, 12] }),
	]:
		out[e.id] = _save(e, "res://data/items/%s.tres" % e.id)
	return out


func _gen_loot(it: Dictionary) -> Dictionary:
	var weight_by_rarity := { Enums.Rarity.COMMON: 6.0, Enums.Rarity.RARE: 3.0, Enums.Rarity.EPIC: 1.0, Enums.Rarity.LEGENDARY: 0.2 }
	var out := {}
	for spec in [["loot_act1", 2, 0.6, false], ["loot_act1_boss", 3, 1.0, true]]:
		var t := LootTable.new()
		t.id = spec[0]
		t.rolls = spec[1]
		t.drop_chance = spec[2]
		for e in it.values():
			if spec[3] and e.rarity == Enums.Rarity.COMMON:
				continue
			t.items.append(e)
			t.weights.append(weight_by_rarity[e.rarity])
		out[t.id] = _save(t, "res://data/loot/%s.tres" % t.id)
	return out


# ---------------------------------------------------------------------------
func _path(points: Array) -> MapPath:
	# points: corner cells; straight orthogonal runs are filled in between.
	var p := MapPath.new()
	for i in points.size():
		var c: Vector2i = points[i]
		if i == 0:
			p.cells.append(c)
			continue
		var prev: Vector2i = p.cells[p.cells.size() - 1]
		var step := Vector2i(signi(c.x - prev.x), signi(c.y - prev.y))
		while prev != c:
			prev += step
			p.cells.append(prev)
	return p


func _cells(arr: Array) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for c in arr:
		out.append(c)
	return out


func _layout(id: String, size: Vector2i, paths: Array, dpath: Array, dedge: Array, builds: Array, limit: int) -> MapLayout:
	var l := MapLayout.new()
	l.id = id
	l.name_key = "MAP_%s_NAME" % id.to_upper()
	l.size = size
	for p in paths:
		l.paths.append(p)
	l.deploy_path_cells = _cells(dpath)
	l.deploy_edge_cells = _cells(dedge)
	l.build_slots = _cells(builds)
	l.hero_limit = limit
	return l


func _gen_layouts() -> Dictionary:
	var out := {}
	var l1 := _layout("layout_a1_01", _v(14, 9),
		[_path([_v(0, 2), _v(6, 2), _v(6, 6), _v(13, 6)])],
		[_v(3, 2), _v(6, 4), _v(9, 6), _v(11, 6)],
		[_v(2, 1), _v(4, 1), _v(5, 3), _v(7, 3), _v(7, 5), _v(8, 7), _v(10, 5), _v(12, 7)],
		[_v(2, 3), _v(8, 4), _v(11, 5)], 4)
	var l2 := _layout("layout_a1_02", _v(14, 11),
		[_path([_v(0, 1), _v(5, 1), _v(5, 5), _v(13, 5)]), _path([_v(0, 9), _v(5, 9), _v(5, 5), _v(13, 5)])],
		[_v(5, 3), _v(5, 7), _v(8, 5), _v(11, 5)],
		[_v(4, 2), _v(6, 3), _v(4, 8), _v(6, 7), _v(7, 4), _v(9, 6), _v(10, 4), _v(12, 6)],
		[_v(3, 3), _v(3, 7), _v(9, 3), _v(9, 7)], 4)
	var l3 := _layout("layout_a1_03", _v(16, 10),
		[_path([_v(0, 1), _v(4, 1), _v(4, 7), _v(10, 7), _v(10, 2), _v(15, 2)])],
		[_v(4, 4), _v(7, 7), _v(10, 4), _v(13, 2)],
		[_v(3, 3), _v(5, 5), _v(6, 6), _v(8, 8), _v(9, 5), _v(11, 3), _v(12, 1), _v(14, 3)],
		[_v(2, 3), _v(6, 5), _v(8, 5), _v(12, 4)], 5)
	for l in [l1, l2, l3]:
		out[l.id] = _save(l, "res://data/maps/%s.tres" % l.id)
	return out


func _gen_dialogs() -> Dictionary:
	var d := DialogData.new()
	d.id = "zir_a1_01_intro"
	for i in 3:
		var line := DialogLine.new()
		line.speaker_name_key = "HERO_ZIR_WARDEN_NAME" if i != 1 else "DIALOG_SPEAKER_SCOUT"
		line.text_key = "DIALOG_ZIR_A1_01_INTRO_%d" % (i + 1)
		line.portrait = _tex("res://assets/units/heroes/gareth_face.png") if i != 1 else null
		d.lines.append(line)
	var hub := DialogData.new()
	hub.id = "zir_hub_warden_1"
	for i in 3:
		var hl := DialogLine.new()
		hl.speaker_name_key = "HERO_ZIR_WARDEN_NAME"
		hl.text_key = "DIALOG_ZIR_HUB_WARDEN_1_%d" % (i + 1)
		hl.portrait = _tex("res://assets/units/heroes/gareth_face.png")
		hub.lines.append(hl)
	return { d.id: _save(d, "res://data/dialogs/%s.tres" % d.id), hub.id: _save(hub, "res://data/dialogs/%s.tres" % hub.id) }


# groups: [[unit, count, interval, delay, path], ...]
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


func _gen_wavesets(un: Dictionary, ly: Dictionary, lt: Dictionary, dl: Dictionary) -> Dictionary:
	var imp: UnitData = un["myr_imp"]
	var hex: UnitData = un["myr_hexer"]
	var gar: UnitData = un["myr_gargoyle"]
	var wra: UnitData = un["myr_wraith"]
	var col: UnitData = un["myr_colossus"]
	var lord: UnitData = un["myr_demon_lord"]
	var out := {}

	var w1 := WaveSet.new()
	w1.id = "zir_a1_01"
	w1.layout = ly["layout_a1_01"]
	w1.pre_dialog = dl["zir_a1_01_intro"]
	w1.waves = [
		_wave([[imp, 4, 2.0]]),
		_wave([[imp, 6, 1.6]]),
		_wave([[imp, 4, 1.8], [hex, 2, 3.0, 4.0]]),
		_wave([[imp, 6, 1.4], [gar, 2, 2.5, 3.0]]),
		_wave([[imp, 8, 1.2], [hex, 3, 2.5, 2.0]], 0.0, "WAVE_FINAL"),
	] as Array[WaveData]
	w1.reward_gold = 60
	w1.reward_material = 1
	w1.raises_hero_level = true
	w1.loot_table = lt["loot_act1"]

	var w2 := WaveSet.new()
	w2.id = "zir_a1_02"
	w2.layout = ly["layout_a1_02"]
	w2.waves = [
		_wave([[imp, 4, 2.0, 0.0, 0], [imp, 4, 2.0, 1.0, 1]]),
		_wave([[imp, 5, 1.6, 0.0, 0], [hex, 2, 3.0, 2.0, 1]]),
		_wave([[wra, 3, 2.5, 0.0, 1], [imp, 5, 1.5, 0.0, 0]], 18.0, "WAVE_ASSASSINS"),
		_wave([[gar, 4, 2.0, 0.0, 0], [imp, 5, 1.5, 0.0, 1]]),
		_wave([[col, 1, 1.0, 0.0, 0], [imp, 4, 1.5, 2.0, 1]], 20.0, "WAVE_SIEGE"),
		_wave([[imp, 5, 1.4, 0.0, 0], [wra, 2, 2.5, 3.0, 1], [hex, 2, 2.5, 1.0, 0]], 0.0, "WAVE_FINAL"),
	] as Array[WaveData]
	w2.reward_gold = 80
	w2.reward_material = 2
	w2.raises_hero_level = true
	w2.loot_table = lt["loot_act1"]

	var w3 := WaveSet.new()
	w3.id = "zir_a1_03"
	w3.layout = ly["layout_a1_03"]
	w3.is_boss = true
	w3.music_key = "boss"
	w3.start_resource = 20
	w3.waves = [
		_wave([[imp, 6, 1.5]]),
		_wave([[imp, 5, 1.4], [hex, 3, 2.5, 2.0]]),
		_wave([[wra, 3, 2.2], [gar, 3, 2.0, 3.0]]),
		_wave([[col, 2, 6.0], [imp, 6, 1.3, 1.0]], 20.0, "WAVE_SIEGE"),
		_wave([[gar, 5, 1.6], [hex, 3, 2.2, 2.0]]),
		_wave([[imp, 7, 1.2], [wra, 2, 2.5, 4.0]]),
		_wave([[lord, 1, 1.0, 2.0], [imp, 5, 1.8], [hex, 2, 3.0, 3.0]], 0.0, "WAVE_BOSS"),
	] as Array[WaveData]
	w3.reward_gold = 150
	w3.reward_material = 4
	w3.raises_hero_level = true
	w3.reward_hero_id = "zir_bladesinger"
	w3.loot_table = lt["loot_act1_boss"]

	for w in [w1, w2, w3]:
		w.name_key = "MAP_%s_NAME" % w.id.to_upper()
		out[w.id] = _save(w, "res://data/waves/%s.tres" % w.id)
	return out


func _city(id: String, pos: Vector2, services: Array) -> CityData:
	var c := CityData.new()
	c.id = id
	c.name_key = "CITY_%s_NAME" % id.to_upper()
	c.map_pos = pos
	for s in services:
		c.services.append(s)
	return c


func _act(id: String, n: int, variant: int, maps: Array, demo: bool) -> ActData:
	var a := ActData.new()
	a.id = id
	a.name_key = "ACT_%s_NAME" % id.to_upper()
	a.act_number = n
	a.variant = variant
	for m in maps:
		a.maps.append(m)
	a.demo_playable = demo
	return a


func _gen_factions(ws: Dictionary, bu: Dictionary, dl: Dictionary) -> void:
	var S := Enums.CityService
	var AV := Enums.ActVariant
	var z := FactionData.new()
	z.id = "zireal"
	z.name_key = "FACTION_ZIREAL_NAME"
	z.color = Color(0.86, 0.62, 0.28)
	z.material_id = "mat_zireal"
	z.material_name_key = "MATERIAL_ZIREAL_NAME"
	z.starter_hero_id = "zir_warden"
	z.acts.append(_act("zir_act1", 1, AV.NONE, [ws["zir_a1_01"], ws["zir_a1_02"], ws["zir_a1_03"]], true))
	z.acts.append(_act("zir_act2", 2, AV.NONE, [], false))
	z.acts.append(_act("zir_act3_noble", 3, AV.NOBLE, [], false))
	z.acts.append(_act("zir_act3_corrupt", 3, AV.CORRUPT, [], false))
	var citadel := _city("zir_citadel", Vector2(0.30, 0.40), [S.HEAL, S.RECRUIT])
	citadel.dialogs.append(dl["zir_hub_warden_1"])
	z.cities.append(citadel)
	z.cities.append(_city("zir_warcamp", Vector2(0.62, 0.30), [S.TRAINING]))
	z.cities.append(_city("zir_armory", Vector2(0.45, 0.70), [S.HEROES]))
	z.cities.append(_city("zir_war_table", Vector2(0.78, 0.62), [S.CAMPAIGN]))
	z.towers.append(bu["zir_ballista"])
	z.towers.append(bu["zir_sun_spire"])
	z.barracks.append(bu["zir_barracks_footman"])
	z.barracks.append(bu["zir_barracks_spear"])
	_save(z, "res://data/factions/zireal.tres")

	var m := FactionData.new()
	m.id = "myrkur"
	m.name_key = "FACTION_MYRKUR_NAME"
	m.playable = false
	m.color = Color(0.55, 0.25, 0.70)
	_save(m, "res://data/factions/myrkur.tres")


func _v(x: int, y: int) -> Vector2i:
	return Vector2i(x, y)
