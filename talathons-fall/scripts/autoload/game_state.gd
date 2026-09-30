# Autoload: the persistent player state (roster, HP, items, currencies, campaign
# progress) plus transient hand-over fields between scenes. Persisted by SaveManager.
extends Node

signal roster_changed
signal currencies_changed

const GOLD := "gold"
const ENERGY_NOBLE := "energy_noble"
const ENERGY_CORRUPT := "energy_corrupt"

# --- Persistent -------------------------------------------------------------
var faction_id: String = ""
## faction_id -> { "cleared": Array[String] of WaveSet ids, "side": Enums.ActVariant }
var campaigns: Dictionary = {}
var owned_heroes: Array[String] = []
## Last chosen loadout (heroes / buildings).
var team_ids: Array[String] = []
var loadout_buildings: Array[String] = []
## hero_id -> current HP (int). Missing = full HP.
var hero_hp: Dictionary = {}
## hero_id -> Enums.TransformState
var hero_transform: Dictionary = {}
## currency id -> amount ("gold", "<faction material>", "energy_noble", "energy_corrupt")
var currencies: Dictionary = {}
## inst_id -> { "tpl": template id, "rolls": { hp, attack, defense, haste } }
var item_instances: Dictionary = {}
## hero_id -> { slot_key(str) -> inst_id }
var equipped: Dictionary = {}
var next_item_uid: int = 1
## barracks_id -> troop upgrade level
var troop_levels: Dictionary = {}
var seen_dialogs: Array[String] = []
## Unix time of the last idle/regeneration tick.
var last_tick_unix: int = 0
## Full version bought (demo boundary lifted).
var full_unlocked: bool = false

# --- Transient (scene hand-over) ---------------------------------------------
var pending_waveset: WaveSet = null
var pending_dialog: DialogData = null
var last_result: Dictionary = {}
var last_idle_report: Dictionary = {}
var rng := RandomNumberGenerator.new()


func _ready() -> void:
	rng.randomize()


func economy() -> EconomyConfig:
	return ContentDB.economy


func reset() -> void:
	faction_id = ""
	campaigns = {}
	owned_heroes = [] as Array[String]
	team_ids = [] as Array[String]
	loadout_buildings = [] as Array[String]
	hero_hp = {}
	hero_transform = {}
	currencies = {}
	item_instances = {}
	equipped = {}
	next_item_uid = 1
	troop_levels = {}
	seen_dialogs = [] as Array[String]
	last_tick_unix = 0
	full_unlocked = false
	pending_waveset = null
	pending_dialog = null
	last_result = {}
	last_idle_report = {}


func start_new_game(fid := "zireal") -> void:
	reset()
	faction_id = fid
	campaign(fid)
	currencies[GOLD] = economy().start_gold
	var f := ContentDB.get_faction(fid)
	if f != null:
		if f.starter_hero_id != "":
			own(f.starter_hero_id)
			team_ids = [f.starter_hero_id] as Array[String]
		for t in f.towers:
			loadout_buildings.append(t.id)
		for b in f.barracks:
			loadout_buildings.append(b.id)
	last_tick_unix = int(Time.get_unix_time_from_system())
	roster_changed.emit()
	currencies_changed.emit()


func has_seen(dialog_id: String) -> bool:
	return dialog_id in seen_dialogs


func mark_dialog_seen(dialog_id: String) -> void:
	if dialog_id != "" and dialog_id not in seen_dialogs:
		seen_dialogs.append(dialog_id)


# ---------------------------------------------------------------------------
# Currencies
# ---------------------------------------------------------------------------
func get_currency(id: String) -> int:
	return int(currencies.get(id, 0))


func add_currency(id: String, amount: int) -> void:
	if id == "" or amount == 0:
		return
	currencies[id] = maxi(0, get_currency(id) + amount)
	currencies_changed.emit()


func can_afford(costs: Dictionary) -> bool:
	for id in costs:
		if get_currency(id) < int(costs[id]):
			return false
	return true


