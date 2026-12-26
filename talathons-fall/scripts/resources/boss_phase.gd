@tool
# A boss phase starts once the boss HP ratio drops to `hp_threshold` (first phase: 1.0).
class_name BossPhase
extends Resource

@export_range(0.0, 1.0) var hp_threshold: float = 1.0
@export var abilities: Array[BossAbility] = []
## Optional banner text key shown when the phase starts.
@export var announce_key: String = ""
## Optional story beat: the match pauses and plays this dialog when the phase starts.
@export var dialog: DialogData

@export_group("Transformation")
## New name / token / size from this phase on ("" / null / 0 = unchanged).
@export var form_name_key: String = ""
@export var form_token: Texture2D
@export var form_scale: float = 0.0
