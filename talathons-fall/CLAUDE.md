# Talathons Fall — Projektkonventionen

Isometrisches Tower-Defense (Arknights-Blocking) in **Godot 4.4**, GL Compatibility, 1280×720 Landscape,
PC + Android. Planung und Entscheidungen: `ROADMAP.md` (Single Source of Truth). Schwesterprojekt mit
gleichem Universum: `E:\Fork\Eldmyrdur\eldmyrdur` (Systeme werden kopiert und angepasst, kein gemeinsames Addon).

## Ordner
| Pfad | Inhalt |
|---|---|
| `scripts/autoload/` | `ContentDB`, `GameState`, `SaveManager`, `SceneRouter`, `Settings`, `AudioManager` |
| `scripts/input/` | `InputRouter` (Autoload): Tap / Long-Press / Pan / Pinch aus Touch **und** Maus |
| `scripts/resources/` | Resource-Klassen (`HeroData`, `UnitData`, `TowerData`, `BarracksData`, `MapLayout`, `WaveSet`, …) |
| `scripts/match/` | `MatchSim` (headless Kampfregeln), `Targeting`, `SimUnit`, `SimBuilding`, `IsoGrid`, Darstellung (`UnitVisual`, …) |
| `scripts/meta/` | reine Meta-Mathematik (`Progression`, `Idle`) |
| `scripts/ui/` | `UITheme`, `FX`, `DialogBox` |
| `scenes/<name>/` | je Szene `<name>.tscn` + `<name>.gd`; UI wird im Code gebaut (`UITheme`) |
| `data/<typ>/` | **Content als `.tres`** — wird von `ContentDB` per Ordner-Scan geladen, nie im Code gebaut |
| `data/rules/` | `target_rules.tres` (Zielregel-Matrix), `economy.tres` (Meta-Ökonomie-Zahlen) |
| `assets/` | Grafik (`units/`, `tiles/`, `shaders/`), `audio/` Musik + SFX |
| `addons/talathon_editor/` | Map- und Wellen-Editor (M5) |
| `tools/` | Einmal-Generatoren (`gen_placeholder_content.gd`) |
| `tests/` | Headless-Test-Szenen (`*_test.tscn`) + `run_tests.sh` |

## Namen
- Dateien/Ordner `snake_case`, Klassen `PascalCase` (`class_name`), Konstanten `UPPER_CASE`.
- Content-IDs: `<fraktion>_<name>` (`zir_warden`, `myr_imp`); Karten `zir_a<akt>_<nr>`; Layouts `layout_a<akt>_<nr>`.
- Loc-Keys: `HERO_<ID>_NAME`, `UNIT_<ID>_NAME`, `ABILITY_<ID>_NAME/_DESC`, `ITEM_<ID>_NAME`, `MAP_<ID>_NAME`, `UI_*`.
  Platzhaltertexte beginnen mit `[PH]`. Neue Texte immer in `localization/text.csv` (Spalten `keys,de,en`).

## Architekturregeln
- **Kampfregeln nur in `MatchSim`/`Targeting`** (RefCounted, ohne Szene). Die Match-Szene beobachtet Signale und liest den Zustand — dadurch ist jede Regel headless testbar.
- Sonderfälle gehören in Daten, nicht in Code: Zielregeln (`TargetRuleSet`), Platzierung (`HeroData.placement`), Ökonomie (`WaveSet`-Felder, `EconomyConfig`).
- Eine Karte = `MapLayout` (fraktionsneutral, geteilt) + `WaveSet` (Wellen, Belohnungen, Fraktion, Akt).
- Einheiten-Darstellung über `UnitVisual`: Standbild + Tweens, automatisch `SpriteFrames`, sobald hinterlegt.
- Eingaben nur über `InputRouter`-Signale, keine verstreuten `Input.*`-Abfragen.
- Save ist versioniertes JSON (`SaveManager.VERSION`); jede Formatänderung bekommt einen Schritt in `_migrate()`.
- `MatchSim.dispose()` beim Verlassen des Matches aufrufen (bricht Referenzzyklen).

## Tests
```
bash tests/run_tests.sh              # alle Suiten, Godot-Pfad per GODOT=... überschreibbar
"E:/Godot/Godot_v4.4-stable_win64_console.exe" --headless --path . res://tests/match_test.tscn
```
Suiten: `match_test` (Kampfregeln), `meta_test` (Ökonomie/Progression), `save_test`, `content_loc_test`,
`validator_test` (Editor-Validierung), `scene_harness` (jede Szene instanziiert), `loc_test.gd` (Script-Modus).
Jede neue Mechanik bekommt einen Headless-Test. Tests schreiben nie in den echten Spielstand.

Nach neuen/umbenannten Assets einmal `--headless --import` laufen lassen. Platzhalter-Content neu erzeugen:
`--headless --script res://tools/gen_placeholder_content.gd` (überschreibt nichts Bestehendes; `-- --force` erzwingt).

## Performance-Budget
Noch nicht gemessen (🧑 misst auf dem alten Android-Testgerät mit `scenes/perf_test`). Bis dahin: Zielwert
≤ 120 gleichzeitige Einheiten bei 60 FPS auf PC; das Handy-Ergebnis hier eintragen.
