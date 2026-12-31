extends SceneTree
# Writes CampaignArt.LINKS into the cutscene panels (only empty art_from fields, like gen_score.gd):
#   --headless --script res://tools/gen_art_links.gd
# A picture of its own always wins in the game, so links may stay when one arrives.

const Table := preload("res://tools/campaign_art.gd")


func _init() -> void:
	var written := 0
	for file in ResourceLoader.list_directory("res://data/cutscenes"):
		if not file.ends_with(".tres"):
			continue
		var c: CutsceneData = load("res://data/cutscenes/" + file)
		var changed := false
		for p in c.panels:
			if p.art_from != "" or not Table.LINKS.has(p.image_id):
				continue
			var link: Array = Table.LINKS[p.image_id]
			p.art_from = link[0]
			p.crop = Table.CROPS[link[1]]
			p.tint = Table.TONES[link[2]]
			changed = true
		if changed and ResourceSaver.save(c, c.resource_path) == OK:
			written += 1
	print("gen_art_links: %d scenes written" % written)
	quit()
