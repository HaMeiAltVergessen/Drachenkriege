# Credits: a slowly scrolling column; dragging or the wheel takes over. Plays after the
# epilogue and from the title screen. The engine licence text is required by its licence.
extends Control

const SPEED := 42.0
## [heading key, line keys ...]
const BLOCKS := [
	["UI_CREDITS_STORY", "UI_CREDITS_STORY_BY"],
	["UI_CREDITS_TEXTS", "UI_CREDITS_TEXTS_BY"],
	["UI_CREDITS_DESIGN", "UI_CREDITS_DESIGN_BY"],
	["UI_CREDITS_CODE", "UI_CREDITS_CODE_BY"],
	["UI_CREDITS_ART", "UI_CREDITS_ART_BY"],
	["UI_CREDITS_AUDIO", "UI_CREDITS_AUDIO_BY"],
]

var _scroll: ScrollContainer
var _pos := 0.0
var _auto := true


func _ready() -> void:
	var vb := UITheme.screen(self, 10)
	vb.add_child(UITheme.header(tr("UI_CREDITS"), "main_menu"))
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.scroll_started.connect(func(): _auto = false)
	_scroll.gui_input.connect(func(e):
		if e is InputEventMouseButton:
			_auto = false)
	vb.add_child(_scroll)
	var col := UITheme.vbox(6)
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.add_child(col)
	_gap(col, 220)
	col.add_child(UITheme.title(tr("UI_TITLE")))
	col.add_child(UITheme.label(tr("UI_SUBTITLE"), 24, UITheme.MUTED))
	for b in BLOCKS:
		_gap(col, 34)
		col.add_child(UITheme.label(tr(b[0]), 20, UITheme.ACCENT))
		for i in range(1, b.size()):
			col.add_child(UITheme.label(tr(b[i]), 24, UITheme.TEXT, true))
	_gap(col, 60)
	col.add_child(UITheme.label(tr("UI_CREDITS_THANKS"), 26, UITheme.ACCENT, true))
	_gap(col, 60)
	col.add_child(UITheme.label("Godot Engine", 20, UITheme.ACCENT))
	col.add_child(UITheme.label(Engine.get_license_text(), 13, UITheme.MUTED, true))
	_gap(col, 120)


func _process(delta: float) -> void:
	if _auto:
		_pos += SPEED * delta
		_scroll.scroll_vertical = int(_pos)


func _gap(col: VBoxContainer, h: float) -> void:
	var c := Control.new()
	c.custom_minimum_size = Vector2(0, h)
	col.add_child(c)
