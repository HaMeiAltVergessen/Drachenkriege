# The score of the game: which track or sound belongs where (MUSIC.md, SOUND.md).
# Pure tables and rules without playback; AudioManager plays what is decided here.
class_name Score

## All tracks in the order of the music room. Title: TRACK_<KEY>.
const TRACKS: Array[String] = [
	"main_theme",
	"base_zireal", "battle_zireal_1", "battle_zireal_2", "boss_zireal", "song_zireal",
	"base_goldagath", "battle_goldagath_1", "battle_goldagath_2", "boss_goldagath", "song_goldagath",
	"base_azar", "battle_azar_1", "battle_azar_2", "boss_azar", "song_azar",
	"battle_dark", "battle_chaos",
	"boss_lorin", "boss_ascharam", "boss_harkim", "boss_leviathan",
	"story", "memory", "night", "farewell", "choice", "false_light", "dragon",
	"end_zireal_dark", "end_zireal_chaos", "end_goldagath_dark", "end_goldagath_chaos", "end_azar_dark", "end_azar_chaos",
	"epilogue", "song_credits",
	"battle_rift", "boss_rift", "ritual",
]
## Tracks with lyrics: <KEY>_TEXT (sung) and <KEY>_MEANING (translation).
const SONGS: Array[String] = ["song_zireal", "song_goldagath", "song_azar", "song_credits"]

## Track -> the next best one while its own file is missing. {f} = faction.
const FALLBACK := {
	"battle_zireal_2": "battle_zireal_1", "battle_goldagath_2": "battle_goldagath_1", "battle_azar_2": "battle_azar_1",
	"battle_dark": "battle_{f}_2", "battle_chaos": "battle_{f}_2", "battle_rift": "battle_chaos",
	"boss_lorin": "boss_{f}", "boss_ascharam": "boss_{f}", "boss_harkim": "boss_{f}", "boss_leviathan": "boss_{f}",
	"boss_rift": "boss_lorin",
	"memory": "story", "night": "story", "farewell": "story", "choice": "story", "false_light": "story", "dragon": "story",
	"end_zireal_dark": "false_light", "end_goldagath_dark": "false_light", "end_azar_dark": "false_light",
	"end_zireal_chaos": "farewell", "end_goldagath_chaos": "farewell", "end_azar_chaos": "farewell",
	"song_zireal": "base_zireal", "song_goldagath": "base_goldagath", "song_azar": "farewell", "song_credits": "main_theme",
	"ritual": "epilogue",
}

## Every sound effect the game asks for (SOUND.md). Voices come on top, see voice().
const SFX: Array[String] = [
	"hit", "hit_blade", "hit_blunt", "hit_arrow", "hit_magic", "hit_fire", "hit_claw",
	"enemy_death", "death_myrk", "death_human", "death_undead", "death_dragon",
	"attack", "dot", "heal", "shield", "debuff", "summon", "transform", "dive",
	"hero_deploy", "hero_retreat", "hero_fall", "guest_arrive", "potion", "overload", "spirit_rise",
	"split", "berserk", "raise_dead",
	"tower_place", "barracks_place", "building_upgrade", "building_destroyed",
	"wave_start", "life_lost", "boss_intro", "boss_phase", "boss_ability", "boss_fled", "victory", "defeat", "loot",
	"blessing_offer", "favour", "whisper_myrkur", "ascend",
	"ui_click", "ui_confirm", "dialog_advance", "scene_transition", "equip", "level_up",
]

## Sound -> the next best one while its own file is missing. Unlisted sounds stay silent.
const SFX_FALLBACK := {
	"hit_blade": "hit", "hit_blunt": "hit", "hit_arrow": "hit", "hit_magic": "hit", "hit_fire": "hit", "hit_claw": "hit",
	"death_myrk": "enemy_death", "death_human": "enemy_death", "death_undead": "enemy_death", "death_dragon": "enemy_death",
	"hero_retreat": "equip", "building_upgrade": "level_up", "guest_arrive": "level_up",
	"dive": "transform", "wave_start": "taunt", "life_lost": "debuff",
	"boss_intro": "summon_rare", "blessing_offer": "level_up", "favour": "victory", "ascend": "summon_rare",
}

const AMBIENCES: Array[String] = ["city", "camp", "ice", "hall", "harbour", "desert", "fog", "black_water"]
const _BASE_AMBIENCE := { "zireal": "city", "goldagath": "hall", "azar": "harbour" }
const _TILES_AMBIENCE := { "zireal": "city", "goldagath": "ice", "azar": "desert", "fog": "fog" }
const _DEATHS := { "myrkur": "death_myrk", "harkim": "death_undead", "dragon": "death_dragon" }


## The track and everything that may stand in for it, best first.
static func chain(key: String, faction := "") -> Array[String]:
	var out: Array[String] = []
	var f := faction if faction in _BASE_AMBIENCE else "zireal"
	while key != "" and key not in out:
		out.append(key)
		key = str(FALLBACK.get(key, "")).replace("{f}", f)
	return out


## Battle track of a map: campaign and act, in act 3 the chosen side.
static func battle(ws: WaveSet, side := Enums.ActVariant.NONE) -> String:
	if ws.music_key not in ["", "battle", "boss"]:
		return ws.music_key   # set by hand
	if ws.endless:
		return "battle_rift"
	if ws.act == 3:
		return "battle_chaos" if side == Enums.ActVariant.CORRUPT else "battle_dark"
	return "battle_%s_%d" % [ws.faction_id, clampi(ws.act, 1, 2)]


## Track for the bosses on the field: a boss with its own track goes first.
static func boss(ws: WaveSet, bosses: Array) -> String:
	for u in bosses:
		if u.music_key != "":
			return u.music_key
	return "boss_rift" if ws.endless else "boss_" + ws.faction_id


static func base(faction: String) -> String:
	return "base_" + (faction if faction in _BASE_AMBIENCE else "zireal")


static func base_ambience(faction: String) -> String:
	return _BASE_AMBIENCE.get(faction, "city")


static func map_ambience(ws: WaveSet) -> String:
	if ws.ambience != "":
		return ws.ambience
	var skin := ws.tileset
	if skin == null:
		return _TILES_AMBIENCE.get(ws.faction_id, "")
	return _TILES_AMBIENCE.get(skin.resource_path.get_file().get_slice("_", 0), "")


## Sound of a hit by what the attacker carries; the field `sfx` in the data overrules it.
static func hit(attacker: Object) -> String:
	var d: Resource = attacker.data if attacker != null and "data" in attacker else null
	if d == null:
		return "hit"
	if d.get("sfx"):
		return "hit_" + d.sfx
	if d.get("burn_power"):
		return "hit_fire"
	if d is TowerData:
		return "hit_arrow"
	if d is HeroData:
		if d.heals or d.hero_class == Enums.HeroClass.SUPPORT:
			return "hit_magic"
		return "hit_arrow" if d.hero_class == Enums.HeroClass.RANGED else "hit_blade"
	if d is UnitData:
		match d.faction_id:
			"myrkur": return "hit_magic" if d.is_ranged else "hit_claw"
			"dragon": return "hit_fire" if d.is_ranged else "hit_claw"
		return "hit_arrow" if d.is_ranged else "hit_blade"
	return "hit"


static func death(u: UnitData) -> String:
	return _DEATHS.get(u.faction_id, "death_human")


## Wordless voice of a person (GameState.person_id): "call" (placed, ability) or "hurt" (falls).
static func voice(person: String, kind: String) -> String:
	return "voice_%s_%s" % [person, kind]
