@tool
# A story sequence of picture panels with dialog (before/after a map, at act borders).
# Seen ids are stored in GameState.seen_dialogs; skippable.
class_name CutsceneData
extends Resource

@export var id: String = ""
@export var panels: Array[CutscenePanel] = []
## Track of the scene (MUSIC.md); "" = "story".
@export var music_key: String = ""
## Muffled and distant, like a memory.
@export var music_far: bool = false


## Wraps a plain dialog (legacy WaveSet.pre_dialog) into a one-panel cutscene.
static func from_dialog(d: DialogData) -> CutsceneData:
	var c := CutsceneData.new()
	c.id = d.id
	var p := CutscenePanel.new()
	p.dialog = d
	p.zoom = false
	c.panels.append(p)
	return c
