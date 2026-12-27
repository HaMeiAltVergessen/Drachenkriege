@tool
# A playable level: layout + waves + match economy + rewards. Belongs to a campaign act.
class_name WaveSet
extends Resource

@export var id: String = ""
@export var name_key: String = ""
## Player campaign faction.
@export var faction_id: String = "zireal"
@export var enemy_faction_id: String = "myrkur"
@export var act: int = 1
@export var layout: MapLayout
@export var waves: Array[WaveData] = []
## -1 = use layout.hero_limit.
@export var hero_limit_override: int = -1
@export var is_boss: bool = false
## Enums.Victory: all waves (default), survive for survive_seconds, or kill the boss.
@export var victory: int = Enums.Victory.ALL_WAVES
## SURVIVE: seconds counted from the first wave.
@export var survive_seconds: float = 180.0
## Never ends: MatchSim takes its waves from EndlessGen, heroes and buildings of all campaigns may join.
## The last path of the layout is the flyers' route.
@export var endless: bool = false
## Endless: bosses of other campaigns that turn up later (the rift remembers them).
@export var endless_bosses: Array[UnitData] = []
## "battle"/"boss" = chosen by campaign, act and side (Score); any other key plays as it is.
@export var music_key: String = "battle"
## Background loop (SOUND.md); "" = by tileset.
@export var ambience: String = ""
## Legacy single dialog before the map (wrapped into a cutscene when intro is empty).
@export var pre_dialog: DialogData

@export_group("Story")
## Played before the map (once).
@export var intro: CutsceneData
## Played after the first victory.
@export var outro: CutsceneData
## One-line story beat shown on the campaign map.
@export var subtitle_key: String = ""
## Station on the act map, 0..1 of the map area (Vector2.ZERO = automatic layout).
@export var station_pos: Vector2 = Vector2.ZERO
## Tutorial hints of this map (shown unless the player turned hints off).
@export var tutorial: Array[TutorialStep] = []
## Heroes lent for this map only (not owned, HP not kept), e.g. Lorin in the prologue.
@export var guest_heroes: Array[HeroData] = []
## Owned heroes that cannot be taken along (they left or stand on the other side).
@export var absent_heroes: Array[String] = []
@export_range(1, 5) var guest_level: int = 5
## Guests who only arrive mid-match are a surprise: no card until then.
@export var secret_arrival: bool = false
## Tileset override for this map (e.g. the grey fog of the prologue); null = faction tileset.
@export var tileset: TileSet

@export_group("Match economy")
@export var start_resource: int = 10
## Resource per second.
@export var resource_regen: float = 1.0
@export var resource_cap: int = 99
## Multiplier on UnitData.bounty.
@export var kill_bonus_mult: float = 1.0
## HP and attack of every enemy on this map (on top of the game difficulty). The main balance
## lever: more enemies also bring more bounty, stronger ones do not.
@export var enemy_strength: float = 1.0
@export var lives: int = 3
## Fire spirits (Azar): what a fallen own unit leaves behind on the path / at the edge (null = nothing).
@export var spirit_melee: UnitData
@export var spirit_ranged: UnitData
## Seconds a spirit burns.
@export var spirit_time: float = 8.0
## Stronger units leave stronger spirits: +this share per 1000 max HP of the fallen.
@export var spirit_growth: float = 0.5
@export var prep_time: float = 60.0
@export_range(0.0, 1.0) var retreat_refund_ratio: float = 0.35

@export_group("Rewards")
@export var reward_gold: int = 50
## Faction material (FactionData.material_id).
@export var reward_material: int = 1
## Veredelung/Verderbnis energy for the chosen act-3 side (first clear only).
@export var reward_energy: int = 0
@export var loot_table: LootTable
## First clear raises the faction's story level (hero level 1–5).
@export var raises_hero_level: bool = false
## Hero granted on first clear (story reward), "" = none.
@export var reward_hero_id: String = ""
## Enums.TransformState the granted hero arrives with (Lorin as an avatar).
@export var reward_hero_transform: int = Enums.TransformState.NONE


func intro_cutscene() -> CutsceneData:
	if intro != null:
		return intro
	return CutsceneData.from_dialog(pre_dialog) if pre_dialog != null else null


func hero_limit() -> int:
	if hero_limit_override > 0:
		return hero_limit_override
	return layout.hero_limit if layout != null else 4
