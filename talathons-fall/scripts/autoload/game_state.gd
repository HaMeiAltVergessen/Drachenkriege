# Autoload: the persistent player state (roster, HP, items, currencies, campaign
# progress) plus transient hand-over fields between scenes. Persisted by SaveManager.
extends Node

signal roster_changed
signal currencies_changed

const GOLD := "gold"
const ENERGY_NOBLE := "energy_noble"
const ENERGY_CORRUPT := "energy_corrupt"
const POTION := "potion_heal"
const CRYSTAL := "void_crystal"
## Per-campaign economy: these fields belong to the active faction; the other
## factions keep theirs in "wallets" until the player switches campaign.
const WALLET_FIELDS := ["owned_heroes", "team_ids", "loadout_buildings", "hero_hp", "hero_transform",
	"currencies", "item_instances", "equipped", "troop_levels"]

## After the epilogue all campaigns share one economy; only these stay per campaign (see "teams").
const TEAM_FIELDS := ["team_ids", "loadout_buildings"]
## Context of the endless map in "teams".
const RIFT := "rift"

# --- Persistent -------------------------------------------------------------
var faction_id: String = ""
## faction_id -> { "cleared": Array[String] of WaveSet ids, "side": Enums.ActVariant, "stars": { ws_id: 1..3 } }
var campaigns: Dictionary = {}
## Enums.Difficulty. HARD is chosen with a new game and can never be changed.
var difficulty: int = Enums.Difficulty.NORMAL
## Campaigns the player may start / switch to.
var unlocked_factions: Array[String] = []
## faction_id -> stashed WALLET_FIELDS of every inactive campaign.
var wallets: Dictionary = {}
## True once the epilogue has merged the campaign economies (opens the endgame).
var shared_economy := false
## Shared economy: faction_id or RIFT -> its TEAM_FIELDS (the active campaign's are the fields below).
var teams: Dictionary = {}
## The endless map: deepest cleared wave, the last run and how often.
var rift := { "best": 0, "last": 0, "runs": 0 }
## Person (see person_id) -> steps the ritual has raised them.
var ascension: Dictionary = {}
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
## Enemy types defeated at least once (shared by all campaigns: knowledge, not economy).
## Only these show their info when tapped and in the bestiary.
var known_enemies: Array[String] = []
## Unix time of the last idle/regeneration tick.
var last_tick_unix: int = 0

# --- Transient (scene hand-over) ---------------------------------------------
var pending_waveset: WaveSet = null
var pending_dialog: DialogData = null
## Potions the loadout takes into the next match (<= economy().potion_loadout_max).
var match_potions: int = 0
## Cutscenes queued for the cutscene scene and where to go afterwards.
var pending_cutscenes: Array[CutsceneData] = []
var after_cutscene: String = "base"
var last_result: Dictionary = {}
## What the running rift match has already paid out (see bank_rift).
var rift_run: Dictionary = {}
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
	known_enemies = [] as Array[String]
	last_tick_unix = 0
	difficulty = Enums.Difficulty.NORMAL
	unlocked_factions = [] as Array[String]
	wallets = {}
	shared_economy = false
	teams = {}
	rift = { "best": 0, "last": 0, "runs": 0 }
	ascension = {}
	rift_run = {}
	pending_waveset = null
	pending_dialog = null
	last_result = {}
	last_idle_report = {}


func start_new_game(fid := "zireal", diff := Enums.Difficulty.NORMAL) -> void:
	reset()
	difficulty = diff
	faction_id = fid
	unlocked_factions = [fid] as Array[String]
	_init_wallet(fid)
	last_tick_unix = int(Time.get_unix_time_from_system())
	roster_changed.emit()
	currencies_changed.emit()


# Fresh economy of a campaign: start gold, starter hero, all faction buildings.
func _init_wallet(fid: String) -> void:
	_clear_wallet()
	campaign(fid)
	currencies[GOLD] = economy().start_gold
	var f := ContentDB.get_faction(fid)
	if f == null:
		return
	if f.starter_hero_id != "":
		own(f.starter_hero_id)
		team_ids = [f.starter_hero_id] as Array[String]
	for t in f.towers:
		loadout_buildings.append(t.id)
	for b in f.barracks:
		loadout_buildings.append(b.id)


func _clear_wallet() -> void:
	owned_heroes = [] as Array[String]
	team_ids = [] as Array[String]
	loadout_buildings = [] as Array[String]
	hero_hp = {}
	hero_transform = {}
	currencies = {}
	item_instances = {}
	equipped = {}
	troop_levels = {}


