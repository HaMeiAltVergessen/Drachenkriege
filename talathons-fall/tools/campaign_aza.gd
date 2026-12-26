# The Azar campaign as data (M11): acts and maps, heroes, buildings, items, base.
# Built by gen_campaign.gd; map fields are explained there, story beats in STORY.md.
# Further fields here: guards ([[elite unit, count, waves before the last], ...]: the Alar),
# arrive ([guest, waves before the last, dialog]: joins mid-match; secret: without a card until then), spirits (see SPIRITS).
class_name CampaignAza

const FACTION := { "id": "azar", "starter": "aza_ibraham", "color": Color(0.92, 0.42, 0.22) }

const ARDAVAN := ["aza_ardavan"]
const LEFT := ["aza_etrusial", "aza_liliana"]
const LEFT_ALL := ["aza_etrusial", "aza_liliana", "aza_azagor"]
const BROKEN := ["aza_kevthar"]
const GHOSTS := ["aza_spirit_blade", "aza_spirit_spark"]
const BLADE := "hrk_alar_blade"
const JUDGE := "hrk_alar_judge"
const MONK := "hrk_alar_monk"
const ACTS := [
	{ "id": "aza_act1", "faction": "azar", "act": 1, "first": 0, "count": 9, "gold": Vector2i(70, 12), "start": 14, "spirits": GHOSTS,
		"loot": "loot_aza_act1", "roster": "harkim", "color": Color(0.21, 0.13, 0.10), "tileset": "azar", "maps": [
		{ "id": "aza_a1_01", "layout": "layout_a1_01", "difficulty": 0.8, "guests": ARDAVAN, "guest_level": 1, "hint": "TUT_AZA_SPIRITS" },
		{ "id": "aza_a1_02", "layout": "layout_a1_02", "difficulty": 0.8 },
		{ "id": "aza_a1_03", "layout": "layout_a1_03", "difficulty": 0.65, "boss": "hrk_boss_bone_lord", "hero": "aza_azagor", "level": true },
		{ "id": "aza_a1_04", "layout": "layout_a1_04" },
		{ "id": "aza_a1_05", "layout": "layout_a1_05" },
		{ "id": "aza_a1_06", "layout": "layout_a1_06" },
		{ "id": "aza_a1_07", "layout": "layout_a1_07", "guests": ARDAVAN, "guest_level": 2, "arrive": ["aza_ardavan", 2, "aza_a1_07_rescue"] },
		{ "id": "aza_a1_08", "layout": "layout_a1_08" },
		{ "id": "aza_a1_09", "layout": "layout_a1_09", "difficulty": 0.85, "boss": "hrk_palace_captain", "guests": ARDAVAN, "guest_level": 2, "level": true },
	] },
	{ "id": "aza_act2", "faction": "azar", "act": 2, "first": 0, "count": 8, "gold": Vector2i(150, 15), "start": 18, "spirits": GHOSTS,
		"loot": "loot_aza_act2", "roster": "harkim", "color": Color(0.14, 0.17, 0.20), "tileset": "zireal", "maps": [
		{ "id": "aza_a2_01", "layout": "layout_a2_01", "strength": 1.8, "tileset": "fog", "survive": 180.0 },
		{ "id": "aza_a2_02", "layout": "layout_a2_02", "strength": 1.6, "guests": ["aza_etrusial"], "guest_level": 3, "hero": "aza_etrusial" },
		{ "id": "aza_a2_03", "layout": "layout_a2_03", "strength": 0.9, "hero": "aza_liliana" },
		{ "id": "aza_a2_04", "layout": "layout_a2_04", "strength": 1.5, "guests": ARDAVAN, "guest_level": 3, "arrive": ["aza_ardavan", 2, "aza_a2_04_rescue"] },
		{ "id": "aza_a2_05", "layout": "layout_a2_05", "strength": 1.8, "survive": 180.0 },
		{ "id": "aza_a2_06", "layout": "layout_a2_06", "strength": 1.5, "boss": "hrk_boss_sahir", "difficulty": 0.7, "guards": [[BLADE, 1, 2], [JUDGE, 1, 1]],
			"guests": ARDAVAN, "guest_level": 3 },
		{ "id": "aza_a2_07", "layout": "layout_a2_07", "strength": 1.4, "guards": [[BLADE, 1, 0]] },
		{ "id": "aza_a2_08", "layout": "layout_a2_08", "strength": 1.6, "boss": "hrk_boss_harkim_coast", "guards": [[BLADE, 1, 2]],
			"guests": ["aza_ardavan", "zir_myth"], "guest_level": 3, "arrive": ["zir_myth", 1, "aza_a2_08_rescue"], "secret": true, "level": true },
	] },
	{ "id": "aza_act3_noble", "variant": Enums.ActVariant.NOBLE, "faction": "azar", "act": 3, "first": 0, "count": 7, "spirits": GHOSTS,
		"gold": Vector2i(260, 20), "start": 22, "loot": "loot_aza_act3", "roster": "harkim",
		"color": Color(0.22, 0.20, 0.13), "tileset": "azar", "limit": 5, "energy": 3, "absent": LEFT, "maps": [
		{ "id": "aza_a3n_01", "layout": "layout_a3_01", "strength": 1.6, "roster": "dragon", "tileset": "zireal" },
		{ "id": "aza_a3n_02", "layout": "layout_a3_02", "strength": 1.6 },
		{ "id": "aza_a3n_03", "layout": "layout_a3_03", "strength": 1.9, "guards": [[BLADE, 1, 2], [MONK, 1, 0]] },
		{ "id": "aza_a3n_04", "layout": "layout_a3_04", "strength": 1.1, "difficulty": 0.7, "start": 34, "boss": "hrk_boss_prince", "level": true, "guests": ARDAVAN, "guest_level": 4 },
		{ "id": "aza_a3n_05", "layout": "layout_a3_05", "strength": 2.2, "survive": 210.0 },
		{ "id": "aza_a3n_06", "layout": "layout_a3_06", "strength": 1.1, "roster": "dragon", "boss": "drc_boss_azagor", "absent": LEFT_ALL, "guests": ARDAVAN, "guest_level": 5 },
		{ "id": "aza_a3n_07", "layout": "layout_a3_07", "strength": 1.7, "boss": "hrk_harkim", "guards": [[JUDGE, 1, 3], [BLADE, 1, 2], [MONK, 1, 1]], "absent": LEFT_ALL,
			"energy": 2, "guests": ARDAVAN, "guest_level": 5, "hero": "aza_ardavan", "hero_transform": Enums.TransformState.NOBLE },
	] },
	{ "id": "aza_act3_corrupt", "variant": Enums.ActVariant.CORRUPT, "faction": "azar", "act": 3, "first": 0, "count": 7, "spirits": GHOSTS,
		"gold": Vector2i(260, 20), "start": 22, "loot": "loot_aza_act3", "roster": "harkim",
		"color": Color(0.24, 0.12, 0.09), "tileset": "azar", "limit": 6, "energy": 3, "absent": BROKEN, "maps": [
		{ "id": "aza_a3c_01", "layout": "layout_a3_01", "strength": 1.8, "roster": "myrkur", "tileset": "zireal" },
		{ "id": "aza_a3c_02", "layout": "layout_a3_02", "strength": 1.1, "survive": 210.0 },
		{ "id": "aza_a3c_03", "layout": "layout_a3_03", "strength": 1.7, "guards": [[BLADE, 1, 2], [JUDGE, 1, 0]] },
		{ "id": "aza_a3c_04", "layout": "layout_a3_04", "strength": 1.2, "difficulty": 0.75, "start": 34, "boss": "hrk_boss_prince_freed", "level": true, "guests": ARDAVAN, "guest_level": 4 },
		{ "id": "aza_a3c_05", "layout": "layout_a3_05", "strength": 1.5, "guards": [[JUDGE, 1, 3], [BLADE, 2, 0]] },
		{ "id": "aza_a3c_06", "layout": "layout_a3_06", "strength": 1.1, "difficulty": 0.8, "start": 34, "boss": "hrk_boss_kevthar", "guards": [[BLADE, 1, 2], [MONK, 1, 1]], "guests": ARDAVAN, "guest_level": 5 },
		{ "id": "aza_a3c_07", "layout": "layout_a3_07", "strength": 1.5, "boss": "hrk_harkim", "escorts": [["hrk_boss_sahir_last", 2]], "guards": [[BLADE, 1, 3]],
			"guests": ["aza_ardavan", "zir_myth"], "guest_level": 5, "arrive": ["zir_myth", 0, "aza_a3c_07_rescue"], "secret": true,
			"energy": 2, "hero": "aza_ardavan", "hero_transform": Enums.TransformState.CORRUPT },
	] },
]

