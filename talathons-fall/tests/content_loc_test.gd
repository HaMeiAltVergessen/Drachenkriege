# Every translation key referenced by .tres content (and every Enums key helper)
# must resolve in German AND English — no raw keys visible in-game.
extends TestSuite

var _missing: Array[String] = []


func _run() -> void:
	tag = "CONTENT_LOC"
	for locale in ["de", "en"]:
		TranslationServer.set_locale(locale)
		for h in ContentDB.heroes.values():
			_check(h.name_key, "hero %s" % h.id)
		for u in ContentDB.units.values():
			_check(u.name_key, "unit %s" % u.id)
			_check(u.desc_key, "unit %s desc" % u.id)
			_check_boss(u)
		for r in ContentDB.rosters.values():
			_check(r.name_key, "roster %s" % r.id)
		for t in Enums.TraitKind.values():
			_check(Enums.trait_name_key(t), "trait")
			_check(Enums.trait_name_key(t) + "_DESC", "trait desc")
		for t in ContentDB.towers.values():
			_check(t.name_key, "tower %s" % t.id)
		for b in ContentDB.barracks.values():
			_check(b.name_key, "barracks %s" % b.id)
		for a in ContentDB.abilities.values():
			_check(a.name_key, "ability %s name" % a.id)
			_check(a.desc_key, "ability %s desc" % a.id)
		for l in ContentDB.layouts.values():
			_check(l.name_key, "layout %s" % l.id)
		for w in ContentDB.wavesets.values():
			_check(w.name_key, "waveset %s" % w.id)
			_check(w.subtitle_key, "waveset %s subtitle" % w.id)
			for wave in w.waves:
				_check(wave.announce_key, "waveset %s announce" % w.id)
				_check_dialog(wave.event_dialog)
				for g in wave.groups:
					if g.unit != null:
						_check_boss(g.unit)
			_check_dialog(w.pre_dialog)
			_check_cutscene(w.intro)
			_check_cutscene(w.outro)
			for st in w.tutorial:
				_check(st.text_key, "waveset %s tutorial" % w.id)
				_check(st.speaker_key, "waveset %s tutorial speaker" % w.id)
		for h in ContentDB.heroes.values():
			if h.passive == null:
				_missing.append("hero %s has no stage bonus" % h.id)
				continue
			_check(h.passive.name_key, "passive of %s" % h.id)
			_check(h.passive.desc_key, "passive of %s" % h.id)
		for i in ContentDB.items.values():
			_check(i.name_key, "item %s" % i.id)
		for f in ContentDB.factions.values():
			_check(f.name_key, "faction %s" % f.id)
			_check(f.material_name_key, "faction %s material" % f.id)
			for a in f.acts:
				_check(a.name_key, "act %s" % a.id)
				_check_cutscene(a.intro)
				_check_cutscene(a.outro)
			for c in f.cities:
				_check(c.name_key, "city %s" % c.id)
		for d in ContentDB.dialogs.values():
			_check_dialog(d)
		_check_cutscene(SceneRouter.epilogue())
		_check_cutscene(load(SceneRouter.RITUAL_INTRO_PATH))
		_check_cutscene(ContentDB.rift.intro)
		_check(ContentDB.rift.name_key, "rift")
		for b in ContentDB.blessings.values():
			_check(b.name_key, "blessing")
			_check(b.desc_key, "blessing")
		for p in Enums.BlessingPower.keys():
			_check("UI_POWER_" + p, "power")
			_check("UI_FAVOUR_" + p, "favour")
		_check("UI_TO_RIFT", "rift")
		for b in load("res://scenes/credits/credits.gd").BLOCKS:
			for k in b:
				_check(k, "credits")
		for k in ["UI_CHRONICLE_ACT_INTRO", "UI_CHRONICLE_ACT_OUTRO", "UI_CHRONICLE_BEFORE", "UI_CHRONICLE_AFTER"]:
			_check(k, "chronicle")
		for t in Score.TRACKS:
			_check("TRACK_" + t.to_upper(), "track")
		for t in Score.SONGS:
			_check(t.to_upper() + "_TEXT", "song")
			_check(t.to_upper() + "_MEANING", "song")
		for d in Enums.Difficulty.values():
			_check(Enums.difficulty_name_key(d), "difficulty")
		for t in Enums.HeroTier.values():
			_check(Enums.tier_name_key(t), "tier")
		for c in Enums.HeroClass.values():
			_check(Enums.class_name_key(c), "class")
		for c in Enums.TargetClass.values():
			_check(Enums.target_class_key(c), "target class")
		for r in Enums.Rarity.values():
			_check(Enums.rarity_name_key(r), "rarity")
		for s in Enums.equip_slots():
			_check(Enums.equip_slot_name_key(s), "slot")
		for t in Enums.TransformState.values():
			_check(Enums.transform_state_key(t), "transform")
		for key in _code_keys():
			_check(key, "code")
	TranslationServer.set_locale(Settings.locale)
	for m in _missing:
		printerr("  MISSING: ", m)
	expect(_missing.is_empty(), "%d missing translation keys" % _missing.size())


# Every literal key in tr("…") / translate("…") across scenes/ and scripts/.
func _code_keys() -> Array[String]:
	var re := RegEx.create_from_string("(?:tr|translate)\\(\"([A-Z][A-Z0-9_]+)\"\\)")
	var out: Array[String] = []
	for dir in ["res://scenes", "res://scripts", "res://addons"]:
		for path in _gd_files(dir):
			var text := FileAccess.get_file_as_string(path)
			for m in re.search_all(text):
				var k := m.get_string(1)
				if k not in out:
					out.append(k)
	return out


func _gd_files(dir: String) -> Array[String]:
	var out: Array[String] = []
	var d := DirAccess.open(dir)
	if d == null:
		return out
	for sub in d.get_directories():
		out.append_array(_gd_files(dir.path_join(sub)))
	for f in d.get_files():
		if f.ends_with(".gd"):
			out.append(dir.path_join(f))
	return out


func _check_dialog(d: DialogData) -> void:
	if d == null:
		return
	for line in d.lines:
		_check(line.speaker_name_key, "dialog %s speaker" % d.id)
		_check(line.text_key, "dialog %s text" % d.id)


func _check(key: String, where: String) -> void:
	if key == "":
		return
	if TranslationServer.translate(key) == key:
		var entry := "%s [%s] (%s)" % [key, TranslationServer.get_locale(), where]
		if entry not in _missing:
			_missing.append(entry)


func _check_cutscene(c: CutsceneData) -> void:
	if c == null:
		return
	for p in c.panels:
		_check(p.title_key, "cutscene %s title" % c.id)
		_check_dialog(p.dialog)


func _check_boss(u: UnitData) -> void:
	for ph in u.boss_phases:
		_check(ph.announce_key, "boss %s phase" % u.id)
		_check_dialog(ph.dialog)
		for ab in ph.abilities:
			_check(ab.name_key, "boss %s skill" % u.id)
