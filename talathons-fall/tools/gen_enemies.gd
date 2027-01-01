# Enemy roster generator (M8): units with traits and bosses for the five opposing
# forces (Myrkur, the dragon, Gol'dagath clans, Zirael's army, Harkim) plus one
# EnemyRoster per force in data/rosters/. Never overwrites (-- --force does);
# existing units only get logged fill-in patches (empty desc_key / traits / speed).
#   godot --headless --path . --script res://tools/gen_enemies.gd [-- --force]
# Names and descriptions are drafts (💡) in localization/text.csv.
extends SceneTree

const UNITS := "res://data/units/%s.tres"
const ROSTERS := "res://data/rosters/%s.tres"
const ENEMY_ART := "res://assets/units/enemies/%s_face.png"

var force := false
var created := 0
var kept := 0
var patched := 0

var T := Enums.TargetClass
var TK := Enums.TraitKind
var K := Enums.BossAbilityKind


func _initialize() -> void:
	force = "--force" in OS.get_cmdline_user_args()
	_patch_existing()
	_gen_myrkur()
	_gen_dragon()
	_gen_goldagath()
	_gen_zirael()
	_gen_harkim()
	_gen_m9_bosses()
	_gen_m10_bosses()
	_gen_m11()
	print("GEN_ENEMIES_DONE created=%d kept=%d patched=%d" % [created, kept, patched])
	quit()


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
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


func _patch(res: Resource, why: String) -> void:
	ResourceSaver.save(res, res.resource_path)
	patched += 1
	print("  patched %s: %s" % [res.resource_path, why])


func _tex(path: String) -> Texture2D:
	return load(path) if ResourceLoader.exists(path) else null


func _hero_token(hero_id: String) -> Texture2D:
	var path := "res://data/heroes/%s.tres" % hero_id
	if not ResourceLoader.exists(path):
		return null
	return (load(path) as HeroData).token


# stats = [max_hp, attack, defense, attack_interval, move_speed, attack_range]
# opt: bounty, threat, weight, leak, scale, token, traits, boss (phases), ranged
func _u(id: String, fid: String, tc: int, stats: Array, opt := {}) -> UnitData:
	var u := UnitData.new()
	u.id = id
	var text: String = opt.get("texts_of", id).to_upper()
	u.name_key = "UNIT_%s_NAME" % text
	u.desc_key = "UNIT_%s_DESC" % text
	u.faction_id = fid
	u.target_class = tc
	u.max_hp = stats[0]
	u.attack = stats[1]
	u.defense = stats[2]
	u.attack_interval = stats[3]
	u.move_speed = stats[4]
	u.attack_range = stats[5]
	u.is_ranged = opt.get("ranged", tc == T.RANGED or tc == T.FLYER)
	u.block_weight = opt.get("weight", 1)
	u.leak_damage = opt.get("leak", 1)
	u.bounty = opt.get("bounty", 1)
	u.threat = opt.get("threat", 1.0)
	u.visual_scale = opt.get("scale", 1.0)
	u.token = opt.get("token", null)
	u.flees = opt.get("flees", false)
	for t in opt.get("traits", []):
		u.traits.append(t)
	if opt.has("boss"):
		u.is_boss = true
		u.block_weight = opt.get("weight", 3)
		u.leak_damage = opt.get("leak", 3)
		u.visual_scale = opt.get("scale", 1.6)
		for ph in opt["boss"]:
			u.boss_phases.append(ph)
	return _save(u, UNITS % id)


func _t(kind: int, value: float, opt := {}) -> UnitTrait:
	var t := UnitTrait.new()
	t.kind = kind
	t.value = value
	t.power = opt.get("power", 0.5)
	t.radius = opt.get("radius", 1.5)
	t.interval = opt.get("interval", 4.0)
	t.duration = opt.get("duration", 3.0)
	t.spawn = opt.get("spawn", null)
	t.count = opt.get("count", 2)
	return t


func _ab(kind: int, cd: float, first: float, power: float, opt := {}) -> BossAbility:
	var a := BossAbility.new()
	a.kind = kind
	a.name_key = {
		K.SUMMON: "BOSS_SKILL_SUMMON", K.SLAM: "BOSS_SKILL_SLAM", K.SHIELD: "BOSS_SKILL_SHIELD",
		K.LEAP: "BOSS_SKILL_LEAP", K.ENRAGE: "BOSS_SKILL_ENRAGE",
	}[kind]
	a.cooldown = cd
	a.first_delay = first
	a.power = power
	a.radius = opt.get("radius", 1.5)
	a.duration = opt.get("duration", 5.0)
	a.summon_unit = opt.get("unit", null)
	a.summon_count = opt.get("count", 2)
	return a


func _ph(threshold: float, abilities: Array, announce := "") -> BossPhase:
	var p := BossPhase.new()
	p.hp_threshold = threshold
	for a in abilities:
		p.abilities.append(a)
	p.announce_key = announce
	return p


func _elite(role: String, unit: UnitData, min_act: int, share: float) -> RosterElite:
	var e := RosterElite.new()
	e.role = role
	e.unit = unit
	e.min_act = min_act
	e.share = share
	return e


func _roster(id: String, color: Color, base: Array, elites: Array, bosses: Array, summons := []) -> EnemyRoster:
	var r := EnemyRoster.new()
	r.id = id
	r.name_key = "ROSTER_%s_NAME" % id.to_upper()
	r.color = color
	r.melee = base[0]
	r.ranged = base[1]
	r.flyer = base[2]
	r.assassin = base[3]
	r.siege = base[4]
	for e in elites:
		r.elites.append(e)
	for b in bosses:
		r.bosses.append(b)
	for s in summons:
		r.summons.append(s)
	return _save(r, ROSTERS % id)


