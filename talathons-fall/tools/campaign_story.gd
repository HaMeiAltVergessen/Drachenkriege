# Structure of the Zirael story: who speaks in which scene, over which picture
# (Gol'dagath: campaign_story_gol.gd; the builders below serve both).
# The texts live in localization/text.csv (CS_<ID>_<n> / DIALOG_<ID>_<n>, numbered
# through the whole scene); this file only fixes speakers, pictures and order.
# Used by tools/gen_campaign.gd and tools/gen_enemies.gd.
class_name CampaignStory

## Letter -> [speaker key, hero whose token is the portrait ("" = none)]
const SPEAKERS := {
	"E": ["SPEAKER_NARRATOR", ""], "T": ["HERO_ZIR_WARDEN_NAME", "zir_warden"],
	"L": ["HERO_ZIR_MYTH_NAME", "zir_myth"], "G": ["HERO_ZIR_BLADESINGER_NAME", "zir_bladesinger"],
	"I": ["HERO_ZIR_LILIANA_NAME", "zir_liliana"], "R": ["HERO_ZIR_ETRUSIAL_NAME", "zir_etrusial"],
	"A": ["UNIT_MYR_ASCHARAM_NAME", ""], "D": ["UNIT_DRC_DRAGON_WOMAN_NAME", ""],
	"F": ["UNIT_GOL_BOSS_FEUERKOPF_NAME", ""], "M": ["UNIT_GOL_BOSS_GROM_NAME", ""],
	"S": ["SPEAKER_SOLDIER", ""], "B": ["SPEAKER_BEGGAR", ""], "N": ["SPEAKER_NORTHMAN", ""],
	"V": ["SPEAKER_VOICE", ""], "X": ["SPEAKER_NORON", ""], "Y": ["HERO_ZIR_MENDER_NAME", "zir_mender"], "O": ["HERO_GOL_ARNORA_NAME", "gol_arnora"], "W": ["UNIT_MYR_MYRK_NAME", ""],
}
## Placeholder colour of a panel until its picture exists.
const COLORS := {
	"forest": Color(0.10, 0.17, 0.12), "fire": Color(0.30, 0.12, 0.08), "stone": Color(0.22, 0.21, 0.20),
	"city": Color(0.26, 0.20, 0.14), "camp": Color(0.24, 0.18, 0.10), "fog": Color(0.30, 0.32, 0.31),
	"ice": Color(0.16, 0.24, 0.32), "snow": Color(0.26, 0.30, 0.34), "sea": Color(0.07, 0.17, 0.24),
	"dark": Color(0.07, 0.06, 0.10), "light": Color(0.36, 0.32, 0.20),
}

