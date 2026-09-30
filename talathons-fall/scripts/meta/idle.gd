# Pure offline/idle math: elapsed real time -> gold and free healing, soft-capped.
class_name Idle


# Seconds that count for idle gains between two unix timestamps (clock going
# backwards counts as 0, anything beyond the cap is dropped).
static func effective_seconds(last_unix: int, now_unix: int, cap_hours: float) -> float:
	if last_unix <= 0:
		return 0.0
	return clampf(float(now_unix - last_unix), 0.0, cap_hours * 3600.0)


static func gold_for(seconds: float, cleared_maps: int, cfg: EconomyConfig) -> int:
	var per_hour := cfg.idle_gold_base_per_hour + cfg.idle_gold_per_clear * float(cleared_maps)
	return int(floor(seconds / 3600.0 * per_hour))


# Fraction of max HP regenerated over `seconds`.
static func heal_ratio_for(seconds: float, cfg: EconomyConfig) -> float:
	return seconds / 3600.0 * cfg.regen_ratio_per_hour