func spend(costs: Dictionary) -> bool:
	if not can_afford(costs):
		return false
	for id in costs:
		currencies[id] = get_currency(id) - int(costs[id])
	currencies_changed.emit()
	return true


func material_id(fid := "") -> String:
	var f := ContentDB.get_faction(fid if fid != "" else faction_id)
	return f.material_id if f != null else ""


# ---------------------------------------------------------------------------
# Heroes: roster, HP, stats
# ---------------------------------------------------------------------------
func own(id: String) -> bool:
	if ContentDB.get_hero(id) == null or id in owned_heroes:
		return false
	owned_heroes.append(id)
	roster_changed.emit()
	return true


func is_owned(id: String) -> bool:
	return id in owned_heroes


func get_owned(fid := "") -> Array[HeroData]:
	var out: Array[HeroData] = []
	for id in owned_heroes:
		var h := ContentDB.get_hero(id)
		if h != null and (fid == "" or h.faction_id == fid):
			out.append(h)
	return out


func set_team(ids: Array[String], limit: int) -> void:
	var out: Array[String] = []
	for id in ids:
		if id in owned_heroes and id not in out and out.size() < limit:
			out.append(id)
	team_ids = out


func hero_level(id: String) -> int:
	var h := ContentDB.get_hero(id)
	return story_level(h.faction_id) if h != null else 1


func get_transform(id: String) -> int:
	return int(hero_transform.get(id, Enums.TransformState.NONE))


func hero_stats(id: String) -> Dictionary:
	var h := ContentDB.get_hero(id)
	if h == null:
		return {}
	return Progression.hero_stats(h, hero_level(id), get_transform(id), equipment_bonus(id))


func hero_max_hp(id: String) -> int:
	return int(hero_stats(id).get("max_hp", 0))


func hero_current_hp(id: String) -> int:
	var mx := hero_max_hp(id)
	return clampi(int(hero_hp.get(id, mx)), 0, mx)


func set_hero_hp(id: String, hp: int) -> void:
	var mx := hero_max_hp(id)
	if hp >= mx:
		hero_hp.erase(id)
	else:
		hero_hp[id] = maxi(0, hp)
	roster_changed.emit()


func is_fallen(id: String) -> bool:
	return hero_current_hp(id) <= 0


func missing_hp(id: String) -> int:
	return hero_max_hp(id) - hero_current_hp(id)


func heal_cost(id: String) -> int:
	var h := ContentDB.get_hero(id)
	if h == null:
		return 0
	return int(ceil(float(missing_hp(id)) * economy().heal_gold_per_hp * economy().heal_mult(h.tier)))


func heal(id: String) -> bool:
	var cost := heal_cost(id)
	if missing_hp(id) <= 0 or not spend({ GOLD: cost }):
		return false
	set_hero_hp(id, hero_max_hp(id))
	return true


# Heals every owned hero by `ratio` of max HP (free base regeneration).
func regen_all(ratio: float) -> int:
	var healed := 0
	if ratio <= 0.0:
		return 0
	for id in owned_heroes:
		var miss := missing_hp(id)
		if miss <= 0:
			continue
		var amount := mini(miss, int(ceil(hero_max_hp(id) * ratio)))
		set_hero_hp(id, hero_current_hp(id) + amount)
		healed += amount
	return healed


# ---------------------------------------------------------------------------
# Recruiting (champions only; legends via story, myths as faction finale)
# ---------------------------------------------------------------------------
func recruit_costs(id: String) -> Dictionary:
	var h := ContentDB.get_hero(id)
	if h == null:
		return {}
	var c := { GOLD: h.recruit_gold }
	if h.recruit_material > 0:
		c[material_id(h.faction_id)] = h.recruit_material
	return c


func can_recruit(id: String) -> bool:
	var h := ContentDB.get_hero(id)
	return h != null and h.recruitable and not is_owned(id) and can_afford(recruit_costs(id))


func recruit(id: String) -> bool:
	if not can_recruit(id) or not spend(recruit_costs(id)):
		return false
	return own(id)


