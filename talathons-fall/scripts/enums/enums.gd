@tool
# Central enum definitions for Talathons Fall. Globally available via class_name.
class_name Enums

## Hero rarity == hero tier.
enum HeroTier { CHAMPION, LEGEND, MYTH }

## Hero role. Placement (path vs. edge tile) is a separate data field on HeroData.
enum HeroClass { MELEE, RANGED, SUPPORT, HYBRID }

## What a map tile is used for.
enum TileKind { NONE, GROUND, PATH, DEPLOY_PATH, DEPLOY_EDGE, BUILD_SLOT, BLOCKED }

## Which deploy tile a hero may stand on.
enum Placement { PATH, EDGE }

## Target class of a unit (enemies and own troops share it). Drives the target-rule matrix.
enum TargetClass { MELEE, RANGED, FLYER, ASSASSIN, SIEGE }

## How an enemy class picks its victim (see TargetRule).
enum AttackMode { BLOCKER_ONLY, ANY_IN_RANGE, UNPROTECTED_FIRST, BUILDINGS_FIRST }

## How own heroes/troops/towers pick their target.
enum TargetPriority { BLOCKED_THEN_FIRST, FIRST, STRONGEST, WEAKEST }

enum Side { PLAYER, ENEMY }

## Append only: .tres files store the number.
enum AbilityKind { STRIKE, HEAL, SUMMON, BUFF_ATTACK, STUN, DIVE, FORM }

enum EquipSlot { WEAPON, ARMOR, TALISMAN }

## Item rarity (separate from hero tier).
enum Rarity { COMMON, RARE, EPIC, LEGENDARY }

## Veredelung / Verderbnis.
enum TransformState { NONE, NOBLE, CORRUPT }

## Act-3 variant chosen at the end of act 2.
enum ActVariant { NONE, NOBLE, CORRUPT }

enum CityService { HEAL, RECRUIT, TRAINING, HEROES, CAMPAIGN }

## Game difficulty. HARD can only be picked for a new game and is locked afterwards.
enum Difficulty { EASY, NORMAL, HARD }

## Boss skill toolbox (see BossAbility).
enum BossAbilityKind { SUMMON, SLAM, SHIELD, LEAP, ENRAGE }

## Enemy/unit trait toolbox (see UnitTrait resource).
enum TraitKind { SPLIT, HEAL_AURA, ARMORED, REGEN, BURN, RAISE_DEAD, STEALTH, BERSERK }

## How a map is won (WaveSet.victory).
enum Victory { ALL_WAVES, SURVIVE, KILL_BOSS }

## The two powers that bless the heroes in the rift.
enum BlessingPower { ELDUR, GALDUR }

## What a blessing does (see BlessingData; the rules are in MatchSim). Append only.
enum BlessingEffect { ATTACK, BURN_HITS, BURN_POWER, LIFESTEAL, RAGE, BOUNTY, COOLDOWN, REGEN, TOWERS, SHIELD, HEAL, DEPLOY }

## Passive bonus of a hero on stage 3 (see HeroPassive; the rules are in MatchSim). Append only.
enum PassiveKind { BURN, BLOCK, BOUNTY, DODGE, EXECUTE, COMPOSURE, BLOODTHIRST, CHIEFTAIN, HUNGER, BIG_GAME, STAGGER, CHILL, ZEAL,
	WHITE_HEAT, WIDE_BLAST, WEAK_SPOT, LAST_OATH, TOUGH, WARMTH }

## Tutorial step: when it appears and what completes it (see TutorialStep).
enum TutorialShow { AFTER_PREVIOUS, WAVE, BLOCK, SECONDS }
enum TutorialUntil { ACK, DEPLOY_HERO, BUILD, START_WAVES, ABILITY, RETREAT, UPGRADE }
enum TutorialFocus { NONE, HERO_CARD, BUILDING_CARD, NEXT_WAVE, SELECTION }


static func tier_name_key(t: int) -> String:
	match t:
		HeroTier.LEGEND: return "UI_TIER_LEGEND"
		HeroTier.MYTH: return "UI_TIER_MYTH"
	return "UI_TIER_CHAMPION"


static func tier_color(t: int) -> Color:
	match t:
		HeroTier.LEGEND: return Color(0.65, 0.35, 0.90)
		HeroTier.MYTH: return Color(0.95, 0.70, 0.20)
	return Color(0.30, 0.55, 0.95)


static func class_name_key(c: int) -> String:
	match c:
		HeroClass.RANGED: return "UI_CLASS_RANGED"
		HeroClass.SUPPORT: return "UI_CLASS_SUPPORT"
		HeroClass.HYBRID: return "UI_CLASS_HYBRID"
	return "UI_CLASS_MELEE"


static func target_class_key(c: int) -> String:
	match c:
		TargetClass.RANGED: return "UI_TCLASS_RANGED"
		TargetClass.FLYER: return "UI_TCLASS_FLYER"
		TargetClass.ASSASSIN: return "UI_TCLASS_ASSASSIN"
		TargetClass.SIEGE: return "UI_TCLASS_SIEGE"
	return "UI_TCLASS_MELEE"


static func trait_name_key(t: int) -> String:
	match t:
		TraitKind.SPLIT: return "UI_TRAIT_SPLIT"
		TraitKind.HEAL_AURA: return "UI_TRAIT_HEAL_AURA"
		TraitKind.ARMORED: return "UI_TRAIT_ARMORED"
		TraitKind.REGEN: return "UI_TRAIT_REGEN"
		TraitKind.BURN: return "UI_TRAIT_BURN"
		TraitKind.RAISE_DEAD: return "UI_TRAIT_RAISE_DEAD"
		TraitKind.STEALTH: return "UI_TRAIT_STEALTH"
	return "UI_TRAIT_BERSERK"


static func rarity_name_key(r: int) -> String:
	match r:
		Rarity.RARE: return "UI_RARITY_RARE"
		Rarity.EPIC: return "UI_RARITY_EPIC"
		Rarity.LEGENDARY: return "UI_RARITY_LEGENDARY"
	return "UI_RARITY_COMMON"


static func rarity_color(r: int) -> Color:
	match r:
		Rarity.RARE: return Color(0.30, 0.55, 0.95)
		Rarity.EPIC: return Color(0.65, 0.35, 0.90)
		Rarity.LEGENDARY: return Color(0.95, 0.70, 0.20)
	return Color(0.62, 0.66, 0.70)


static func equip_slots() -> Array:
	return [EquipSlot.WEAPON, EquipSlot.ARMOR, EquipSlot.TALISMAN]


static func equip_slot_name_key(slot: int) -> String:
	match slot:
		EquipSlot.ARMOR: return "UI_SLOT_ARMOR"
		EquipSlot.TALISMAN: return "UI_SLOT_TALISMAN"
	return "UI_SLOT_WEAPON"


static func difficulty_name_key(d: int) -> String:
	match d:
		Difficulty.EASY: return "UI_DIFF_EASY"
		Difficulty.HARD: return "UI_DIFF_HARD"
	return "UI_DIFF_NORMAL"


static func transform_state_key(t: int) -> String:
	match t:
		TransformState.NOBLE: return "UI_STATE_NOBLE"
		TransformState.CORRUPT: return "UI_STATE_CORRUPT"
	return "UI_STATE_NORMAL"


static func transform_color(t: int) -> Color:
	match t:
		TransformState.NOBLE: return Color(0.98, 0.92, 0.55)
		TransformState.CORRUPT: return Color(0.70, 0.25, 0.85)
	return Color.WHITE