func stash_wallet() -> Dictionary:
	var w := {}
	for k in WALLET_FIELDS:
		w[k] = get(k).duplicate(true)
	return w


func load_wallet(w: Dictionary) -> void:
	_clear_wallet()
	for k in WALLET_FIELDS:
		if not w.has(k):
			continue
		var cur = get(k)
		if cur is Array:
			cur.assign(w[k])
		else:
			set(k, w[k].duplicate(true))


# ---------------------------------------------------------------------------
# Difficulty + campaign switching
# ---------------------------------------------------------------------------
## Easy/Normal can be swapped any time; Hard is locked in for good.
func can_change_difficulty() -> bool:
	return difficulty != Enums.Difficulty.HARD


func set_difficulty(d: int) -> bool:
	if not can_change_difficulty() or d == Enums.Difficulty.HARD:
		return false
	difficulty = d
	return true


func is_faction_unlocked(fid: String) -> bool:
	return fid in unlocked_factions


func unlock_faction(fid: String) -> bool:
	var f := ContentDB.get_faction(fid)
	if f == null or not f.playable or is_faction_unlocked(fid):
		return false
	unlocked_factions.append(fid)
	return true


## Activates another campaign with its own economy (created fresh on first visit).
func switch_faction(fid: String) -> bool:
	if not is_faction_unlocked(fid):
		return false
	if fid == faction_id:
		return true
	if shared_economy:
		teams[faction_id] = _team_fields(self)
		faction_id = fid
		_load_team(teams.get(fid, {}))
		teams.erase(fid)
		roster_changed.emit()
		return true
	if faction_id != "":
		wallets[faction_id] = stash_wallet()
	faction_id = fid
	if wallets.has(fid):
		load_wallet(wallets[fid])
		wallets.erase(fid)
	else:
		_init_wallet(fid)
	roster_changed.emit()
	currencies_changed.emit()
	return true


# ---------------------------------------------------------------------------
# Shared economy (after the epilogue)
# ---------------------------------------------------------------------------
func _team_fields(from) -> Dictionary:
	var out := {}
	for k in TEAM_FIELDS:
		out[k] = from[k].duplicate() if from is Dictionary else from.get(k).duplicate()
	return out


func _load_team(t: Dictionary) -> void:
	for k in TEAM_FIELDS:
		get(k).assign(t.get(k, []))


## Merges every campaign economy into one, for good: amounts add up, the rest is united.
## Hero, material, barracks and item instance ids are unique across campaigns.
func merge_wallets() -> bool:
	if shared_economy or faction_id == "":
		return false
	var all := wallets.duplicate()
	all[faction_id] = stash_wallet()
	for fid in all:
		teams[fid] = _team_fields(all[fid])
	_clear_wallet()
	for w in all.values():
		for id in w["owned_heroes"]:
			if id not in owned_heroes:
				owned_heroes.append(id)
		for c in w["currencies"]:
			currencies[c] = get_currency(c) + int(w["currencies"][c])
		for k in ["hero_hp", "hero_transform", "item_instances", "equipped", "troop_levels"]:
			get(k).merge(w[k])
	_load_team(teams[faction_id])
	teams.erase(faction_id)
	wallets = {}
	shared_economy = true
	roster_changed.emit()
	currencies_changed.emit()
	return true


## The loadout belongs to a campaign or to the rift, which mixes all of them.
func loadout_of(ws: WaveSet) -> Dictionary:
	return teams.get(RIFT, { "team_ids": [] as Array[String], "loadout_buildings": [] as Array[String] }) if ws.endless else _team_fields(self)


func set_loadout(ws: WaveSet, team: Array[String], buildings: Array[String]) -> void:
	if ws.endless:
		teams[RIFT] = { "team_ids": team.duplicate(), "loadout_buildings": buildings.duplicate() }
	else:
		set_team(team, ws.hero_limit())
		loadout_buildings = buildings.duplicate()


## The epilogue is over: merge (once). Asked by the base and after loading.
func check_endgame() -> bool:
	return has_seen(SceneRouter.EPILOGUE_ID) and all_campaigns_done() and merge_wallets()


func is_endgame_open() -> bool:
	return shared_economy


func has_seen(dialog_id: String) -> bool:
	return dialog_id in seen_dialogs


func is_enemy_known(unit_id: String) -> bool:
	return unit_id in known_enemies


## Adds defeated enemy types; returns the ids that were new.
func learn_enemies(ids: Array) -> Array[String]:
	var fresh: Array[String] = []
	for id in ids:
		var s := str(id)
		if s != "" and s not in known_enemies:
			known_enemies.append(s)
			fresh.append(s)
	return fresh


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
	return Progression.hero_stats(h, hero_level(id), get_transform(id), equipment_bonus(id), ascension_of(id))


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


