# The stage-3 bonus of every hero (HeroPassive). Like the other generators it never
# overwrites files; in heroes it only fills an empty `passive`.
#   godot --headless --path . --script res://tools/gen_passives.gd
extends SceneTree

const K := Enums.PassiveKind
const HEROES := "res://data/heroes/%s.tres"
const PASSIVES := "res://data/passives/%s.tres"

## Passive id: [heroes, kind, value, further fields]
const LIST := {
	"flame_blades": [["zir_mender"], K.BURN, 0.12, { "duration": 3.0 }],
	"one_more": [["zir_warden"], K.BLOCK, 1.0, {}],
	"head_money": [["zir_archer"], K.BOUNTY, 1.0, {}],
	"dance_step": [["zir_bladesinger"], K.DODGE, 0.2, {}],
	"executioner": [["zir_etrusial", "aza_etrusial"], K.EXECUTE, 0.5, { "limit": 0.3 }],
	"composure": [["zir_liliana", "aza_liliana"], K.COMPOSURE, 2.0, {}],
	"dragon_ember": [["zir_myth"], K.BURN, 0.2, { "duration": 3.0 }],
	"bloodthirst": [["gol_illya"], K.BLOODTHIRST, 0.05, {}],
	"chieftain": [["gol_grom"], K.CHIEFTAIN, 0.15, { "radius": 1.5 }],
	"grimms_hunger": [["gol_fala"], K.HUNGER, 0.03, { "limit": 0.45 }],
	"big_game": [["gol_iskor"], K.BIG_GAME, 0.3, { "limit": 2.0 }],
	"concussion": [["gol_reithur"], K.STAGGER, 5.0, { "duration": 1.0 }],
	"icy_air": [["gol_arnora"], K.CHILL, 0.15, { "radius": 2.5 }],
	"ancestral_blood": [["gol_thora"], K.ZEAL, 0.15, { "duration": 3.0 }],
	"white_heat": [["aza_ardavan"], K.WHITE_HEAT, 0.25, {}],
	"world_blaze": [["aza_azagor"], K.WIDE_BLAST, 0.4, {}],
	"weak_spot": [["aza_nadarin"], K.WEAK_SPOT, 4.0, {}],
	"last_oath": [["aza_kevthar"], K.LAST_OATH, 0.4, { "limit": 0.4 }],
	"tough_dog": [["aza_ibraham"], K.TOUGH, 0.3, { "limit": 0.5 }],
	"warmth": [["aza_shanyi"], K.WARMTH, 0.3, { "duration": 3.0 }],
}


func _initialize() -> void:
	var created := 0
	var patched := 0
	DirAccess.make_dir_recursive_absolute("res://data/passives")
	for id in LIST:
		var e: Array = LIST[id]
		var path := PASSIVES % id
		if not FileAccess.file_exists(path):
			var p := HeroPassive.new()
			p.id = id
			p.name_key = "PASSIVE_%s_NAME" % id.to_upper()
			p.desc_key = "PASSIVE_%s_DESC" % id.to_upper()
			p.kind = e[1]
			p.value = e[2]
			for k in e[3]:
				p.set(k, e[3][k])
			p.take_over_path(path)
			ResourceSaver.save(p, path)
			created += 1
		for hid in e[0]:
			var h: HeroData = load(HEROES % hid)
			if h.passive == null:
				h.passive = load(path)
				ResourceSaver.save(h, HEROES % hid)
				patched += 1
	print("GEN_PASSIVES_DONE created=%d patched=%d" % [created, patched])
	quit()