# Fill-ins for units that existed before M8 (decided in the M8 plan).
func _patch_existing() -> void:
	for id in ["drc_imp", "drc_demon_lord", "myr_hexer", "myr_gargoyle", "myr_wraith", "myr_colossus",
			"myr_light_herald", "zir_footman", "zir_spearman"]:
		var u: UnitData = load(UNITS % id)
		var why := []
		if u.desc_key == "":
			u.desc_key = "UNIT_%s_DESC" % id.to_upper()
			why.append("desc_key")
		if id == "myr_wraith" and u.traits.is_empty():
			u.traits.append(_t(TK.STEALTH, 0.0))
			why.append("STEALTH")
		if id.begins_with("zir_") and u.move_speed <= 0.0:
			# own troops never walk; as enemies (Gol'dagath campaign) they do
			u.move_speed = 0.9 if id == "zir_footman" else 0.85
			u.threat = 1.0 if id == "zir_footman" else 1.2
			why.append("enemy move speed")
		if not why.is_empty():
			_patch(u, ", ".join(PackedStringArray(why)))


# ---------------------------------------------------------------------------
# Myrkur: Myrks from the Black Water and the Army of Light
# ---------------------------------------------------------------------------
func _gen_myrkur() -> void:
	var myrk := _u("myr_myrk", "myrkur", T.MELEE, [320, 40, 5, 1.1, 1.05, 0.8])
	var brood := _u("myr_myrk_brood", "myrkur", T.MELEE, [650, 55, 10, 1.3, 0.8, 0.8], {
		"bounty": 3, "threat": 2.6, "weight": 2, "scale": 1.2,
		"traits": [_t(TK.SPLIT, 0.0, { "spawn": myrk, "count": 2 })] })
	var priest := _u("myr_light_priest", "myrkur", T.RANGED, [420, 35, 5, 2.0, 0.75, 2.2], {
		"bounty": 3, "threat": 2.2,
		"traits": [_t(TK.HEAL_AURA, 45.0, { "radius": 1.8, "interval": 4.0 })] })
	var deep := _u("myr_deep_myrk", "myrkur", T.SIEGE, [2200, 190, 40, 2.6, 0.45, 1.6], {
		"bounty": 6, "threat": 1.6, "weight": 2, "leak": 2, "scale": 1.4,
		"traits": [_t(TK.REGEN, 18.0)] })
	var lord := _u("myr_myrk_lord", "myrkur", T.MELEE, [7000, 200, 45, 2.0, 0.4, 0.9], {
		"bounty": 15, "boss": [
			_ph(1.0, [_ab(K.SUMMON, 14.0, 3.0, 1.0, { "unit": myrk, "count": 4 }), _ab(K.SLAM, 11.0, 6.0, 1.3, { "radius": 1.6 })]),
			_ph(0.4, [_ab(K.SHIELD, 18.0, 1.0, 0.2, { "duration": 6.0 }), _ab(K.ENRAGE, 20.0, 3.0, 0.5, { "duration": 8.0 })], "BOSS_PHASE_MYRK_LORD"),
		] })
	_roster("myrkur", Color(0.55, 0.25, 0.7),
		[myrk, load(UNITS % "myr_hexer"), load(UNITS % "myr_gargoyle"), load(UNITS % "myr_wraith"), load(UNITS % "myr_colossus")],
		[_elite("melee", brood, 2, 0.3), _elite("ranged", priest, 2, 0.35), _elite("siege", deep, 3, 0.5)],
		[load(UNITS % "myr_light_herald"), lord])


# ---------------------------------------------------------------------------
# The dragon: demons, shard bearers, fire brood, dragon whelps
# ---------------------------------------------------------------------------
func _gen_dragon() -> void:
	var imp: UnitData = load(UNITS % "drc_imp")
	var ember := _u("drc_ember", "dragon", T.MELEE, [130, 25, 0, 0.9, 1.3, 0.8])
	var spitter := _u("drc_ember_spitter", "dragon", T.RANGED, [300, 40, 0, 2.0, 0.8, 2.5], {
		"bounty": 2, "traits": [_t(TK.BURN, 12.0, { "duration": 3.0 })] })
	var whelp := _u("drc_whelp", "dragon", T.FLYER, [380, 50, 10, 1.5, 1.2, 1.5], { "bounty": 2 })
	var bearer := _u("drc_shard_bearer", "dragon", T.ASSASSIN, [450, 95, 10, 1.4, 1.25, 1.3], { "bounty": 2 })
	var brood := _u("drc_fire_brood", "dragon", T.SIEGE, [1500, 140, 25, 2.5, 0.5, 1.6], {
		"bounty": 5, "weight": 2, "leak": 2, "scale": 1.3,
		"traits": [_t(TK.SPLIT, 0.0, { "spawn": ember, "count": 3 })] })
	var shard := _u("drc_awakened_shard", "dragon", T.MELEE, [900, 80, 20, 1.2, 0.9, 0.8], {
		"bounty": 3, "threat": 2.5, "weight": 2, "scale": 1.2,
		"traits": [_t(TK.BERSERK, 0.5, { "power": 0.8 })] })
	var hound := _u("drc_hellhound", "dragon", T.ASSASSIN, [500, 70, 10, 1.0, 1.6, 1.0], {
		"bounty": 3, "threat": 1.5, "traits": [_t(TK.BURN, 8.0, { "duration": 3.0 })] })
	var makgorax := _u("drc_makgorax", "dragon", T.MELEE, [8000, 210, 45, 1.9, 0.4, 0.9], {
		"bounty": 15, "boss": [
			_ph(1.0, [_ab(K.SUMMON, 15.0, 3.0, 1.0, { "unit": imp, "count": 4 }), _ab(K.LEAP, 16.0, 8.0, 1.5)]),
			_ph(0.5, [_ab(K.ENRAGE, 18.0, 1.0, 0.6, { "duration": 8.0 }), _ab(K.SUMMON, 12.0, 4.0, 1.0, { "unit": shard, "count": 1 })], "BOSS_PHASE_MAKGORAX"),
		] })
	var burning := _ph(0.25, [_ab(K.ENRAGE, 15.0, 0.5, 0.8, { "duration": 10.0 }), _ab(K.LEAP, 12.0, 4.0, 2.0)], "BOSS_PHASE_SURT_2")
	burning.form_scale = 2.0  # nothing but flame in the old armour
	var surt := _u("drc_surt", "dragon", T.MELEE, [11000, 240, 50, 2.0, 0.35, 1.0], {
		"bounty": 20, "scale": 1.8, "traits": [_t(TK.BURN, 20.0, { "duration": 4.0 })], "boss": [
			_ph(1.0, [_ab(K.SLAM, 10.0, 4.0, 1.4, { "radius": 2.0 }), _ab(K.SUMMON, 16.0, 6.0, 1.0, { "unit": ember, "count": 5 })]),
			_ph(0.6, [_ab(K.SHIELD, 20.0, 1.0, 0.25, { "duration": 6.0 }), _ab(K.SLAM, 9.0, 3.0, 1.6, { "radius": 2.2 })], "BOSS_PHASE_SURT_1"),
			burning,
		] })
	_roster("dragon", Color(0.85, 0.32, 0.12),
		[imp, spitter, whelp, bearer, brood],
		[_elite("melee", shard, 2, 0.3), _elite("assassin", hound, 2, 0.4)],
		[load(UNITS % "drc_demon_lord"), makgorax, surt], [ember])