# ---------------------------------------------------------------------------
# Campaign progress
# ---------------------------------------------------------------------------
func campaign(fid := "") -> Dictionary:
	var key := fid if fid != "" else faction_id
	if not campaigns.has(key):
		campaigns[key] = { "cleared": [], "side": Enums.ActVariant.NONE }
	return campaigns[key]


func is_cleared(ws_id: String) -> bool:
	for c in campaigns.values():
		if ws_id in c["cleared"]:
			return true
	return false


func cleared_count(fid := "") -> int:
	if fid == "":
		var n := 0
		for c in campaigns.values():
			n += c["cleared"].size()
		return n
	return campaign(fid)["cleared"].size()


func story_level(fid: String) -> int:
	var n := 0
	for ws_id in campaign(fid)["cleared"]:
		var ws := ContentDB.get_waveset(ws_id)
		if ws != null and ws.raises_hero_level:
			n += 1
	return Progression.story_level(n)


func chosen_side(fid := "") -> int:
	return int(campaign(fid)["side"])


func choose_side(variant: int, fid := "") -> void:
	if chosen_side(fid) == Enums.ActVariant.NONE:
		campaign(fid)["side"] = variant


func _act_of(ws: WaveSet) -> ActData:
	var f := ContentDB.get_faction(ws.faction_id)
	if f == null:
		return null
	for a in f.acts:
		if ws in a.maps:
			return a
	return null


func _act_complete(a: ActData) -> bool:
	if a == null or a.maps.is_empty():
		return false
	return is_cleared(a.maps[a.maps.size() - 1].id)


# After the act-2 finale the player must pick the act-3 side once.
func needs_side_choice(fid := "") -> bool:
	var f := ContentDB.get_faction(fid if fid != "" else faction_id)
	if f == null or chosen_side(f.id) != Enums.ActVariant.NONE:
		return false
	return _act_complete(f.act(2))


# "" when playable, otherwise a UI text key explaining the lock.
func map_lock_reason(ws: WaveSet) -> String:
	var a := _act_of(ws)
	if a == null:
		return ""
	if not a.demo_playable and not full_unlocked:
		return "UI_LOCK_DEMO"
	if a.act_number == 3 and a.variant != chosen_side(ws.faction_id):
		return "UI_LOCK_SIDE"
	var idx := a.maps.find(ws)
	if idx > 0:
		return "" if is_cleared(a.maps[idx - 1].id) else "UI_LOCK_PREVIOUS"
	if a.act_number > 1:
		var f := ContentDB.get_faction(ws.faction_id)
		return "" if _act_complete(f.act(a.act_number - 1)) else "UI_LOCK_PREVIOUS"
	return ""


func is_map_unlocked(ws: WaveSet) -> bool:
	return map_lock_reason(ws) == ""


# ---------------------------------------------------------------------------
# Equipment (instances with rolled values)
# ---------------------------------------------------------------------------
func grant_item(template_id: String, rolls := {}) -> String:
	var tpl := ContentDB.get_item(template_id)
	if tpl == null:
		return ""
	var inst_id := "itm_%d" % next_item_uid
	next_item_uid += 1
	item_instances[inst_id] = { "tpl": template_id, "rolls": rolls if not rolls.is_empty() else tpl.roll(rng) }
	return inst_id


func item_template(inst_id: String) -> EquipmentData:
	var inst = item_instances.get(inst_id)
	return ContentDB.get_item(inst["tpl"]) if inst != null else null


func item_rolls(inst_id: String) -> Dictionary:
	var inst = item_instances.get(inst_id)
	return inst.get("rolls", {}) if inst != null else {}


func _slot_key(slot: int) -> String:
	return str(slot)


func equipped_item(hero_id: String, slot: int) -> String:
	var slots = equipped.get(hero_id)
	return slots.get(_slot_key(slot), "") if slots != null else ""


