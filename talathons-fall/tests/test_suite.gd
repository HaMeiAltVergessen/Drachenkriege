# Base for headless test scenes: autoloads are present, failures are counted,
# the process exits with the failure count. Subclasses implement _run() and
# set `tag` (printed as "<tag>_OK" / "<tag>_FAILED").
class_name TestSuite
extends Node

var tag := "TEST"
var failures := 0


func _ready() -> void:
	# Never touch a real savegame from tests.
	# One file per process: the suites run in parallel (tests/run_tests.sh).
	SaveManager.save_path = "user://test_savegame_%d.json" % OS.get_process_id()
	SaveManager.slot_pattern = SaveManager.save_path.replace(".json", "_slot%d.json")
	Unlock.profile_path = SaveManager.save_path.replace("savegame", "profile")
	Unlock.reset()
	await get_tree().process_frame
	await _run()
	SaveManager.delete_save()
	for n in range(1, SaveManager.SLOTS + 1):
		SafeFile.delete(SaveManager.slot_pattern % n)
	SafeFile.delete(Unlock.profile_path)
	if failures == 0:
		print("%s_OK" % tag)
	else:
		printerr("%s_FAILED: %d" % [tag, failures])
	get_tree().quit(failures)


func _run() -> void:
	pass


func expect(cond: bool, msg: String) -> void:
	if not cond:
		failures += 1
		printerr("  CHECK FAILED: ", msg)


func expect_eq(a, b, msg: String) -> void:
	if a != b:
		failures += 1
		printerr("  CHECK FAILED: %s (got %s, expected %s)" % [msg, str(a), str(b)])
