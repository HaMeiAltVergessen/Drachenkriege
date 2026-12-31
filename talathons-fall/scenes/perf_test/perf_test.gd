# Performance measurement (M1/M3): streams N enemies over the longest layout,
# optionally with a defended line (heroes, barracks, towers) so blocking and
# combat cost is included. Shows FPS, unit count and sim time per frame.
# "Measure" runs fixed stages with a defended line and shows a table to photograph or
# copy; "-- --measure" on the command line does the same, prints it and quits.
extends Node2D

const STAGES := [30, 60, 90, 120]
const WARMUP := 2.5
const MEASURE := 6.0
const RESULT_PATH := "user://perf_result.txt"

const LAYOUT := "layout_a1_03"

var _sim: MatchSim
var _world: MatchWorld
var _target := 60
var _label: Label
var _sim_ms := 0.0
var _defended := false
var _enemy: UnitData
var _stage := -1          # -1 = free mode
var _stage_time := 0.0
var _frames: PackedFloat32Array = []
var _sims: PackedFloat32Array = []
var _rows: PackedStringArray = []
var _result: Label


func _ready() -> void:
	_enemy = ContentDB.get_unit("drc_imp")
	for a in OS.get_cmdline_user_args():   # "-- --measure --unit=myr_myrk": with real art
		if a.begins_with("--unit="):
			_enemy = ContentDB.get_unit(a.trim_prefix("--unit="))
	_start()
	var layer := CanvasLayer.new()
	add_child(layer)
	var bar := UITheme.hbox(10)
	bar.position = Vector2(12, 12)
	layer.add_child(bar)
	_label = UITheme.label("", 20)
	_label.custom_minimum_size = Vector2(460, 0)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	var panel := UITheme.panel(Color(0, 0, 0, 0.6))
	panel.add_child(_label)
	bar.add_child(panel)
	for spec in [["-50", -50], ["-10", -10], ["+10", 10], ["+50", 50]]:
		var b := UITheme.button(spec[0], 20)
		b.custom_minimum_size = Vector2(70, 48)
		var d: int = spec[1]
		b.pressed.connect(func(): _target = clampi(_target + d, 0, 1000))
		bar.add_child(b)
	var def := UITheme.button(tr("UI_PERF_DEFENDED"), 20)
	def.toggle_mode = true
	def.toggled.connect(func(v):
		_defended = v
		_restart())
	bar.add_child(def)
	var measure := UITheme.button(tr("UI_PERF_MEASURE"), 20)
	measure.pressed.connect(_start_measure)
	bar.add_child(measure)
	_result = UITheme.label("", 20)
	_result.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	_result.position = Vector2(16, 84)
	_result.add_theme_color_override("font_outline_color", Color.BLACK)
	_result.add_theme_constant_override("outline_size", 8)
	layer.add_child(_result)
	var back := UITheme.button(tr("UI_BACK"), 20)
	back.pressed.connect(func(): SceneRouter.goto("main_menu"))
	SceneRouter.back_key = "main_menu"
	if "--measure" in OS.get_cmdline_user_args():
		_start_measure()
	bar.add_child(back)


func _start() -> void:
	var ws := WaveSet.new()
	ws.id = "perf"
	ws.layout = ContentDB.layouts[LAYOUT]
	ws.lives = 1000000
	ws.prep_time = 1.0e9
	ws.start_resource = 999
	ws.resource_cap = 999
	var heroes := []
	if _defended:
		for id in ["zir_warden", "zir_bladesinger", "zir_archer", "zir_mender"]:
			var h := ContentDB.get_hero(id)
			var st := Progression.hero_stats(h, 1, 0, {})
			st["max_hp"] = 999999
			heroes.append({ "id": id, "data": h, "stats": st, "hp": 999999, "abilities": [] })
	_sim = MatchSim.new()
	_sim.setup(ws, heroes)
	_world = MatchWorld.new()
	_world.popups = false
	add_child(_world)
	_world.start(_sim)
	if _defended:
		var l: MapLayout = ws.layout
		_sim.deploy_hero("zir_warden", l.deploy_path_cells[0])
		_sim.deploy_hero("zir_bladesinger", l.deploy_path_cells[2])
		_sim.deploy_hero("zir_archer", l.deploy_edge_cells[1])
		_sim.deploy_hero("zir_mender", l.deploy_edge_cells[4])
		_sim.build(ContentDB.barracks["zir_barracks_footman"], l.build_slots[1])
		_sim.build(ContentDB.towers["zir_ballista"], l.build_slots[2])
		_sim.build(ContentDB.towers["zir_sun_spire"], l.build_slots[3])


func _restart() -> void:
	_sim.dispose()
	_world.queue_free()
	_start()


func _start_measure() -> void:
	_defended = true
	_rows = ["%s · %s · %s · v%s" % [OS.get_name(), OS.get_model_name(), RenderingServer.get_video_adapter_name(),
		ProjectSettings.get_setting("application/config/version", "")]]
	_stage = 0
	_begin_stage()


func _begin_stage() -> void:
	_target = STAGES[_stage]
	_stage_time = 0.0
	_frames.clear()
	_sims.clear()
	_restart()
	_world.popups = true
	_result.text = "\n".join(_rows) + "\n… %d" % _target


# Average FPS, and FPS over the slowest 5 % of the frames (what stuttering feels like).
func _measure_frame(delta: float, sim_ms: float) -> void:
	_stage_time += delta
	if _stage_time < WARMUP:
		return
	_frames.append(delta)
	_sims.append(sim_ms)
	if _stage_time < WARMUP + MEASURE:
		return
	_frames.sort()
	var sum := 0.0
	for f in _frames:
		sum += f
	var slow_n := maxi(1, _frames.size() / 20)
	var slow := 0.0
	for i in slow_n:
		slow += _frames[_frames.size() - 1 - i]
	var sim := 0.0
	for s in _sims:
		sim += s
	_rows.append(tr("UI_PERF_ROW") % [_target, _frames.size() / sum, slow_n / slow, sim / _sims.size()])
	_stage += 1
	if _stage < STAGES.size():
		_begin_stage()
		return
	_stage = -1
	_result.text = "\n".join(_rows)
	var file := FileAccess.open(RESULT_PATH, FileAccess.WRITE)
	if file != null:
		file.store_string(_result.text)
		file.close()
	DisplayServer.clipboard_set(_result.text)
	if "--measure" in OS.get_cmdline_user_args():
		print(_result.text)
		get_tree().quit()


func _process(delta: float) -> void:
	var enemies := _sim.alive_enemies().size()
	# keep the enemy count at the target: spawn a few per frame along both ends
	var spawn := mini(_target - enemies, 4)
	for i in maxi(0, spawn):
		var u := _sim.spawn_enemy(_enemy)
		if u != null:
			u.progress = randf() * 3.0
			u.pos = MatchSim.path_point(u.path, u.progress)
	var t0 := Time.get_ticks_usec()
	_sim.step(delta)
	var sim_ms := (Time.get_ticks_usec() - t0) / 1000.0
	_sim_ms = lerpf(_sim_ms, sim_ms, 0.1)
	if _stage >= 0:
		_measure_frame(delta, sim_ms)
	_label.text = "FPS %d   %s %d/%d   sim %.2f ms   %s" % [Engine.get_frames_per_second(), tr("UI_UNITS"),
		_sim.units.size(), _target, _sim_ms, OS.get_name()]


func _exit_tree() -> void:
	if _sim != null:
		_sim.dispose()
