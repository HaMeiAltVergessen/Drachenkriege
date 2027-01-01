# Talathons Fall: The Dragonwars — Roadmap

Lebendes Planungsdokument und **Single Source of Truth** für die Projektrichtung.
Wird beim Abarbeiten gepflegt: erledigte Punkte abhaken, Neues ergänzen. Größere Meilensteine
werden vor der Umsetzung einzeln geplant, bevor Code entsteht.

**Owner-Legende:** 🤖 Claude (Code/Systeme/Content-Generierung/Text-Entwürfe/Tests/Docs) · 🧑 Sebastian (Lore-Entscheidungen,
Korrektur der Texte, Assets, Playtest-Feedback, Konten/Hosting, Business) · 🤝 gemeinsam (Design/Balance-Feinschliff).
**Kennzeichnung** (wie in `LORE.md`/`STORY.md`): ✅ entschieden · 💡 Vorschlag von Claude · ❓ offen.

> **Stand 2026-12-31.** Phase A und B sind fertig: alle drei Feldzüge (94 Karten, DE und EN, beide Enden) und das Endgame (M13) sind durchspielbar.
> In Arbeit ist **M14, echte Assets**. Die Demo (Prolog, Zirael Akt 1) hat alle Feldfiguren, Gebäude und Kacheln, ihr fehlen noch Schlüsselbilder.
> Zirael Akt 2 hat seine Feldfiguren. 28 von 29 Porträts sind gemalt.
>
> **Danach:** Playtest → Rest von M14 → Schicksalsschlacht → **M15** Monetarisierung und Release.
> ✅ Das Spiel bleibt bewusst klein. Es ist das **Fundament** für die nachfolgenden Spiele, es gibt **kein DLC**.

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
| Assets | **Spielgrafik aus Blender** (`art_source/`, gemalter Stil, stehende Figuren, ein Standbild je Figur + Tweens), **Porträts und Story-Bilder mit Nano Banana**, Korrekturen in Krita. Zwischensequenzen: Schlüsselbilder zuerst, der Rest leiht sich Ausschnitte. Aufteilung in `ASSETS.md` |
| Platzhalter | Laufen neben echter Grafik weiter. Neutrale `[PH]`-Inhalte; Grafik aus Eldmyrdur (Gesichter als Medaillon-Token), Iso-Kacheln prozedural |
| Monetarisierung | **Free + Werbung/Unlock**: Demo gratis, Vollversion per Einmal-Kauf, optionale Rewarded Ads (M15) |
| PvP | ✅ **Gestrichen**, auch die Vorbereitung (serialisierbares Layout). Das Spiel bleibt klein |
| Ordner | Eldmyrdur-Spiegel: `scripts/{autoload,resources,match,meta,ui,input}`, `scenes/<name>/`, `data/<typ>/*.tres`, `assets/`, `localization/`, `tests/`, `addons/talathon_editor/`; snake_case-Dateien, PascalCase-Klassen |
| Auflösung | 1280×720 Landscape, Stretch `canvas_items`/`expand` (16:9–20:9), Iso-Kachel **128×64** |
| Match-Ressource | **Zeit-Regeneration + Kill-Bonus** (Startguthaben, Rate, Obergrenze und Kopfgeld als Datenfelder) |
| Feldtypen | **Pfad-Felder** (Nahkampf, blocken dort) und **Rand-Felder** (Fernkampf/Support, blocken nie) + Bau-Slots für Türme/Kasernen. Erlaubter Feldtyp ist ein Datenfeld des Helden |
| Rückzug | **35 % Rückerstattung**, Neusetzen zum vollen Preis, Redeploy-Cooldown je Held |
| Abriss | Gebäude lassen sich jederzeit abreißen (Auswahlfenster, zweimal tippen): **35 % von Bau und Ausbau** zurück, Bauplatz sofort frei, Truppen der Kaserne ziehen mit ab |
| Zielwahl (eigene) | Blockierte zuerst, dann der am weitesten vorgerückte Gegner; als Prioritäts-Datenfeld erweiterbar |
| Zielregel-Matrix | 5 Gegnerklassen: Nahkampf, Fernkampf/Artillerie, Flieger, Attentäter, **Belagerer** (greift Gebäude an) |
| Kasernen | **Eine Kaserne je Truppentyp**, Sammelpunkt **fix** am nächsten Pfad-Feld |
| Turmfähigkeit | Manuell, Einstellung „automatisch auslösen" |
| Heldenstufen im Match | ✅ Drei Stufen wie bei Türmen, Stufe 3 mit eigenem passivem Bonus (`FACTIONS.md`). Rückzug kostet die Stufen |
| Gebäude-Upgrades | Türme **und** Kasernen im Match aufwerten (3 Stufen, Werte je Stufe als Daten: `TowerLevel`, `BarracksLevel`) |
| Blocken | **Stau hinter Helden**: an einem lebenden Helden kommt niemand vorbei; Truppen/Beschwörungen lassen Überzählige vorbei (`holds_line`), Flieger ignorieren Blocken |
| Währungen | **Gold + Material je Fraktion + Energie** (Veredelung/Verderbnis). Zirael-Material: **Ziraels Zorn** |
| Sicherheitsventil | Idle-Gold als Grundeinnahme + langsame Gratis-Regeneration in der Basis + **Mindest-Held** (Starter kehrt nie unter X % HP zurück) |
| Anwerben | Champions kaufbar, Legenden über die Story, **Mythen nur als Story-Finale je Fraktion**; das Ritual (M13) hebt Champions und Legenden im Rang |
| Idle | Gold + Heilung ticken offline, Soft-Cap **8 h** |
| Demo-Grenze | **Zirael Akt 1** (Flag im Save) |
| Feldzug-Reihenfolge | ✅ **Nacheinander**: Gol'dagath öffnet mit Ziraels Seitenwahl (Akt 2 fertig), Azar mit der von Gol'dagath. Danach frei wechselbar |
| Wirtschaft je Feldzug | ✅ **Komplett getrennt** (Gold, Material, Helden, Ausrüstung, Truppen-Stufen). Nach dem Epilog wird alles zu einem gemeinsamen Bestand (M13), Teams bleiben je Feldzug |
| Schwierigkeit | ✅ Leicht/Normal jederzeit umschaltbar. **Schwer nur beim neuen Spiel, danach dauerhaft gesperrt** (Warnhinweis). Feldzug auf Schwer geschafft → später **„Schicksalsschlacht"** (vierte Schwierigkeit, nach M14) |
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
| Story-Quelle | Roman **„Die Drachenkriege: Sonnenfinsternis"** (Band 1 von 7) = Grundspiel; je Fraktion ein Erzählstrang (Zirael: Thorgrimm/Egon/Liliana/Lorin · Norden: Illya · Süden: Ardavan vs. Harkim). **Kein DLC**, Teil 2 wird ein eigenes Spiel. Details: `LORE.md` |
| Welt & Mächte | **Talathon = der Planet.** **Myrkur** = Herrscher der „Götter", Finsternis, die als Licht erscheint (Myrks aus dem Schwarzen Wasser gehören dazu). **Der Drache** = Chaos + Feuer, eigene Fraktion |
| Andere Seite | ✅ Nach dem Finale der gewählten Seite öffnet sich **auch die andere Akt-3-Variante** im selben Spielstand |
| Helden, die gehen | ✅ Zirael: Egon geht bei Chaos, Liliana und Etrusial bei Finsternis. Umgesetzt je Karte (`WaveSet.absent_heroes`), Ausrüstung kommt ins Inventar zurück |
| Testen | ✅ **Entwickler-Schalter** in den Einstellungen, nur in Debug-Builds (Vollversion, Karte abschließen) |
| Seitenwahl-Rahmung | **Finsternis vs. Chaos**: Veredelung = Avatar/Sklave der „Götter", Verderbnis = Bund mit dem Drachen. Gilt für alle Feldzüge |
| Mythen | Zirael: Lorin Rin · Norden: Illya · Süden: Ardavan |
| Spielstände | ✅ **3 Plätze** (Spielstand v7), sicher geschrieben mit `.bak`. Der Kaufstatus liegt getrennt im Profil (`Unlock`) |
| Epilog | ✅ Einmal nach allen drei Feldzügen (je eine Seite), Narben je nach gewählten Seiten, danach Credits. Schaltet die **Chronik** frei (gesehene Szenen erneut ansehen) |
| Testversionen | ✅ Demo **und** Vollversion, je Windows und Android |
| Schwellenwelt | ✅ Endlosmodus an der **Spalte bei Thorg i dalkum**, offen nach dem Epilog. Helden aller Fraktionen gemischt, volle LP, kein Schaden bleibt, feste Schwierigkeit, Bestmarke nur lokal |
| Segen | ✅ Nach jedem Boss (alle 5 Wellen) einer aus drei, von **Eldur** oder **Galdur**. Ab 3 derselben Macht *Gunst*, bei 3 + 3 das *alte Bündnis* |
| Ritual | ✅ **Aufstieg** Champion → Legende → Mythos in Galdurs Zitadelle, geführt von St. Ohmear. Kostet **Leerenkristalle**, Gold und Material. Werte, stärkere Fähigkeit, beim Mythos eine neue eigene. Lorin, Illya und Ardavan sind schon die Spitze. Doppelfiguren (Etrusial, Liliana) steigen gemeinsam auf |
| Credits | ✅ Texte: Sebastian und Claude gemeinsam |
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
- [x] 🤖 **Drachen-Fraktion `drc_`**: `drc_imp`/`drc_demon_lord` umgezogen, dazu Glutspeier, Wyver, Az Ar Gull, Feuerbrut, Ke Baché, Höllenhund (Namen seit M14); Bosse Mak'gorax, Surt.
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
- [x] 🤖 **12.1 Doku**: neuer Zuschnitt M12–M15, neue Lore (drei Mächte, Noron, Dämonen, Schwert des Drachen).
- [x] 🤖 **12.2 Spielstände**: 3 Plätze, sicheres Schreiben mit `.bak`, Kaufstatus im Profil (`Unlock`), Spielstand v7.
- [x] 🤖 **12.3 Ablauf und Handy**: Zurück-Taste, Pause im Hintergrund, Outro auch bei „Nochmal", Tempo-Standard, Schadenszahlen, Version im Menü.
- [x] 🤖 **12.4 Epilog, Credits, Chronik.**
- [x] 🤖 **12.5 Ton**: alle 11 Stücke aus Eldmyrdur verteilt, SFX im Kampf, Wunschliste für neue Musik in `MUSIC.md`.
- [x] 🤖 **12.6 Bilder-Anschluss**: Bilder werden über Dateiname und Ordner erkannt, Liste der fehlenden.
- [x] 🤖 **12.7 Balance und Ökonomie**: Bot auf Leicht, Normal und Schwer, Ökonomie-Bericht je Akt.
  Ergebnis: Leicht und Normal 94 von 94, Schwer 62 von 94 (Bot spielt mit akt-typischer Ausrüstung, ohne Truppenausbau und Tränke). Heilung kostet 0,08 statt 0,1 Gold je HP. Dünn bleibt Azar Akt 2, Material ist reichlich da.
