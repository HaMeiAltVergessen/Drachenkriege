# Visual side of a match: map, y-sorted entities and camera. Observes a MatchSim
# (signals + per-frame state) and never changes rules itself.
class_name MatchWorld
extends Node2D

const RING_HERO := Color(0.95, 0.75, 0.30)
const RING_TROOP := Color(0.55, 0.80, 1.00)
const RING_ENEMY := Color(0.85, 0.25, 0.30)
const RING_BOSS := Color(0.75, 0.20, 0.85)

var sim: MatchSim
var map: MapView
var entities: Node2D
var numbers: NumberLayer
var camera: MatchCamera
var popups := true
## 0..1 between the last two rule steps (SimClock.alpha).
var alpha := 1.0
## Longer ways within one step are leaps (grid units): the figure appears there at once.
const LEAP_DIST := 0.4
var unit_visuals: Dictionary = {}       # SimUnit -> UnitVisual
var _looks_shown := {}   # unit id -> how many have appeared, for units with several pictures
var building_visuals: Dictionary = {}   # SimBuilding -> BuildingVisual


# Campaign look of a map: the WaveSet override, else the faction's tileset.
static func skin_for(ws: WaveSet) -> TileSet:
	if ws == null:
		return null
	if ws.tileset != null:
		return ws.tileset
	var f := ContentDB.get_faction(ws.faction_id)
	return f.tileset if f != null else null


# Loads every picture this match may show, so that nothing has to be read from disk mid-fight.
# ArtLookup keeps them until the match is left.
static func preload_art(p_sim: MatchSim, buildings: Array) -> void:
	var done := {}
	var ws := p_sim.ws
	for w in ws.waves:
		for g in w.groups:
			_preload_unit(g.unit, done)
	if ws.endless:
		var roster := ContentDB.get_roster(ws.enemy_faction_id)
		for u in (roster.all_units() if roster != null else []) + ws.endless_bosses:
			_preload_unit(u, done)
	_preload_unit(ws.spirit_melee, done)
	_preload_unit(ws.spirit_ranged, done)
	for id in p_sim.heroes:
		PlaceholderArt.token_of(p_sim.heroes[id]["data"])
		if p_sim.heroes[id]["abilities"].any(func(ab): return ab.kind == Enums.AbilityKind.FORM):
			ArtLookup.unit(p_sim.heroes[id]["data"], "_form")
		for ab in p_sim.heroes[id]["abilities"]:
			_preload_unit(ab.summon_unit, done)
	for b in buildings:
		for level in range(1, b.upgrades.size() + 2):
			ArtLookup.building(b, level)
		if b is BarracksData:
			_preload_unit(b.unit, done)
		elif b.ability != null:
			_preload_unit(b.ability.summon_unit, done)


# A unit and everything it may turn into, call or leave behind.
static func _preload_unit(u: UnitData, done: Dictionary) -> void:
	if u == null or done.has(u):
		return
	done[u] = true
	PlaceholderArt.token_of(u)
	ArtLookup.variants(u)
	for t in u.traits:
		_preload_unit(t.spawn, done)
	for ph in u.boss_phases:
		if ph.form_token != null or ph.form_scale > 0.0:
			ArtLookup.unit(u, "_form")
		for ab in ph.abilities:
			_preload_unit(ab.summon_unit, done)


func start(p_sim: MatchSim) -> void:
	sim = p_sim
	map = MapView.new()
	add_child(map)
	map.build(sim.layout, MatchWorld.skin_for(sim.ws))
	entities = Node2D.new()
	entities.y_sort_enabled = true
	add_child(entities)
	numbers = NumberLayer.new()
	add_child(numbers)
	camera = MatchCamera.new()
	add_child(camera)
	camera.make_current()
	camera.frame(map.world_rect(), Settings.camera_zoom)
	sim.unit_spawned.connect(_on_unit_spawned)
	sim.unit_removed.connect(_on_unit_removed)
	sim.unit_attacked.connect(_on_attacked)
	sim.building_added.connect(_on_building_added)
	sim.building_removed.connect(_on_building_removed)
	sim.building_upgraded.connect(_on_building_upgraded)
	sim.hero_upgraded.connect(_on_hero_upgraded)
	sim.hit_dodged.connect(_on_dodged)
	sim.ability_used.connect(_on_ability_used)
	sim.trait_triggered.connect(_on_trait)
	sim.boss_phase_changed.connect(_on_boss_phase)
	sim.hero_overload.connect(_on_overload)


