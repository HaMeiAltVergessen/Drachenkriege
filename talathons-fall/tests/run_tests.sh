#!/usr/bin/env bash
# Runs the headless test suites in parallel. Usage: tests/run_tests.sh [godot-binary]
# Default binary: E:/Godot/Godot_v4.4-stable_win64_console.exe (override with GODOT env var).
# JOBS=n limits the parallel processes (default: 3 of 4 CPU threads); the balance report runs in SHARDS parts.
# The balance report is kept in $REPORT when that variable is set.
cd "$(dirname "$0")/.."
GODOT="${1:-${GODOT:-E:/Godot/Godot_v4.4-stable_win64_console.exe}}"
JOBS="${JOBS:-$(( ( $(nproc) * 3 + 3 ) / 4 ))}"
SHARDS="${SHARDS:-10}"
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
# Import once up front: parallel runs must not write the import cache.
"$GODOT" --headless --path . --import >/dev/null 2>&1

run() {   # name, godot arguments ...
	local name="$1"; shift
	timeout 240 "$GODOT" --headless --path . "$@" >"$out/$name.log" 2>&1
	echo $? >"$out/$name.code"
}
start() {
	while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done
	run "$@" &
	names+=("$1")
}

names=()
start content_sim_test.probes res://tests/content_sim_test.tscn -- --probes
for i in $(seq 0 $((SHARDS - 1))); do
	start "content_sim_test.$i" res://tests/content_sim_test.tscn -- "--shard=$i/$SHARDS"
done
for scene in tests/*_test.tscn tests/scene_harness.tscn; do
	name=$(basename "$scene" .tscn)
	[ "$name" = content_sim_test ] || start "$name" "res://$scene"
done
start loc_test --script res://tests/loc_test.gd
wait

fail=0
for name in "${names[@]}"; do
	log="$out/$name.log"
	ok=$(grep -oE '[A-Z_]+_OK' "$log" | tail -1)
	# A script that does not compile never reports OK, whatever its exit code; one that breaks off
	# in the middle of a check still does, so script errors count as well.
	if [ "$(cat "$out/$name.code")" != 0 ] || [ -z "$ok" ] || grep -q "SCRIPT ERROR" "$log"; then
		echo "FAIL $name (exit $(cat "$out/$name.code"))"
		grep -E "CHECK FAILED|MISSING|SCRIPT ERROR|Parse Error|_FAILED" -A1 "$log" | awk '!seen[$0]++' | head -30; fail=1
	else
		echo "ok   $name  $ok"
	fi
done
[ -n "$REPORT" ] && cat "$out"/content_sim_test.*.log | grep -E '^  ' | sort -V >"$REPORT"
exit $fail
