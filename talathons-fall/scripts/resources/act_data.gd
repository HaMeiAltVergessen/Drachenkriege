@tool
# One act of a faction campaign. Act 3 exists twice (NOBLE / CORRUPT variant).
class_name ActData
extends Resource

@export var id: String = ""
@export var name_key: String = ""
@export var act_number: int = 1
## Enums.ActVariant — NONE for acts 1/2.
@export var variant: int = Enums.ActVariant.NONE
@export var maps: Array[WaveSet] = []
## Playable without the full-version unlock.
@export var demo_playable: bool = false

@export_group("Story")
## Played before the first map of the act (once).
@export var intro: CutsceneData
## Played after the act's last map is cleared for the first time.
@export var outro: CutsceneData

@export_group("Campaign map")
## Painted campaign map; null = assets/ui/map_<act id>, else a placeholder in map_color.
@export var map_texture: Texture2D
@export var map_color: Color = Color(0.16, 0.14, 0.12)