func _process(_delta: float) -> void:
	if sim == null:
		return
	for u in unit_visuals:
		var v: UnitVisual = unit_visuals[u]
		if not is_instance_valid(v):
			continue
		if u.kind == SimUnit.Kind.HERO and v.shaped != (u.form != null):
			_shape_hero(u, v)
		var at: Vector2 = u.pos if u.prev_pos.distance_squared_to(u.pos) > LEAP_DIST * LEAP_DIST else u.prev_pos.lerp(u.pos, alpha)
		var target := map.grid.to_world(at)
		var dx := target.x - v.position.x
		v.moving = v.position.distance_squared_to(target) > 0.01
		if v.moving:
			v.set_facing(dx)
		v.position = target
		v.set_hp(u.hp_ratio())
		v.set_status(u.stealthed(), u.burn_left > 0.0, u.overloaded(),
			u.rage_bonus() / maxf(0.01, u.blood_rage) if u.blood_rage > 0.0 else 0.0, u.form != null, u.spirit)
		if u.kind == SimUnit.Kind.HERO:
			v.set_charge(_hero_charge(u))
	for b in building_visuals:
		var bv: BuildingVisual = building_visuals[b]
		if is_instance_valid(bv):
			bv.set_state(b.hp / b.max_hp, b.charge if b.ability() != null else -1.0)


func _hero_charge(u: SimUnit) -> float:
	var slot: Dictionary = sim.heroes.get(u.hero_id, {})
	var abilities: Array = slot.get("abilities", [])
	if abilities.is_empty():
		return -1.0
	if u.form != null:
		return u.form_left / maxf(0.01, u.form.duration)
	if abilities[0].charge_kills > 0:
		return float(slot["charge"]) / float(abilities[0].charge_kills)
	var cd: float = slot["ability_cd"][0]
	return 1.0 - cd / maxf(0.01, abilities[0].cooldown)


func screen_to_world(p: Vector2) -> Vector2:
	return get_viewport().get_canvas_transform().affine_inverse() * p


func cell_at_screen(p: Vector2) -> Vector2i:
	return map.grid.to_cell(screen_to_world(p))


func visual_of(obj: Object) -> Node2D:
	if obj is SimUnit:
		return unit_visuals.get(obj)
	return building_visuals.get(obj)


# A hero's form (Illya's Dracul) has its own picture as long as it lasts. Heroes without one keep theirs and only glow.
func _shape_hero(u: SimUnit, v: UnitVisual) -> void:
	v.shaped = u.form != null
	var art := ArtLookup.unit(u.data, "_form")
	if art == null:
		return
	v.own_form = v.shaped
	v.set_form(art if v.shaped else PlaceholderArt.token_of(u.data), v.size_mult, true)


# A boss changes its shape (dragon woman -> leviathan, Ascharam without his mask).
func _on_boss_phase(u: SimUnit, _index: int, ph: BossPhase) -> void:
	var v: UnitVisual = unit_visuals.get(u)
	if not is_instance_valid(v) or (ph.form_token == null and ph.form_scale <= 0.0):
		return
	var art := ArtLookup.unit(u.data, "_form")
	v.set_form(art if art != null else ph.form_token, ph.form_scale if ph.form_scale > 0.0 else v.size_mult, art != null)


func _on_overload(u: SimUnit, _started: bool) -> void:
	AudioManager.play_sfx("overload")
	var fx := AbilityFx.new()
	fx.radius_px = (u.data as HeroData).overload_radius * float(IsoGrid.TILE_SIZE.x) * 0.5
	fx.color = Color(0.85, 0.3, 1.0)
	fx.position = map.grid.to_world(u.pos)
	add_child(fx)