# ---------------------------------------------------------------------------
# Gol'dagath clans as enemies (Zirael act 2/3, Feuerkopf's people)
# ---------------------------------------------------------------------------
func _gen_goldagath() -> void:
	var warrior := _u("gol_clan_warrior", "goldagath", T.MELEE, [420, 50, 15, 1.2, 0.95, 0.8])
	var thrower := _u("gol_spear_thrower", "goldagath", T.RANGED, [320, 60, 5, 2.1, 0.8, 2.6], { "bounty": 2 })
	var spirit := _u("gol_ice_spirit", "goldagath", T.FLYER, [340, 45, 5, 1.6, 1.2, 1.5], { "bounty": 2 })
	var jumper := _u("gol_cliff_jumper", "goldagath", T.ASSASSIN, [420, 95, 10, 1.4, 1.35, 1.2], { "bounty": 2 })
	var ram := _u("gol_ram_crew", "goldagath", T.SIEGE, [1600, 170, 35, 2.6, 0.5, 1.4], {
		"bounty": 5, "weight": 2, "leak": 2, "scale": 1.3 })
	var guard := _u("gol_hall_guard", "goldagath", T.MELEE, [1000, 60, 45, 1.4, 0.75, 0.8], {
		"bounty": 3, "threat": 2.2, "weight": 2, "scale": 1.15, "traits": [_t(TK.ARMORED, 0.4)] })
	var berserker := _u("gol_berserker", "goldagath", T.ASSASSIN, [600, 110, 10, 1.2, 1.3, 1.0], {
		"bounty": 3, "threat": 1.6, "traits": [_t(TK.BERSERK, 0.5, { "power": 0.7 })] })
	var feuerkopf := _u("gol_boss_feuerkopf", "goldagath", T.MELEE, [5500, 180, 35, 1.8, 0.4, 0.9], {
		"bounty": 12, "traits": [_t(TK.BURN, 10.0, { "duration": 3.0 })], "boss": [
			_ph(1.0, [_ab(K.SUMMON, 14.0, 3.0, 1.0, { "unit": warrior, "count": 3 }), _ab(K.SLAM, 12.0, 6.0, 1.2, { "radius": 1.6 })]),
			_ph(0.5, [_ab(K.ENRAGE, 18.0, 1.0, 0.5, { "duration": 8.0 })], "BOSS_PHASE_FEUERKOPF"),
		] })
	var grom := _u("gol_boss_grom", "goldagath", T.MELEE, [7500, 200, 50, 1.9, 0.4, 0.9], {
		"bounty": 15, "boss": [
			_ph(1.0, [_ab(K.SHIELD, 16.0, 4.0, 0.2, { "duration": 6.0 }), _ab(K.SUMMON, 15.0, 6.0, 1.0, { "unit": guard, "count": 1 })]),
			_ph(0.5, [_ab(K.SLAM, 10.0, 2.0, 1.5, { "radius": 1.8 }), _ab(K.ENRAGE, 20.0, 4.0, 0.5, { "duration": 8.0 })], "BOSS_PHASE_GROM"),
		] })
	var iskor := _u("gol_boss_iskor", "goldagath", T.ASSASSIN, [6500, 230, 35, 1.5, 0.55, 1.2], {
		"bounty": 15, "traits": [_t(TK.STEALTH, 0.0)], "boss": [
			_ph(1.0, [_ab(K.LEAP, 12.0, 5.0, 1.8), _ab(K.SUMMON, 16.0, 3.0, 1.0, { "unit": jumper, "count": 2 })]),
			_ph(0.4, [_ab(K.ENRAGE, 15.0, 1.0, 0.7, { "duration": 8.0 }), _ab(K.LEAP, 9.0, 3.0, 2.0)], "BOSS_PHASE_ISKOR"),
		] })
	_roster("goldagath", Color(0.45, 0.72, 0.9),
		[warrior, thrower, spirit, jumper, ram],
		[_elite("melee", guard, 2, 0.3), _elite("assassin", berserker, 2, 0.4)],
		[feuerkopf, grom, iskor])


