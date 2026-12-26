# The Gol'dagath campaign as data (M10): acts and maps, heroes, buildings, items, base.
# Built by gen_campaign.gd; map fields are explained there, story beats in STORY.md.
class_name CampaignGol

const FACTION := { "id": "goldagath", "starter": "gol_grom", "color": Color(0.45, 0.72, 0.9) }

const ILLYA := ["gol_illya"]
const GONE := ["gol_grom", "gol_iskor", "gol_reithur"]
const ACTS := [
	{ "id": "gol_act1", "faction": "goldagath", "act": 1, "first": 0, "count": 9, "gold": Vector2i(70, 12), "start": 14,
		"loot": "loot_gol_act1", "roster": "goldagath", "color": Color(0.12, 0.16, 0.21), "tileset": "goldagath", "maps": [
		{ "id": "gol_a1_01", "layout": "layout_a1_01", "roster": "myrkur", "difficulty": 0.8, "guests": ILLYA, "guest_level": 1 },
		{ "id": "gol_a1_02", "layout": "layout_a1_02", "roster": "myrkur", "difficulty": 0.8 },
		{ "id": "gol_a1_03", "layout": "layout_a1_03", "roster": "myrkur", "difficulty": 0.65, "boss": "myr_boss_lordling", "level": true },
		{ "id": "gol_a1_04", "layout": "layout_a1_04" },
		{ "id": "gol_a1_05", "layout": "layout_a1_05", "roster": "dragon", "hero": "gol_fala" },
		{ "id": "gol_a1_06", "layout": "layout_a1_06" },
		{ "id": "gol_a1_07", "layout": "layout_a1_07" },
		{ "id": "gol_a1_08", "layout": "layout_a1_08", "difficulty": 0.85 },
		{ "id": "gol_a1_09", "layout": "layout_a1_09", "difficulty": 0.75, "boss": "gol_boss_arnora", "guests": ILLYA, "guest_level": 2,
			"hero": "gol_arnora", "level": true },
	] },
	{ "id": "gol_act2", "faction": "goldagath", "act": 2, "first": 0, "count": 8, "gold": Vector2i(150, 15), "start": 18,
		"loot": "loot_gol_act2", "roster": "zireal", "color": Color(0.13, 0.17, 0.21), "tileset": "goldagath", "maps": [
		{ "id": "gol_a2_01", "layout": "layout_a2_01", "strength": 1.6, "roster": "myrkur", "survive": 180.0, "guests": ILLYA, "guest_level": 3 },
		{ "id": "gol_a2_02", "layout": "layout_a2_02", "strength": 1.6 },
		{ "id": "gol_a2_03", "layout": "layout_a2_03", "strength": 1.1, "start": 26 },
		{ "id": "gol_a2_04", "layout": "layout_a2_04", "strength": 1.5, "roster": "myrkur", "guests": ILLYA, "guest_level": 3 },
		{ "id": "gol_a2_05", "layout": "layout_a2_05", "strength": 1.4 },
		{ "id": "gol_a2_06", "layout": "layout_a2_06", "strength": 1.1, "boss": "zir_boss_captain" },
		{ "id": "gol_a2_07", "layout": "layout_a2_07" },
		{ "id": "gol_a2_08", "layout": "layout_a2_08", "strength": 1.3, "roster": "goldagath", "boss": "gol_boss_blutsonne",
			"guests": ILLYA, "guest_level": 3, "level": true },
	] },
	{ "id": "gol_act3_noble", "variant": Enums.ActVariant.NOBLE, "faction": "goldagath", "act": 3, "first": 0, "count": 7,
		"gold": Vector2i(260, 20), "start": 22, "loot": "loot_gol_act3", "roster": "goldagath",
		"color": Color(0.11, 0.11, 0.17), "tileset": "goldagath", "limit": 6, "energy": 3, "maps": [
		{ "id": "gol_a3n_01", "layout": "layout_a3_01", "strength": 1.4, "roster": "dragon", "boss": "drc_boss_lorin_robbed", "guests": ILLYA, "guest_level": 4 },
		{ "id": "gol_a3n_02", "layout": "layout_a3_02", "strength": 1.1, "roster": "zireal", "start": 34 },
		{ "id": "gol_a3n_03", "layout": "layout_a3_03", "strength": 1.7 },
		{ "id": "gol_a3n_04", "layout": "layout_a3_04", "strength": 1.1, "boss": "gol_boss_regin", "level": true, "start": 34, "difficulty": 0.7 },
		{ "id": "gol_a3n_05", "layout": "layout_a3_05", "strength": 1.8, "roster": "dragon", "survive": 210.0 },
		{ "id": "gol_a3n_06", "layout": "layout_a3_06", "strength": 1.6, "roster": "dragon", "boss": "drc_leviathan", "guests": ILLYA, "guest_level": 5 },
		{ "id": "gol_a3n_07", "layout": "layout_a3_07", "strength": 1.6, "roster": "dragon", "boss": "drc_boss_lorin_friend",
			"escorts": [["gol_boss_reithur", 3], ["gol_boss_iskor", 2], ["gol_boss_grom", 1]],
			"guests": ILLYA, "guest_level": 5, "absent": GONE, "limit": 4, "energy": 2,
			"hero": "gol_illya", "hero_transform": Enums.TransformState.NOBLE },
	] },
	{ "id": "gol_act3_corrupt", "variant": Enums.ActVariant.CORRUPT, "faction": "goldagath", "act": 3, "first": 0, "count": 7,
		"gold": Vector2i(260, 20), "start": 22, "loot": "loot_gol_act3", "roster": "myrkur",
		"color": Color(0.22, 0.12, 0.10), "tileset": "goldagath", "limit": 6, "energy": 3, "maps": [
		{ "id": "gol_a3c_01", "layout": "layout_a3_01", "strength": 1.8, "roster": "zireal" },
		{ "id": "gol_a3c_02", "layout": "layout_a3_02", "strength": 2.0, "survive": 210.0, "guests": ["zir_myth"], "guest_level": 4 },
		{ "id": "gol_a3c_03", "layout": "layout_a3_03", "strength": 1.9 },
		{ "id": "gol_a3c_04", "layout": "layout_a3_04", "strength": 1.1, "roster": "zireal", "boss": "zir_boss_egon", "level": true, "absent": ["gol_fala"],
			"guests": ILLYA, "guest_level": 4 },
		{ "id": "gol_a3c_05", "layout": "layout_a3_05", "strength": 1.4, "absent": ["gol_fala"] },
		{ "id": "gol_a3c_06", "layout": "layout_a3_06", "strength": 1.8, "survive": 210.0, "absent": ["gol_fala"], "guests": ILLYA, "guest_level": 5 },
		{ "id": "gol_a3c_07", "layout": "layout_a3_07", "strength": 1.7, "boss": "myr_boss_fala", "absent": ["gol_fala"], "energy": 2,
			"guests": ["gol_illya", "zir_myth"], "guest_level": 5, "hero": "gol_illya", "hero_transform": Enums.TransformState.CORRUPT },
	] },
]

