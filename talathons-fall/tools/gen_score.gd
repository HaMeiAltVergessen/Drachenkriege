# Writes tracks, background loops and attack sounds into the content (campaign_score.gd).
# Only fills fields that are still empty: whatever was set by hand in the inspector stays.
#   godot --headless --path . --script res://tools/gen_score.gd
extends SceneTree

const Table := preload("res://tools/campaign_score.gd")
var _written := 0


func _initialize() -> void:
	var colors := {}   # Color -> name
	for n in CampaignStory.COLORS:
		colors[CampaignStory.COLORS[n]] = n
	var found := {}
	for file in ResourceLoader.list_directory("res://data/cutscenes"):
		var c: CutsceneData = load("res://data/cutscenes/" + file)
		found[c.id] = true
		_scene(c, colors)
	for id in Table.SCENES:
		if not found.has(id):
			push_error("campaign_score.gd: no scene %s" % id)
	for id in Table.BOSSES:
		_set_field("res://data/units/%s.tres" % id, "music_key", Table.BOSSES[id])
	for id in Table.MAPS:
		_set_field("res://data/rift/rift.tres" if id == "rift" else "res://data/waves/%s.tres" % id, "ambience", Table.MAPS[id])
	for dir in Table.ATTACKS:
		for id in Table.ATTACKS[dir]:
			_set_field("res://data/%s/%s.tres" % [dir, id], "sfx", Table.ATTACKS[dir][id])
	print("GEN_SCORE_DONE %d files" % _written)
	quit()


func _scene(c: CutsceneData, colors: Dictionary) -> void:
	var changed := false
	var spec = Table.SCENES.get(c.id, "")
	var track: String = spec[0] if spec is Array else spec
	if track != "" and c.music_key == "":
		c.music_far = track.ends_with("~")
		c.music_key = track.trim_suffix("~")
		if spec is Array:
			for n in spec[1]:
				c.panels[n - 1].music_key = spec[1][n]
		changed = true
	var faction: String = { "gol": "goldagath", "aza": "azar" }.get(c.id.get_slice("_", 0), "")
	for p in c.panels:
		if p.ambience != "":
			continue
		var tone := ""
		for col in colors:
			if p.color.is_equal_approx(col):
				tone = colors[col]
		var loop: String = Table.AMBIENCE.get(faction, {}).get(tone, Table.AMBIENCE.get(tone, ""))
		if loop != "":
			p.ambience = loop
			changed = true
	if changed:
		_save(c)


func _set_field(path: String, field: String, value: String) -> void:
	if not ResourceLoader.exists(path):
		push_error("campaign_score.gd: no file %s" % path)
		return
	var r: Resource = load(path)
	if str(r.get(field)) == "":
		r.set(field, value)
		_save(r)


func _save(r: Resource) -> void:
	if ResourceSaver.save(r, r.resource_path) == OK:
		_written += 1