# ---------------------------------------------------------------------------
# Zirael's army as enemy (Gol'dagath act 2/3); heroes return as bosses
# ---------------------------------------------------------------------------
func _gen_zirael() -> void:
	# The player troop zir_footman (DEF 25) is too tanky against own barracks; the army
	# fields the lighter militia as its base melee unit.
	var militia := _u("zir_militia", "zireal", T.MELEE, [400, 45, 10, 1.2, 0.95, 0.8])
	var spearman: UnitData = load(UNITS % "zir_spearman")
	var crossbow := _u("zir_crossbow", "zireal", T.RANGED, [300, 60, 5, 2.1, 0.8, 2.8], { "bounty": 2 })
	var falcon := _u("zir_falcon", "zireal", T.FLYER, [280, 40, 5, 1.4, 1.4, 1.4], { "bounty": 2 })
	var runner := _u("zir_bladerunner", "zireal", T.ASSASSIN, [340, 75, 5, 1.3, 1.15, 1.2], { "bounty": 2 })
	var ballista := _u("zir_ballista", "zireal", T.SIEGE, [1200, 180, 25, 2.8, 0.45, 2.0], {
		"bounty": 5, "weight": 2, "leak": 2, "scale": 1.3 })
	var templar := _u("zir_templar", "zireal", T.MELEE, [1000, 65, 35, 1.4, 0.75, 0.8], {
		"bounty": 3, "threat": 2.2, "weight": 2, "scale": 1.15, "traits": [_t(TK.ARMORED, 0.4)] })
	var healer := _u("zir_field_healer", "zireal", T.RANGED, [380, 30, 5, 2.0, 0.75, 2.0], {
		"bounty": 3, "threat": 2.0, "traits": [_t(TK.HEAL_AURA, 40.0, { "radius": 1.8, "interval": 4.0 })] })
	var thorgrimm := _u("zir_boss_thorgrimm", "zireal", T.MELEE, [7000, 190, 60, 1.9, 0.4, 0.9], {
		"bounty": 15, "token": _hero_token("zir_warden"), "boss": [
			_ph(1.0, [_ab(K.SHIELD, 15.0, 4.0, 0.25, { "duration": 6.0 }), _ab(K.SUMMON, 15.0, 6.0, 1.0, { "unit": militia, "count": 3 })]),
			_ph(0.5, [_ab(K.SLAM, 10.0, 2.0, 1.4, { "radius": 1.6 })], "BOSS_PHASE_THORGRIMM"),
		] })
	var egon := _u("zir_boss_egon", "zireal", T.ASSASSIN, [6000, 220, 30, 1.3, 0.55, 1.1], {
		"bounty": 15, "token": _hero_token("zir_bladesinger"), "boss": [
			_ph(1.0, [_ab(K.LEAP, 12.0, 5.0, 1.6), _ab(K.SUMMON, 16.0, 4.0, 1.0, { "unit": runner, "count": 2 })]),
			_ph(0.4, [_ab(K.ENRAGE, 16.0, 1.0, 0.6, { "duration": 8.0 }), _ab(K.SHIELD, 20.0, 5.0, 0.2, { "duration": 5.0 })], "BOSS_PHASE_EGON"),
		] })
	var lorin := _u("zir_boss_lorin", "zireal", T.MELEE, [12000, 260, 55, 1.7, 0.4, 1.0], {
		"bounty": 20, "scale": 1.8, "token": _hero_token("zir_myth"), "boss": [
			_ph(1.0, [_ab(K.SLAM, 10.0, 4.0, 1.5, { "radius": 1.8 }), _ab(K.LEAP, 14.0, 7.0, 1.5)]),
			_ph(0.6, [_ab(K.SHIELD, 18.0, 1.0, 0.3, { "duration": 6.0 }), _ab(K.SUMMON, 14.0, 3.0, 1.0, { "unit": templar, "count": 2 })], "BOSS_PHASE_LORIN_1"),
			_ph(0.25, [_ab(K.ENRAGE, 14.0, 0.5, 0.9, { "duration": 10.0 }), _ab(K.SLAM, 7.0, 2.0, 1.8, { "radius": 2.2 })], "BOSS_PHASE_LORIN_2"),
		] })
	_roster("zireal", Color(0.86, 0.62, 0.28),
		[militia, crossbow, falcon, runner, ballista],
		[_elite("melee", spearman, 1, 0.3), _elite("melee", templar, 2, 0.25), _elite("ranged", healer, 2, 0.3)],
		[thorgrimm, egon, lorin])


# ---------------------------------------------------------------------------
# Harkim: the risen dead and the possessed (Azar)
# ---------------------------------------------------------------------------
func _gen_harkim() -> void:
	var risen := _u("hrk_risen", "harkim", T.MELEE, [300, 40, 5, 1.2, 0.85, 0.8])
	var archer := _u("hrk_grave_archer", "harkim", T.RANGED, [280, 55, 0, 2.0, 0.8, 2.6], { "bounty": 2 })
	var carrion := _u("hrk_carrion", "harkim", T.FLYER, [260, 35, 5, 1.4, 1.35, 1.4], { "bounty": 2 })
	var possessed := _u("hrk_possessed", "harkim", T.ASSASSIN, [400, 85, 10, 1.3, 1.3, 1.2], {
		"bounty": 2, "traits": [_t(TK.BERSERK, 0.5, { "power": 0.5 })] })
	var giant := _u("hrk_bone_giant", "harkim", T.SIEGE, [1500, 160, 30, 2.6, 0.5, 1.6], {
		"bounty": 5, "weight": 2, "leak": 2, "scale": 1.35, "token": _tex(ENEMY_ART % "bone_colossus") })
	var guard := _u("hrk_palace_guard", "harkim", T.MELEE, [1000, 65, 45, 1.4, 0.75, 0.8], {
		"bounty": 3, "threat": 2.2, "weight": 2, "scale": 1.15, "traits": [_t(TK.ARMORED, 0.4)] })
	var necro := _u("hrk_necromancer", "harkim", T.RANGED, [450, 40, 5, 2.2, 0.7, 2.2], {
		"bounty": 3, "threat": 2.5, "traits": [_t(TK.RAISE_DEAD, 0.0, { "radius": 2.5, "interval": 6.0 })] })
	var captain := _u("hrk_palace_captain", "harkim", T.MELEE, [5500, 180, 45, 1.8, 0.4, 0.9], {
		"bounty": 12, "boss": [
			_ph(1.0, [_ab(K.SHIELD, 16.0, 4.0, 0.2, { "duration": 6.0 }), _ab(K.SUMMON, 15.0, 6.0, 1.0, { "unit": guard, "count": 1 })]),
			_ph(0.5, [_ab(K.SLAM, 11.0, 2.0, 1.3, { "radius": 1.6 })], "BOSS_PHASE_CAPTAIN"),
		] })
	# Phase 2: the dragon shard inside him awakens, the man is gone.
	var awakened := _ph(0.5, [_ab(K.ENRAGE, 16.0, 0.5, 0.7, { "duration": 10.0 }), _ab(K.SLAM, 9.0, 2.0, 1.6, { "radius": 2.2 }), _ab(K.LEAP, 14.0, 5.0, 1.5)], "BOSS_PHASE_HARKIM_SHARD")
	awakened.form_scale = 2.1
	var harkim := _u("hrk_harkim", "harkim", T.RANGED, [10000, 220, 40, 1.8, 0.35, 2.0], {
		"bounty": 20, "scale": 1.8, "traits": [_t(TK.RAISE_DEAD, 0.0, { "radius": 3.0, "interval": 8.0 })], "boss": [
			_ph(1.0, [_ab(K.SUMMON, 13.0, 3.0, 1.0, { "unit": risen, "count": 4 }), _ab(K.SHIELD, 18.0, 6.0, 0.2, { "duration": 6.0 })]),
			awakened,
		] })
	_roster("harkim", Color(0.4, 0.62, 0.42),
		[risen, archer, carrion, possessed, giant],
		[_elite("melee", guard, 2, 0.3), _elite("ranged", necro, 2, 0.35)],
		[captain, harkim])


