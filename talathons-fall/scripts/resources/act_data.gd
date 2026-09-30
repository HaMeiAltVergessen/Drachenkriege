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