- [x] 🤖 **12.8 Leistung und Builds**: fester Messlauf, Demo und Vollversion für Windows und Android, `docs/PLAYTEST.md`.
- [x] 🤖 EN-Lokalisierung aller Entwürfe (schon in M9–M11 mitgeschrieben), Loc-Test grün.
- [x] 🤖 **12.9 Leistungspause (31.12.2026)**: Regeln im festen Takt, schnellere Warteschlange, Zahlen und Ringe gebündelt, Bilder vor dem Kampf geladen und danach freigegeben, Speicherleck gefallener Einheiten behoben, Bilddateien um drei Viertel kleiner. Messwerte in `CLAUDE.md`.
  - 💡 Später: 32-Bit-Teil der Android-Datei weglassen (rund 27 MB), wenn das Testhandy 64 Bit hat · Demo ohne Inhalte der Vollversion (vor der öffentlichen Demo) · Bilder im Grafikspeicher komprimieren, nur falls das Handy knapp wird · Musikformat festlegen, bevor viele Suno-Stücke kommen · Release-Builds und `rcedit` (M15).
- [ ] 🧑 Performance auf dem **alten Android-Testgerät** messen (Hauptmenü → Leistungstest).
- [ ] 🧑 Playtest auf PC und Handy nach `docs/PLAYTEST.md`, Texte korrigieren; Demo an Tester:innen geben.
- *Done:* Alle drei Feldzüge samt Epilog sind spielbar, alle Tests sind grün, die Builds laufen auf PC und dem Testgerät.

