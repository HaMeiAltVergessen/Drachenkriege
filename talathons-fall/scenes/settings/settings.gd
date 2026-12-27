# Settings screen: volumes, UI scale, language, difficulty, match options (SettingsPanel).
extends Control


func _ready() -> void:
	var vb := UITheme.screen(self, 14)
	vb.add_child(UITheme.header(tr("UI_SETTINGS"), "base" if SceneRouter.previous_key == "base" else "main_menu"))
	var scroll := ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(scroll)
	scroll.add_child(SettingsPanel.new())
