@tool
# One hint of a tutorial map. It appears when show_when is met (after the previous
# step, at wave N, when the first enemy is blocked, or after N seconds) and is done
# when the player performs the until action (or confirms an ACK hint).
class_name TutorialStep
extends Resource

@export var text_key: String = ""
## Optional speaker shown in front of the text (e.g. Thorgrimm).
@export var speaker_key: String = ""
@export var show_when: int = Enums.TutorialShow.AFTER_PREVIOUS
## WAVE: wave index (0-based) · SECONDS: match time.
@export var show_value: float = 0.0
@export var until: int = Enums.TutorialUntil.ACK
## UI element to point at.
@export var focus: int = Enums.TutorialFocus.NONE
## HERO_CARD / BUILDING_CARD: id of the card ("" = any).
@export var focus_id: String = ""
## Freeze the match while this hint is open (ACK hints only).
@export var pause: bool = true
