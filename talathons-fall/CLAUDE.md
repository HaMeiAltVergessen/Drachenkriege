# Talathons Fall — Projektkonventionen

Isometrisches Tower-Defense (Arknights-Blocking) in **Godot 4.4**, GL Compatibility, 1280×720 Landscape,
PC + Android. Planung und Entscheidungen: `ROADMAP.md` (Single Source of Truth). Schwesterprojekt mit
gleichem Universum: `E:\Fork\Eldmyrdur\eldmyrdur` (Systeme werden kopiert und angepasst, kein gemeinsames Addon).

## Ordner
| Pfad | Inhalt |
|---|---|
| `scripts/autoload/` | `ContentDB`, `GameState`, `SaveManager` (3 Plätze), `Unlock` (Profil: Kaufstatus, letzter Platz), `SceneRouter`, `Settings`, `AudioManager` (Musik, Umgebung, Effekte) |
| `scripts/input/` | `InputRouter` (Autoload): Tap / Long-Press / Pan / Pinch aus Touch **und** Maus |
| `scripts/resources/` | Resource-Klassen (`HeroData`, `UnitData`, `TowerData`, `BarracksData`, `MapLayout`, `WaveSet`, …) |
| `scripts/match/` | `MatchSim` (headless Kampfregeln), `Targeting`, `SimUnit`, `SimBuilding`, `IsoGrid`, `SimClock` (fester Takt), Darstellung (`UnitVisual`, `NumberLayer`, …) |
| `scripts/meta/` | reine Meta-Mathematik (`Progression`, `Idle`), `Score` (welches Stück und welcher Klang wann läuft, Ersatzketten) |
| `scripts/ui/` | `UITheme`, `FX`, `DialogBox`, `PlaceholderArt` (prozedurale Token für Einheiten ohne Bild), `ArtLookup` (Bilder per Dateiname), `SettingsPanel` (Menü und Pause) |
| `scenes/<name>/` | je Szene `<name>.tscn` + `<name>.gd`; UI wird im Code gebaut (`UITheme`) |
| `data/<typ>/` | **Content als `.tres`** — wird von `ContentDB` per Ordner-Scan geladen, nie im Code gebaut |
| `data/rules/` | `target_rules.tres` (Zielregel-Matrix), `economy.tres` (Meta-Ökonomie-Zahlen) |
| `assets/` | Grafik (`units/`, `tiles/`, `shaders/`), `audio/` Musik + SFX |
| `addons/talathon_editor/` | Map- und Wellen-Editor (M5) |
| `tools/` | Generatoren: `gen_placeholder_content.gd` (M0-Platzhalter), `gen_campaign.gd` (Kampagnen-Content, M7) mit `campaign_layouts.gd` (handentworfene Layouts als Daten) (Wellen: `scripts/match/wave_gen.gd`), `gen_enemies.gd` (Gegner-Einheiten + Roster, M8), `campaign_story.gd` (Szenen-Struktur: Sprecher, Bilder, Reihenfolge), `campaign_gol.gd` + `campaign_story_gol.gd` (dasselbe für Gol'dagath), `campaign_aza.gd` + `campaign_story_aza.gd` (Azar), `gen_endgame.gd` + `campaign_story_endgame.gd` (Schwellenwelt, Segen, Mythos-Fähigkeiten), `art_report.gd` (fehlende Bilder → `docs/ART_LIST.md`), `gen_score.gd` + `campaign_score.gd` (Stück und Umgebung je Szene, Boss, Karte), `audio_report.gd` (fehlende Klänge → `docs/AUDIO_LIST.md`), `gen_motifs.gd` (Motiv-Vorlagen → `docs/motifs/`), `gen_art_links.gd` + `campaign_art.gd` (geliehene Szenenbilder) |
| `tests/` | Headless-Test-Szenen (`*_test.tscn`) + `run_tests.sh` |

## Namen
- Dateien/Ordner `snake_case`, Klassen `PascalCase` (`class_name`), Konstanten `UPPER_CASE`.
- Content-IDs: `<fraktion>_<name>` (`zir_warden`, `drc_imp`); Karten `zir_a<akt>_<nr>` bzw. `gol_a<akt>_<nr>` und `aza_a<akt>_<nr>`, Akt 3 je Seite `zir_a3n_<nr>` (Finsternis, noble) und `zir_a3c_<nr>` (Chaos, corrupt); Layouts `layout_a<akt>_<nr>`.
- Loc-Keys: `HERO_<ID>_NAME`, `UNIT_<ID>_NAME`, `ABILITY_<ID>_NAME/_DESC`, `ITEM_<ID>_NAME`, `MAP_<ID>_NAME`, `UI_*`.
  Platzhaltertexte beginnen mit `[PH]`. Neue Texte immer in `localization/text.csv` (Spalten `keys,de,en`).

## Architekturregeln
- **Kampfregeln nur in `MatchSim`/`Targeting`** (RefCounted, ohne Szene). Die Match-Szene beobachtet Signale und liest den Zustand — dadurch ist jede Regel headless testbar.
- Sonderfälle gehören in Daten, nicht in Code: Zielregeln (`TargetRuleSet`), Platzierung (`HeroData.placement`), Ökonomie (`WaveSet`-Felder, `EconomyConfig`).
- Eine Karte = `MapLayout` (fraktionsneutral, geteilt) + `WaveSet` (Wellen, Belohnungen, Fraktion, Akt).
- Einheiten-Darstellung über `UnitVisual`: Standbild + Tweens, automatisch `SpriteFrames`, sobald hinterlegt. Echte Bilder stehen (Fußpunkt `UnitVisual.FOOT`), Platzhalter sind Medaillons. Auf dem Feld `PlaceholderArt.token_of`, in Listen und Karten `face_of`.
- Spielgrafik kommt aus `../art_source` (Blender, `bash art_source/render.sh <name>`), nie von Hand ändern: Modell ändern und neu rendern. Maße in `ASSETS.md`.
- Szenenbilder: `CutscenePanel.art_from` / `crop` / `tint` leihen ein Schlüsselbild, eigenes Bild geht vor. Tabelle `tools/campaign_art.gd`, geschrieben von `gen_art_links.gd` (nur leere Felder; nach neu erzeugtem Content erneut starten).
- Mehrere Gestalten einer Einheit: `<id>_b.png`, `_c.png` neben `<id>.png` legen, das Feld wechselt reihum (`ArtLookup.variants`), Regeln bleiben gleich.
- Gemalte Bilder: Rohdatei in `../art_source/raw/`, Zuschnitt nur über `tools/import_art.gd`. Andere Porträts je Szene: `DialogLine.look` (`LOOKS` in `campaign_art.gd`), Held als Boss: `ArtLookup.SAME_FACE`.
- Karten: `assets/ui/map_<fraktion>`, Orte gelten im Bild (0..1, `MapFrame`) und stehen nur in `ZIR_PLACES` (`gen_campaign.gd`), nicht von Hand in den `.tres`.
- Eingaben nur über `InputRouter`-Signale, keine verstreuten `Input.*`-Abfragen.
- Save ist versioniertes JSON (`SaveManager.VERSION`); jede Formatänderung bekommt einen Schritt in `_migrate()`.
- Dateien in `user://` nur über `SafeFile` schreiben (temporär → `.bak` → umbenennen). Kaufstatus nie im Spielstand, immer `Unlock.is_full()` fragen.
- Zurück-Taste und App im Hintergrund laufen zentral über `SceneRouter`: Szenen setzen `back_key` oder haben `on_back()` / `on_app_paused()`. Fenster über `UITheme.overlay()` schließt die Zurück-Taste zuerst.
- Epilog: eine Szene, `CutscenePanel.if_faction` / `if_side` filtert die Bilder nach gewählter Seite. Die Chronik zeigt nur, was in `seen_dialogs` steht.
- Bilder und Musik: Datei mit dem richtigen Namen ablegen genügt (`ASSETS.md`, `MUSIC.md`, `SOUND.md`), Datei geht vor Platzhalter.
- Klang: Keys stehen nur in `Score` (`TRACKS`, `SFX`, `AMBIENCES`), jeder braucht einen Eintrag in `MUSIC.md` / `SOUND.md` (Test prüft das) und Stücke einen Titel `TRACK_<KEY>`. Fehlt die Datei, läuft die Ersatzkette (`Score.FALLBACK`, `SFX_FALLBACK`). Dumpf und leiser nur über `AudioManager.set_muffled(grund, an)` / `set_ducked`, jeder Szenenwechsel setzt beides zurück.
- Erfundene Sprachen: Grammatik und Wortschatz nur in `LANGUAGES.md`. Neue Liedwörter zuerst dort eintragen, gleiches Wort immer gleich schreiben.
- Liedtexte: deutsche Vorlagen und Gesangs-Prompts in `LYRICS.md`. Mit 🔒 markierte Stücke bekommen im Spiel nie ein `_MEANING` und keine Namen im Text.
- Stück je Szene, Bild, Boss und Karte: Felder `music_key`, `ambience`, `sfx` in den `.tres`. `gen_score.gd` füllt nur leere Felder; nach neu erzeugtem Content erneut starten.
- Ein Boss in der Warteschlange beschwört erst neu, wenn seine Diener weg sind (sonst Patt).
- `MatchSim.dispose()` beim Verlassen des Matches aufrufen (bricht Referenzzyklen).
- Wirtschaft je Feldzug: `GameState` hält die Felder des aktiven Feldzugs, die übrigen liegen in `wallets` (`switch_faction`).
- Nach dem Epilog legt `GameState.merge_wallets()` alles einmalig zusammen (`shared_economy`). Team und Gebäude bleiben je Feldzug in `teams`, die Schwellenwelt hat dort den Eintrag `rift` (immer über `loadout_of` / `set_loadout`).
- Schwellenwelt: `ContentDB.rift` (`data/rift/`, bewusst nicht in `wavesets`), `WaveSet.endless`. Wellen kommen einzeln aus `EndlessGen` (gleicher Seed = gleiche Wellen), im Match immer `sim.wave(i)` statt `ws.waves[i]`. Belohnung laufend über `GameState.bank_rift`, LP bleiben unberührt.
- Segen: `BlessingData` in `data/blessings/`, Wirkung über `MatchSim.mod(effect)`. Ohne Segen liefert `mod` 0, Feldzugkarten ändern sich also nicht.
- Ritual: `GameState.ascension` je **Person** (`person_id`, Etrusial und Liliana gibt es doppelt). Angezeigter Rang immer `GameState.hero_tier(id)`, nie `HeroData.tier` (gilt nur für Heilkosten).
- Laufzeit-Code nie in `tools/`: Der Ordner fehlt im Export.
- Bosse, Siegbedingungen, Gast-Helden und Tutorial-Schritte sind Daten (`BossPhase`/`BossAbility`, `WaveSet.victory`, `WaveSet.guest_heroes`, `TutorialStep` + `TutorialRunner`).
- Gegner: Eigenschaften als `UnitTrait` an `UnitData.traits` (Ausführung in `MatchSim._tick_traits` / `_on_enemy_death`), Aufstellungen als `EnemyRoster` in `data/rosters/` (Basis je Rolle, Elite ab `min_act`, Bosse). `WaveGen` nimmt ein Roster direkt.
- Gegner-Wissen: `GameState.known_enemies` (feldzugübergreifend) schaltet Gegner-Info im Match und das Bestiarium (`scenes/bestiary/`) frei.
- Story-Ablauf: `SceneRouter.goto_match` / `goto_after_match` spielen Intro/Outro je Karte und Akt (`CutsceneData`).
- Helden je Karte: `WaveSet.guest_heroes` (geliehen, zählen zum Heldenlimit) und `WaveSet.absent_heroes` (gehören dem Spieler, sind hier aber nicht dabei). Nie aus dem Roster löschen, sonst brechen alte Karten und die zweite Seite.
- Die zweite Akt-3-Seite öffnet nach dem Finale der gewählten (`GameState.is_side_open`, aus `cleared` abgeleitet).
- Ein Feldzug = Akte + Basisgespräche als Daten im Generator (`_patch_faction`) + `FactionData`. Szenen-IDs mit `gol_` / `aza_` kommen aus `campaign_story_gol.gd` / `campaign_story_aza.gd`.
- Schwierigkeit einer Karte: zuerst `WaveSet.enemy_strength` (HP und Angriff je Gegner). Mehr Gegner bringen auch mehr Beute und helfen dem Spieler oft sogar.
- Feuerblut (`blood_rage`) und Formen (`AbilityKind.FORM`, Laden über `charge_kills`) gelten nur für die Spielerseite.
- Feuergeister (Azar): `WaveSet.spirit_melee/_ranged` gesetzt = eigene Gefallene kämpfen kurz weiter (`MatchSim._leave_spirit`). Brand der Spielerseite: `burn_power`/`burn_time` an Held, Turm und Fähigkeit.
- Heldenstufen im Match: `MatchSim.upgrade_hero`, Werte für alle in `Progression.STAGE_*`, Bonus auf Stufe 3 als `HeroPassive` (`data/passives/`, Tabelle `tools/gen_passives.gd`). `SimUnit.passive` ist nur auf Stufe 3 gesetzt. LP verlassen das Feld immer über `_base_hp`.
- Gäste mitten im Match: `WaveData.guests_arrive` (mit `event_dialog`), `WaveSet.secret_arrival` verbirgt ihre Karte bis dahin.
- Die Alar (`hrk_alar_*`) stehen im Roster unter `summons` und kommen nur über `guards` im Karten-Datensatz.
- Boss-Varianten für andere Karten teilen sich die Texte (`texts_of`) und damit den Bestiarium-Eintrag.
- `KILL_BOSS` endet erst, wenn auch die Bosse späterer Wellen gefallen sind (`escorts` im Generator).
- `AbilityKind` und andere gespeicherte Enums nur am Ende erweitern (`.tres` speichert die Zahl).

## Tests
```
bash tests/run_tests.sh              # alle Suiten, Godot-Pfad per GODOT=... überschreibbar
REPORT=bericht.txt bash tests/run_tests.sh   # zusätzlich Balance-Bericht speichern; JOBS=n begrenzt die Prozesse
"...console.exe" --headless --path . res://tests/content_sim_test.tscn -- --only=zir_a2_06,zir_a3c_07   # einzelne Karten
"E:/Godot/Godot_v4.4-stable_win64_console.exe" --headless --path . res://tests/match_test.tscn
```
Suiten: `match_test` (Kampfregeln), `meta_test` (Ökonomie/Progression), `save_test`, `content_loc_test`, `campaign_test` (Layouts, Wellen-Generator, Kampagnen-Verdrahtung), `content_sim_test` (Probelauf jeder Karte + Roster-Probe = Balance-Bericht),
`endgame_test` (geteilte Wirtschaft, Endloswellen, Segen, Ritual), `rift_sim_test` (Bot in der Schwellenwelt, `-- --team=0 --steps=0,1,2 --seeds=3`),
`story_test` (Epilog, Chronik, Musik- und Bild-Suche), `validator_test` (Editor-Validierung), `scene_harness` (jede Szene instanziiert), `loc_test.gd` (Script-Modus).
`ENEMY=1.5,1.25 bash tests/balance_report.sh hard` probiert andere Gegnerwerte (LP, Angriff), ohne Daten zu ändern.
Balance auf drei Schwierigkeiten mit Ökonomie je Akt: `OUT=<ordner> bash tests/balance_report.sh [easy] [normal] [hard]` (etwa 4 Minuten).
Tester-Builds (immer nacheinander bauen, Godot teilt sich Temp-Dateien): Presets `Windows Demo`, `Windows Vollversion`, `Android Demo`, `Android Vollversion` (`--export-debug "<Preset>" <Pfad>`), Merkmale `demo_version` / `full_version`.
Jede neue Mechanik bekommt einen Headless-Test. Tests schreiben nie in den echten Spielstand.

Nach neuen/umbenannten Assets einmal `--headless --import` laufen lassen. Platzhalter-Content neu erzeugen:
`--headless --script res://tools/gen_placeholder_content.gd` (überschreibt nichts Bestehendes; `-- --force` erzwingt).
Kampagnen-Content erzeugen: `--headless --script res://tools/gen_campaign.gd` (überschreibt nie; neue Tileset-PNGs brauchen danach
`--import` und einen zweiten Lauf). Eine Karte neu würfeln: ihre `.tres` löschen und den Generator erneut starten.
Gegner erzeugen: `--headless --script res://tools/gen_enemies.gd` (überschreibt nie; einzelne Einheit/Roster neu: Datei löschen).
Bei leerem Projekt: `gen_campaign` (Helden) → `gen_enemies` (Bosse) → `gen_campaign` (Karten mit diesen Bossen). Neue Szene: Eintrag in `campaign_story.gd` + Texte `CS_<ID>_<n>`.

## Performance-Budget
PC (RTX 4050, 31.12.2026, Messlauf ohne Bildschirmgrenze): 120 Gegner rund 2 ms je Bild (vorher 5,7), 120 gemischte mit Brand und Zahlen 2,1 bis 2,3 ms (vorher 9,3);
ein Regelschritt 1,4 bzw. 1,8 ms (vorher 1,8 bzw. 2,6), 321 Zeichenaufrufe (vorher 582 bzw. rund 1150). Handy noch offen (🧑 Hauptmenü → Performance-Test → Messlauf). Bis dahin: Zielwert
≤ 120 gleichzeitige Einheiten bei 60 FPS auf PC; das Handy-Ergebnis hier eintragen.
- Regeln laufen nur in festen Schritten von 1/30 s (`SimClock`), nie mit dem Bildtakt; `MatchWorld` zeichnet dazwischen über `SimUnit.prev_pos` und `alpha`.
- `alive_enemies()` / `alive_defenders()` geben geteilte Listen zurück: nur lesen. Wer `alive` oder `side` ändert, geht über `_remove` / `_add_unit`.
- Zahlen über Einheiten nur über `NumberLayer`, Ringe und Balken aus `unit_marks.svg` (ein Bild = wenige Zeichenaufrufe), keine `Label` je Treffer.
- Neue Quellen für Einheiten (Beschwörung, Verwandlung …) in `MatchWorld.preload_art` ergänzen, sonst lädt das Bild mitten im Kampf.
- `ArtLookup.forget()` gibt Bilder beim Wechsel in und aus bilderreichen Szenen frei (`SceneRouter._PICTURE_SCENES`).
