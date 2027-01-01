# Endgame content (M13): the endless map, the blessings of Eldur and Galdur and the own
# ability every hero gains as a myth. Like the other generators it never overwrites files;
# in heroes it only fills an empty ability_myth.
#   godot --headless --path . --script res://tools/gen_endgame.gd
extends SceneTree

const K := Enums.AbilityKind
const UNITS := "res://data/units/%s.tres"

## Enums.BlessingEffect: [id, power, values]
const BLESSINGS := {
	Enums.BlessingEffect.ATTACK: ["eld_wrath", 0, [0.12, 0.24, 0.36]],
	Enums.BlessingEffect.BURN_HITS: ["eld_sparks", 0, [0.10, 0.20, 0.30]],
	Enums.BlessingEffect.BURN_POWER: ["eld_ember", 0, [0.50, 1.0, 1.5]],
	Enums.BlessingEffect.LIFESTEAL: ["eld_blood", 0, [0.05, 0.10, 0.15]],
	Enums.BlessingEffect.RAGE: ["eld_defiance", 0, [0.40, 0.80, 1.20]],
	Enums.BlessingEffect.BOUNTY: ["eld_spoils", 0, [0.25, 0.50, 0.75]],
	Enums.BlessingEffect.COOLDOWN: ["gal_clarity", 1, [0.20, 0.40, 0.60]],
	Enums.BlessingEffect.REGEN: ["gal_wellspring", 1, [0.20, 0.40, 0.60]],
	Enums.BlessingEffect.TOWERS: ["gal_runes", 1, [0.20, 0.40, 0.60]],
	Enums.BlessingEffect.SHIELD: ["gal_veil", 1, [0.12, 0.24, 0.36]],
	Enums.BlessingEffect.HEAL: ["gal_breath", 1, [0.05, 0.10, 0.15]],
	Enums.BlessingEffect.DEPLOY: ["gal_paths", 1, [0.10, 0.20, 0.30]],
}

## The rift remembers the bosses of all campaigns (not the story variants).
const MEMORIES := ["zir_boss_egon", "zir_boss_thorgrimm", "gol_boss_grom", "gol_boss_iskor", "gol_boss_blutsonne",
	"drc_demon_lord", "drc_makgorax", "drc_surt", "drc_leviathan", "drc_boss_azagor",
	"hrk_boss_bone_lord", "hrk_boss_kevthar", "hrk_boss_prince", "hrk_harkim"]

## Ability id: [heroes, kind, power, radius, cooldown, further fields]
const MYTH_ABILITIES := {
	"royal_discipline": [["zir_warden"], K.STUN, 0.0, 3.0, 28.0, { "duration": 4.0 }],
	"rain_of_arrows": [["zir_archer"], K.STRIKE, 3.0, 3.5, 24.0, {}],
	"lantern_light": [["zir_mender"], K.HEAL, 2.95, 4.5, 28.0, {}],
	"last_dance": [["zir_bladesinger"], K.FORM, 0.6, 1.4, 32.0, { "duration": 10.0, "lifesteal": 0.2 }],
	"what_sleeps_within": [["zir_etrusial", "aza_etrusial"], K.FORM, 0.9, 1.5, 0.0, { "duration": 10.0, "lifesteal": 0.2, "charge_kills": 14 }],
	"every_branch": [["zir_liliana", "aza_liliana"], K.STRIKE, 4.0, 4.0, 34.0, { "self_cost": 0.25 }],
	"black_water": [["gol_grom"], K.FORM, 1.0, 1.4, 32.0, { "duration": 10.0 }],
	"ice_cliff": [["gol_iskor"], K.STUN, 0.0, 3.5, 30.0, { "duration": 3.5 }],
	"call_of_the_owls": [["gol_reithur"], K.SUMMON, 1.0, 0.0, 30.0, { "duration": 16.0, "summon_unit": "gol_clansman", "summon_count": 4 }],
	"plateau_spirits": [["gol_thora"], K.SUMMON, 1.0, 0.0, 30.0, { "duration": 15.0, "summon_unit": "gol_ice_spirit", "summon_count": 3 }],
	"grimm_laughs": [["gol_fala"], K.STRIKE, 9.0, 0.0, 24.0, { "lifesteal": 0.4 }],
	"her_voice": [["gol_arnora"], K.STUN, 0.0, 4.0, 32.0, { "duration": 3.5 }],
	"the_whole_regiment": [["aza_ibraham"], K.SUMMON, 1.0, 0.0, 32.0, { "duration": 16.0, "summon_unit": "aza_regiment", "summon_count": 5 }],
	"twenty_years": [["aza_kevthar"], K.FORM, 1.2, 1.2, 30.0, { "duration": 10.0, "self_cost": 0.2 }],
	"thousand_knives": [["aza_nadarin"], K.STRIKE, 1.8, 3.0, 9.0, {}],
	"phoenix_ash": [["aza_shanyi"], K.HEAL, 4.0, 4.5, 28.0, {}],
	"world_fire": [["aza_azagor"], K.STRIKE, 2.4, 3.5, 32.0, { "burn_power": 0.6, "burn_time": 12.0 }],
}

