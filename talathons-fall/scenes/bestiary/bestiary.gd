# Bestiary: every enemy of every roster, one tab per opposing force. An entry is
# only readable once its type was defeated (GameState.known_enemies); unknown
# entries are locked tiles without any text.
extends Control

## Tab order; rosters not listed here follow alphabetically.
const ORDER := ["myrkur", "dragon", "goldagath", "zireal", "harkim"]
const COLS := 5

var _roster_id := ""
var _unit_id := ""
var _tabs: HBoxContainer
var _count: Label
var _grid: GridContainer
var _detail: VBoxContainer


func _ready() -> void:
	var vb := UITheme.screen(self, 10)
	var head := UITheme.header(tr("UI_BESTIARY"), "base")
	_count = UITheme.label("", 20, UITheme.MUTED)
	head.add_child(_count)
	vb.add_child(head)
	_tabs = UITheme.hbox(8)
	vb.add_child(_tabs)
	var body := UITheme.hbox(16)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	vb.add_child(body)
	var gs := ScrollContainer.new()
	gs.custom_minimum_size = Vector2(610, 0)
	gs.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	body.add_child(gs)
	_grid = GridContainer.new()
	_grid.columns = COLS
	_grid.add_theme_constant_override("h_separation", 8)
	_grid.add_theme_constant_override("v_separation", 8)
	gs.add_child(_grid)
	var dp := UITheme.panel()
	dp.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_child(dp)
	var ds := ScrollContainer.new()
	ds.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	dp.add_child(ds)
	_detail = UITheme.vbox(8)
	_detail.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	ds.add_child(_detail)
	var ids := rosters()
	if not ids.is_empty():
		_roster_id = ids[0]
	_rebuild()


static func rosters() -> Array[String]:
	var out: Array[String] = []
	for id in ORDER:
		if ContentDB.rosters.has(id):
			out.append(id)
	var rest: Array = ContentDB.rosters.keys().filter(func(k): return k not in ORDER)
	rest.sort()
	for id in rest:
		out.append(str(id))
	return out


## One entry per enemy: variants of a boss for other maps share its texts, so they share its
## entry too. It shows the first variant the player has defeated.
static func entries(r: EnemyRoster) -> Array[UnitData]:
	var out: Array[UnitData] = []
	for u in r.all_units():
		var at := -1
		for i in out.size():
			if u.desc_key != "" and out[i].desc_key == u.desc_key:
				at = i
		if at < 0:
			out.append(u)
		elif GameState.is_enemy_known(u.id) and not GameState.is_enemy_known(out[at].id):
			out[at] = u
	return out


## [known, total] over all rosters.
static func progress() -> Vector2i:
	var known := 0
	var total := 0
	for id in ContentDB.rosters:
		for u in entries(ContentDB.rosters[id]):
			total += 1
			if GameState.is_enemy_known(u.id):
				known += 1
	return Vector2i(known, total)


func _rebuild() -> void:
	var p := progress()
	_count.text = tr("UI_BESTIARY_COUNT") % [p.x, p.y]
	for ch in _tabs.get_children():
		ch.queue_free()
	for id in rosters():
		var r: EnemyRoster = ContentDB.get_roster(id)
		var b := UITheme.button(tr(r.name_key), 18)
		b.toggle_mode = true
		b.button_pressed = id == _roster_id
		UITheme.style_toggle(b)
		b.add_theme_color_override("font_color", r.color.lightened(0.35))
		b.pressed.connect(func():
			_roster_id = id
			_unit_id = ""
			_rebuild())
		_tabs.add_child(b)
	for ch in _grid.get_children():
		ch.queue_free()
	var roster: EnemyRoster = ContentDB.get_roster(_roster_id)
	if roster == null:
		return
	for u in entries(roster):
		_grid.add_child(_tile(u))
	_build_detail()


func _tile(u: UnitData) -> Button:
	var b := Button.new()
	b.custom_minimum_size = Vector2(114, 118)
	b.toggle_mode = true
	UITheme.style_toggle(b, 64)
	b.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	b.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
	b.add_theme_font_size_override("font_size", 12)
	b.autowrap_mode = TextServer.AUTOWRAP_WORD
	if not GameState.is_enemy_known(u.id):
		b.text = "?"
		b.disabled = true
		b.tooltip_text = tr("UI_BESTIARY_LOCKED")
		return b
	b.icon = PlaceholderArt.token_of(u)
	b.text = tr(u.name_key)
	var longest := 0
	for w in b.text.split(" "):
		longest = maxi(longest, w.length())
	if longest > 12:
		b.add_theme_font_size_override("font_size", 11)   # long single words must not break
	b.button_pressed = u.id == _unit_id
	if u.is_boss:
		b.add_theme_color_override("font_color", UITheme.ACCENT)
	b.pressed.connect(func():
		_unit_id = u.id
		_rebuild())
	return b


func _build_detail() -> void:
	for ch in _detail.get_children():
		ch.queue_free()
	var u := ContentDB.get_unit(_unit_id)
	if u == null or not GameState.is_enemy_known(u.id):
		var hint := UITheme.label(tr("UI_BESTIARY_HINT"), 18, UITheme.MUTED, true)
		_detail.add_child(hint)
		return
	var top := UITheme.hbox(14)
	_detail.add_child(top)
	var pic := TextureRect.new()
	pic.texture = PlaceholderArt.token_of(u)
	pic.custom_minimum_size = Vector2(112, 112)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	top.add_child(pic)
	var info := UITheme.vbox(4)
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(info)
	var name_l := UITheme.label(tr(u.name_key), 26, UITheme.ACCENT if u.is_boss else UITheme.TEXT)
	name_l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	info.add_child(name_l)
	var cls := tr(Enums.target_class_key(u.target_class))
	if u.is_boss:
		cls += " · " + tr("UI_BESTIARY_BOSS")
	var cl := UITheme.label(cls, 18, UITheme.MUTED)
	cl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	info.add_child(cl)
	var stats := UITheme.label("%s %d   %s %d   %s %d\n%s %.2f   %s %d" % [
		tr("UI_STAT_HP"), u.max_hp, tr("UI_STAT_ATK"), u.attack, tr("UI_STAT_DEF"), u.defense,
		tr("UI_STAT_SPEED"), u.move_speed, tr("UI_BOUNTY"), u.bounty], 17)
	stats.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	info.add_child(stats)
	if u.desc_key != "":
		var desc := UITheme.label(tr(u.desc_key), 18, UITheme.TEXT, true)
		desc.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		_detail.add_child(desc)
	for t in u.traits:
		var tl := UITheme.label("%s – %s" % [tr(Enums.trait_name_key(t.kind)), tr(Enums.trait_name_key(t.kind) + "_DESC")], 17, UITheme.GOOD, true)
		tl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		_detail.add_child(tl)
	if u.is_boss and not u.boss_phases.is_empty():
		var pl := UITheme.label(tr("UI_BESTIARY_PHASES") % u.boss_phases.size(), 17, UITheme.MUTED, true)
		pl.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
		_detail.add_child(pl)
