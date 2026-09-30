# Title screen: continue / new game / settings (+ performance test for measurements).
extends Control


func _ready() -> void:
	var vb := UITheme.screen(self, 16)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_child(UITheme.title(tr("UI_TITLE")))
	vb.add_child(UITheme.label(tr("UI_SUBTITLE"), 22, UITheme.MUTED))

	var col := UITheme.vbox(12)
	col.custom_minimum_size = Vector2(420, 0)
	col.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	vb.add_child(col)

	if GameState.faction_id != "":
		var cont := UITheme.button(tr("UI_CONTINUE"), 26, "ui_confirm")
		cont.pressed.connect(func(): SceneRouter.goto("base"))
		col.add_child(cont)
	var new_game := UITheme.button(tr("UI_NEW_GAME"), 26, "ui_confirm")
	new_game.pressed.connect(_on_new_game)
	col.add_child(new_game)
	var settings := UITheme.button(tr("UI_SETTINGS"), 24)
	settings.pressed.connect(func(): SceneRouter.goto("settings"))
	col.add_child(settings)
	var perf := UITheme.button(tr("UI_PERF_TEST"), 20)
	perf.pressed.connect(func(): SceneRouter.goto("perf_test"))
	col.add_child(perf)


func _on_new_game() -> void:
	GameState.start_new_game("zireal")
	SaveManager.save_game()
	SceneRouter.goto("base")
