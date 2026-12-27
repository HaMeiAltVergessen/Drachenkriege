# Structure of the endgame story (M13): the way into the rift, the voice of the Lord at
# waves 10 / 20 / 30 and the first ritual. Same format as campaign_story.gd.
class_name CampaignStoryEndgame

const SPEAKERS := {
	"E": ["SPEAKER_NARRATOR", ""], "L": ["HERO_ZIR_MYTH_NAME", "zir_myth"], "X": ["SPEAKER_NORON", ""],
	"V": ["SPEAKER_LORD", ""], "O": ["HERO_ST_OHMEAR_NAME", ""],
}
const CUTSCENES := {
	"rift_intro": [["cs_rift_1", "dark", "MAP_RIFT_NAME", "ELXLX"], ["cs_rift_2", "fog", "", "ELXLXEX"]],
	"ritual_intro": [["cs_ritual_1", "stone", "UI_RITUAL", "EOLOLO"], ["cs_ritual_2", "dark", "", "OLOELOLO"]],
}
const DIALOGS := { "rift_wave_10": "VLV", "rift_wave_20": "VXV", "rift_wave_30": "VLVE" }
const HUB := {}
