# Row of the player's currencies (gold, faction material, energies); refreshes itself and
# breaks into a second line where the width is short.
class_name CurrencyBar
extends HFlowContainer


func _ready() -> void:
	add_theme_constant_override("h_separation", 16)
	add_theme_constant_override("v_separation", 0)
	alignment = FlowContainer.ALIGNMENT_END
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	size_flags_stretch_ratio = 2.0
	size_flags_vertical = Control.SIZE_SHRINK_CENTER
	GameState.currencies_changed.connect(refresh)
	refresh()


func refresh() -> void:
	var f := ContentDB.get_faction(GameState.faction_id)
	var parts: Array[String] = ["%s %d" % [tr("CURRENCY_GOLD"), GameState.get_currency(GameState.GOLD)]]
	if f != null and f.material_id != "":
		parts.append("%s %d" % [tr(f.material_name_key), GameState.get_currency(f.material_id)])
	if GameState.is_endgame_open():
		parts.append("%s %d" % [tr("CURRENCY_VOID_CRYSTAL"), GameState.get_currency(GameState.CRYSTAL)])
	for eid in [GameState.ENERGY_NOBLE, GameState.ENERGY_CORRUPT]:
		if GameState.get_currency(eid) > 0:
			parts.append("%s %d" % [tr("CURRENCY_" + eid.to_upper()), GameState.get_currency(eid)])
	for ch in get_children():
		remove_child(ch)
		ch.queue_free()
	for p in parts:
		add_child(UITheme.label(p, 20, UITheme.ACCENT))
