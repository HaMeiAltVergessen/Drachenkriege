# Turns frame time into fixed rule steps, so the rules cost the same at 30, 60 or 144 FPS
# and a match plays out exactly like in the balance report. What is left over (alpha)
# tells MatchWorld how far the units are between two steps.
class_name SimClock
extends RefCounted

const STEP := 1.0 / 30.0
## A hitch is not caught up beyond this many real seconds: on a weak device the extra
## steps would cause the next one.
const MAX_FRAME := 0.1

var _left := 0.0


func add(delta: float, speed := 1.0) -> void:
	_left = minf(_left, STEP) + minf(delta, MAX_FRAME) * speed


## True while another step is due. Stop asking when the match is paused in between.
func take() -> bool:
	if _left < STEP - 0.00001:
		return false
	_left = maxf(0.0, _left - STEP)
	return true


## 0..1: how far the time is between the last two steps.
func alpha() -> float:
	return clampf(_left / STEP, 0.0, 1.0)
