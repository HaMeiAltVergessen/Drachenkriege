#!/usr/bin/env bash
# Balance and economy report for one or more difficulties, all maps played by the bot.
# Usage: OUT=dir tests/balance_report.sh [easy] [normal] [hard]   (default: all three)
# ENEMY=hp,attack tries other enemy factors than those of the difficulty.
# Writes $OUT/balance_<difficulty>.txt and prints losses, star counts and the economy per act.
cd "$(dirname "$0")/.."
GODOT="${GODOT:-E:/Godot/Godot_v4.4-stable_win64_console.exe}"
JOBS="${JOBS:-$(( ( $(nproc) * 3 + 3 ) / 4 ))}"
OUT="${OUT:-$(mktemp -d)}"
SHARDS=16
[ $# -eq 0 ] && set -- easy normal hard
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
for d in "$@"; do
	for i in $(seq 0 $((SHARDS - 1))); do
		while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done
		timeout 300 "$GODOT" --headless --path . res://tests/content_sim_test.tscn -- "--shard=$i/$SHARDS" "--difficulty=$d" ${ENEMY:+"--enemy=$ENEMY"} </dev/null >"$tmp/$d.$i" 2>&1 &
	done
done
wait
for d in "$@"; do
	file="$OUT/balance_$d.txt"
	cat "$tmp/$d".* | grep -E '^  (costs|[a-z]{3}_)|STUCK|SCRIPT ERROR' | sort -V >"$file"
	echo "== $d: $(grep -c 'WIN .*mat' "$file") won, $(grep -c 'LOSS .*mat' "$file") lost, 3 stars $(grep -c '★★★' "$file"), 2 stars $(grep -c '★★☆' "$file"), 1 star $(grep -c '★☆☆' "$file")"
	grep 'LOSS .*mat' "$file"
	bash tests/economy_report.sh "$file"
done
