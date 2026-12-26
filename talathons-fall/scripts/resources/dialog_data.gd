@tool
# A sequence of dialog lines. Played by DialogBox (standalone scene or in-battle overlay).
class_name DialogData
extends Resource

@export var id: String = ""                  # unique id, used for "already seen" tracking
@export var lines: Array[DialogLine] = []
## Base conversations: only offered once this map is cleared ("" = always).
@export var requires_cleared: String = ""