## [id, AbilityKind, power, radius, cooldown, further AbilityData fields]
const ABILITIES := [
	["to_me_regiment", Enums.AbilityKind.SUMMON, 1.0, 0.0, 26.0, { "summon_unit": "aza_regiment", "summon_count": 3, "duration": 14.0 }],
	["cleansing_fire", Enums.AbilityKind.STRIKE, 1.5, 2.4, 22.0, { "burn_power": 0.8, "burn_time": 6.0 }],
	["blood_oath", Enums.AbilityKind.STRIKE, 5.5, 0.0, 14.0, { "self_cost": 0.12 }],
	["knife_fan", Enums.AbilityKind.STRIKE, 2.0, 2.6, 18.0],
	["unleashed", Enums.AbilityKind.STRIKE, 2.8, 2.6, 26.0, { "self_cost": 0.2, "burn_power": 0.5, "burn_time": 6.0 }],
	["agamoths_flame", Enums.AbilityKind.STRIKE, 2.2, 2.5, 20.0, { "burn_power": 0.5, "burn_time": 8.0 }],
	["wall_bolt", Enums.AbilityKind.STRIKE, 5.0, 0.0, 16.0],
	["fire_bowl", Enums.AbilityKind.STRIKE, 1.5, 2.0, 22.0, { "burn_power": 0.8, "burn_time": 5.0 }],
]