var created := 0
var patched := 0


func _initialize() -> void:
	for effect in BLESSINGS:
		var e: Array = BLESSINGS[effect]
		var b := BlessingData.new()
		b.id = e[0]
		b.name_key = "BLESSING_%s_NAME" % b.id.to_upper()
		b.desc_key = "BLESSING_%s_DESC" % b.id.to_upper()
		b.power = e[1]
		b.effect = effect
		b.values.assign(e[2])
		_save(b, "res://data/blessings/%s.tres" % b.id)
	for id in MYTH_ABILITIES:
		_myth_ability(id, MYTH_ABILITIES[id])
	for id in CampaignStoryEndgame.DIALOGS:
		_save(CampaignStory.build_dialog(id), "res://data/dialogs/%s.tres" % id)
	_save(CampaignStory.build_cutscene("ritual_intro", "ritual"), "res://data/cutscenes/ritual_intro.tres")
	_rift()
	print("GEN_ENDGAME_DONE created=%d patched=%d" % [created, patched])
	quit()


func _myth_ability(id: String, e: Array) -> void:
	var a := AbilityData.new()
	a.id = id
	a.name_key = "ABILITY_%s_NAME" % id.to_upper()
	a.desc_key = "ABILITY_%s_DESC" % id.to_upper()
	a.kind = e[1]
	a.power = e[2]
	a.radius = e[3]
	a.duration = 0.0
	a.cooldown = e[4]
	for k in e[5]:
		a.set(k, load(UNITS % e[5][k]) if k == "summon_unit" else e[5][k])
	a = _save(a, "res://data/abilities/%s.tres" % id)
	for hid in e[0]:
		var path := "res://data/heroes/%s.tres" % hid
		var h: HeroData = load(path)
		if h.ability_myth == null:
			h.ability_myth = a
			ResourceSaver.save(h, path)
			patched += 1


func _rift() -> void:
	var layout: MapLayout = null
	for spec in CampaignLayouts.endgame():
		layout = _save(load("res://tools/gen_campaign.gd").build_layout(spec), "res://data/maps/%s.tres" % spec["id"])
	var ws := WaveSet.new()
	ws.id = "rift"
	ws.name_key = "MAP_RIFT_NAME"
	ws.subtitle_key = "MAP_RIFT_SUB"
	ws.faction_id = ""   # all campaigns
	ws.enemy_faction_id = "myrkur"
	ws.act = 3
	ws.layout = layout
	ws.tileset = load("res://assets/tiles/fog_iso_tileset.tres")
	ws.endless = true
	for id in MEMORIES:
		ws.endless_bosses.append(load(UNITS % id))
	ws.intro = _save(CampaignStory.build_cutscene("rift_intro"), "res://data/cutscenes/rift_intro.tres")
	ws.start_resource = 24
	ws.prep_time = 45.0
	ws.reward_gold = 0
	ws.reward_material = 0
	_save(ws, "res://data/rift/rift.tres")


func _save(res: Resource, path: String) -> Resource:
	if FileAccess.file_exists(path):
		return load(path)
	DirAccess.make_dir_recursive_absolute(path.get_base_dir())
	res.take_over_path(path)
	if ResourceSaver.save(res, path) != OK:
		push_error("save failed %s" % path)
	created += 1
	return res
