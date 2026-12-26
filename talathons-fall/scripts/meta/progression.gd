# Pure hero stat math (no engine state) so it stays headless-testable.
# Heroes grow through story levels 1–5 (+LEVEL_STEP of base per level above 1)
# and a one-time Veredelung/Verderbnis (+TRANSFORM_BONUS of base).
class_name Progression

const MAX_LEVEL := 5
const LEVEL_STEP := 0.15
const TRANSFORM_BONUS := 0.30


# base: { hp, attack, defense }. Returns the same keys, scaled.
static func scaled_stats(base: Dictionary, level: int, transform: int) -> Dictionary:
	var mult := 1.0 + LEVEL_STEP * float(clampi(level, 1, MAX_LEVEL) - 1)
	if transform != Enums.TransformState.NONE:
		mult += TRANSFORM_BONUS
	return {
		"hp": int(round(float(base.get("hp", 0)) * mult)),
		"attack": int(round(float(base.get("attack", 0)) * mult)),
		"defense": int(round(float(base.get("defense", 0)) * mult)),
	}


# Final match stats: level/transform scaling first, then flat equipment on top.
# equip: { hp, attack, defense, haste } (haste = attack speed %).
static func hero_stats(hero: HeroData, level: int, transform: int, equip: Dictionary) -> Dictionary:
	var s := scaled_stats({ "hp": hero.max_hp, "attack": hero.attack, "defense": hero.defense }, level, transform)
	var haste := float(equip.get("haste", 0))
	return {
		"max_hp": s["hp"] + int(equip.get("hp", 0)),
		"attack": s["attack"] + int(equip.get("attack", 0)),
		"defense": s["defense"] + int(equip.get("defense", 0)),
		"attack_interval": hero.attack_interval / (1.0 + maxf(haste, -50.0) / 100.0),
		"block": hero.block,
	}


# Story level from the number of cleared level-raising maps.
static func story_level(raising_clears: int) -> int:
	return clampi(1 + raising_clears, 1, MAX_LEVEL)


# Map rating: 3 = no life lost, 2 = one lost, 1 = won with more lost, 0 = lost.
static func stars_for(lives_left: int, max_lives: int) -> int:
	if lives_left <= 0:
		return 0
	return clampi(3 - (max_lives - lives_left), 1, 3)
