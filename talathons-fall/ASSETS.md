# Assets — Pipeline und Liste

## Wer macht was ✅ (31.12.2026)
| Was | Womit | Wo |
|---|---|---|
| Einheiten auf dem Feld (101 Dateien, etwa 86 Modelle), Verwandlungen, Türme und Kasernen in 3 Stufen, Kacheln, Gesichter namenloser Einheiten, Gegenstände | 🤖 **Blender**, als Python-Modell | `../art_source/` |
| Wappen, App-Symbol, Wortmarke | 🤖 Skript und **Krita** | später |
| 29 Porträts benannter Figuren, 102 Schlüsselbilder, 3 Kontinentkarten, Key Art und Poster | 🧑 **Nano Banana** | Prompts in `ARTBOOK.md` |
| Korrekturen: Hände, Augen, Säume, Posterschrift | 🧑 **Krita** | direkt in der Datei |

Entschieden: stehende Figuren statt Medaillons, gemalter Stil auch auf dem Feld, je Figur **ein** Standbild (Bewegung über Tweens,
gespiegelt nach Laufrichtung). Platzhalter bleiben Medaillons, beides läuft nebeneinander.

## Bilder in Blender erzeugen
```
bash art_source/render.sh thorgrimm myrk       # fertig, schreibt nach talathons-fall/assets
bash art_source/render.sh thorgrimm --probe --fast   # Probe nach art_source/.out/probe, Spiel bleibt unberührt
bash art_source/render.sh thorgrimm --blend    # zusätzlich .blend zum Anschauen
```
Danach einmal `--headless --import`. Ein Modell = `art_source/blender/figures/<name>.py` mit `FILES` (Bilddatei → Farbvariante) und `build()`.
Der Renderer malt jedes Bild (Pinselstriche, dunkle Kontur) und warnt, wenn etwas den Rand berührt.
`<id>_portrait.png` entsteht mit, **überschreibt aber nie ein gemaltes Porträt**.

## Gemalte Bilder einbauen
Rohbilder nach `art_source/raw/`, Zeile in `tools/import_art.gd` eintragen (Quelle, Ausschnitt, Ziel), dann:
```
--headless --script res://tools/import_art.gd                          # nur Fehlendes; -- --force --only=zir_myth schneidet neu
--headless --import
--headless --script res://tools/art_report.gd                          # docs/ART_LIST.md neu
```

**Kompression:** Neue Bilder werden als WebP mit Qualität 0,9 importiert (Voreinstellung in `project.godot`). Das spart etwa drei Viertel der Dateigröße, vergrößert ist kein
Unterschied zu sehen. Die Originale im Ordner bleiben verlustfrei. Bildspeicher im Spiel spart das nicht: Ein Bild mit 512 × 512 belegt dort immer 1,4 MB. Deshalb nichts größer anlegen als nötig.

Geschnitten wird oben, weil Nano Banana gern erfundene Signaturen an den unteren Rand malt.

**Karten** (`MAPS` in `import_art.gd`) landen als `assets/ui/map_<fraktion>` in der Basis. Eine Feldzugkarte je Akt nimmt `ActData.map_texture`, sonst
`map_<akt-id>`. Orte stehen als Pixel des Rohbilds in `ZIR_PLACES` (`gen_campaign.gd`), der Generator schreibt daraus `map_pos` und `station_pos` als Anteil
am Ausschnitt. `MapFrame` hält sie bei jedem Seitenverhältnis auf ihrem Platz. Eine neue Karte sollte 2048 Punkte breit und lesbar beschriftet sein.

**So entsteht eine Figur** (Muster: `figures/yskaria.py`):
1. **Vorlage:** Das gemalte Bild in `art_source/raw/` gilt, auch gegen ältere Entwürfe.
2. **Oberflächen** aus `lib/surface.py` (`cloth`, `leather`, `steel`, `mail`, `wood`, `locks`), Licht aus `surface.studio`, Malstufe mit `PAINT = surface.brush(glow=…, halo=…)`.
3. **Einzelteile** aus `lib/gear.py` (`boots`, `mane`, `braid`, `Front` für alles auf der Brust, `rivets`, `flame`) und `person.cuirass` für Harnische, die dem Körper folgen.
4. **Hände** aus `lib/grasp.py`: `fingers(b, rechts, links)` wählt `griff`, `faust`, `locker`, `schale` oder `offen` und kommt vor `person.face`. Nach `h.pose()` setzt `hold` eine Faust um einen Griff, `both` beide Fäuste an eine Waffe, `turn` richtet eine leere Hand aus, `palm_at` gibt den Punkt über der Handfläche. Der Renderer warnt, wenn eine Hand über 1 cm danebenliegt oder das Gelenk über 70° knickt.
5. **Prüfen:** `bash art_source/render.sh <figur> --probe --fast` für das Bild, `--hands --fast` für beide Hände vergrößert (`art_source/.out/hand_<name>_r.png`, `_l.png`).

**Übermalte Figuren (Test, `ARTBOOK.md` §1.8d):** `bash art_source/render.sh <figur> --big` legt eine große Vorlage auf magentafarbenem Grund nach
`art_source/vorlagen/`. Das übermalte Bild kommt nach `art_source/raw/figuren/` und wird mit `import_figure.gd` freigestellt und auf Höhe und Fußpunkt der
Blender-Figur gebracht. Ohne `--game` landet es nur zum Vergleich in `art_source/.out/uebermalt/`:
```
--headless --script res://tools/import_figure.gd -- figuren/yskaria.png heroes/zir_mender [--game]
```

