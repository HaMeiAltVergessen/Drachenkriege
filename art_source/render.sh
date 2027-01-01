#!/usr/bin/env bash
# Rendert Spielbilder: bash art_source/render.sh thorgrimm [weitere figuren] [--probe] [--fast] [--blend]
# --probe: nur nach .out/probe, das Spiel bleibt unberuehrt. --fast: wenig Strahlen. --blend: Szene als .out/<id>.blend ablegen.
# --only=<Ende des Pfads>: nur dieses Bild der Figur, z. B. --only=heroes/gol_iskor.
# Anderer Blender-Ort: Umgebungsvariable BLENDER. Ablauf und Masse: talathons-fall/ASSETS.md
BLENDER="${BLENDER:-E:/SteamLibrary/steamapps/common/Blender/blender.exe}"
here="$(cd "$(dirname "$0")" && pwd)"
"$BLENDER" -b --factory-startup --python-exit-code 1 --python "$here/blender/render.py" -- "$@" 2>&1 |
	grep -E "^(FERTIG|WARNUNG|FEHLER|Traceback|\s+File|\s{4}|\w*Error)"
exit "${PIPESTATUS[0]}"