func potion_count() -> int:
	return get_currency(POTION)


func buy_potion() -> bool:
	if not spend({ GOLD: economy().potion_price_gold }):
		return false
	add_currency(POTION, 1)
	return true


# In the base a potion also lifts a fallen hero back up.
func use_potion_on(id: String) -> bool:
	if potion_count() <= 0 or not is_owned(id) or missing_hp(id) <= 0:
		return false
	add_currency(POTION, -1)
	set_hero_hp(id, hero_current_hp(id) + int(ceil(hero_max_hp(id) * economy().potion_heal_ratio)))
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
		campaigns[key] = { "cleared": [], "side": Enums.ActVariant.NONE, "stars": {} }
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
	if chosen_side(fid) != Enums.ActVariant.NONE:
		return
	campaign(fid)["side"] = variant
	var f := ContentDB.get_faction(fid if fid != "" else faction_id)
	var act := f.act(3, variant) if f != null else null
	if act != null and not act.maps.is_empty():
		_release_items(act.maps[0].absent_heroes)
	if f != null and f.unlocks_faction_id != "":
		unlock_faction(f.unlocks_faction_id)


## Act 3 variants the player may enter: the chosen side, and the other one as a
## "what if" once the chosen side is finished.
func is_side_open(variant: int, fid := "") -> bool:
	var side := chosen_side(fid)
	if side == Enums.ActVariant.NONE:
		return false
	if variant == side:
		return true
	var f := ContentDB.get_faction(fid if fid != "" else faction_id)
	return f != null and _act_complete(f.act(3, side))


## The first open map that is not cleared yet (null = everything done or locked).
func next_story_map(fid := "") -> WaveSet:
	var f := ContentDB.get_faction(fid if fid != "" else faction_id)
	if f == null:
		return null
	for ws in f.all_maps():
		if not is_cleared(ws.id) and is_map_unlocked(ws):
			return ws
	return null


## Heroes that left the player on the current act-3 path (nobody once it is finished).
func is_away(hero_id: String) -> bool:
	var h := ContentDB.get_hero(hero_id)
	if h == null:
		return false
	var f := ContentDB.get_faction(h.faction_id)
	var a := f.act(3, chosen_side(h.faction_id)) if f != null else null
	if a == null or a.variant != chosen_side(h.faction_id):
		return false
	for ws in a.maps:
		if not is_cleared(ws.id):
			return hero_id in ws.absent_heroes
	return false


# Equipment of heroes that leave goes back to the inventory.
func _release_items(hero_ids: Array[String]) -> void:
	for id in hero_ids:
		for slot in Enums.equip_slots():
			if equipped_item(id, slot) != "":
				unequip(id, slot)


func map_stars(ws_id: String, fid := "") -> int:
	return int(campaign(fid).get("stars", {}).get(ws_id, 0))


func faction_stars(fid := "") -> int:
	var n := 0
	for v in campaign(fid).get("stars", {}).values():
		n += int(v)
	return n


func act_of(ws: WaveSet) -> ActData:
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


## Every playable campaign is finished on its chosen side: time for the epilogue.
func all_campaigns_done() -> bool:
	for f in ContentDB.playable_factions():
		var side := chosen_side(f.id)
		if side == Enums.ActVariant.NONE or not _act_complete(f.act(3, side)):
			return false
	return true


## Panels may depend on the side chosen in a campaign (the scars in the epilogue).
func panel_applies(p: CutscenePanel) -> bool:
	return p.if_faction == "" or chosen_side(p.if_faction) == p.if_side


# After the act-2 finale the player must pick the act-3 side once.
func needs_side_choice(fid := "") -> bool:
	var f := ContentDB.get_faction(fid if fid != "" else faction_id)
	if f == null or chosen_side(f.id) != Enums.ActVariant.NONE:
		return false
	return _act_complete(f.act(2))


# "" when playable, otherwise a UI text key explaining the lock.
func map_lock_reason(ws: WaveSet) -> String:
	var a := act_of(ws)
	if a == null:
		return ""
	if not a.demo_playable and not Unlock.is_full():
		return "UI_LOCK_DEMO"
	if a.act_number == 3 and not is_side_open(a.variant, ws.faction_id):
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
	var steps := ascension_of(hero_id)
	if steps > 0:
		for i in out.size():
			out[i] = Progression.ascended_ability(out[i], steps)
		if hero_tier(hero_id) == Enums.HeroTier.MYTH and h.ability_myth != null:
			out.append(h.ability_myth)
	return out


