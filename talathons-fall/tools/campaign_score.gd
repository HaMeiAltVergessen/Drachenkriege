# Which track plays in which scene (MUSIC.md), as data for tools/gen_score.gd.
# Scenes not listed play "story".
class_name CampaignScore

## Scene id -> track, or [track, { panel number (from 1): track }]. A trailing "~" = far away, muffled.
const SCENES := {
	# --- Zirael ---
	"zir_a1_01_intro": "memory", "zir_a1_01_outro": "memory", "zir_a1_02_intro": "memory", "zir_a1_02_outro": "memory",
	"zir_a1_03_intro": "memory", "zir_a1_03_outro": "memory", "zir_a1_04_intro": "memory", "zir_a1_04_outro": "memory",
	"zir_a1_05_intro": "memory", "zir_a1_05_outro": ["memory", { 2: "story" }],
	"zir_a1_08_intro": "song_zireal",
	"zir_a1_09_intro": ["story", { 2: "false_light" }], "zir_a1_09_outro": "false_light",
	"zir_act2_intro": "song_zireal",
	"zir_a2_02_outro": "dragon", "zir_a2_03_outro": "dragon", "zir_a2_04_outro": "night",
	"zir_a2_08_intro": "dragon", "zir_a2_08_outro": "dragon",
	"zir_act2_outro": ["choice", { 2: "false_light", 3: "dragon" }],
	"zir_act3_noble_intro": "false_light", "zir_a3n_01_intro": "false_light", "zir_a3n_01_outro": "false_light",
	"zir_a3n_02_intro": "false_light", "zir_a3n_02_outro": "farewell",
	"zir_a3n_05_intro": "night", "zir_a3n_05_outro": "farewell",
	"zir_a3n_06_intro": "false_light", "zir_a3n_06_outro": "farewell",
	"zir_a3n_07_intro": "farewell", "zir_a3n_07_outro": "false_light", "zir_act3_noble_outro": "end_zireal_dark",
	"zir_act3_corrupt_intro": "dragon", "zir_a3c_02_intro": "dragon",
	"zir_a3c_04_intro": "farewell", "zir_a3c_04_outro": "farewell", "zir_a3c_05_outro": "night",
	"zir_a3c_06_intro": "dragon", "zir_a3c_06_outro": "dragon",
	"zir_a3c_07_intro": "false_light", "zir_act3_corrupt_outro": "end_zireal_chaos",
	# --- Gol'dagath ---
	"gol_a1_02_outro": "memory", "gol_a1_03_intro": "song_goldagath",
	"gol_a1_05_intro": "dragon", "gol_a1_05_outro": "dragon", "gol_a1_06_outro": "night",
	"gol_a1_09_intro": ["dragon", { 2: "story" }], "gol_a1_09_outro": "night",
	"gol_a2_01_intro": "farewell", "gol_a2_01_outro": "farewell", "gol_a2_04_outro": "farewell",
	"gol_a2_08_outro": "song_goldagath", "gol_act2_outro": ["night", { 2: "choice" }],
	"gol_act3_noble_intro": "false_light", "gol_a3n_01_outro": "farewell", "gol_a3n_02_outro": "false_light",
	"gol_a3n_03_outro": "farewell", "gol_a3n_04_outro": "false_light",
	"gol_a3n_05_intro": "song_goldagath~", "gol_a3n_05_outro": "farewell",
	"gol_a3n_06_intro": "dragon", "gol_a3n_06_outro": "farewell",
	"gol_a3n_07_intro": "farewell", "gol_a3n_07_outro": "farewell", "gol_act3_noble_outro": "end_goldagath_dark",
	"gol_act3_corrupt_intro": "night", "gol_a3c_01_intro": "dragon", "gol_a3c_01_outro": "dragon",
	"gol_a3c_02_intro": "dragon", "gol_a3c_02_outro": "dragon",
	"gol_a3c_03_intro": "false_light", "gol_a3c_03_outro": "farewell",
	"gol_a3c_04_intro": "false_light", "gol_a3c_04_outro": "farewell", "gol_a3c_05_outro": "night",
	"gol_a3c_07_intro": "farewell", "gol_a3c_07_outro": "farewell", "gol_act3_corrupt_outro": "end_goldagath_chaos",
	# --- Azar ---
	"aza_a1_02_outro": "farewell", "aza_a1_04_outro": "farewell", "aza_a1_06_outro": "farewell",
	"aza_a1_08_outro": "farewell", "aza_a1_09_outro": "farewell",
	"aza_a2_03_outro": "night", "aza_a2_04_outro": "night", "aza_a2_07_intro": "night", "aza_a2_07_outro": "night",
	"aza_act2_outro": ["choice", { 2: "false_light", 3: "dragon" }],
	"aza_act3_noble_intro": "false_light", "aza_a3n_01_intro": "farewell", "aza_a3n_01_outro": "farewell",
	"aza_a3n_02_outro": "false_light", "aza_a3n_03_outro": "farewell", "aza_a3n_04_outro": "farewell",
	"aza_a3n_05_intro": "night", "aza_a3n_05_outro": "farewell", "aza_a3n_06_intro": "farewell", "aza_a3n_06_outro": "farewell",
	"aza_a3n_07_outro": "false_light", "aza_act3_noble_outro": "end_azar_dark",
	"aza_act3_corrupt_intro": "dragon", "aza_a3c_01_intro": "dragon", "aza_a3c_01_outro": "night", "aza_a3c_02_outro": "night",
	"aza_a3c_03_intro": "song_azar", "aza_a3c_03_outro": "song_azar", "aza_a3c_04_outro": "farewell",
	"aza_a3c_05_outro": "night", "aza_a3c_06_outro": "farewell", "aza_a3c_07_outro": "farewell",
	"aza_act3_corrupt_outro": "end_azar_chaos",
	# --- Schwellenwelt ---
	"rift_intro": "epilogue",
}