## Cutscene id -> panels [picture id, colour, title key, speakers line by line]
## and, for panels that depend on a finished campaign, [..., faction id, Enums.ActVariant]
const CUTSCENES := {
	"epilogue": [["cs_epilogue_1", "dark", "UI_EPILOGUE", "EVLVLXLXL"], ["cs_epilogue_2", "fog", "", "ELX"],
		["cs_epilogue_zir_n", "light", "FACTION_ZIREAL_NAME", "LXL", "zireal", Enums.ActVariant.NOBLE],
		["cs_epilogue_zir_c", "fire", "FACTION_ZIREAL_NAME", "LXL", "zireal", Enums.ActVariant.CORRUPT],
		["cs_epilogue_gol_n", "ice", "FACTION_GOLDAGATH_NAME", "LXL", "goldagath", Enums.ActVariant.NOBLE],
		["cs_epilogue_gol_c", "sea", "FACTION_GOLDAGATH_NAME", "LXL", "goldagath", Enums.ActVariant.CORRUPT],
		["cs_epilogue_aza_n", "light", "FACTION_AZAR_NAME", "LXL", "azar", Enums.ActVariant.NOBLE],
		["cs_epilogue_aza_c", "fire", "FACTION_AZAR_NAME", "LXL", "azar", Enums.ActVariant.CORRUPT],
		["cs_epilogue_2", "fog", "", "LXL"], ["cs_epilogue_3", "fog", "", "EYLYLYL"], ["cs_epilogue_4", "fire", "", "ELYLYE"],
		["cs_epilogue_5", "fire", "", "EXYXYX"], ["cs_epilogue_6", "dark", "", "LYLYELXE"]],
	"zir_p_00_outro": [["cs_zir_p_00_5", "fog", "", "ELE"]],
	"zir_a1_01_intro": [["cs_zir_a1_01_1", "forest", "MAP_ZIR_A1_01_NAME", "EGTILT"]],
	"zir_a1_01_outro": [["cs_zir_a1_01_2", "forest", "", "ELI"]],
	"zir_a1_02_intro": [["cs_zir_a1_02_1", "forest", "MAP_ZIR_A1_02_NAME", "ETILGL"]],
	"zir_a1_02_outro": [["cs_zir_a1_02_2", "forest", "", "TLE"]],
	"zir_a1_03_intro": [["cs_zir_a1_03_1", "fire", "MAP_ZIR_A1_03_NAME", "EGILE"]],
	"zir_a1_03_outro": [["cs_zir_a1_03_2", "fire", "", "ETL"]],
	"zir_a1_04_intro": [["cs_zir_a1_04_1", "dark", "MAP_ZIR_A1_04_NAME", "ELGLRT"]],
	"zir_a1_04_outro": [["cs_zir_a1_04_2", "dark", "", "ERL"]],
	"zir_a1_05_intro": [["cs_zir_a1_05_1", "dark", "MAP_ZIR_A1_05_NAME", "EIGLTE"]],
	"zir_a1_05_outro": [["cs_zir_a1_05_2", "light", "", "EE"], ["cs_zir_a1_05_3", "city", "", "ERT"]],
	"zir_a1_06_intro": [["cs_zir_a1_06_1", "city", "MAP_ZIR_A1_06_NAME", "ESTRET"]],
	"zir_a1_06_outro": [["cs_zir_a1_06_2", "city", "", "EGT"]],
	"zir_a1_07_intro": [["cs_zir_a1_07_1", "city", "MAP_ZIR_A1_07_NAME", "ETLTLE"]],
	"zir_a1_07_outro": [["cs_zir_a1_07_2", "city", "", "LTL"]],
	"zir_a1_08_intro": [["cs_zir_a1_08_1", "camp", "MAP_ZIR_A1_08_NAME", "ESGET"]],
	"zir_a1_08_outro": [["cs_zir_a1_08_2", "camp", "", "TL"]],
	"zir_a1_09_intro": [["cs_zir_a1_09_1", "city", "MAP_ZIR_A1_09_NAME", "EERE"], ["cs_zir_a1_09_3", "light", "", "GT"]],
	"zir_a1_09_outro": [["cs_zir_a1_09_2", "light", "", "ETGLT"]],
	"zir_act2_intro": [["cs_zir_a2_intro", "snow", "", "ELTLG"]],
	"zir_a2_01_intro": [["cs_zir_a2_01_1", "stone", "MAP_ZIR_A2_01_NAME", "ESTRL"]],
	"zir_a2_01_outro": [["cs_zir_a2_01_2", "stone", "", "EL"]],
	"zir_a2_02_intro": [["cs_zir_a2_02_1", "fog", "MAP_ZIR_A2_02_NAME", "EGLTL"]],
	"zir_a2_02_outro": [["cs_zir_a2_02_2", "fog", "", "ETL"]],
	"zir_a2_03_intro": [["cs_zir_a2_03_1", "ice", "MAP_ZIR_A2_03_NAME", "ENTLG"]],
	"zir_a2_03_outro": [["cs_zir_a2_03_2", "ice", "", "ERLR"]],
	"zir_a2_04_intro": [["cs_zir_a2_04_1", "ice", "MAP_ZIR_A2_04_NAME", "ETILIT"]],
	"zir_a2_04_outro": [["cs_zir_a2_04_2", "ice", "", "EITI"]],
	"zir_a2_05_intro": [["cs_zir_a2_05_1", "ice", "MAP_ZIR_A2_05_NAME", "ESTST"]],
	"zir_a2_05_outro": [["cs_zir_a2_05_2", "ice", "", "ET"]],
	"zir_a2_06_intro": [["cs_zir_a2_06_1", "ice", "MAP_ZIR_A2_06_NAME", "EFTLG"]],
	"zir_a2_06_outro": [["cs_zir_a2_06_2", "ice", "", "FTR"]],
	"zir_a2_07_intro": [["cs_zir_a2_07_1", "snow", "MAP_ZIR_A2_07_NAME", "EBIGT"]],
	"zir_a2_07_outro": [["cs_zir_a2_07_2", "snow", "", "EBE"]],
	"zir_a2_08_intro": [["cs_zir_a2_08_1", "sea", "MAP_ZIR_A2_08_NAME", "ELDGLE"]],
	"zir_a2_08_outro": [["cs_zir_a2_boss", "sea", "", "EST"]],
	"zir_act2_outro": [["cs_zir_a2_choice", "dark", "", "E"], ["cs_zir_a2_choice_light", "light", "", "AG"], ["cs_zir_a2_choice_fire", "fire", "", "LLTLIE"]],
	"zir_act3_noble_intro": [["cs_zir_a3_dark", "light", "", "EALE"]],
	"zir_a3n_01_intro": [["cs_zir_a3n_01_1", "light", "MAP_ZIR_A3N_01_NAME", "EITIEG"]],
	"zir_a3n_01_outro": [["cs_zir_a3n_01_2", "light", "", "ETR"]],
	"zir_a3n_02_intro": [["cs_zir_a3n_02_1", "sea", "MAP_ZIR_A3N_02_NAME", "EAGTE"]],
	"zir_a3n_02_outro": [["cs_zir_a3n_02_2", "sea", "", "EDE"]],
	"zir_a3n_03_intro": [["cs_zir_a3n_03_1", "snow", "MAP_ZIR_A3N_03_NAME", "ENTN"]],
	"zir_a3n_03_outro": [["cs_zir_a3n_03_2", "snow", "", "ET"]],
	"zir_a3n_04_intro": [["cs_zir_a3n_04_1", "ice", "MAP_ZIR_A3N_04_NAME", "EMTM"]],
	"zir_a3n_04_outro": [["cs_zir_a3n_04_2", "ice", "", "EGR"]],
	"zir_a3n_05_intro": [["cs_zir_a3n_05_1", "dark", "MAP_ZIR_A3N_05_NAME", "ERTRTE"]],
	"zir_a3n_05_outro": [["cs_zir_a3n_05_2", "dark", "", "ETG"]],
	"zir_a3n_06_intro": [["cs_zir_a3n_06_1", "dark", "MAP_ZIR_A3N_06_NAME", "ETAGR"]],
	"zir_a3n_06_outro": [["cs_zir_a3n_06_2", "dark", "", "EGT"]],
	"zir_a3n_07_intro": [["cs_zir_a3n_07_1", "fire", "MAP_ZIR_A3N_07_NAME", "ELTLGL"]],
	"zir_a3n_07_outro": [["cs_zir_a3n_07_2", "light", "", "EGA"]],
	"zir_act3_noble_outro": [["cs_zir_a3n_end", "light", "", "ETLEW"]],
	"zir_act3_corrupt_intro": [["cs_zir_a3_chaos", "fire", "", "TEGTG"]],
	"zir_a3c_01_intro": [["cs_zir_a3c_01_1", "camp", "MAP_ZIR_A3C_01_NAME", "ESIL"]],
	"zir_a3c_01_outro": [["cs_zir_a3c_01_2", "camp", "", "ETL"]],
	"zir_a3c_02_intro": [["cs_zir_a3c_02_1", "sea", "MAP_ZIR_A3C_02_NAME", "ELDTE"]],
	"zir_a3c_02_outro": [["cs_zir_a3c_02_2", "sea", "", "EIL"]],
	"zir_a3c_03_intro": [["cs_zir_a3c_03_1", "snow", "MAP_ZIR_A3C_03_NAME", "ENTNL"]],
	"zir_a3c_03_outro": [["cs_zir_a3c_03_2", "snow", "", "ENEOT"]],
	"zir_a3c_04_intro": [["cs_zir_a3c_04_1", "light", "MAP_ZIR_A3C_04_NAME", "EGTGLG"]],
	"zir_a3c_04_outro": [["cs_zir_a3c_04_2", "light", "", "EGLE"]],
	"zir_a3c_05_intro": [["cs_zir_a3c_05_1", "dark", "MAP_ZIR_A3C_05_NAME", "EWRLR"]],
	"zir_a3c_05_outro": [["cs_zir_a3c_05_2", "dark", "", "ERT"]],
	"zir_a3c_06_intro": [["cs_zir_a3c_06_1", "fire", "MAP_ZIR_A3C_06_NAME", "ELILTE"]],
	"zir_a3c_06_outro": [["cs_zir_a3c_06_2", "fire", "", "EVIL"]],
	"zir_a3c_07_intro": [["cs_zir_a3c_07_1", "light", "MAP_ZIR_A3C_07_NAME", "EATALE"]],
	"zir_a3c_07_outro": [["cs_zir_a3c_07_2", "fire", "", "ETL"]],
	"zir_act3_corrupt_outro": [["cs_zir_a3c_end", "fire", "", "EDLTLE"]],
}