# ---------------------------------------------------------------------------
# The ritual (Galdur's citadel): Champion -> Legend -> Myth
# ---------------------------------------------------------------------------
## Etrusial and Liliana exist in two campaigns: the same person, one ascension.
func person_id(hero_id: String) -> String:
	var h := ContentDB.get_hero(hero_id)
	return ArtLookup.id_of_key(h.name_key) if h != null else hero_id


func ascension_of(hero_id: String) -> int:
	return int(ascension.get(person_id(hero_id), 0))


## The tier the player sees. Healing prices stay with the original tier.
func hero_tier(hero_id: String) -> int:
	var h := ContentDB.get_hero(hero_id)
	return mini(Enums.HeroTier.MYTH, h.tier + ascension_of(hero_id)) if h != null else Enums.HeroTier.CHAMPION


func ascend_costs(hero_id: String) -> Dictionary:
	var h := ContentDB.get_hero(hero_id)
	var t := hero_tier(hero_id)
	if h == null or t >= Enums.HeroTier.MYTH:
		return {}
	var e := economy()
	return { CRYSTAL: e.ascend_crystals[t], GOLD: e.ascend_gold[t], material_id(h.faction_id): e.ascend_material[t] }


func can_ascend(hero_id: String) -> bool:
	var costs := ascend_costs(hero_id)
	return shared_economy and is_owned(hero_id) and not costs.is_empty() and can_afford(costs)


func ascend(hero_id: String) -> bool:
	if not can_ascend(hero_id):
		return false
	var pid := person_id(hero_id)
	var same := owned_heroes.filter(func(id): return person_id(id) == pid)
	var before := {}
	for id in same:
		before[id] = [hero_current_hp(id), hero_max_hp(id)]
	spend(ascend_costs(hero_id))
	ascension[pid] = int(ascension.get(pid, 0)) + 1
	for id in same:
		_keep_damage(id, before[id][0], before[id][1])
	roster_changed.emit()
	return true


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
	report["gold"] = Idle.gold_for(secs, cleared_count("" if shared_economy else faction_id), economy())
	add_currency(GOLD, report["gold"])
	report["healed"] = regen_all(Idle.heal_ratio_for(secs, economy()))
	return report


# ---------------------------------------------------------------------------
# Match result
# ---------------------------------------------------------------------------
# result: { "victory": bool, "hero_hp": { id: hp }, "lives": int, "potions_used": int }.
# Returns the reward summary.
func apply_match_result(ws: WaveSet, result: Dictionary) -> Dictionary:
	var rewards := { "victory": bool(result.get("victory", false)), "gold": 0, "material": 0,
		"energy": 0, "energy_id": "", "items": [], "first_clear": false, "new_hero": "", "level_up": false,
		"stars": 0, "best_stars": 0, "new_enemies": [] }
	# Knowledge sticks even after a defeat.
	rewards["new_enemies"] = learn_enemies(result.get("killed_types", []))
	add_currency(POTION, -int(result.get("potions_used", 0)))
	var hp: Dictionary = result.get("hero_hp", {})
	for id in hp:
		var h := ContentDB.get_hero(id)
		if h == null or not is_owned(id):
			continue   # guest heroes keep nothing
		var value := int(hp[id])
		# Safety valve: the starter never comes back below its minimum.
		var floor_hp := int(ceil(hero_max_hp(id) * h.min_return_hp_ratio))
		set_hero_hp(id, maxi(value, floor_hp))
	if not rewards["victory"]:
		return rewards

	var first := not is_cleared(ws.id)
	rewards["first_clear"] = first
	var stars := Progression.stars_for(int(result.get("lives", ws.lives)), ws.lives)
	var stars_dict: Dictionary = campaign(ws.faction_id)["stars"]
	stars_dict[ws.id] = maxi(int(stars_dict.get(ws.id, 0)), stars)
	rewards["stars"] = stars
	rewards["best_stars"] = stars_dict[ws.id]
	var level_before := story_level(ws.faction_id)
	var mult := economy().reward_mult_for(difficulty)
	var gold := int(ws.reward_gold * mult * (1.0 if first else economy().repeat_gold_ratio))
	rewards["gold"] = gold
	add_currency(GOLD, gold)
	var mat := int(round(ws.reward_material * (1.0 if first else economy().repeat_material_ratio)))
	rewards["material"] = mat
	add_currency(material_id(ws.faction_id), mat)
	if first:
		campaign(ws.faction_id)["cleared"].append(ws.id)
		var a := act_of(ws)
		if ws.reward_energy > 0 and a != null and a.variant != Enums.ActVariant.NONE:
			var eid := ENERGY_NOBLE if a.variant == Enums.ActVariant.NOBLE else ENERGY_CORRUPT
			add_currency(eid, ws.reward_energy)
			rewards["energy"] = ws.reward_energy
			rewards["energy_id"] = eid
		if ws.reward_hero_id != "" and own(ws.reward_hero_id):
			rewards["new_hero"] = ws.reward_hero_id
			if ws.reward_hero_transform != Enums.TransformState.NONE:
				hero_transform[ws.reward_hero_id] = ws.reward_hero_transform
		rewards["level_up"] = story_level(ws.faction_id) > level_before
		if a != null and a.maps.find(ws) + 1 < a.maps.size():
			var leaving: Array[String] = []
			for id in a.maps[a.maps.find(ws) + 1].absent_heroes:
				if id not in ws.absent_heroes:
					leaving.append(id)
			_release_items(leaving)
	if ws.loot_table != null:
		for tpl in ws.loot_table.roll(rng):
			rewards["items"].append(grant_item(tpl.id))
	return rewards