## Fire (burn_power, burn_time): the shamans. "reach": [distance, square] of the range pattern.
const HEROES := {
	"aza_ibraham": { "tier": Enums.HeroTier.CHAMPION, "hero_class": Enums.HeroClass.MELEE, "placement": Enums.Placement.PATH,
		"max_hp": 1700, "attack": 78, "defense": 70, "attack_interval": 1.4, "block": 3, "deploy_cost": 10, "reach": [1, false],
		"ability": "to_me_regiment" },
	"aza_shanyi": { "tier": Enums.HeroTier.CHAMPION, "hero_class": Enums.HeroClass.SUPPORT, "placement": Enums.Placement.EDGE,
		"max_hp": 800, "attack": 70, "defense": 18, "attack_interval": 2.2, "block": 0, "deploy_cost": 10, "reach": [2, false],
		"heals": true, "recruitable": true, "recruit_gold": 300, "recruit_material": 3, "ability": "cleansing_fire" },
	"aza_kevthar": { "tier": Enums.HeroTier.CHAMPION, "hero_class": Enums.HeroClass.MELEE, "placement": Enums.Placement.PATH,
		"max_hp": 1300, "attack": 125, "defense": 38, "attack_interval": 0.95, "block": 1, "deploy_cost": 11, "reach": [1, false],
		"recruitable": true, "recruit_gold": 260, "recruit_material": 2, "ability": "blood_oath" },
	"aza_nadarin": { "tier": Enums.HeroTier.CHAMPION, "hero_class": Enums.HeroClass.RANGED, "placement": Enums.Placement.EDGE,
		"max_hp": 780, "attack": 95, "defense": 18, "attack_interval": 1.05, "block": 0, "deploy_cost": 10, "reach": [3, false],
		"recruitable": true, "recruit_gold": 250, "recruit_material": 2, "ability": "knife_fan" },
	"aza_azagor": { "tier": Enums.HeroTier.LEGEND, "hero_class": Enums.HeroClass.RANGED, "placement": Enums.Placement.EDGE,
		"max_hp": 1000, "attack": 120, "defense": 22, "attack_interval": 1.9, "block": 0, "deploy_cost": 16, "reach": [3, false],
		"splash_radius": 1.1, "burn_power": 0.25, "burn_time": 3.0, "ability": "unleashed" },
	"aza_ardavan": { "tier": Enums.HeroTier.MYTH, "hero_class": Enums.HeroClass.MELEE, "placement": Enums.Placement.PATH,
		"max_hp": 2100, "attack": 180, "defense": 52, "attack_interval": 1.05, "block": 2, "deploy_cost": 20, "reach": [1, true],
		"splash_radius": 0.9, "burn_power": 0.25, "burn_time": 3.0, "ability": "agamoths_flame" },
}
## The same people as in Zirael's campaign, but with their own level and side here.
const COPIES := { "aza_etrusial": "zir_etrusial", "aza_liliana": "zir_liliana" }

