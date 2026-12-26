# Drives the tutorial steps of a WaveSet (no scene, headless-testable). The match
# scene forwards player actions via notify() and calls update() every frame;
# it renders the current step and calls acknowledge() for ACK hints.
class_name TutorialRunner
extends RefCounted

signal step_shown(step: TutorialStep)
signal step_done(step: TutorialStep)
signal finished

var steps: Array[TutorialStep] = []
var index := 0
## The step currently on screen (null while waiting for its show condition).
var current: TutorialStep = null
var _blocked_seen := false


func setup(p_steps: Array[TutorialStep]) -> void:
	steps = p_steps
	index = 0
	current = null


func active() -> bool:
	return index < steps.size()


func wants_pause() -> bool:
	return current != null and current.until == Enums.TutorialUntil.ACK and current.pause


# Shows the next step once its condition holds.
func update(sim: MatchSim) -> void:
	if current != null or not active():
		return
	if not _blocked_seen:
		for e in sim.alive_enemies():
			if e.blocked_by != null:
				_blocked_seen = true
				break
	var st := steps[index]
	var ok := true
	match st.show_when:
		Enums.TutorialShow.WAVE:
			ok = sim.phase != MatchSim.Phase.PREP and sim.wave_index >= int(st.show_value)
		Enums.TutorialShow.BLOCK:
			ok = _blocked_seen
		Enums.TutorialShow.SECONDS:
			ok = sim.time >= st.show_value
	if ok:
		current = st
		step_shown.emit(st)


## action: an Enums.TutorialUntil value the player just performed.
func notify(action: int) -> void:
	if current != null and current.until == action:
		_complete()


func acknowledge() -> void:
	if current != null and current.until == Enums.TutorialUntil.ACK:
		_complete()


func skip_all() -> void:
	current = null
	index = steps.size()
	finished.emit()


func _complete() -> void:
	var done := current
	current = null
	index += 1
	step_done.emit(done)
	if not active():
		finished.emit()
