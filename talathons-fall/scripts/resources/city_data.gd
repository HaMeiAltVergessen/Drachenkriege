@tool
# A city on a faction's continent base; offers services (heal, recruit, ...).
class_name CityData
extends Resource

@export var id: String = ""
@export var name_key: String = ""
## Position on the continent map, 0..1 of the painted map (of the whole area without one).
@export var map_pos: Vector2 = Vector2(0.5, 0.5)
## Enums.CityService values.
@export var services: Array[int] = []
## Hub conversations offered here (played with DialogBox, marked as seen).
@export var dialogs: Array[DialogData] = []