func equip(hero_id: String, slot: int, inst_id: String) -> bool:
	var tpl := item_template(inst_id)
	if tpl == null or tpl.slot != slot or not is_owned(hero_id):
		return false
	# An item can only sit on one hero at a time.
	for other in equipped:
		var slots: Dictionary = equipped[other]
		for k in slots.keys():
			if slots[k] == inst_id:
				slots.erase(k)
	var hp_before := hero_current_hp(hero_id)
	var max_before := hero_max_hp(hero_id)
	if not equipped.has(hero_id):
		equipped[hero_id] = {}
	equipped[hero_id][_slot_key(slot)] = inst_id
	_keep_damage(hero_id, hp_before, max_before)
	roster_changed.emit()
	return true


func unequip(hero_id: String, slot: int) -> void:
	var slots = equipped.get(hero_id)
	if slots == null:
		return
	var hp_before := hero_current_hp(hero_id)
	var max_before := hero_max_hp(hero_id)
	slots.erase(_slot_key(slot))
	_keep_damage(hero_id, hp_before, max_before)
	roster_changed.emit()


# Equipment changes max HP; keep the absolute damage taken (not the ratio).
func _keep_damage(hero_id: String, hp_before: int, max_before: int) -> void:
	var dmg := max_before - hp_before
	if dmg <= 0:
		hero_hp.erase(hero_id)
		return
	hero_hp[hero_id] = maxi(0, hero_max_hp(hero_id) - dmg)
	if hp_before <= 0:
		hero_hp[hero_id] = 0


func is_equipped(inst_id: String) -> bool:
	for hid in equipped:
		for k in equipped[hid]:
			if equipped[hid][k] == inst_id:
				return true
	return false


func inventory_for_slot(slot: int) -> Array[String]:
	var out: Array[String] = []
	for inst_id in item_instances:
		if is_equipped(inst_id):
			continue
		var tpl := item_template(inst_id)
		if tpl != null and tpl.slot == slot:
			out.append(inst_id)
	return out


func equipment_bonus(hero_id: String) -> Dictionary:
	var b := { "hp": 0, "attack": 0, "defense": 0, "haste": 0 }
	var slots = equipped.get(hero_id)
	if slots == null:
		return b
	for k in slots:
		var r := item_rolls(slots[k])
		for s in b:
			b[s] += int(r.get(s, 0))
	return b


# ---------------------------------------------------------------------------
# Veredelung / Verderbnis
# ---------------------------------------------------------------------------
func energy_id(t: int) -> String:
	return ENERGY_NOBLE if t == Enums.TransformState.NOBLE else ENERGY_CORRUPT


func can_transform(hero_id: String, t: int) -> bool:
	if t == Enums.TransformState.NONE or not is_owned(hero_id):
		return false
	return get_transform(hero_id) == Enums.TransformState.NONE \
		and get_currency(energy_id(t)) >= economy().transform_cost


func transform(hero_id: String, t: int) -> bool:
	if not can_transform(hero_id, t):
		return false
	var hp_before := hero_current_hp(hero_id)
	var max_before := hero_max_hp(hero_id)
	spend({ energy_id(t): economy().transform_cost })
	hero_transform[hero_id] = t
	_keep_damage(hero_id, hp_before, max_before)
	roster_changed.emit()
	return true


# Abilities usable in a match: base + the transform ability (if any).
func hero_abilities(hero_id: String) -> Array[AbilityData]:
	var out: Array[AbilityData] = []
	var h := ContentDB.get_hero(hero_id)
	if h == null:
		return out
	if h.ability != null:
		out.append(h.ability)
	match get_transform(hero_id):
		Enums.TransformState.NOBLE:
			if h.ability_noble != null:
				out.append(h.ability_noble)
		Enums.TransformState.CORRUPT:
			if h.ability_corrupt != null:
				out.append(h.ability_corrupt)
	return out


# ---------------------------------------------------------------------------
# Troop upgrades (per barracks / troop type)
# ---------------------------------------------------------------------------
func troop_level(barracks_id: String) -> int:
	return int(troop_levels.get(barracks_id, 0))