## Dialogs during a match
const DIALOGS := {
	"zir_a1_04_fall": "ETL",
	"zir_a2_08_boss": "EDT",
	"zir_a3n_06_boss": "RGE",
	"zir_a3c_07_boss": "EALA",
}

## Base conversations: id -> [speakers, map that must be cleared ("" = always)]
const HUB := {
	"zir_hub_warden_1": ["TTT", ""],
	"zir_hub_lassau_2": ["GTG", "zir_a1_09"],
	"zir_hub_camp_1": ["ST", "zir_a1_05"],
	"zir_hub_camp_2": ["SI", "zir_a2_04"],
	"zir_hub_samron_1": ["ERT", "zir_a1_03"],
	"zir_hub_samron_2": ["LTL", "zir_a2_06"],
	"zir_hub_senate_1": ["ET", "zir_a1_06"],
	"zir_hub_senate_2": ["TI", "zir_a2_07"],
}


## The tables of the campaign a scene belongs to (by its id prefix).
static func _tables(id: String) -> Dictionary:
	if id.begins_with("gol_"):
		return { "speakers": CampaignStoryGol.SPEAKERS, "cutscenes": CampaignStoryGol.CUTSCENES,
			"dialogs": CampaignStoryGol.DIALOGS, "hub": CampaignStoryGol.HUB }
	if id.begins_with("aza_"):
		return { "speakers": CampaignStoryAza.SPEAKERS, "cutscenes": CampaignStoryAza.CUTSCENES,
			"dialogs": CampaignStoryAza.DIALOGS, "hub": CampaignStoryAza.HUB }
	if id.begins_with("rift_") or id.begins_with("ritual_"):
		return { "speakers": CampaignStoryEndgame.SPEAKERS, "cutscenes": CampaignStoryEndgame.CUTSCENES,
			"dialogs": CampaignStoryEndgame.DIALOGS, "hub": CampaignStoryEndgame.HUB }
	return { "speakers": SPEAKERS, "cutscenes": CUTSCENES, "dialogs": DIALOGS, "hub": HUB }