## Bosses with their own track, in whatever campaign they appear.
const BOSSES := {
	"drc_boss_lorin": "boss_lorin", "drc_boss_lorin_robbed": "boss_lorin", "drc_boss_lorin_friend": "boss_lorin", "zir_boss_lorin": "boss_lorin",
	"myr_ascharam": "boss_ascharam", "hrk_harkim": "boss_harkim", "hrk_boss_harkim_coast": "boss_harkim",
	"drc_dragon_woman": "boss_leviathan", "drc_leviathan": "boss_leviathan",
}

## Panel colour (CampaignStory.COLORS) -> background loop, per campaign where it differs.
const AMBIENCE := {
	"city": "city", "camp": "camp", "fog": "fog", "ice": "ice", "snow": "ice", "sea": "harbour", "stone": "",
	"goldagath": { "fire": "hall", "dark": "black_water", "sea": "black_water", "city": "hall", "stone": "ice" },
	"azar": { "stone": "desert", "fire": "desert", "camp": "camp" },
}

## Maps that sound different from their ground.
const MAPS := {
	"zir_a1_08": "camp", "zir_a2_08": "harbour", "zir_a3n_02": "harbour", "zir_a3c_02": "harbour", "zir_a3c_05": "black_water",
	"gol_a1_02": "black_water", "gol_a1_03": "hall", "gol_a2_01": "black_water", "gol_a3n_02": "harbour", "gol_a3n_06": "black_water",
	"gol_a3n_07": "black_water", "gol_a3c_02": "harbour", "gol_a3c_06": "black_water", "gol_a3c_07": "black_water",
	"aza_a1_05": "city", "aza_a1_06": "city", "aza_a1_09": "harbour", "aza_a2_01": "harbour", "aza_a2_05": "harbour", "aza_a2_08": "harbour",
	"aza_a3n_02": "harbour", "aza_a3c_02": "harbour", "aza_a2_04": "camp", "rift": "black_water",
}

## Attack sounds that cannot be derived from the numbers (Score.hit).
const ATTACKS := {
	"heroes": { "zir_warden": "blunt", "gol_iskor": "arrow" },
	"units": { "gol_ram_crew": "blunt", "gol_boss_grom": "blade", "hrk_bone_giant": "blunt", "hrk_boss_bone_lord": "blunt", "myr_colossus": "blunt",
		"myr_ascharam": "magic", "myr_light_herald": "magic", "myr_boss_etrusial": "blade", "myr_boss_fala": "blade",
		"hrk_necromancer": "magic", "hrk_alar_monk": "magic", "zir_field_healer": "magic", "gol_ice_spirit": "magic", "zir_boss_thorgrimm": "blunt" },
	"towers": { "zir_sun_spire": "magic" },
}
