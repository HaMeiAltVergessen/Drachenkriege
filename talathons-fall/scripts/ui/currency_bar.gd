# Row of the player's currencies (gold, faction material, energies); refreshes itself.
class_name CurrencyBar
extends HBoxContainer

var _label: Label


func _ready() -> void:
	add_theme_constant_override("separation", 12)
	_label = UITheme.label("", 20, UITheme.ACCENT)
	_label.autowrap_mode = TextServer.AUTOWRAP_OFF
	add_child(_label)
	GameState.currencies_changed.connect(refresh)
	refresh()


func refresh() -> void:
	var f := ContentDB.get_faction(GameState.faction_id)
	var parts: Array[String] = ["%s %d" % [tr("CURRENCY_GOLD"), GameState.get_currency(GameState.GOLD)]]
	if f != null and f.material_id != "":
		parts.append("%s %d" % [tr(f.material_name_key), GameState.get_currency(f.material_id)])
	for eid in [GameState.ENERGY_NOBLE, GameState.ENERGY_CORRUPT]:
		if GameState.get_currency(eid) > 0:
			parts.append("%s %d" % [tr("CURRENCY_" + eid.to_upper()), GameState.get_currency(eid)])
	_label.text = "   ".join(parts)