# ---------------------------------------------------------------------------
# The rift (endless map)
# ---------------------------------------------------------------------------
func start_rift() -> void:
	rift_run = { "waves": 0, "crystals": 0, "gold": 0, "items": [] as Array[String], "best_before": int(rift["best"]) }
	rift["runs"] = int(rift["runs"]) + 1
	rift["last"] = 0


## Pays every newly cleared wave at once, so an interrupted run loses next to nothing.
func bank_rift(waves: int) -> bool:
	if rift_run.is_empty() or waves <= int(rift_run["waves"]):
		return false
	for n in range(int(rift_run["waves"]) + 1, waves + 1):
		var c := economy().rift_crystals(n)
		add_currency(CRYSTAL, c)
		rift_run["crystals"] += c
		if EndlessGen.is_boss_wave(n - 1):
			var gold := economy().rift_boss_gold + economy().rift_boss_gold_per_wave * n
			add_currency(GOLD, gold)
			rift_run["gold"] += gold
			var lt := _rift_loot(n)
			if lt != null:
				for tpl in lt.roll(rng):
					rift_run["items"].append(grant_item(tpl.id))
	rift_run["waves"] = waves
	rift["last"] = waves
	rift["best"] = maxi(int(rift["best"]), waves)
	return true


# Loot of a random campaign; the act grows with the depth.
func _rift_loot(n: int) -> LootTable:
	var act := clampi(n / EndlessGen.BOSS_EVERY, 1, 3)
	return ContentDB.loot_tables.get("loot_%sact%d_boss" % [["", "gol_", "aza_"][rng.randi_range(0, 2)], act])


## End of a run. HP are not touched: nobody keeps wounds from the rift.
func finish_rift(result: Dictionary) -> Dictionary:
	bank_rift(int(result.get("waves_cleared", 0)))
	add_currency(POTION, -int(result.get("potions_used", 0)))
	var out := rift_run
	out["victory"] = false
	out["new_enemies"] = learn_enemies(result.get("killed_types", []))
	out["record"] = int(out["waves"]) > int(out["best_before"])
	rift_run = {}
	return out


# ---------------------------------------------------------------------------
# Developer tools (debug builds only, see the settings screen)
# ---------------------------------------------------------------------------
## Wins the next open story map with full rewards. Returns its id, "" = nothing left.
func dev_clear_next_map() -> String:
	if needs_side_choice():
		return ""
	var ws := next_story_map()
	if ws == null:
		return ""
	apply_match_result(ws, { "victory": true, "lives": ws.lives })
	return ws.id


## Finishes every campaign on its chosen side (default: Darkness), marks the epilogue as seen
## and opens the endgame with all heroes and a purse to try things out.
func dev_open_endgame() -> bool:
	if shared_economy or faction_id == "":
		return false
	var home := faction_id
	for f in ContentDB.playable_factions():
		unlock_faction(f.id)
		switch_faction(f.id)
		for n in [1, 2]:
			_dev_clear_act(f.act(n))
		choose_side(Enums.ActVariant.NOBLE, f.id)   # keeps a side chosen before
		_dev_clear_act(f.act(3, chosen_side(f.id)))
		for h in ContentDB.heroes_of(f.id):
			own(h.id)
	switch_faction(home)
	mark_dialog_seen(SceneRouter.EPILOGUE_ID)
	add_currency(GOLD, 10000)
	add_currency(CRYSTAL, 1000)
	return check_endgame()


func _dev_clear_act(a: ActData) -> void:
	for ws in a.maps:
		if not is_cleared(ws.id):
			apply_match_result(ws, { "victory": true, "lives": ws.lives })