# ---------------------------------------------------------------------------
# Bosses of the Zirael campaign (M9). Appended to rosters that already exist.
# ---------------------------------------------------------------------------
func _gen_m9_bosses() -> void:
	var imp: UnitData = load(UNITS % "drc_imp")
	var ember: UnitData = load(UNITS % "drc_ember")
	var whelp: UnitData = load(UNITS % "drc_whelp")
	var shard: UnitData = load(UNITS % "drc_awakened_shard")
	var wraith: UnitData = load(UNITS % "myr_wraith")
	var myrk: UnitData = load(UNITS % "myr_myrk")
	var priest: UnitData = load(UNITS % "myr_light_priest")

	# Act 2 finale: the woman from the Ìsnef turns into the leviathan and flees into the sea.
	var turned := _ph(0.55, [_ab(K.SLAM, 9.0, 3.0, 1.3, { "radius": 2.2 }), _ab(K.SUMMON, 15.0, 5.0, 1.0, { "unit": whelp, "count": 2 })], "BOSS_PHASE_LEVIATHAN")
	turned.form_name_key = "UNIT_DRC_LEVIATHAN_NAME"
	turned.form_scale = 2.4
	turned.dialog = _story_dialog("zir_a2_08_boss")
	var woman := _u("drc_dragon_woman", "dragon", T.MELEE, [8500, 190, 40, 1.6, 0.4, 1.0], {
		"bounty": 15, "scale": 1.3, "boss": [
			_ph(1.0, [_ab(K.LEAP, 14.0, 6.0, 1.5), _ab(K.SUMMON, 15.0, 4.0, 1.0, { "unit": imp, "count": 3 })]),
			turned,
		] })
	if not woman.flees:
		woman.flees = true
		_patch(woman, "flees")
	var leviathan := _u("drc_leviathan", "dragon", T.MELEE, [12000, 220, 45, 1.9, 0.38, 1.2], {
		"bounty": 18, "scale": 2.4, "boss": [
			_ph(1.0, [_ab(K.SLAM, 10.0, 4.0, 1.2, { "radius": 2.0 }), _ab(K.SUMMON, 15.0, 6.0, 1.0, { "unit": whelp, "count": 3 })]),
			_ph(0.4, [_ab(K.SHIELD, 20.0, 1.0, 0.2, { "duration": 6.0 }), _ab(K.ENRAGE, 18.0, 5.0, 0.5, { "duration": 8.0 })], "BOSS_PHASE_LEVIATHAN_2"),
		] })
	# Lorin as the enemy of the Darkness path: the dragon's fire, not Ascharam's templars.
	var lorin := _u("drc_boss_lorin", "dragon", T.MELEE, [15000, 250, 55, 1.7, 0.4, 1.0], {
		"bounty": 20, "scale": 1.8, "token": _hero_token("zir_myth"), "boss": [
			_ph(1.0, [_ab(K.SLAM, 10.0, 4.0, 1.4, { "radius": 1.8 }), _ab(K.LEAP, 15.0, 7.0, 1.5)]),
			_ph(0.6, [_ab(K.SUMMON, 14.0, 2.0, 1.0, { "unit": shard, "count": 2 }), _ab(K.SHIELD, 18.0, 5.0, 0.2, { "duration": 6.0 })], "BOSS_PHASE_LORIN_DIVE"),
			_ph(0.25, [_ab(K.ENRAGE, 14.0, 0.5, 0.8, { "duration": 10.0 }), _ab(K.SUMMON, 12.0, 3.0, 1.0, { "unit": ember, "count": 5 })], "BOSS_PHASE_LORIN_FREE"),
		] })
	_add_bosses("dragon", [woman, leviathan, lorin])

	var awake := _ph(0.5, [_ab(K.ENRAGE, 16.0, 1.0, 0.6, { "duration": 8.0 }), _ab(K.LEAP, 11.0, 4.0, 1.8)], "BOSS_PHASE_ETRUSIAL")
	awake.dialog = _story_dialog("zir_a3n_06_boss")
	var etrusial := _u("myr_boss_etrusial", "myrkur", T.ASSASSIN, [10000, 240, 35, 1.3, 0.5, 1.1], {
		"bounty": 18, "scale": 1.5, "token": _hero_token("zir_etrusial"), "traits": [_t(TK.REGEN, 15.0)], "boss": [
			_ph(1.0, [_ab(K.LEAP, 13.0, 5.0, 1.6), _ab(K.SUMMON, 15.0, 3.0, 1.0, { "unit": wraith, "count": 2 })]),
			awake,
		] })
	# Ascharam: the mask breaks, but he stays himself - a servant of Myrkur.
	var unmasked := _ph(0.35, [_ab(K.ENRAGE, 15.0, 1.0, 0.7, { "duration": 9.0 }), _ab(K.SUMMON, 13.0, 3.0, 1.0, { "unit": myrk, "count": 5 })], "BOSS_PHASE_ASCHARAM_MASK")
	unmasked.form_name_key = "UNIT_MYR_ASCHARAM_UNMASKED_NAME"
	unmasked.form_scale = 2.2
	unmasked.dialog = _story_dialog("zir_a3c_07_boss")
	var ascharam := _u("myr_ascharam", "myrkur", T.MELEE, [16000, 260, 55, 1.8, 0.36, 1.2], {
		"bounty": 20, "scale": 1.8, "token": _tex("res://assets/units/troops/the_seraph_face.png"), "boss": [
			_ph(1.0, [_ab(K.SHIELD, 17.0, 5.0, 0.15, { "duration": 6.0 }), _ab(K.SUMMON, 16.0, 3.0, 1.0, { "unit": priest, "count": 2 })]),
			_ph(0.7, [_ab(K.SLAM, 9.0, 2.0, 1.4, { "radius": 2.2 }), _ab(K.LEAP, 16.0, 6.0, 1.5)], "BOSS_PHASE_ASCHARAM_LIGHT"),
			unmasked,
		] })
	_add_bosses("myrkur", [etrusial, ascharam])