func troop_upgrade_costs(barracks_id: String) -> Dictionary:
	var b: BarracksData = ContentDB.barracks.get(barracks_id)
	if b == null:
		return {}
	var next := troop_level(barracks_id) + 1
	var c := { GOLD: economy().troop_upgrade_gold_base * next }
	var mat := material_id(b.faction_id)
	if mat != "":
		c[mat] = economy().troop_upgrade_material * next
	return c


func can_upgrade_troop(barracks_id: String) -> bool:
	return troop_level(barracks_id) < economy().troop_max_level \
		and ContentDB.barracks.has(barracks_id) and can_afford(troop_upgrade_costs(barracks_id))


func upgrade_troop(barracks_id: String) -> bool:
	if not can_upgrade_troop(barracks_id) or not spend(troop_upgrade_costs(barracks_id)):
		return false
	troop_levels[barracks_id] = troop_level(barracks_id) + 1
	return true


func troop_mult(barracks_id: String) -> float:
	return 1.0 + economy().troop_bonus_per_level * float(troop_level(barracks_id))


# ---------------------------------------------------------------------------
# Idle / offline ticking (gold + free regeneration, soft-capped)
# ---------------------------------------------------------------------------
func apply_elapsed(now_unix: int) -> Dictionary:
	var secs := Idle.effective_seconds(last_tick_unix, now_unix, economy().idle_cap_hours)
	last_tick_unix = now_unix
	var report := { "seconds": secs, "gold": 0, "healed": 0 }
	if secs <= 0.0:
		return report
	report["gold"] = Idle.gold_for(secs, cleared_count(), economy())
	add_currency(GOLD, report["gold"])
	report["healed"] = regen_all(Idle.heal_ratio_for(secs, economy()))
	return report


# ---------------------------------------------------------------------------
# Match result
# ---------------------------------------------------------------------------
# result: { "victory": bool, "hero_hp": { id: hp } }. Returns the reward summary.
func apply_match_result(ws: WaveSet, result: Dictionary) -> Dictionary:
	var rewards := { "victory": bool(result.get("victory", false)), "gold": 0, "material": 0,
		"energy": 0, "energy_id": "", "items": [], "first_clear": false, "new_hero": "", "level_up": false }
	var hp: Dictionary = result.get("hero_hp", {})
	for id in hp:
		var h := ContentDB.get_hero(id)
		if h == null:
			continue
		var value := int(hp[id])
		# Safety valve: the starter never comes back below its minimum.
		var floor_hp := int(ceil(hero_max_hp(id) * h.min_return_hp_ratio))
		set_hero_hp(id, maxi(value, floor_hp))
	if not rewards["victory"]:
		return rewards

	var first := not is_cleared(ws.id)
	rewards["first_clear"] = first
	var level_before := story_level(ws.faction_id)
	var gold := ws.reward_gold if first else int(ws.reward_gold * economy().repeat_gold_ratio)
	rewards["gold"] = gold
	add_currency(GOLD, gold)
	rewards["material"] = ws.reward_material
	add_currency(material_id(ws.faction_id), ws.reward_material)
	if first:
		campaign(ws.faction_id)["cleared"].append(ws.id)
		var a := _act_of(ws)
		if ws.reward_energy > 0 and a != null and a.variant != Enums.ActVariant.NONE:
			var eid := ENERGY_NOBLE if a.variant == Enums.ActVariant.NOBLE else ENERGY_CORRUPT
			add_currency(eid, ws.reward_energy)
			rewards["energy"] = ws.reward_energy
			rewards["energy_id"] = eid
		if ws.reward_hero_id != "" and own(ws.reward_hero_id):
			rewards["new_hero"] = ws.reward_hero_id
		rewards["level_up"] = story_level(ws.faction_id) > level_before
	if ws.loot_table != null:
		for tpl in ws.loot_table.roll(rng):
			rewards["items"].append(grant_item(tpl.id))
	return rewards
