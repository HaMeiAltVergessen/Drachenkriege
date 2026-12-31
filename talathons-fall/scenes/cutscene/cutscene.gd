# Story cutscene: picture panels (placeholder colour + title + ARTBOOK image id until
# the art exists) with dialog lines over them. Plays GameState.pending_cutscenes in
# order, marks each as seen, then continues to GameState.after_cutscene.
extends Control

const ZOOM := 1.08
const ZOOM_TIME := 14.0

var _queue: Array[CutsceneData] = []
var _scene: CutsceneData
var _panels: Array[CutscenePanel] = []   # those that apply to this savegame
var _panel_index := 0

var _pic_holder: Control
var _title: Label
var _tap_hint: Button
var _dialog_box: DialogBox


func _ready() -> void:
	_queue = GameState.pending_cutscenes.duplicate()
	GameState.pending_cutscenes = [] as Array[CutsceneData]
	UITheme.fill(self)
	add_child(UITheme.background(Color.BLACK))
	_pic_holder = Control.new()
	UITheme.fill(_pic_holder)
	_pic_holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_pic_holder)

	_title = UITheme.label("", 34, UITheme.ACCENT)
	_title.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_title.offset_top = 28
	_title.add_theme_color_override("font_outline_color", Color.BLACK)
	_title.add_theme_constant_override("outline_size", 8)
	add_child(_title)

	var skip := UITheme.button(tr("UI_CUTSCENE_SKIP"), 20)
	skip.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	skip.offset_left = -220
	skip.offset_right = -16
	skip.offset_top = 16
	skip.offset_bottom = 64
	skip.pressed.connect(_skip_scene)
	add_child(skip)

	_tap_hint = UITheme.button(tr("UI_DIALOG_NEXT"), 22)
	_tap_hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_tap_hint.offset_left = -140
	_tap_hint.offset_right = 140
	_tap_hint.offset_top = -90
	_tap_hint.offset_bottom = -30
	_tap_hint.pressed.connect(_next_panel)
	add_child(_tap_hint)

	if not _next_scene():
		_done()


# Starts the next cutscene of the queue; false when none is left.
func _next_scene() -> bool:
	if _queue.is_empty():
		return false
	_scene = _queue.pop_front()
	_panels = _scene.panels.filter(GameState.panel_applies)
	_panel_index = -1
	AudioManager.play_music(_scene.music_key if _scene.music_key != "" else "story", GameState.faction_id)
	AudioManager.set_muffled("far", _scene.music_far)
	_next_panel()
	return true


func _next_panel() -> void:
	_panel_index += 1
	if _panel_index >= _panels.size():
		_finish_scene()
		return
	_show_panel(_panels[_panel_index])


func _show_panel(p: CutscenePanel) -> void:
	if p.music_key != "":
		AudioManager.play_music(p.music_key, GameState.faction_id)
	AudioManager.play_ambience(p.ambience)
	for ch in _pic_holder.get_children():
		ch.queue_free()
	var pic := _picture(p)
	_pic_holder.add_child(pic)
	pic.modulate.a = 0.0
	var tw := pic.create_tween()
	tw.tween_property(pic, "modulate:a", 1.0, 0.5)
	if p.zoom:
		pic.pivot_offset = get_viewport_rect().size * 0.5
		pic.create_tween().tween_property(pic, "scale", Vector2(ZOOM, ZOOM), ZOOM_TIME).set_trans(Tween.TRANS_SINE)
	_title.text = tr(p.title_key) if p.title_key != "" else ""
	if _dialog_box != null:
		_dialog_box.queue_free()
		_dialog_box = null
	var has_lines := p.dialog != null and not p.dialog.lines.is_empty()
	_tap_hint.visible = not has_lines
	if has_lines:
		_dialog_box = DialogBox.new()
		add_child(_dialog_box)
		_dialog_box.finished.connect(_next_panel)
		_dialog_box.play(p.dialog)


# The final art, or a placeholder: panel colour with a vignette and the image id.
func _picture(p: CutscenePanel) -> Control:
	var art := ArtLookup.panel(p)
	if art == null:
		art = p.texture
	if art != null:
		var tr_ := TextureRect.new()
		tr_.texture = art
		tr_.self_modulate = ArtLookup.panel_tint(p)
		tr_.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr_.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		UITheme.fill(tr_)
		tr_.mouse_filter = Control.MOUSE_FILTER_IGNORE
		return tr_
	var c := ColorRect.new()
	c.color = p.color
	UITheme.fill(c)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if p.image_id != "":
		var id := UITheme.label("[%s]" % p.image_id, 22, Color(1, 1, 1, 0.35))
		id.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
		id.offset_left = -300
		id.offset_right = 300
		id.offset_top = -140
		c.add_child(id)
	return c


func _finish_scene() -> void:
	GameState.mark_dialog_seen(_scene.id)
	SaveManager.save_game()
	if not _next_scene():
		_done()


func on_back() -> bool:
	_skip_scene()   # the chronicle keeps it
	return true


func _skip_scene() -> void:
	if _scene != null:
		_finish_scene()


func _done() -> void:
	var key := GameState.after_cutscene if GameState.after_cutscene != "" else "base"
	GameState.after_cutscene = "base"
	SceneRouter.goto(key)
