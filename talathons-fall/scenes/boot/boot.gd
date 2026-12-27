# Entry scene: loads the savegame (if any), applies idle time, then shows the menu.
extends Control


func _ready() -> void:
	UITheme.fill(self)
	add_child(UITheme.background())
	var l := UITheme.title(tr("UI_TITLE"))
	UITheme.fill(l)
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(l)
	SaveManager.import_legacy()
	SaveManager.select_slot(Unlock.last_slot)
	if SaveManager.load_game():
		GameState.last_idle_report = GameState.apply_elapsed(int(Time.get_unix_time_from_system()))
		SaveManager.save_game()
	await get_tree().process_frame
	SceneRouter.goto("main_menu")