# ---------------------------------------------------------------------------
# Bosses of the Gol'dagath campaign (M10)
# ---------------------------------------------------------------------------
func _gen_m10_bosses() -> void:
	var warrior: UnitData = load(UNITS % "gol_clan_warrior")
	var guard: UnitData = load(UNITS % "gol_hall_guard")
	var spirit: UnitData = load(UNITS % "gol_ice_spirit")
	var berserker: UnitData = load(UNITS % "gol_berserker")
	var militia: UnitData = load(UNITS % "zir_militia")
	var ember: UnitData = load(UNITS % "drc_ember")
	var myrk: UnitData = load(UNITS % "myr_myrk")
	var brood: UnitData = load(UNITS % "myr_myrk_brood")

	# Act 1: Blutsonne's daughter. Her wounds close; she submits instead of dying.
	var voice := _ph(0.5, [_ab(K.SLAM, 10.0, 2.0, 1.4, { "radius": 1.9 }), _ab(K.SHIELD, 18.0, 5.0, 0.15, { "duration": 5.0 })], "BOSS_PHASE_ARNORA")
	voice.dialog = _story_dialog("gol_a1_09_boss")
	var arnora := _u("gol_boss_arnora", "goldagath", T.MELEE, [5200, 150, 25, 1.7, 0.4, 1.1], {
		"bounty": 12, "flees": true, "scale": 1.4, "token": _hero_token("gol_arnora"), "traits": [_t(TK.REGEN, 12.0)], "boss": [
			_ph(1.0, [_ab(K.SUMMON, 15.0, 4.0, 1.0, { "unit": spirit, "count": 2 })]), voice] })
	# Act 2: the king in the circle of the renowned.
	var fallen := _ph(0.25, [_ab(K.ENRAGE, 15.0, 0.5, 0.8, { "duration": 9.0 }), _ab(K.SLAM, 9.0, 3.0, 1.6, { "radius": 2.0 })], "BOSS_PHASE_BLUTSONNE_2")
	fallen.dialog = _story_dialog("gol_a2_08_boss")
	var king := _u("gol_boss_blutsonne", "goldagath", T.MELEE, [9500, 210, 45, 1.7, 0.4, 1.0], { "bounty": 18, "scale": 1.8, "boss": [
		_ph(1.0, [_ab(K.SUMMON, 15.0, 4.0, 1.0, { "unit": guard, "count": 2 }), _ab(K.SLAM, 12.0, 7.0, 1.3, { "radius": 1.8 })]),
		_ph(0.6, [_ab(K.LEAP, 13.0, 2.0, 1.6), _ab(K.SHIELD, 18.0, 5.0, 0.2, { "duration": 6.0 })], "BOSS_PHASE_BLUTSONNE"), fallen] })
	# Act 3, Darkness: those who can no longer follow her.
	var regin := _u("gol_boss_regin", "goldagath", T.MELEE, [8500, 175, 55, 1.8, 0.4, 0.9], { "bounty": 15, "boss": [
		_ph(1.0, [_ab(K.SHIELD, 15.0, 4.0, 0.2, { "duration": 6.0 }), _ab(K.SUMMON, 15.0, 6.0, 1.0, { "unit": warrior, "count": 3 })]),
		_ph(0.5, [_ab(K.SLAM, 10.0, 2.0, 1.5, { "radius": 1.8 }), _ab(K.SUMMON, 16.0, 5.0, 1.0, { "unit": berserker, "count": 2 })], "BOSS_PHASE_REGIN")] })
	var reithur := _u("gol_boss_reithur", "goldagath", T.MELEE, [7000, 210, 50, 1.6, 0.42, 1.0], {
		"bounty": 15, "token": _hero_token("gol_reithur"), "boss": [
			_ph(1.0, [_ab(K.SLAM, 12.0, 5.0, 1.3, { "radius": 1.7 })]),
			_ph(0.5, [_ab(K.ENRAGE, 17.0, 1.0, 0.6, { "duration": 8.0 }), _ab(K.SHIELD, 18.0, 5.0, 0.2, { "duration": 5.0 })], "BOSS_PHASE_REITHUR")] })
	_add_bosses("goldagath", [arnora, king, regin, reithur])

	# Act 3, Darkness 1: Lorin without the power she took. He escapes.
	var robbed := _u("drc_boss_lorin_robbed", "dragon", T.MELEE, [9000, 215, 45, 1.7, 0.4, 1.0], {
		"bounty": 15, "flees": true, "scale": 1.7, "token": _hero_token("zir_myth"), "boss": [
			_ph(1.0, [_ab(K.SLAM, 11.0, 4.0, 1.3, { "radius": 1.8 })]),
			_ph(0.5, [_ab(K.SUMMON, 14.0, 2.0, 1.0, { "unit": ember, "count": 4 }), _ab(K.ENRAGE, 18.0, 5.0, 0.5, { "duration": 8.0 })], "BOSS_PHASE_ROBBED")] })
	# Finale of Darkness: the same fight as in Zirael's campaign, seen from the other side.
	var dive := _ph(0.5, [_ab(K.SHIELD, 18.0, 1.0, 0.2, { "duration": 6.0 }), _ab(K.LEAP, 14.0, 5.0, 1.5)], "BOSS_PHASE_LORIN_DIVE")
	dive.dialog = _story_dialog("gol_a3n_07_boss")
	var free := _u("drc_boss_lorin_friend", "dragon", T.MELEE, [13000, 245, 50, 1.7, 0.4, 1.0], {
		"bounty": 20, "scale": 1.8, "token": _hero_token("zir_myth"), "texts_of": "drc_boss_lorin", "boss": [
			_ph(1.0, [_ab(K.SLAM, 10.0, 4.0, 1.4, { "radius": 1.8 })]),
			dive,
			_ph(0.2, [_ab(K.ENRAGE, 14.0, 0.5, 0.8, { "duration": 10.0 })], "BOSS_PHASE_LORIN_FREE")] })
	_add_bosses("dragon", [robbed, free])

	# Act 3, Chaos: the drowned man and the army behind him.
	var laugh := _ph(0.6, [_ab(K.ENRAGE, 16.0, 1.0, 0.5, { "duration": 8.0 }), _ab(K.LEAP, 13.0, 4.0, 1.6)], "BOSS_PHASE_FALA")
	laugh.dialog = _story_dialog("gol_a3c_07_boss")
	var fala := _u("myr_boss_fala", "myrkur", T.MELEE, [15000, 250, 45, 1.4, 0.42, 1.1], {
		"bounty": 20, "scale": 1.6, "token": _hero_token("gol_fala"), "traits": [_t(TK.REGEN, 15.0)], "boss": [
			_ph(1.0, [_ab(K.SUMMON, 13.0, 3.0, 1.0, { "unit": myrk, "count": 5 }), _ab(K.SLAM, 12.0, 6.0, 1.3, { "radius": 1.8 })]),
			laugh,
			_ph(0.3, [_ab(K.SUMMON, 10.0, 0.5, 1.0, { "unit": brood, "count": 3 }), _ab(K.SHIELD, 18.0, 4.0, 0.2, { "duration": 6.0 })], "BOSS_PHASE_FALA_2")] })
	# Act 1, Hall of Fires: a lesser lord of the Black Water.
	var lordling := _u("myr_boss_lordling", "myrkur", T.MELEE, [3800, 140, 25, 1.9, 0.42, 0.9], { "bounty": 10, "scale": 1.5, "boss": [
		_ph(1.0, [_ab(K.SUMMON, 15.0, 4.0, 1.0, { "unit": myrk, "count": 3 })]),
		_ph(0.4, [_ab(K.ENRAGE, 18.0, 1.0, 0.4, { "duration": 6.0 })], "BOSS_PHASE_MYRK_LORD")] })
	_add_bosses("myrkur", [fala, lordling])
	var captain := _u("zir_boss_captain", "zireal", T.MELEE, [7000, 175, 55, 1.9, 0.4, 0.9], {
		"bounty": 14, "flees": true, "token": _hero_token("zir_warden"), "boss": [
			_ph(1.0, [_ab(K.SHIELD, 15.0, 4.0, 0.2, { "duration": 6.0 }), _ab(K.SUMMON, 15.0, 6.0, 1.0, { "unit": militia, "count": 3 })]),
			_ph(0.5, [_ab(K.SLAM, 10.0, 2.0, 1.4, { "radius": 1.6 })], "BOSS_PHASE_CAPTAIN_T")] })
	_add_bosses("zireal", [captain])