func _on_trait(u: SimUnit, t: UnitTrait) -> void:
	var v: UnitVisual = unit_visuals.get(u)
	if not is_instance_valid(v):
		return
	match t.kind:
		Enums.TraitKind.SPLIT:
			AudioManager.play_sfx("split")
		Enums.TraitKind.BERSERK:
			AudioManager.play_sfx("berserk")
			v.flash(Color(2.0, 0.4, 0.3))
			if popups:
				numbers.add(v.position + Vector2(-16, -69), tr("UI_TRAIT_BERSERK"), Color(1.0, 0.4, 0.3))
		Enums.TraitKind.HEAL_AURA, Enums.TraitKind.RAISE_DEAD:
			if t.kind == Enums.TraitKind.RAISE_DEAD:
				AudioManager.play_sfx("raise_dead")
			v.flash(Color(0.6, 1.6, 0.7) if t.kind == Enums.TraitKind.HEAL_AURA else Color(1.2, 0.7, 1.8))


## Units with several pictures take turns, so a pack never looks like copies.
func _look_of(data: Resource) -> Texture2D:
	var looks := ArtLookup.variants(data)
	if looks.size() < 2:
		return PlaceholderArt.token_of(data)
	var n: int = _looks_shown.get(data.id, 0)
	_looks_shown[data.id] = n + 1
	return looks[n % looks.size()]


func _on_unit_spawned(u: SimUnit) -> void:
	var v := UnitVisual.new()
	var tex := _look_of(u.data)
	var frames: SpriteFrames = u.data.sprite_frames
	var ring := RING_ENEMY
	var mult := 1.0
	match u.kind:
		SimUnit.Kind.HERO:
			AudioManager.play_sfx("hero_deploy")
			AudioManager.play_sfx(Score.voice(GameState.person_id(u.hero_id), "call"))
			var t := GameState.get_transform(u.hero_id)
			ring = RING_HERO if t == Enums.TransformState.NONE else Enums.transform_color(t)
			mult = 1.15
		SimUnit.Kind.TROOP, SimUnit.Kind.SUMMON:
			ring = RING_TROOP
			mult = 0.8
			if u.data == sim.ws.spirit_melee or u.data == sim.ws.spirit_ranged:
				AudioManager.play_sfx("spirit_rise")
		_:
			var ud: UnitData = u.data
			ring = RING_BOSS if ud.is_boss else RING_ENEMY
			mult = ud.visual_scale
	v.setup(tex, frames, ring, mult, ArtLookup.unit(u.data) != null)
	v.position = map.grid.to_world(u.pos)
	entities.add_child(v)
	unit_visuals[u] = v
	v.modulate.a = 0.0
	v.create_tween().tween_property(v, "modulate:a", 1.0, 0.2)


func _on_unit_removed(u: SimUnit, reason: String) -> void:
	var v: UnitVisual = unit_visuals.get(u)
	unit_visuals.erase(u)
	if is_instance_valid(v):
		v.die(reason)
	if reason == "died" and u.side == Enums.Side.ENEMY:
		AudioManager.play_sfx(Score.death(u.data), 0.1, -4.0)
	elif reason == "died" and u.kind == SimUnit.Kind.HERO:
		AudioManager.play_sfx("hero_fall")
		AudioManager.play_sfx(Score.voice(GameState.person_id(u.hero_id), "hurt"))
	elif reason == "retreated" and u.kind == SimUnit.Kind.HERO:
		AudioManager.play_sfx("hero_retreat")


func _on_attacked(attacker: Object, target: Object, amount: float, is_heal: bool) -> void:
	var av := visual_of(attacker)
	var tv := visual_of(target)
	if av is UnitVisual and tv != null and not is_heal:
		av.lunge(tv.global_position)
	if tv is UnitVisual:
		if is_heal:
			tv.flash(Color(0.6, 1.6, 0.7))
		else:
			tv.flash()
	elif tv is BuildingVisual and not is_heal:
		tv.flash()
	if tv != null and not is_heal:
		AudioManager.play_sfx(Score.hit(attacker), 0.15, -10.0)
	if popups and tv != null and amount >= 1.0:
		var col := Color(0.5, 1.0, 0.55) if is_heal else (Color(1.0, 0.45, 0.4) if target is SimUnit and target.is_player() else Color(1, 1, 1))
		numbers.add(tv.position + Vector2(randf_range(-26, -6), -49), ("+" if is_heal else "") + str(int(round(amount))), col)