static func has_cutscene(id: String) -> bool:
	return _tables(id)["cutscenes"].has(id)


static func _dialog(id: String, speakers: String, key_prefix: String, first: int) -> DialogData:
	var d := DialogData.new()
	d.id = id
	for i in speakers.length():
		var who: Array = _tables(id)["speakers"][speakers[i]]
		var l := DialogLine.new()
		l.speaker_name_key = who[0]
		l.text_key = "%s_%d" % [key_prefix, first + i]
		if who[1] != "":
			l.portrait = (load("res://data/heroes/%s.tres" % who[1]) as HeroData).token
		d.lines.append(l)
	return d


static func build_dialog(id: String) -> DialogData:
	var t := _tables(id)
	var hub: Dictionary = t["hub"]
	var d := _dialog(id, hub[id][0] if hub.has(id) else t["dialogs"][id], "DIALOG_" + id.to_upper(), 1)
	if hub.has(id):
		d.requires_cleared = hub[id][1]
	return d


## The dialogs are embedded in the cutscene (one per panel).
static func build_cutscene(id: String, music := "") -> CutsceneData:
	var c := CutsceneData.new()
	c.id = id
	c.music_key = music
	var line := 1
	for spec in _tables(id)["cutscenes"][id]:
		var p := CutscenePanel.new()
		p.image_id = spec[0]
		p.color = COLORS[spec[1]]
		p.title_key = spec[2]
		p.dialog = _dialog("%s_%d" % [id, c.panels.size() + 1], spec[3], "CS_" + id.to_upper(), line)
		line += (spec[3] as String).length()
		if spec.size() > 4:
			p.if_faction = spec[4]
			p.if_side = spec[5]
		c.panels.append(p)
	return c
