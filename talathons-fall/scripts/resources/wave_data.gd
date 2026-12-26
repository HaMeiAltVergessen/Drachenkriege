@tool
# One wave: parallel spawn groups. The next wave starts automatically
# `next_delay` seconds after this wave's last spawn (or earlier when called).
class_name WaveData
extends Resource

@export var groups: Array[SpawnGroup] = []
@export var next_delay: float = 20.0
## Optional announcement text key (e.g. boss incoming).
@export var announce_key: String = ""
## Optional story beat: the match pauses and plays this dialog when the wave starts.
@export var event_dialog: DialogData
## Guest heroes leave the field when this wave starts (e.g. Lorin's seals close).
@export var guests_leave: bool = false
## Ids of guest heroes who only arrive with this wave (greyed out until then).
@export var guests_arrive: Array[String] = []


func duration() -> float:
	var d := 0.0
	for g in groups:
		d = maxf(d, g.duration())
	return d


func unit_count() -> int:
	var n := 0
	for g in groups:
		n += g.count
	return n