func _on_building_added(b: SimBuilding) -> void:
	var bv := BuildingVisual.new()
	bv.setup(b.data, b.is_tower)
	bv.max_level = b.max_level()
	bv.position = map.grid.to_world(Vector2(b.cell))
	entities.add_child(bv)
	building_visuals[b] = bv
	AudioManager.play_sfx("tower_place" if b.is_tower else "barracks_place")
	bv.scale = Vector2(1.0, 0.2)
	bv.create_tween().tween_property(bv, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)


func _on_building_upgraded(b: SimBuilding) -> void:
	var bv: BuildingVisual = building_visuals.get(b)
	if is_instance_valid(bv):
		var art := ArtLookup.building(b.data, b.level)
		bv.set_level(b.level, b.max_level(), art if art != null else b.level_texture())
	AudioManager.play_sfx("building_upgrade")


func _on_hero_upgraded(u: SimUnit) -> void:
	var v: UnitVisual = unit_visuals.get(u)
	if is_instance_valid(v):
		v.set_stage(u.stage)
		v.flash(Color(2.0, 1.7, 0.8))
	AudioManager.play_sfx("building_upgrade")


func _on_dodged(u: SimUnit) -> void:
	if popups and unit_visuals.has(u):
		numbers.add(unit_visuals[u].position + Vector2(-40, -69), tr("UI_DODGED"), Color(0.75, 0.9, 1.0))


func _on_building_removed(b: SimBuilding) -> void:
	var bv: BuildingVisual = building_visuals.get(b)
	building_visuals.erase(b)
	if is_instance_valid(bv):
		bv.die()
	AudioManager.play_sfx("building_destroyed")


func _on_ability_used(source: Object, ab: AbilityData, at: Vector2) -> void:
	var fx := AbilityFx.new()
	fx.radius_px = maxf(0.6, ab.radius) * float(IsoGrid.TILE_SIZE.x) * 0.5
	fx.color = _ability_color(ab.kind)
	if ab.kind == Enums.AbilityKind.FORM and source is SimUnit and ArtLookup.unit(source.data, "_form") != null:
		fx.color = Color(0.5, 0.85, 1.0)   # the picture shows the shape, the light stays cold
	fx.position = map.grid.to_world(at)
	add_child(fx)
	AudioManager.play_sfx(_ability_sfx(ab), 0.05)
	if source is SimUnit and source.kind == SimUnit.Kind.HERO:
		AudioManager.play_sfx(Score.voice(GameState.person_id(source.hero_id), "call"))


func _ability_sfx(ab: AbilityData) -> String:
	match ab.kind:
		Enums.AbilityKind.HEAL: return "heal"
		Enums.AbilityKind.BUFF_ATTACK: return "shield"
		Enums.AbilityKind.STUN: return "debuff"
		Enums.AbilityKind.SUMMON: return "summon"
		Enums.AbilityKind.FORM: return "transform"
		Enums.AbilityKind.DIVE: return "dive"
	return "dot" if ab.burn_power > 0.0 else "attack"


func _ability_color(kind: int) -> Color:
	match kind:
		Enums.AbilityKind.HEAL: return Color(0.5, 1.0, 0.6)
		Enums.AbilityKind.BUFF_ATTACK: return Color(1.0, 0.85, 0.35)
		Enums.AbilityKind.STUN: return Color(0.6, 0.8, 1.0)
		Enums.AbilityKind.SUMMON: return Color(0.8, 0.9, 1.0)
		Enums.AbilityKind.FORM: return Color(1.0, 0.35, 0.15)
		Enums.AbilityKind.DIVE: return Color(0.25, 0.45, 0.95)
	return Color(1.0, 0.5, 0.3)