---

## 🌌 M13 — Schwellenwelt, Ritual und geteilte Wirtschaft
*Ziel: ein Grund, nach dem Epilog weiterzuspielen. Epilog → Schwellenwelt → Leerenkristalle → Ritual → stärkere Helden → tiefer hinab.
Die Balance der Feldzüge bleibt unangetastet.*
- [x] 🤖 **13.1 Aufräumen und Doku**: Name in den Credits, Dämonen-Texte, neue Lore (Zitadelle, St. Ohmear).
- [x] 🤖 **13.2 Geteilte Wirtschaft**: nach dem Epilog ein gemeinsamer Bestand, Spielstand v8, Entwickler-Knopf „Endgame öffnen".
- [x] 🤖 **13.3 Schwellenwelt**: endlose Karte an der Spalte, gemischte Teams, Boss alle 5 Wellen, Leerenkristalle, Bestmarke.
- [x] 🤖 **13.4 Segen** von Eldur und Galdur nach jedem Boss, Gunst ab 3, altes Bündnis bei 3 + 3.
- [x] 🤖 **13.5 Ritual**: Champion → Legende → Mythos, 17 neue Fähigkeiten.
- [x] 🤖 **13.6 Oberfläche und Geschichte**: Schwellenwelt, Zitadelle, Auftakt, Myrkurs Stimme, erstes Ritual.
- [x] 🤖 **13.7 Balance, Tests, Builds** (Version 0.13).
- [ ] 🧑 Anspielen (Einstellungen → [Entwickler] → „Endgame öffnen"), Texte korrigieren.

## 🎵 Klang (Version 0.13.1)
*Ziel: Das Spiel kennt jedes Stück und jeden Klang, bevor es sie gibt. Datei ablegen genügt.*
- [x] 🤖 `MUSIC.md`: 40 Stücke mit Suno-Prompts, Klangregel, Motive, vier Lieder in erfundenen Sprachen. `SOUND.md`: 53 Effekte, 8 Umgebungen, Laute für 20 Figuren.
- [x] 🤖 Anschluss: Musik je Feldzug, Akt, Seite, Szene und Boss, Wechsel mitten in Szenen, Umgebungen, Verhalten im Kampf, Treffer und Tode nach Art.
- [x] 🤖 Musikraum in der Chronik, `docs/AUDIO_LIST.md`.
- [x] 🤖 `LYRICS.md`: deutsche Texte und Gesangs-Prompts für 26 Stücke. Die vier fertigen Lieder bleiben.
- [ ] 🧑 Texte laut lesen, korrigieren und in die Fantasiesprachen umwandeln.
- [ ] 🤖 Umgewandelte Texte in die Chronik bringen (`text.csv`, `Score.SONGS`), 🔒-Stücke ohne Übersetzung.
- [x] 🤖 `LANGUAGES.md`: sieben Sprachen mit Grammatik und Wortschatz. Kulturen in `LORE.md` 2b, neue Klangregel in `MUSIC.md`.
- [ ] 🧑 Musik-Pilot anhören: fünf Stücke aus `docs/MUSIC_PILOT.md`.
- [ ] 🤖 Danach die übrigen 35 Prompts und 25 Lieder neu, vier Liedtexte im Spiel tauschen.
- [ ] 🧑 Welle 1 in Suno (20 Stücke), Reihenfolge in `MUSIC.md`. Läuft neben dem Playtest.
- [ ] 🧑 Welle 2 (20 Stücke), Effekte und Stimmen nach `SOUND.md`.

## 🎨 M14 — Echte Assets
Aufteilung und Maße in `ASSETS.md`, Prompts in `ARTBOOK.md`, Musik und Klänge in `MUSIC.md`/`SOUND.md`. Datei ablegen genügt.

- [x] 🤖 **14.1 Werkzeug:** `art_source/` (Blender-Modelle in Python, gemalter Stil, 30° Iso-Kamera, automatische Randprüfung).
- [x] 🤖 **14.2 Anschluss:** stehende Figuren neben Medaillons, Gesichter auf Karten, größere Kachelblätter mit Spielarten, geliehene Szenenbilder.
- [x] 🤖 **14.3 Pilot:** Thorgrimm, Myrk, Mak'gorax, Balliste (3 Stufen), Kacheln Zirael. ✅ Stil an Thorgrimm abgenommen (31.12.2026), Figuren danach auf Yskarias Stand gehoben (14.5).
- [x] 🧑 **14.4 Stiltest Nano Banana:** bestanden. 28 von 29 Porträts (es fehlt Sahir), 13 Ortsbilder und das Testcover sind im Spiel, Porträts wechseln je Szene.
- [ ] 🤝 **14.5 Welle 1, Demo:** Prolog und Zirael Akt 1 (🤖 Einheiten, Gebäude, Gesichter · 🧑 Porträts, Schlüsselbilder). ✅ Karte von Zirael in Basis und Akt 1, Etrusial als Held und Boss. 🧑 Als Nächstes die 13 Schlüsselbilder, zuerst `cs_zir_a1_05_3`. ✅ Feldfiguren Lorin (Held und drei Bossfassungen), Egon (Held und Boss), Liliana, Yskaria.
  - [x] 🤖 **Qualitätssprung der Feldfiguren:** Yskaria abgenommen, danach Lorin, Egon, Liliana, Thorgrimm, Etrusial, Myrk und Mak'gorax auf denselben Stand gebracht (`ASSETS.md`, „So entsteht eine Figur"). Hände greifen jetzt wirklich (`lib/grasp.py`). Mak'gorax und Myrk folgen den gemalten Bildern. ✅ Von Sebastian angenommen. 🧑 Offen bleibt der Übermal-Test (`ARTBOOK.md` §1.8d).
  - [x] 🤖 **Rest der Demo aus Blender:** Sonnenturm und beide Kasernen (je 3 Stufen), Kacheln Reich der Nebel und Gol'dagath, neun Gegner und Truppen samt Gesichtern, Mak'gorax' Porträt aus dem Gemälde. Der Dämonenwichtel hat drei Gestalten (`ArtLookup.variants`). ✅ Von Sebastian angenommen.
  - [x] 🤖 **Kessa** nach ihrem Porträt. Damit sind alle Feldfiguren der Demo da. 🧑 Urteil offen.
  - 💡 Später: Atmen, flackernde Flammen und Runen, besserer Bodenschatten auf dem Feld (`UnitVisual`).
- [ ] 🤝 **14.6 Welle 2:** übriges Zirael-Heer, Myrkur, Drache.
  - [x] 🤖 **Zirael Akt 2, der Norden:** sieben Clan-Gegner samt Gesichtern, Feuerkopf, Grom (Held und Boss), Frau vom Ìsnef und Leviathan. Porträts von Thora, Regin, dem Prinzen und St. Ohmear sind eingebaut. St. Ohmear ist jetzt offen untot (`LORE.md` §4). 🧑 Urteil offen.
  - [x] 🤖 **Rest von Zirael:** 26 Feldbilder samt Gesichtern, damit ist jeder Gegner des Zirael-Feldzugs auf dem Feld bebildert (Test `_field_art`). Ziraels Heer mit drei Landwehr-Gestalten und Hauptmann Thorgrimm, die Drachen-Fraktion samt Surt (letzte Phase: nur noch Flamme), Myrkur bis Ascharam (ohne Helm nach dem Bruch). 🧑 Urteil offen.
  - [x] 🤝 **Lore dazu:** genau vier Splitter, neue Namen *Wyver*, *Az Ar Gull*, *Ke Baché* (`LORE.md` §2). ✅ Die offenen Fragen zu Illya und Lorin sind beantwortet und in den Szenen (14.7).
- [ ] 🤝 **14.7 Welle 3:** Gol'dagath. 🧑 Offen: Urteil zu den Figuren und Gebäuden, Schlüsselbilder, Karte des Nordens (14.9).
  - [x] 🤝 **Splitter-Szenen:** Illya holt ihren Splitter in der Nacht nach `gol_a1_05` vom Gipfel des Ìsnef, nur Fala weiß davon. Lorin verlor seinen an den Drachen, geblieben ist ihm die Glut (`LORE.md` §2). Neues Bild `cs_gol_a1_05_3` leiht vorerst.
  - [x] 🤖 **Feld komplett bebildert:** Illya, Iskor, Reithur, Fala, Arnora, Thora, die Bosse Blutsonne, Regin, Iskor, Reithur, Arnora und der ertrunkene Fala, Wellenbrecher und Eisbeißer samt Gesichtern, alle vier Gebäude in drei Stufen. Test `_field_art` gilt jetzt für beide Feldzüge. 🧑 Urteil offen.
  - [x] 🤖 **Dracul-Modus** als eigene Gestalt auf dem Feld (`gol_illya_form.png`, `MatchWorld._shape_hero`).
- [ ] 🤝 **14.8 Welle 4:** Azar und Harkim. 🧑 Offen: Urteil zu Figuren, Gebäuden und Kacheln, Porträt von Sahir, Schlüsselbilder, Karte von Azar (14.9).
  - [x] 🤝 **Harkims Bruch mit Myrkur:** Er sagte sich los, als er im Ritus den Splitter bekam, will eine Welt ohne Tod und dafür selbst der Drache werden. Die Alar wissen nichts davon (`LORE.md` §2, §5, §9). Vier Szenen und der Bosskampf sind angepasst, Lorins Splitter wird nur angedeutet.
  - [x] 🤖 **Feld komplett bebildert:** sechs Helden, Harkim, der Prinz, Sahir, Azagor und Kevthar als Bosse, Knochenfürst und Hauptmann, drei Alar, Erweckte in drei Gestalten, alle übrigen Gegner, beide Feuergeister, Truppen, vier Gebäude in drei Stufen und neue Kacheln `azar_iso`. Damit sind alle drei Feldzüge auf dem Feld bebildert (Test `_field_art`).
  - [x] 🤖 **Harkim als Drache:** In Phase 2 wechselt sein Bild (`hrk_harkim_form.png`), Test in `scene_harness`.
- [ ] 🤝 **14.9 Welle 5:** Karten von Gol'dagath und Azar im Stil der Zirael-Karte (🧑, danach 🤖 Orte für Akt 2 und 3), Gegenstände, Wappen, App-Symbol.

- [x] 🤝 **Zwischenschritt 0.15, Heldenstufen:** Yskaria kämpft jetzt im Nahkampf, alle Helden haben drei Stufen im Match und einen Bonus auf Stufe 3. Schwer ist angeglichen. 🧑 Anspielen: Sind die Boni spürbar, lohnt Aufwerten gegen Türme?

**Danach, vor dem Release: Schicksalsschlacht** ✅ — vierte, extrem schwere Schwierigkeit für jeden Feldzug, der auf Schwer geschafft ist.
Vorher eine kurze Fragenrunde. Sie rechnet mit aufgestiegenen Helden (M13).

## 🚀 M15 — Monetarisierung & Release
Unlock-Kauf (Google Play Billing) + Rewarded Ads hinter einer Schnittstelle (`Unlock`; PC läuft ohne), Release-Keystore, Store-Konten, Store-Assets,
Datenschutzerklärung; Angabe zu KI-Inhalten (Bilder, Musik) auf Steam, Suno-Bedingungen noch einmal prüfen; Key Art, Poster, Social Media nach `ARTBOOK.md` §3–4. ⚠️ Plugins früh mit Compatibility-Renderer prüfen.

## ❓ Offene Entscheidungen
- 🤝 Konkrete Zahlen: Startguthaben, Regeneration, Kosten je Tier, Cooldowns, Preise, Idle-Rate — Platzhalterwerte stehen in den `.tres`-Daten, Justierung über den Balance-Bericht und Playtests. *(M8–M12)*
- 🤝 Rewarded-Ads-Belohnungen *(M15)*.
- Lore-Fragen (Uktrasul, Airis, Aussehen für Bilder …): `LORE.md` §9.

## 🔄 Querschnitt-Tracks (laufen parallel)
- **Lore & Story** 🧑 entscheidet offene Fragen in `LORE.md` §9; 🤖 überträgt sie in `STORY.md`/`FACTIONS.md` und die Text-Entwürfe.
- **Texte** 🤖 schreibt Entwürfe direkt in `localization/text.csv` (DE und EN); 🧑 korrigiert. Ungeprüfte Entwürfe bleiben in `STORY.md` als 💡 markiert.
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
6. **Asset-Konsistenz (M14).** Tween-first-Darstellung, Referenzbilder + Seeds je Fraktion, `SpriteFrames` nur, wo es sich lohnt.

## 🙋 Wo ich (Claude) deinen Input brauche
| Wann | Was | Form |
|---|---|---|
| M9 | Zirael anspielen (Einstellungen → [Entwickler]), Texte korrigieren | direkt in `localization/text.csv` oder als Anmerkung |
| M10 | Korrektur der Gol'dagath-Texte | Antworten / Anmerkungen |
| M11 | Korrektur der Azar-Texte, OK zu den 💡-Namen (Städte, Sahir) | Antworten / Anmerkungen |
| M12 | Messung auf dem alten Handy, Playtest-Feedback, Tester:innen | Zahlen + Notizen |
| laufend | Lore-Antworten, gern auch Bilder | `LORE.md` / `ASSETS.md` |
