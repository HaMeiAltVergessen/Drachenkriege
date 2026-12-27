#!/usr/bin/env bash
# Income of the first clears against healing, per act; then what is left for recruiting,
# troops and potions. Input: a balance report. Idle gold and repeats come on top.
awk '
$1 == "costs" { for (i = 3; i < NF; i += 2) c[$2, $i] = $(i + 1); next }
/ mat / {
	id = $1; sub(/:$/, "", id); split(id, p, "_"); a = p[1] "_" p[2]
	for (i = 2; i < NF; i++) { if ($i == "gold") g[a] += $(i+1); if ($i == "mat") m[a] += $(i+1); if ($i == "heal") h[a] += $(i+1) }
}
END {
	split("zir gol aza", pre, " "); split("zireal goldagath azar", fac, " "); split("p a1 a2 a3n a3c", acts, " ")
	for (f = 1; f <= 3; f++) {
		tg = 0; th = 0; tm = 0
		for (k = 1; k <= 5; k++) {
			a = pre[f] "_" acts[k]; if (!(a in g)) continue
			printf "  %-8s gold %5d  heal %5d (%3d %%)  material %3d\n", a, g[a], h[a], g[a] ? 100 * h[a] / g[a] : 0, m[a]
			if (acts[k] != "a3c") { tg += g[a]; th += h[a]; tm += m[a] }
		}
		F = fac[f]
		printf "  %-8s left after healing %d gold / %d mat; all heroes %d / %d, all troop levels %d / %d\n", F,
			c[F, "start_gold"] + tg - th, tm, c[F, "recruit_gold"], c[F, "recruit_mat"], c[F, "troops_gold"], c[F, "troops_mat"]
	}
}' "$1"
