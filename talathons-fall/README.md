# Talathons Fall: The Dragonwars

Isometrisches Tower-Defense mit Arknights-Blocking, Helden-Meta-Loop und Idle-Ertrag.
Godot **4.4**, GL Compatibility, Landscape, PC + Android. Planung: [`ROADMAP.md`](ROADMAP.md),
Konventionen: [`CLAUDE.md`](CLAUDE.md), Editor: [`docs/EDITOR.md`](docs/EDITOR.md).

## Starten
Projekt in Godot 4.4 öffnen (`project.godot`) und F5 drücken. Einzelne Karte direkt testen:
`scenes/match/match.tscn` mit F6 (startet einen temporären Spielstand mit allen Zireal-Helden) oder im
Talathon-Editor „Schnelltest ▶".

**Steuerung:** Tippen/Linksklick = auswählen und setzen · lange drücken/Rechtsklick = Held zurückziehen ·
Ziehen = Kamera bewegen · Pinch/Mausrad = Zoom.

## Demo-Build
Voraussetzung: Export-Templates 4.4 (Editor → *Export-Vorlagen verwalten*), für Android zusätzlich
Android-SDK + JDK 17 in den Editor-Einstellungen (*Export → Android*).

```
GODOT="E:/Godot/Godot_v4.4-stable_win64_console.exe"

# Windows (eine .exe, PCK eingebettet)
"$GODOT" --headless --path . --export-debug "Windows Demo" builds/windows/TalathonsFall-Demo.exe
"$GODOT" --headless --path . --export-debug "Windows Vollversion" builds/windows/TalathonsFall.exe

# Android (Debug-signiert – zum Testen auf dem eigenen Gerät)
"$GODOT" --headless --path . --export-debug "Android Demo" builds/android/TalathonsFall-Demo.apk
"$GODOT" --headless --path . --export-debug "Android Vollversion" builds/android/TalathonsFall.apk
adb install -r builds/android/TalathonsFall.apk
```

Für eine **Release-APK** (Play Store) braucht es einen eigenen Keystore: im Export-Dialog unter
*Android → Keystore → Release* eintragen. Die Zugangsdaten landen in `.godot/export_credentials.cfg`
und werden **nicht** eingecheckt. Paketname aktuell `com.talathonsfall.game` (Platzhalter).

Selbsttest eines Builds: `TalathonsFall.exe --headless --quit-after 120 -- --content-report`
muss die Anzahl geladener Helden/Karten ausgeben.

## Tests
```
bash tests/run_tests.sh
```
Alle Suiten laufen headless (Kampfregeln, Meta-Ökonomie, Save, Lokalisierung, Editor, jede Szene,
automatischer Probelauf jeder Karte). Details in `CLAUDE.md`.

## Ordner
`scripts/` Code · `scenes/` Szenen · `data/` Content als `.tres` · `assets/` Grafik · `audio/` Musik/SFX ·
`localization/` Texte (DE/EN) · `addons/talathon_editor/` Karten-/Wellen-Editor · `tests/` · `tools/`.
