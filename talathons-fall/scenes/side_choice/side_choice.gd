# One-time act-3 side choice after the act-2 finale: Veredelung or Verderbnis.
extends Control


func _ready() -> void:
	var vb := UITheme.screen(self, 18)
	vb.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_child(UITheme.title(tr("UI_CHOOSE_SIDE")))
	vb.add_child(UITheme.label(tr("UI_CHOOSE_SIDE_HINT"), 20, UITheme.MUTED, true))
	var row := UITheme.hbox(24)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	vb.add_child(row)
	var fid := "_" + GameState.faction_id.to_upper()   # every campaign has its own texts
	for spec in [[Enums.ActVariant.NOBLE, "UI_SIDE_NOBLE", "UI_SIDE_NOBLE_DESC" + fid, Enums.transform_color(Enums.TransformState.NOBLE)],
			[Enums.ActVariant.CORRUPT, "UI_SIDE_CORRUPT", "UI_SIDE_CORRUPT_DESC" + fid, Enums.transform_color(Enums.TransformState.CORRUPT)]]:
		var panel := UITheme.panel(UITheme.PANEL, spec[3], 3)
		panel.custom_minimum_size = Vector2(420, 300)
		row.add_child(panel)
		var pv := UITheme.vbox(12)
		panel.add_child(pv)
		pv.add_child(UITheme.label(tr(spec[1]), 30, spec[3]))
		var desc := UITheme.label(tr(spec[2]), 18, UITheme.TEXT, true)
		desc.size_flags_vertical = Control.SIZE_EXPAND_FILL
		pv.add_child(desc)
		var b := UITheme.button(tr("UI_CHOOSE"), 24, "transform")
		var variant: int = spec[0]
		b.pressed.connect(func():
			GameState.choose_side(variant)
			SaveManager.save_game()
			SceneRouter.goto("campaign"))
		pv.add_child(b)