Gemeinsame Bausteine je Volk: `lib/zirael.py` (Gebäude), `lib/soldier.py` (Heer), `lib/servant.py` (Diener des Lichts), `lib/demon.py` (Dämonen), `lib/slime.py` (Myrkur),
`lib/clan.py` (Clans des Nordens: `build` zieht einen Krieger komplett an, dazu Äxte, Rund- und Setzschild, Fell). `lib/north.py` (Gebäude des Nordens: gefrorener Fels, Balken, Felle, Schädel, Eis). `lib/south.py` (Menschen Azars: `build`, Lamellen, Turbanhelm, Kapuze, Rock, Umhang, Waffen des Südens), `lib/alar.py` (die Alar), `lib/risen.py` (Erweckte und Gerippe), `lib/azar.py` (Gebäude Azars: roter Mauerstein, Basalt, Kupfer, Stoffdächer). Mehrere Körper in einem Bild: Muster `figures/gol_ram_crew.py`.

## Maße
| Was | Datei | Regel |
|---|---|---|
| Figur | 512 × 512, transparent | Kamera 30° von oben. Füße 96 Punkte über dem unteren Rand, mittig (`UnitVisual.FOOT`). 128 Spielpunkte breit, Mensch etwa 94 hoch, große Gegner zusätzlich über `visual_scale` |
| Porträt | 512 × 512 | Schulterstück, dunkler Hintergrund |
| Gebäude | 512 breit, beliebig hoch, transparent | Mitte der Kachel 136 Punkte über dem unteren Rand (`BuildingVisual.FOOT`) |
| Kachelblatt | 6 Spalten, je Kachel 2:1 | Spalten: Boden, Pfad, Pfad-Feld, Rand-Feld, Bau-Slot, Blockiert. Jede weitere Zeile ist eine Spielart, das Spiel mischt sie. Kachelgröße frei (gemalt 256 × 128). Zutaten einer Welt (Wurzeln, Eisschollen): `extra` in `figures/<fraktion>_iso.py` |
| Zwischensequenz | 16:9, mindestens 1280 × 720 | unteres Viertel ruhig (Dialograhmen) |

Echte Animationen bleiben möglich: `SpriteFrames` mit `idle`, `walk`, `attack` an `UnitData`/`HeroData`, `UnitVisual` schaltet um.

## Ablage: Datei hinlegen genügt ✅
Das Spiel sucht Bilder über Ordner und Dateinamen (`ArtLookup`). PNG, WebP oder JPG in den Ordner legen, Godot einmal öffnen, fertig.
Eine Datei geht immer vor den Platzhalter. **Was noch fehlt, steht nach Relevanz sortiert in `docs/ART_LIST.md`** (oben Nano Banana, unten Blender); neu erzeugen mit
`--headless --script res://tools/art_report.gd`.

| Was | Pfad | Zusätze |
|---|---|---|
| Held | `assets/units/heroes/<id>.png` | `<id>_portrait.png` für Dialoge, Karten und Heldenansicht (sonst die Figur). `<id>_portrait_<look>.png` für einzelne Szenen: `DialogLine.look`, Tabelle `LOOKS` in `tools/campaign_art.gd`, geschrieben von `gen_art_links.gd`. `none` zeigt kein Porträt. `<id>_form.png` für eine Fähigkeit der Art `FORM` (Illyas Dracul): gilt auf dem Feld, solange die Form läuft; ohne die Datei leuchtet der Held nur orange |
| Gegner, Truppe | `assets/units/enemies/<id>.png` oder `assets/units/troops/<id>.png` | `<id>_form.png` für die Boss-Verwandlung, `<id>_portrait.png` für Dialoge, Karten und Bestiarium. `<id>_b.png`, `<id>_c.png`, `<id>_d.png` sind weitere Gestalten derselben Einheit: Auf dem Feld wechseln sie reihum, Listen zeigen die erste (`ArtLookup.variants`) |
| Turm, Kaserne | `assets/buildings/<id>.png` | `<id>_2.png`, `<id>_3.png` für die Ausbaustufen |
| Zwischensequenz | `assets/cutscenes/<bild-id>.png` | Bild-IDs aus `ARTBOOK.md` §2.0; ohne eigenes Bild gilt die Leihgabe aus `tools/campaign_art.gd` |
| Tileset | `assets/tiles/<fraktion>_iso.png` | Ändert sich die Kachelgröße, die `<fraktion>_iso_tileset.tres` löschen und `gen_campaign.gd` starten. Ein zweiter Lauf muss ohne Fehler durchgehen, beim ersten lassen sich die Karten mit dem gelöschten Tileset noch nicht laden |

Kämpft ein Held als Boss, gilt sein Heldenporträt (`ArtLookup.SAME_FACE`).
Boss-Varianten auf anderen Karten zeigen das Bild der Einheit, mit der sie sich die Texte teilen.

## Platzhalter
Gesichter aus Eldmyrdur (`assets/units/**/_face.png`), per `tools/square_tokens.gd` quadratisch geschnitten und als Medaillon gezeigt.
Gebäude ohne Bild sind gezeichnete Iso-Blöcke in ihrer Farbe.
