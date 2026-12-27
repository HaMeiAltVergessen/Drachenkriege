@tool
# One full-screen picture of a cutscene with the lines spoken over it.
# Until the art exists the panel shows its colour, title and the ARTBOOK image id.
class_name CutscenePanel
extends Resource

## Image id from ARTBOOK.md section 2 (e.g. "ZIR-A1-01").
@export var image_id: String = ""
## Final art; null = placeholder (colour + title + image id).
@export var texture: Texture2D
@export var color: Color = Color(0.12, 0.10, 0.14)
@export var title_key: String = ""
## Lines over this picture (may be empty: the picture alone, tap to continue).
@export var dialog: DialogData
## Only shown when this campaign was finished on if_side ("" = always). See GameState.panel_applies.
@export var if_faction: String = ""
@export var if_side: Enums.ActVariant = Enums.ActVariant.NONE
## Slow Ken-Burns zoom while the panel is shown.
@export var zoom: bool = true
## The music changes with this picture ("" = it keeps playing).
@export var music_key: String = ""
## Background loop (SOUND.md), "" = none.
@export var ambience: String = ""