## [id, AbilityKind, power, radius, cooldown, further AbilityData fields]
const ABILITIES := [
	["axe_whirl", Enums.AbilityKind.STRIKE, 2.0, 1.6, 18.0],
	["white_death", Enums.AbilityKind.STRIKE, 5.0, 0.0, 16.0],
	["dread_gaze", Enums.AbilityKind.STUN, 0.0, 1.8, 20.0, { "duration": 2.5 }],
	["spirit_call", Enums.AbilityKind.HEAL, 2.2, 3.5, 24.0],
	["grimm_wakes", Enums.AbilityKind.STRIKE, 2.4, 1.6, 20.0, { "lifesteal": 0.35 }],
	["icy_voice", Enums.AbilityKind.STRIKE, 2.0, 2.4, 22.0, { "lifesteal": 0.3 }],
	["dracul", Enums.AbilityKind.FORM, 1.0, 1.4, 0.0, { "duration": 10.0, "lifesteal": 0.25, "charge_kills": 12 }],
	["stake_volley", Enums.AbilityKind.STRIKE, 5.0, 0.0, 16.0],
	["hall_blaze", Enums.AbilityKind.STRIKE, 3.0, 2.0, 22.0],
]

## Fire blood (blood_rage): full for the Eldglodi, half for Arnora, a little for every Northman.
## "reach": [distance, square] of the range pattern.
const HEROES := {
	"gol_grom": { "tier": Enums.HeroTier.CHAMPION, "hero_class": Enums.HeroClass.MELEE, "placement": Enums.Placement.PATH,
		"max_hp": 1650, "attack": 75, "defense": 72, "attack_interval": 1.4, "block": 3, "deploy_cost": 10, "reach": [1, false],
		"blood_rage": 0.3, "min_return_hp_ratio": 0.3, "ability": "axe_whirl" },
	"gol_iskor": { "tier": Enums.HeroTier.CHAMPION, "hero_class": Enums.HeroClass.RANGED, "placement": Enums.Placement.EDGE,
		"max_hp": 800, "attack": 110, "defense": 20, "attack_interval": 1.3, "block": 0, "deploy_cost": 10, "reach": [3, false],
		"blood_rage": 0.3, "recruitable": true, "recruit_gold": 250, "recruit_material": 2, "ability": "white_death" },
	"gol_reithur": { "tier": Enums.HeroTier.CHAMPION, "hero_class": Enums.HeroClass.MELEE, "placement": Enums.Placement.PATH,
		"max_hp": 1400, "attack": 105, "defense": 55, "attack_interval": 1.15, "block": 2, "deploy_cost": 11, "reach": [1, false],
		"blood_rage": 0.3, "recruitable": true, "recruit_gold": 280, "recruit_material": 2, "ability": "dread_gaze" },
	"gol_thora": { "tier": Enums.HeroTier.CHAMPION, "hero_class": Enums.HeroClass.SUPPORT, "placement": Enums.Placement.EDGE,
		"max_hp": 850, "attack": 68, "defense": 20, "attack_interval": 2.2, "block": 0, "deploy_cost": 10, "reach": [2, false],
		"blood_rage": 0.6, "heals": true, "recruitable": true, "recruit_gold": 300, "recruit_material": 3, "ability": "spirit_call" },
	"gol_fala": { "tier": Enums.HeroTier.LEGEND, "hero_class": Enums.HeroClass.MELEE, "placement": Enums.Placement.PATH,
		"max_hp": 1500, "attack": 150, "defense": 48, "attack_interval": 1.1, "block": 2, "deploy_cost": 16, "reach": [1, true],
		"blood_rage": 0.6, "ability": "grimm_wakes" },
	"gol_arnora": { "tier": Enums.HeroTier.LEGEND, "hero_class": Enums.HeroClass.HYBRID, "placement": Enums.Placement.EDGE,
		"max_hp": 900, "attack": 95, "defense": 25, "attack_interval": 1.5, "block": 0, "deploy_cost": 15, "reach": [3, false],
		"splash_radius": 0.9, "blood_rage": 0.3, "ability": "icy_voice" },
	"gol_illya": { "tier": Enums.HeroTier.MYTH, "hero_class": Enums.HeroClass.MELEE, "placement": Enums.Placement.PATH,
		"max_hp": 2300, "attack": 200, "defense": 60, "attack_interval": 0.95, "block": 2, "deploy_cost": 20, "reach": [1, true],
		"blood_rage": 0.6, "ability": "dracul" },
}

