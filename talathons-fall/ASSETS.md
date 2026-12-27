# Assets — Pipeline und Liste

## Aktueller Stand
Platzhalter: Gesichter aus Eldmyrdur (`assets/units/**/_face.png`), per `tools/square_tokens.gd`
quadratisch auf 256 px geschnitten und im Spiel als **Medaillon-Token** (Kreismaske + farbiger Ring)
gezeigt. Iso-Kacheln werden prozedural erzeugt (`assets/tiles/placeholder_iso.png`, Generator in
`tools/gen_placeholder_content.gd`). Türme/Kasernen sind gezeichnete Iso-Blöcke in der Gebäudefarbe.

## Zielbild (🤝 in M1 festzurren)
- **Flux-Standbild je Einheit**, 1–2 Blickwinkel; Spiegelung ergibt die Gegenrichtung (`UnitVisual`
  spiegelt nach Laufrichtung). Bewegung per Tween (Bob, Lunge, Flash, Fade).
- Freigestellt (transparenter Hintergrund), quadratisch, **512 px** Quelle → Import auf 256 px.
- Echte Animationen optional: `SpriteFrames` mit den Animationen `idle`, `walk`, `attack` am
  `UnitData`/`HeroData` hinterlegen — `UnitVisual` schaltet automatisch um.
- Kacheln: 2:1-Iso, **128×64**, Atlas mit derselben Reihenfolge wie der Platzhalter
  (Boden, Pfad, Pfad-Feld, Rand-Feld, Bau-Slot, Blockiert) → als `TileSet` am `MapLayout.tileset`.
- Gebäude: Standbild mit Fußpunkt unten mittig, ca. 128 px breit → `TowerData.texture` / `BarracksData.texture`.

## Ablage: Datei hinlegen genügt ✅
Das Spiel sucht Bilder über Ordner und Dateinamen (`ArtLookup`). PNG, WebP oder JPG in den Ordner legen, Godot einmal öffnen, fertig.
Eine Datei geht immer vor den Platzhalter. **Was noch fehlt, steht in `docs/ART_LIST.md`**; neu erzeugen mit
`--headless --script res://tools/art_report.gd`.

| Was | Pfad | Zusätze |
|---|---|---|
| Held | `assets/units/heroes/<id>.png` | `<id>_portrait.png` für Dialoge und Heldenansicht (sonst das Hauptbild) |
| Gegner, Truppe | `assets/units/enemies/<id>.png` oder `assets/units/troops/<id>.png` | `<id>_form.png` für die Boss-Verwandlung, `<id>_portrait.png` für Dialoge |
| Turm, Kaserne | `assets/buildings/<id>.png` | `<id>_2.png`, `<id>_3.png` für die Ausbaustufen |
| Zwischensequenz | `assets/cutscenes/<bild-id>.png` | Bild-IDs aus `ARTBOOK.md` §2 |
| Tileset | `assets/tiles/<fraktion>_iso.png` | gleiche Reihenfolge wie der Platzhalter, Datei überschreiben |

Boss-Varianten auf anderen Karten zeigen das Bild der Einheit, mit der sie sich die Texte teilen.

## Story-Bilder (Cutscenes, Poster, Social Media)
Stehen in **`ARTBOOK.md`**: Art-Bibel (Stil „dunkle Ölmalerei", Lichtregel, Paletten, Figurenblätter),
Cutscene-Shotlist mit Flux-Prompts, Poster und Social-Media-Plan. Farbwelten und Figurenblätter von dort
gelten auch für die Spielgrafik unten.

## Stilblöcke für Flux (Vorlage — 🧑 ergänzt; Paletten siehe `ARTBOOK.md` §1.3)
```
Zireal:  [Stil-Referenz / Seed], Farbwelt Gold/Sandstein, Licht von oben links, ...
Myrkur:  [wie Eldmyrdur], Violett/Schwarz, ...
Allgemein: isometric 3/4 view, full body, centered, transparent background, painterly, ...
```

## Benötigte Bilder
Vollständige Liste: `docs/ART_LIST.md`. 🧑 Noch offen aus M1: eine Referenzeinheit als Iso-Stiltest.
