# Musik & SFX

Alle Stücke sind Platzhalter aus Eldmyrdur (`audio/music/`, `audio/sfx/`).

## Neue Musik einbauen
Datei als **`audio/music/<key>.ogg`** (oder `.mp3`) ablegen, Godot einmal öffnen, fertig. Sie geht vor den Platzhalter. Für einen eigenen Track
je Feldzug den Namen der Fraktion anhängen: `battle_zireal`, `battle_goldagath`, `battle_azar`. Fehlt er, läuft der allgemeine.
Die Platzhalter-Zuordnung steht in `scripts/autoload/audio_manager.gd` (`MUSIC`).

| Key | Wo | Platzhalter |
|---|---|---|
| `main_theme` | Hauptmenü, Credits | `music_maintheme` |
| `base` · `base_goldagath` · `base_azar` | Basis, Feldzugkarte, Aufstellung, Helden, Bestiarium | `music_atmo01` · `02` · `03` |
| `story` | Zwischensequenzen, Chronik | `music_atmo04` |
| `epilogue` | Epilog | `music_atmo05` |
| `ritual` | Zitadelle, erstes Ritual | `music_atmo05` |
| `battle_rift` · `finale_rift` | Schwellenwelt (fehlt noch, es laufen `battle` und `finale`) | – |
| `battle` · `battle_goldagath` · `battle_azar` | normale Karten | `music_battle01` · `02` · `03` |
| `boss` | Bosse in Akt 1 und 2 | `music_elite01` |
| `finale` | Bosse in Akt 3 | `music_boss01` |

⚠️ Verteilt nach Dateinamen, nicht nach Gehör. 🧑 bitte beim Playtest prüfen, ob die Stimmung passt.

## Wunschliste für neue Musik 💡
Sauber loopbar, 2–4 Minuten, am besten OGG. Reihenfolge = Wichtigkeit.

| Key | Stimmung |
|---|---|
| `main_theme` | Düster und groß, ein einfaches Motiv, das in `finale` und `epilogue` wiederkehrt |
| `battle_zireal` | Marschtrommeln, Blech, Söldnerlied. Stolz, der langsam falsch klingt |
| `battle_goldagath` | Tiefe Trommeln, Kehlgesang, Kälte und viel Raum |
| `battle_azar` | Rahmentrommel, Oud oder Ney, Hitze, darunter etwas Totes |
| `boss` | Druck und Bedrohung, passt zu Mensch und Myrk |
| `finale` | Chor, das Hauptmotiv verzerrt. Tragisch statt siegreich |
| `base_zireal` | Taverne und Feldlager, Laute, leicht angetrunken |
| `base_goldagath` | Feuer in einer großen Halle, warm gegen die Kälte draußen |
| `base_azar` | Nacht am Hafen, ruhig, sehnsüchtig |
| `story` | Leise, viel Platz für Text |
| `epilogue` | Schwebend, Traum. Das Hauptmotiv auf einem einzelnen Instrument, am Ende ein Herzschlag |
| `battle_rift` | Endlos und hypnotisch, tiefer Puls, wird mit der Zeit enger. Muss 20 Minuten lang nicht nerven |
| `ritual` | Orgel oder Männerchor in einer Ruine, feierlich und falsch zugleich |

## SFX
Per Kurzname aus `audio/sfx/<name>.ogg`, fehlende Dateien bleiben stumm. Häufige Klänge haben einen Mindestabstand (`_MIN_GAP`).

| Name | Wann |
|---|---|
| `hit` | jeder Treffer im Kampf (leise, gedrosselt) |
| `enemy_death` | Gegner fällt |
| `attack` · `dot` · `heal` · `shield` · `debuff` · `summon` · `transform` | Fähigkeiten: Schlag · Brand · Heilung · Stärkung · Betäubung · Beschwörung · Form/Tauchen |
| `debuff` | Leben verloren |
| `taunt` · `summon_rare` | neue Welle · Boss erscheint |
| `equip` · `level_up` · `potion` | Rückzug, Ausrüstung · Ausbau, Gäste kommen · Trank |
| `victory` · `defeat` · `loot` | Matchende |
| `ui_click` · `ui_confirm` · `dialog_advance` · `scene_transition` | Oberfläche |