const TOWERS := {
	"gol_stake_wall": { "cost": 12, "max_hp": 900, "attack": 105, "attack_interval": 2.0, "attack_range": 3.2,
		"ability": "stake_volley", "color": Color(0.55, 0.42, 0.30) },
	"gol_hearth": { "cost": 14, "max_hp": 700, "attack": 44, "attack_interval": 1.3, "attack_range": 2.5, "splash_radius": 1.1,
		"ability": "hall_blaze", "color": Color(0.95, 0.45, 0.20) },
}
const BARRACKS := {
	"gol_barracks_clan": { "unit": "gol_clansman", "cost": 10, "max_hp": 900, "respawn_time": 12.0,
		"stats": { "max_hp": 480, "attack": 36, "defense": 18, "attack_interval": 1.2, "attack_range": 0.8, "move_speed": 0.0, "blood_rage": 0.5 } },
	"gol_barracks_cliff": { "unit": "gol_icebiter", "cost": 12, "max_hp": 800, "respawn_time": 13.0,
		"stats": { "max_hp": 360, "attack": 60, "defense": 10, "attack_interval": 1.2, "attack_range": 1.2, "move_speed": 0.0, "blood_rage": 0.5 } },
}
const ITEMS := {
	"myrk_blade": { "slot": Enums.EquipSlot.WEAPON, "rarity": Enums.Rarity.EPIC, "attack_min": 28, "attack_max": 40, "haste_min": 3, "haste_max": 8 },
	"walrus_coat": { "slot": Enums.EquipSlot.ARMOR, "rarity": Enums.Rarity.RARE, "hp_min": 200, "hp_max": 290, "defense_min": 8, "defense_max": 14 },
	"hall_horn": { "slot": Enums.EquipSlot.TALISMAN, "rarity": Enums.Rarity.EPIC, "hp_min": 140, "hp_max": 210, "attack_min": 12, "attack_max": 18, "haste_min": 4, "haste_max": 8 },
}
## In the north's loot tables these take the place of a southern item.
const REPLACES := { "myrk_blade": "wrath_edge", "walrus_coat": "chain_mail", "hall_horn": "zireal_sigil" }

## [id, position on the base picture, services]
const CITIES := [
	["gol_thorg", Vector2(0.42, 0.18), [Enums.CityService.HEAL, Enums.CityService.RECRUIT]],
	["gol_wood", Vector2(0.28, 0.52), [Enums.CityService.TRAINING]],
	["gol_furu", Vector2(0.72, 0.42), [Enums.CityService.HEROES]],
	["gol_vatnsborg", Vector2(0.54, 0.76), [Enums.CityService.CAMPAIGN]],
]
## City -> base conversations (texts and conditions: campaign_story_gol.gd).
const HUB := {
	"gol_thorg": ["gol_hub_thorg_1", "gol_hub_thorg_2"], "gol_wood": ["gol_hub_wood_1", "gol_hub_wood_2"],
	"gol_furu": ["gol_hub_furu_1", "gol_hub_furu_2"], "gol_vatnsborg": ["gol_hub_vatn_1", "gol_hub_vatn_2"],
}