const TOWERS := {
	"aza_wall_bow": { "cost": 12, "max_hp": 750, "attack": 82, "attack_interval": 1.5, "attack_range": 3.3,
		"ability": "wall_bolt", "color": Color(0.70, 0.50, 0.32) },
	"aza_fire_bowl": { "cost": 14, "max_hp": 700, "attack": 38, "attack_interval": 1.4, "attack_range": 2.5, "splash_radius": 1.1,
		"burn_power": 0.3, "burn_time": 3.0, "ability": "fire_bowl", "color": Color(1.0, 0.45, 0.15) },
}
const BARRACKS := {
	"aza_barracks_regiment": { "unit": "aza_regiment", "cost": 10, "max_hp": 900, "respawn_time": 12.0,
		"stats": { "max_hp": 520, "attack": 32, "defense": 24, "attack_interval": 1.2, "attack_range": 0.8, "move_speed": 0.0 } },
	"aza_barracks_ember": { "unit": "aza_emberblade", "cost": 12, "max_hp": 800, "respawn_time": 13.0, "burn": [14.0, 3.0],
		"stats": { "max_hp": 350, "attack": 52, "defense": 10, "attack_interval": 1.2, "attack_range": 1.0, "move_speed": 0.0 } },
}
## What a fallen unit leaves behind (WaveSet.spirit_melee / spirit_ranged).
const SPIRITS := {
	"aza_spirit_blade": { "max_hp": 260, "attack": 42, "defense": 0, "attack_interval": 1.0, "attack_range": 0.8, "move_speed": 0.0 },
	"aza_spirit_spark": { "max_hp": 180, "attack": 46, "defense": 0, "attack_interval": 1.1, "attack_range": 2.6, "move_speed": 0.0,
		"is_ranged": true, "block_capacity": 0, "target_class": Enums.TargetClass.RANGED },
}
const ITEMS := {
	"kazuun_saber": { "slot": Enums.EquipSlot.WEAPON, "rarity": Enums.Rarity.EPIC, "attack_min": 26, "attack_max": 38, "haste_min": 4, "haste_max": 9 },
	"ash_coat": { "slot": Enums.EquipSlot.ARMOR, "rarity": Enums.Rarity.RARE, "hp_min": 190, "hp_max": 280, "defense_min": 9, "defense_max": 15 },
	"spirit_lamp": { "slot": Enums.EquipSlot.TALISMAN, "rarity": Enums.Rarity.EPIC, "hp_min": 150, "hp_max": 220, "attack_min": 11, "attack_max": 17, "haste_min": 4, "haste_max": 8 },
}
## In the south's loot tables these take the place of a Zirael item.
const REPLACES := { "kazuun_saber": "wrath_edge", "ash_coat": "chain_mail", "spirit_lamp": "zireal_sigil" }

## [id, position on the base picture, services]
const CITIES := [
	["aza_nar", Vector2(0.50, 0.30), [Enums.CityService.HEAL, Enums.CityService.RECRUIT]],
	["aza_sur", Vector2(0.26, 0.58), [Enums.CityService.TRAINING]],
	["aza_ramad", Vector2(0.74, 0.56), [Enums.CityService.HEROES]],
	["aza_bahr", Vector2(0.50, 0.78), [Enums.CityService.CAMPAIGN]],
]
## City -> base conversations (texts and conditions: campaign_story_aza.gd).
const HUB := {
	"aza_nar": ["aza_hub_nar_1", "aza_hub_nar_2"], "aza_sur": ["aza_hub_sur_1", "aza_hub_sur_2"],
	"aza_ramad": ["aza_hub_ramad_1", "aza_hub_ramad_2"], "aza_bahr": ["aza_hub_bahr_1", "aza_hub_bahr_2"],
}