# ---------------------------------------------------------------------------
# The Azar campaign (M11): the Alar and its bosses. The Alar are almost bosses themselves,
# so the wave generator never draws them; maps place them one by one ("guards").
# ---------------------------------------------------------------------------
func _gen_m11() -> void:
	var risen: UnitData = load(UNITS % "hrk_risen")
	var archer: UnitData = load(UNITS % "hrk_grave_archer")
	var possessed: UnitData = load(UNITS % "hrk_possessed")
	var palace: UnitData = load(UNITS % "hrk_palace_guard")
	var ember: UnitData = load(UNITS % "drc_ember")
	var blade := _u("hrk_alar_blade", "harkim", T.MELEE, [2600, 125, 50, 1.2, 0.6, 0.9], {
		"bounty": 8, "threat": 6.0, "weight": 2, "leak": 2, "scale": 1.25, "traits": [_t(TK.ARMORED, 0.4), _t(TK.BERSERK, 0.4, { "power": 0.5 })] })
	var judge := _u("hrk_alar_judge", "harkim", T.RANGED, [1600, 150, 30, 2.0, 0.6, 2.8], {
		"bounty": 8, "threat": 6.0, "leak": 2, "scale": 1.2, "traits": [_t(TK.BURN, 18.0, { "duration": 4.0 })] })
	var monk := _u("hrk_alar_monk", "harkim", T.RANGED, [1900, 70, 30, 1.8, 0.6, 2.2], {
		"bounty": 8, "threat": 6.0, "leak": 2, "scale": 1.2, "traits": [_t(TK.HEAL_AURA, 120.0, { "radius": 2.2, "interval": 4.0 }), _t(TK.REGEN, 15.0)] })

	var lord := _u("hrk_boss_bone_lord", "harkim", T.MELEE, [3800, 145, 30, 2.1, 0.4, 1.0], {
		"bounty": 10, "scale": 1.6, "token": _tex(ENEMY_ART % "bone_colossus"), "boss": [
			_ph(1.0, [_ab(K.SLAM, 13.0, 5.0, 1.2, { "radius": 1.6 })]),
			_ph(0.45, [_ab(K.SUMMON, 15.0, 1.0, 1.0, { "unit": risen, "count": 4 }), _ab(K.SHIELD, 18.0, 4.0, 0.2, { "duration": 6.0 })], "BOSS_PHASE_BONE_LORD")] })
	# Harkim before Zirael: Lorin drives him back into the sea.
	var coast := _u("hrk_boss_harkim_coast", "harkim", T.RANGED, [9000, 190, 35, 1.8, 0.35, 2.0], {
		"bounty": 18, "flees": true, "scale": 1.8, "texts_of": "hrk_harkim", "traits": [_t(TK.RAISE_DEAD, 0.0, { "radius": 3.0, "interval": 8.0 })], "boss": [
			_ph(1.0, [_ab(K.SUMMON, 13.0, 3.0, 1.0, { "unit": risen, "count": 5 }), _ab(K.SHIELD, 18.0, 6.0, 0.2, { "duration": 6.0 })]),
			_ph(0.5, [_ab(K.SUMMON, 12.0, 0.5, 1.0, { "unit": archer, "count": 4 }), _ab(K.SLAM, 11.0, 3.0, 1.4, { "radius": 2.0 })], "BOSS_PHASE_HARKIM_COAST")] })
	# Sahir walks away laughing the first time. In front of the temple he does not.
	var sahirs := []
	for spec in [["hrk_boss_sahir", 6500, 185, true], ["hrk_boss_sahir_last", 8000, 210, false]]:
		sahirs.append(_u(spec[0], "harkim", T.MELEE, [spec[1], spec[2], 50, 1.4, 0.42, 1.0], {
			"bounty": 14, "flees": spec[3], "scale": 1.5, "texts_of": "hrk_boss_sahir", "boss": [
				_ph(1.0, [_ab(K.LEAP, 14.0, 5.0, 1.5), _ab(K.SHIELD, 18.0, 8.0, 0.15, { "duration": 5.0 })]),
				_ph(0.5, [_ab(K.ENRAGE, 16.0, 0.5, 0.6, { "duration": 8.0 }), _ab(K.SLAM, 11.0, 3.0, 1.4, { "radius": 1.8 })], "BOSS_PHASE_SAHIR")] }))
	# The prince dies on the Darkness path and is freed on the other.
	var princes := []
	for spec in [["hrk_boss_prince", false], ["hrk_boss_prince_freed", true]]:
		princes.append(_u(spec[0], "harkim", T.RANGED, [9000, 180, 35, 1.6, 0.4, 2.0], {
			"bounty": 15, "flees": spec[1], "scale": 1.5, "texts_of": "hrk_boss_prince", "boss": [
				_ph(1.0, [_ab(K.SUMMON, 15.0, 4.0, 1.0, { "unit": palace, "count": 2 })]),
				_ph(0.5, [_ab(K.SUMMON, 14.0, 1.0, 1.0, { "unit": possessed, "count": 3 }), _ab(K.ENRAGE, 18.0, 4.0, 0.5, { "duration": 8.0 })], "BOSS_PHASE_PRINCE")] }))
	var kevthar := _u("hrk_boss_kevthar", "harkim", T.MELEE, [8500, 220, 45, 1.0, 0.45, 1.0], {
		"bounty": 15, "scale": 1.5, "token": _hero_token("aza_kevthar"), "boss": [
			_ph(1.0, [_ab(K.LEAP, 13.0, 4.0, 1.5)]),
			_ph(0.5, [_ab(K.SHIELD, 16.0, 0.5, 0.25, { "duration": 6.0 }), _ab(K.ENRAGE, 17.0, 6.0, 0.6, { "duration": 8.0 })], "BOSS_PHASE_KEVTHAR")] })
	_add_bosses("harkim", [coast, lord] + sahirs + princes + [kevthar])
	_add_summons("harkim", [blade, judge, monk])

	var azagor := _u("drc_boss_azagor", "dragon", T.RANGED, [11000, 220, 35, 1.9, 0.36, 2.2], {
		"bounty": 18, "scale": 1.6, "token": _hero_token("aza_azagor"), "traits": [_t(TK.BURN, 22.0, { "duration": 4.0 })], "boss": [
			_ph(1.0, [_ab(K.SUMMON, 14.0, 3.0, 1.0, { "unit": ember, "count": 4 })]),
			_ph(0.6, [_ab(K.SLAM, 10.0, 2.0, 1.5, { "radius": 2.2 }), _ab(K.SHIELD, 18.0, 5.0, 0.15, { "duration": 5.0 })], "BOSS_PHASE_AZAGOR"),
			_ph(0.25, [_ab(K.ENRAGE, 14.0, 0.5, 0.7, { "duration": 9.0 }), _ab(K.SLAM, 8.0, 3.0, 1.6, { "radius": 2.6 })], "BOSS_PHASE_AZAGOR_2")] })
	_add_bosses("dragon", [azagor])

	# The two bosses from M8 get their scenes.
	var captain: UnitData = load(UNITS % "hrk_palace_captain")
	if captain.boss_phases[1].dialog == null:
		captain.boss_phases[1].dialog = _story_dialog("aza_a1_09_boss")
		_patch(captain, "dialog")
	var harkim: UnitData = load(UNITS % "hrk_harkim")
	if harkim.boss_phases.size() == 2:
		harkim.boss_phases[1].dialog = _story_dialog("aza_a3_boss")
		harkim.boss_phases.append(_ph(0.2, [_ab(K.ENRAGE, 14.0, 0.5, 0.8, { "duration": 10.0 }), _ab(K.SUMMON, 12.0, 2.0, 1.0, { "unit": risen, "count": 5 })], "BOSS_PHASE_HARKIM_LAST"))
		_patch(harkim, "dialog, last phase")


func _add_summons(roster_id: String, list: Array) -> void:
	var r: EnemyRoster = load(ROSTERS % roster_id)
	var fresh := list.filter(func(u): return u not in r.summons)
	if not fresh.is_empty():
		r.summons.append_array(fresh)
		_patch(r, "summons")


func _add_bosses(roster_id: String, bosses: Array) -> void:
	var r: EnemyRoster = load(ROSTERS % roster_id)
	var why := []
	for b in bosses:
		if b not in r.bosses:
			r.bosses.append(b)
			why.append(b.id)
	if not why.is_empty():
		_patch(r, "bosses " + ", ".join(PackedStringArray(why)))


# Dialogs come from the shared story structure (tools/campaign_story.gd).
func _story_dialog(id: String) -> DialogData:
	return _save(CampaignStory.build_dialog(id), "res://data/dialogs/%s.tres" % id)
