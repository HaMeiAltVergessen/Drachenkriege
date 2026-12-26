# Talathons Fall: The Dragonwars — Roadmap

Lebendes Planungsdokument und **Single Source of Truth** für die Projektrichtung.
Wird beim Abarbeiten gepflegt: erledigte Punkte abhaken, Neues ergänzen. Größere Meilensteine
werden vor der Umsetzung einzeln geplant, bevor Code entsteht.

**Owner-Legende:** 🤖 Claude (Code/Systeme/Content-Generierung/Text-Entwürfe/Tests/Docs) · 🧑 Sebastian (Lore-Entscheidungen,
Korrektur der Texte, Assets, Playtest-Feedback, Konten/Hosting, Business) · 🤝 gemeinsam (Design/Balance-Feinschliff).
**Kennzeichnung** (wie in `LORE.md`/`STORY.md`): ✅ entschieden · 💡 Vorschlag von Claude · ❓ offen.

> **Stand 2026-12-26.** Phase A (M0–M6) ist mit Platzhaltern fertig: Match, Türme/Kasernen, Helden, Ausrüstung,
> Loot, Editor, Basis, Meta-Loop, Windows-/Android-Demo-Build, 9 Headless-Test-Suiten. Inhaltlich gibt es aber
> nur **Zirael Akt 1 mit 3 von 9 Karten**, 6 Helden, 6 Myrkur-Gegner und 2 Dialoge. Die Lore ist seitdem stark
> gewachsen (`LORE.md`, `STORY.md`, `FACTIONS.md`, `ARTBOOK.md`).
>
> **Aktuelles Ziel (Phase B): Alle drei Feldzüge (Zirael, Gol'dagath, Azar) sind komplett durchspielbar, mit Platzhalter-Grafik.**
> Endgame (Ritual, Schwellenwelt), echte Assets und Monetarisierung/Store-Release kommen danach (Phase C).

**Schwesterprojekt:** `E:\Fork\Eldmyrdur\eldmyrdur` — **gleiches Universum** (Myrkur ist dieselbe Macht).
Systeme wurden von dort kopiert und angepasst (siehe „Übernahme aus Eldmyrdur").

---

## 📌 Design-Fundament (entschieden)

| Bereich | Entscheidung |
|---|---|
| Engine / Darstellung | Godot 4.4, 2D **isometrisch**, `TileMapLayer` + Y-Sorting |
| Renderer | **GL Compatibility** (schwache Android-Geräte, Web-Build als Option offen) |
| Plattform | PC **und** Android parallel, Landscape, Touch-first mit Maus-Parität |
| Repo | Godot-Projekt in `talathons-fall/`, Docs (ROADMAP, STORY, LORE, FACTIONS, ASSETS, ARTBOOK) daneben |
| Content-Format | **`.tres`-Ressourcen** — im Inspector und im Map-/Wellen-Editor bearbeitbar, kein im Code gebautes ContentDB |
| Content-Erstellung | ✅ **Claude erzeugt alle Karten und Wellen** per Generator-Skript (abgesichert über `MapValidator` + Auto-Probelauf), Sebastian feilt im Editor nach. Generatoren überschreiben nie Handarbeit |
| Texte | ✅ **Claude schreibt Entwürfe** aus Roman + `LORE.md`, Sebastian korrigiert. Wo Lore fehlt: 💡-Entwurf oder `[PH]` |
| Universum | Gleiche Welt wie Eldmyrdur; Lore-Bezüge und Cameos erlaubt |
| Kernmechanik | **Blocking** wie Arknights: Gegner bleiben am Blocker stehen, fester Pfad, kein Re-Pathing |
| Platzierung | Kachelbasiert auf markierten Feldern, **auch während der Wellen**, kostet Match-Ressource |
| Vorbereitung | 60 s vor Wellenstart; Wellen sind vorziehbar, keine Zeitstopps dazwischen |
| Rückruf | Held kann zurückgezogen und neu gesetzt werden, **behält seine HP** (Redeploy-Cooldown) |
| Held bei 0 HP | Fällt aus, Schaden **bleibt bis zur bezahlten Heilung** in der Basis; Items/Fähigkeiten können heilen |
| Zielregeln | **Klassenabhängig** als Datenfeld (Matrix) — nicht als Sonderfall im Code |
| Ebenen | Eine Ebene, keine Hoch/Tief-Trennung — Schutz von Fernkampf läuft über die Zielregel-Matrix |
| Truppen | Eigene **und** gegnerische Einheiten aus demselben Datensatz; Quelle: Kaserne, Turm oder Heldenfähigkeit |
| Truppen-Zyklus | Kaserne hält einen Trupp, **kostenloser Respawn** nach Cooldown |
| Fraktionen | Zirael, Gol'dagath, Azar spielbar · Myrkur und der Drache nur Gegner (Drache ggf. später spielbar) · **Zirael ist der erste Feldzug (Demo)** |
| Helden-Tiers | Champion/Legende/Mythos **sind** die Heldenrarität (Items haben eine eigene Item-Rarität) |
| Helden-Erwerb | Story-Belohnungen **+ Anwerben gegen Ingame-Währung in der Basis** — kein Gacha/Summon |
| Helden-Stufen | Stufe 1–5 **nur über Story-Fortschritt**; Veredelung/Verderbnis als zweite Säule |
| Gruppe | Helden-Limit **je Map** als Datenfeld (`hero_limit`), nicht global fest |
| Ausrüstung | Nach Eldmyrdur-Schema (Slots, Rarität, Instanzen mit gerollten Werten, Live-Vorschau) + Loot-Drops nach Maps |
| Story-Struktur | Pro Feldzug 3 Akte, **Seitenwahl** am Ende von Akt 2 → zwei Akt-3-Varianten |
| Maps | **24 Layouts** (Akt 1: 9, Akt 2: 8, Akt 3: 7), pro Fraktion neu geskinnt statt neu gebaut |
| Wellen je Map | Richtwert Akt 1: 5–7, Akt 2: 7–9, Akt 3: 9–12 (Editor-Warnung, kein Fehler) |
| Leben | 3 pro Map, als Modifier offen gehalten |
| Assets | **Flux-Standbilder** + Nachbearbeitung; Bewegung zuerst per Tween (Bob/Lunge/Flash), Spritesheets optional |
| Platzhalter | Neutrale `[PH]`-Inhalte; Grafik aus Eldmyrdur (Gesichter als Medaillon-Token), Iso-Kacheln prozedural |
| Monetarisierung | **Free + Werbung/Unlock**: Demo gratis, Vollversion per Einmal-Kauf, optionale Rewarded Ads (Phase C) |
| PvP | Für v1 **gestrichen**, später asynchron gegen gespeicherte Layouts |
| Ordner | Eldmyrdur-Spiegel: `scripts/{autoload,resources,match,meta,ui,input}`, `scenes/<name>/`, `data/<typ>/*.tres`, `assets/`, `localization/`, `tests/`, `addons/talathon_editor/`; snake_case-Dateien, PascalCase-Klassen |
| Auflösung | 1280×720 Landscape, Stretch `canvas_items`/`expand` (16:9–20:9), Iso-Kachel **128×64** |
| Match-Ressource | **Zeit-Regeneration + Kill-Bonus** (Startguthaben, Rate, Obergrenze und Kopfgeld als Datenfelder) |
| Feldtypen | **Pfad-Felder** (Nahkampf, blocken dort) und **Rand-Felder** (Fernkampf/Support, blocken nie) + Bau-Slots für Türme/Kasernen. Erlaubter Feldtyp ist ein Datenfeld des Helden |
| Rückzug | **35 % Rückerstattung**, Neusetzen zum vollen Preis, Redeploy-Cooldown je Held |
| Zielwahl (eigene) | Blockierte zuerst, dann der am weitesten vorgerückte Gegner; als Prioritäts-Datenfeld erweiterbar |
| Zielregel-Matrix | 5 Gegnerklassen: Nahkampf, Fernkampf/Artillerie, Flieger, Attentäter, **Belagerer** (greift Gebäude an) |
| Kasernen | **Eine Kaserne je Truppentyp**, Sammelpunkt **fix** am nächsten Pfad-Feld |
| Turmfähigkeit | Manuell, Einstellung „automatisch auslösen" |
| Gebäude-Upgrades | Türme **und** Kasernen im Match aufwerten (3 Stufen, Werte je Stufe als Daten: `TowerLevel`, `BarracksLevel`) |
| Blocken | **Stau hinter Helden**: an einem lebenden Helden kommt niemand vorbei; Truppen/Beschwörungen lassen Überzählige vorbei (`holds_line`), Flieger ignorieren Blocken |
| Währungen | **Gold + Material je Fraktion + Energie** (Veredelung/Verderbnis). Zirael-Material: **Ziraels Zorn** |
| Sicherheitsventil | Idle-Gold als Grundeinnahme + langsame Gratis-Regeneration in der Basis + **Mindest-Held** (Starter kehrt nie unter X % HP zurück) |
| Anwerben | Champions kaufbar, Legenden über die Story, **Mythen nur als Story-Finale je Fraktion**; Ritual später (Phase C) |
| Idle | Gold + Heilung ticken offline, Soft-Cap **8 h** |
| Demo-Grenze | **Zirael Akt 1** (Flag im Save) |
| Feldzug-Reihenfolge | ✅ **Nacheinander**: Gol'dagath öffnet mit Ziraels Seitenwahl (Akt 2 fertig), Azar mit der von Gol'dagath. Danach frei wechselbar |
| Wirtschaft je Feldzug | ✅ **Komplett getrennt** (Gold, Material, Helden, Ausrüstung, Truppen-Stufen). Nach allen drei Feldzügen (Phase C) werden Gold + Ausrüstung geteilt |
| Schwierigkeit | ✅ Leicht/Normal jederzeit umschaltbar. **Schwer nur beim neuen Spiel, danach dauerhaft gesperrt** (Warnhinweis). Feldzug auf Schwer geschafft → später **„Schicksalsschlacht"** (extrem schwer, Phase C) |
| Wertung | ✅ **Sterne 1–3 nach Restleben** (3 = kein Leben verloren) |
| Wiederholen | ✅ Geschaffte Karten bringen **50 % Gold/Material** und normale Loot-Chance; Energie, Heldenstufe und Story-Helden nur beim ersten Sieg |
| Siegbedingungen | ✅ Datenfeld je Karte: alle Wellen (Standard), **X Sekunden überleben**, **Boss besiegen** |
| Bosse | ✅ **Phasen (HP-Schwellen) + 2–3 Fähigkeiten aus einem Baukasten** (Diener beschwören, Flächenschlag, Schild, Sprung über Blocker, Raserei), HP-Leiste + Ansage. **Boss-Leak = sofort verloren** |
| Zwischensequenzen | ✅ **Bild-Panels + Dialog** (Bild-IDs aus `ARTBOOK.md` §2, bis dahin Farbfläche), vor der Karte, nach dem Sieg, mitten im Match (pausiert) und an Akt-Grenzen; überspringbar |
| Kampagnenkarte | ✅ **Gezeichneter Weg** je Akt mit Stationen, Sternen, Boss-Symbol und Gabelung zur Seitenwahl |
| Tutorial | ✅ **Prolog `zir_p_00` = Tutorial-Karte** (Lorin mit voller Macht + Thorgrimm, dann greifen die Siegel) |
| Heil-Tränke | ✅ Loot/Kauf; heilen in der Basis, **bis zu 2 im Loadout** für den Einsatz im Match |
| Gegner-Traits | ✅ **Baukasten aus 8 Eigenschaften** (Zerfall, Heilaura, Gepanzert, Regeneration, Brand, Totenruf, Getarnt, Raserei) als Datenfeld je Einheit |
| Gegner-Roster | ✅ Je Gegnerfraktion **5 Basis-Einheiten (eine je Zielklasse) + 2–3 Elite ab Akt 2/3 + Bosse**; Helden der Spielfraktionen treten als **benannte Bosse** auf |
| Gegner-Wissen | ✅ **Info beim Antippen + Bestiarium** in der Basis, erst nachdem ein Gegnertyp einmal besiegt wurde; gilt für alle Feldzüge gemeinsam |
| Layouts | ✅ **Handentworfen als Daten** (je Story-Beat), Akt 3 nutzt **dieselben 7 Layouts** für beide Varianten |
| Story-Quelle | Roman **„Die Drachenkriege: Sonnenfinsternis"** (Band 1 von 7) = Grundspiel; je Fraktion ein Erzählstrang (Zirael: Thorgrimm/Egon/Liliana/Lorin · Norden: Illya · Süden: Ardavan vs. Harkim). **Band 2+ als DLC.** Details: `LORE.md` |
| Welt & Mächte | **Talathon = der Planet.** **Myrkur** = Herrscher der „Götter", Finsternis, die als Licht erscheint (Myrks aus dem Schwarzen Wasser gehören dazu). **Der Drache** = Chaos + Feuer, eigene Fraktion |
| Andere Seite | ✅ Nach dem Finale der gewählten Seite öffnet sich **auch die andere Akt-3-Variante** im selben Spielstand |
| Helden, die gehen | ✅ Zirael: Egon geht bei Chaos, Liliana und Etrusial bei Finsternis. Umgesetzt je Karte (`WaveSet.absent_heroes`), Ausrüstung kommt ins Inventar zurück |
| Testen | ✅ **Entwickler-Schalter** in den Einstellungen, nur in Debug-Builds (Vollversion, Karte abschließen) |
| Seitenwahl-Rahmung | **Finsternis vs. Chaos**: Veredelung = Avatar/Sklave der „Götter", Verderbnis = Bund mit dem Drachen. Gilt für alle Feldzüge |
| Mythen | Zirael: Lorin Rin · Norden: Illya · Süden: Ardavan |
| Schreibweise | Wie im Roman: **Zirael**, **Gol'dagath**, Azar (IDs `zir_`, `gol_`, `aza_`; bestehende IDs wie `zireal` bleiben) |

**Architektur-Konsequenzen:** Ein Level = `MapLayout` (fraktionsneutral, geteilt, Tileset-Referenz) + `WaveSet`
(Wellen, Gegnerfraktion, Belohnungen, Akt). Einheiten-Darstellung über `UnitVisual` (Standbild + Tweens,
automatisch `SpriteFrames`, sobald hinterlegt) — echte Grafik kann einzeln nachgeliefert werden, ohne Code zu ändern.

## 🔁 Übernahme aus Eldmyrdur (erledigt)
Quelle: `E:\Fork\Eldmyrdur\eldmyrdur`, Strategie **kopieren und anpassen** (kein gemeinsames Addon). Übernommen:
Save/Load (versioniert), SceneRouter, Settings, AudioManager + Busse, Dialogsystem, Lokalisierung inkl. Content-Test,
Roster/Team, Ausrüstung (jetzt mit gerollten Werten), Loot (als Ressource), Progression, Veredelung/Verderbnis,
Seitenwahl, `fx.gd`/`ui_theme.gd`, Test-Harness. **Nicht übernommen:** kartenbasierter Energiekampf, Beschwörung,
Splitter-Fusion, im Code gebautes `ContentDB`, Fraktale/Endlos-Runs.

---

## ✅ Phase A — Fundament & Demo-Systeme (M0–M6)
*Alle 🤖-Aufgaben erledigt, mit Platzhalter-Content. Offene Reste sind unten in Phase B bzw. den Tracks einsortiert.*
- **M0 Fundament:** `project.godot` (Compatibility, Landscape, Stretch), Autoloads, Resource-Klassen, Save/Load, Loc DE/EN, `InputRouter`, Test-Harness, `CLAUDE.md`, Umzug nach `talathons-fall/`.
- **M1 Iso-Grid:** `TileMapLayer` + Y-Sorting, Kachelpfade (Diagonal-Regel im Validator), Kamera Pan/Zoom, `UnitVisual`, Perf-Szene.
- **M2 Kampfkern:** Match-Ressource, `hero_limit`, Blocking, Zielregel-Matrix (per Test vollständig), Reichweiten-Muster, Rückruf mit HP-Erhalt, Wellen-Runner (Vorziehen, Leaks, 3 Leben, 1×/2×), Headless-Tests.
- **M3 Türme/Kasernen/Truppen:** Turm-Slots + Fähigkeiten, Kasernen mit Respawn, Beschwörungen, teamneutrale Einheiten, Gebäude-Upgrades (3 Stufen), Stau-Blocken.
- **M4 Helden/Ausrüstung/Loot:** Klassen + Tiers, aktive Fähigkeiten, persistente HP, Ausrüstung mit gerollten Werten, Loot-Tabellen, Stufen 1–5, Veredelung/Verderbnis, Helden-Screen.
- **M5 Editor:** Karten- und Wellen-Editor-Plugin, Validierung, Schnelltest, `docs/EDITOR.md`.
- **M6 Meta-Loop → Demo:** Kontinent-Basis mit Städten, Heilung, Anwerben, Idle-Ertrag, Loadout, Hub-Dialoge, Windows-/Android-Demo-Build (APK debug-signiert).

---

## 🎯 Phase B — Content-komplett mit Platzhaltern (aktuelles Ziel)
*Reihenfolge = empfohlene Bearbeitung. M7 ist das Werkzeug für alles danach und wird zuerst einzeln geplant.*

## 🧰 M7 — Content-Werkzeuge & Systemlücken
*Ziel: Alles, was die Feldzüge brauchen, existiert als System; Karten und Wellen entstehen per Generator statt per Hand.
Entscheidungen siehe Design-Fundament (2026-12-26).*
- [x] 🤖 **7.1 Doku:** Entscheidungen in ROADMAP/STORY/FACTIONS eingetragen.
- [x] 🤖 **7.2 Save & Meta:** Wirtschaft je Feldzug (Migration alter Spielstände nach Zirael), Schwierigkeit (Schwer gesperrt), Sterne, Wiederholungs-Belohnung (50 %), Feldzug-Freischaltung über die Seitenwahl.
- [x] 🤖 **7.3 Match-Systeme:** Siegbedingungen (alle Wellen / überleben / Boss), Boss-Phasen + Fähigkeiten-Baukasten + HP-Leiste, Boss-Leak = Niederlage, Ereignis-Dialoge mitten im Match, Heil-Tränke (2 im Loadout), Sterne am Matchende.
- [x] 🤖 **7.4 Story-Präsentation:** Cutscene-Szene (Bild-Panels + Dialog) vor/nach Karten und an Akt-Grenzen, Kampagnenkarte als gezeichneter Weg, Hauptmenü mit Schwierigkeits- und Feldzugwahl.
- [x] 🤖 **7.5 Tutorial-Prolog `zir_p_00`:** Tutorial-Schritte als Daten + Overlay, Lorin als Gast-Held, überspringbar.
- [x] 🤖 **7.6 Content-Werkzeuge:** `tools/gen_campaign.gd` mit 24 handentworfenen Layouts, Wellen-Generator (Archetypen × Budget-Kurve), Balance-Bericht aus `content_sim_test`, prozedurale Platzhalter-Token, Tilesets je Fraktion. **Nachweis:** Zirael Akt 1 mit 9 Karten neu erzeugt.
- [x] 🤖 Headless-Tests für alles Neue (`campaign_test`, Boss/Tutorial/Trank/Feldzug-Tests, Balance-Bericht).
- [ ] 🧑 Prolog und Akt 1 anspielen: Tutorial verständlich? Texte (💡-Entwürfe) passend? Thorgrimm im Prolog ok?
- *Done:* Neues Spiel → Schwierigkeit → Prolog-Tutorial → Kampagnenkarte → Zirael Akt 1 (9 Karten mit Intro/Outro, Boss mit Phasen, Sterne). Alle 24 Layouts bestehen den Validator, alle Tests sind grün.

## 👹 M8 — Gegner-Roster ✅
*Ziel: Jeder Feldzug hat glaubwürdige Feinde, die die ganze Zielregel-Matrix abdecken.*
- [x] 🤖 **Trait-Baukasten** (`UnitTrait`, 8 Eigenschaften) in `MatchSim` mit Darstellung (Tarnung durchscheinend, Brand orange).
- [x] 🤖 **`EnemyRoster`** als Daten (`data/rosters/`), Elite-Einheiten im Wellen-Generator ab `min_act` (Kosten × `threat`).
- [x] 🤖 **Myrkur nach Band 1** umgedeutet (IDs bleiben): Myrk, Schleimwerfer, Diener des Lichts, Schemen, Großer Myrk; Elite Myrk-Brut, Lichtpriester, Tiefen-Myrk; Bosse Herold des Lichts, Myrk-Fürst.
- [x] 🤖 **Drachen-Fraktion `drc_`**: `drc_imp`/`drc_demon_lord` umgezogen, dazu Glutspeier, Drachenkind, Splitterträger, Feuerbrut, Erwachter Splitter, Höllenhund; Bosse Mak'gorax, Surt.
- [x] 🤖 **Spielbare Fraktionen als Gegner**: Gol'dagath-Clans (Bosse Feuerkopf, Grom, Iskor) und Heer von Zireal (Landwehr statt Spieler-Fußsoldat; Bosse Thorgrimm, Egon, Lorin).
- [x] 🤖 **Azar-Feinde**: Harkims Erweckte, Palastwache, Totenbeschwörer; Harkim als Boss mit Splitter-Phase.
- [x] 🤖 **Gegner-Wissen**: Info beim Antippen, Bestiarium, Spielstand v3 (`known_enemies`).
- [x] 🤖 Test: Jedes Roster deckt alle 5 Zielklassen ab, hat Bosse mit Phasen, jeder Trait wird genutzt.
- [x] 🤝 Erste Werte über die Roster-Probe im Balance-Bericht justiert (Klingenläufer, Landwehr, Templer). Absolute Akt-2/3-Balance folgt in M9.
- [ ] 🧑 Namen und Beschreibungen der Gegner prüfen (💡-Entwürfe in `text.csv`, Übersicht in `FACTIONS.md`).
- *Done:* Fünf Gegner-Roster (Myrkur, Drache, Gol'dagath, Zireal, Harkim) mit Loc-Entwürfen und Platzhalter-Token.

## 📖 M9 — Feldzug Zirael komplett ✅
*Ziel: Zirael ist von Akt 1 bis zu beiden Akt-3-Enden durchspielbar.*
- [x] 🤖 **Systeme**: Tauchen, Seelenklinge, Lilianas Wachstum und Überladung, abwesende Helden (`WaveSet.absent_heroes`), Boss-Verwandlung und -Flucht, zweite Seite nach dem Finale, Spielstand v4 (Klingenruferin erstattet), Entwickler-Schalter in den Einstellungen (nur Debug-Build).
- [x] 🤖 **Helden und Bosse**: `zir_liliana`, `zir_etrusial`, Lorin mit Tauchen; Drachenfrau → Leviathan, Leviathan, Etrusial, Ascharam, Lorin auf der Seite des Drachen (`drc_boss_lorin`). Klingenruferin gestrichen.
- [x] 🤖 **Akt 2 (8 Karten) und Akt 3 in zwei Varianten (je 7)** aus `gen_campaign.gd` (Akte als Daten), Etrusial als Gast in Akt 1, Verwandlungsenergie für 4 Helden je Seite.
- [x] 🤖 ✅ Egon (Legende) schließt sich erst nach `zir_a1_09` an (wie im Roman).
- [x] 🤖 **Texte**: Intro und Outro für alle 31 Karten, Akt-Szenen, Seitenwahl, Boss-Dialoge, 8 Gespräche in 4 Städten (Lassau, Feldlager, Samron, Senatsviertel). Struktur in `tools/campaign_story.gd`, Texte in `text.csv`.
- [x] 🤖 **Balance**: Der Referenz-Bot spielt mit Gästen, Ausrüstung, Stufen und Verwandlungen des jeweiligen Akts und gewinnt alle 32 Karten. Der Bericht zeigt Gold gegen Heilkosten.
- [x] 🤖 **Regelfehler behoben**, die Matches endlos machten: Schützen rücken nach 12 s vor (`TargetRule.stand_time`), ein freier Linienhalter nimmt auch zu schwere Gegner an, Bosse rufen nur begrenzt Nachschub (`BossAbility.max_alive`).
- [ ] 🧑 Akt 2 und beide Enden anspielen, Texte korrigieren (alle Entwürfe 💡), Schwierigkeit einschätzen (der Bot holt überall 3 Sterne).
- *Done:* Zirael ist auf PC durchspielbar, beide Enden sind erreichbar. Android-Build folgt in M12.

## ❄️ M10 — Feldzug Gol'dagath ✅
*Ziel: Zweiter Feldzug auf denselben 24 Layouts, eigenes Spielgefühl.*
- [x] 🤖 **Systeme**: Feuerblut (`blood_rage`), Dracul-Form mit Aufladung durch Kills (`AbilityKind.FORM`, `charge_kills`), mehrere Bosse je Karte mit eigener Leiste, Gegnerstärke je Karte (`WaveSet.enemy_strength`), Seitenwahl-Texte je Feldzug, Spielstand v5.
- [x] 🤖 **Fraktion**: Material *Myrk-Augen*, 4 Städte, 2 Kasernen, 2 Türme, 3 eigene Gegenstände. Öffnet mit Ziraels Seitenwahl.
- [x] 🤖 **Helden**: Grom (Starter), Iskor, Reithur, Thora, Fala, Arnora, **Illya (Mythos)**.
- [x] 🤖 **31 Karten** mit beiden Akt-3-Seiten, neue Bosse (Arnora, Blutsonne, Regin, Reithur, Fala, Lorin, Hauptmann Thorgrimm). Generator für mehrere Feldzüge (`tools/campaign_gol.gd`).
- [x] 🤖 **Texte** DE und EN: Intro und Outro je Karte, Akt-Szenen, Boss-Dialoge, 8 Gespräche in der Basis.
- [x] 🤖 **Balance beider Feldzüge angehoben**: Akt 2 und 3 über die Stärke der einzelnen Gegner (bis 2,0×). Mehr Gegner allein machten es kaum schwerer, weil sie Beute bringen. Der Bot gewinnt alle 63 Karten, meist weiter mit 3 Sternen: Zwischen „ohne Verlust" und „verloren" liegt bei ihm nur ein schmaler Bereich.
- [ ] 🧑 Texte korrigieren, beide Enden anspielen, Schwierigkeit einschätzen (gesammelt nach M12).
- *Done:* Gol'dagath ist vom Anfang bis zu beiden Enden durchspielbar und fühlt sich anders an als Zirael.

## 🔥 M11 — Feldzug Azar ✅
*Ziel: Dritter Feldzug auf denselben 24 Layouts, eigenes Spielgefühl.*
- [x] 🤖 **Systeme**: Feuergeister aus eigenen Gefallenen (`WaveSet.spirit_*`), Brand der Spielerseite, Gäste, die mitten im Match eintreffen (`WaveData.guests_arrive`, `WaveSet.secret_arrival`), Spielstand v6.
- [x] 🤖 **Fraktion**: Material *Feuergeist-Glut*, 4 Städte, 2 Kasernen, 2 Türme, 3 eigene Gegenstände. Öffnet mit der Seitenwahl von Gol'dagath.
- [x] 🤖 **Helden**: Ibraham (Starter), Shanyi, Kevthar, Nadarin, Azagor, Etrusial, Liliana, **Ardavan (Mythos)**.
- [x] 🤖 **31 Karten** mit beiden Akt-3-Seiten, die Alar als Elite, neue Bosse (Knochenfürst, Sahir, Prinz, Azagor, Kevthar, Harkim an der Küste).
- [x] 🤖 **Texte** DE und EN: Intro und Outro je Karte, Akt-Szenen, Kampf-Dialoge, 8 Gespräche in der Basis. Nachträge in Zirael und Gol'dagath (Thorgrimm und Arnora, Lilianas Vater).
- [x] 🤖 **Balance**: Der Bot gewinnt alle 94 Karten. Geister sieht er in Akt 1 kaum (0–3 je Karte), weil dort wenig fällt.
- [x] 🧑 Süd-Lore entschieden (sieben Fragerunden).
- [ ] 🧑 Texte korrigieren, beide Enden anspielen, Schwierigkeit einschätzen (gesammelt nach M12).
- *Done:* Azar ist vollständig durchspielbar.

## ✨ M12 — Feature-komplett & Politur
*Ziel: Das Spiel ist mit Platzhalter-Grafik „fertig" und an Tester:innen gebbar.*
- [ ] 🤖 Balance-Durchlauf aller 72+ Karten über den Sim-Bericht, Ökonomie-Kurve je Feldzug.
- [ ] 🤖 **Audio-Platzhalter**: Musik je Szene/Akt/Boss, SFX für Treffer, Tod, Setzen, Fähigkeiten, UI (lizenzfrei, Liste in `MUSIC.md`).
- [ ] 🤖 Epilog (fraktionsübergreifend, Yskaria/Lorin), Credits, Abschluss-Freischaltungen.
- [ ] 🤖 EN-Lokalisierung aller Entwürfe, Loc-Test grün.
- [ ] 🤖 Save-Migration über alle Phase-B-Formatänderungen getestet (alter Demo-Spielstand lädt).
- [ ] 🤖 Einstellungen vervollständigen (Lautstärken, Auto-Fähigkeiten, Tempo-Standard, Hinweise an/aus).
- [ ] 🤖 Performance-Budget in `CLAUDE.md` eintragen; Windows- und Android-Builds aktualisieren.
- [ ] 🧑 Performance auf dem **alten Android-Testgerät** messen (`scenes/perf_test`, aus M1/M3 offen).
- [ ] 🧑 Playtest auf PC und Handy, Feedback zu Spielgefühl und Ökonomie (aus M2/M6 offen); Demo an Tester:innen geben.
- *Done:* Alle drei Feldzüge sind vom Anfang bis zu beiden Enden spielbar, alle Tests sind grün, die Builds laufen auf PC und dem Testgerät.

---

## 🌌 Phase C — Danach (bewusst nicht im aktuellen Ziel)
- **Echte Assets:** Asset-Pipeline festzurren (Flux-Standbild je Einheit, Freistellen, Ablagepfade, Referenz-Einheit als Stiltest — aus M1 offen), dann Rosters, Tilesets und Cutscenes nach `ASSETS.md`/`ARTBOOK.md`. Dank `UnitVisual` und Texturfeldern nur Verdrahtung, kein Umbau.
- **Ritual & Endgame:** Verschmelzung Champion → Legende → Mythos; Schwellenwelt (Endlosmodus gegen Myrkur, Skalierung, Score); Verteidigungs-Layout serialisierbar (Vorbereitung auf asynchrones PvP).
- **Monetarisierung & Release:** Unlock-Kauf (Google Play Billing) + Rewarded Ads hinter einer Schnittstelle (PC läuft ohne), Release-Keystore, Store-Konten, Store-Assets, Datenschutzerklärung; Key Art, Poster, Social Media nach `ARTBOOK.md` §3–4. ⚠️ Plugins früh mit Compatibility-Renderer prüfen.
- **DLC:** Romanbände 2–7, ggf. spielbarer Drache, Alyria.

## ❓ Offene Entscheidungen
- 🤝 Konkrete Zahlen: Startguthaben, Regeneration, Kosten je Tier, Cooldowns, Preise, Idle-Rate — Platzhalterwerte stehen in den `.tres`-Daten, Justierung über den Balance-Bericht und Playtests. *(M8–M12)*
- 🤝 Ritual-Details und Rewarded-Ads-Belohnungen *(Phase C)*.
- Lore-Fragen (Uktrasul, Airis, Aussehen für Bilder …): `LORE.md` §9.

## 🔄 Querschnitt-Tracks (laufen parallel)
- **Lore & Story** 🧑 entscheidet offene Fragen in `LORE.md` §9; 🤖 überträgt sie in `STORY.md`/`FACTIONS.md` und die Text-Entwürfe.
- **Texte** 🤖 schreibt Entwürfe direkt in `localization/text.csv` (DE, EN folgt in M12); 🧑 korrigiert. Ungeprüfte Entwürfe bleiben in `STORY.md` als 💡 markiert.
- **Assets** 🧑 darf jederzeit Bilder liefern (`ASSETS.md`, `ARTBOOK.md`); 🤖 verdrahtet sie. Kein Blocker für Phase B.
- **Performance** 🤖 hält das Einheiten-Budget im Blick (Bosse + Beschwörungen + Horden), 🧑 misst auf dem Testgerät.
- **Balancing** 🤝 bei jedem neuen Inhalt, gestützt auf den Sim-Bericht.
- **Tests** 🤖 jede neue Mechanik headless absichern; generierter Content muss Validator und Probelauf bestehen.

## ⚠️ Hauptrisiken
1. **Content-Menge.** 24 Layouts × 3 Feldzüge (+ Akt-3-Varianten) sind rund 90 Wellensets. Gegenmaßnahme: Generator + Validator + Sim-Bericht (M7) statt Handarbeit — Qualität entsteht durch Nachfeilen der Schlüsselkarten.
2. **Generierte Gleichförmigkeit.** Generierte Karten fühlen sich schnell gleich an. Gegenmaßnahme: handverlesene Archetypen statt reinem Zufall, Bosskarten und Story-Karten gezielt nachbearbeiten.
3. **Mobile-Budget.** Blocking + Kasernen + Horden + Boss-Beschwörungen erzeugen viele gleichzeitige Einheiten. Die Messung auf dem Testgerät fehlt noch — spätestens vor M12 nachholen.
4. **Attrition-Sackgasse.** Persistente HP + dünne Heldenbank + knappe Währung können Spieler feststecken lassen. Sicherheitsventil steht; der Balance-Bericht prüft, ob jeder Akt mit dem Starter-Roster schaffbar bleibt.
5. **Lore-Lücken.** Blockieren nicht: Claude schreibt 💡-Entwürfe, die IDs bleiben, Texte werden später ersetzt.
6. **Asset-Konsistenz (Phase C).** Tween-first-Darstellung, Referenzbilder + Seeds je Fraktion, `SpriteFrames` nur, wo es sich lohnt.

## 🙋 Wo ich (Claude) deinen Input brauche
| Wann | Was | Form |
|---|---|---|
| M9 | Zirael anspielen (Einstellungen → [Entwickler]), Texte korrigieren | direkt in `localization/text.csv` oder als Anmerkung |
| M10 | Korrektur der Gol'dagath-Texte | Antworten / Anmerkungen |
| M11 | Korrektur der Azar-Texte, OK zu den 💡-Namen (Städte, Sahir) | Antworten / Anmerkungen |
| M12 | Messung auf dem alten Handy, Playtest-Feedback, Tester:innen | Zahlen + Notizen |
| laufend | Lore-Antworten, gern auch Bilder | `LORE.md` / `ASSETS.md` |
