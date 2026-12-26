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

## Ablage
| Was | Pfad | Feld |
|---|---|---|
| Helden-Token/Porträt | `assets/units/heroes/<id>.png` | `HeroData.token`, `.portrait` |
| Gegner/Truppen | `assets/units/enemies/`, `assets/units/troops/` | `UnitData.token` |
| Gebäude | `assets/buildings/<id>.png` | `TowerData.texture`, `BarracksData.texture` |
| Tilesets | `assets/tiles/<fraktion>_iso.png` + `.tres` | `MapLayout.tileset` |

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

## Benötigte Bilder (Demo)
| ID | Art | Status |
|---|---|---|
| zir_warden, zir_archer, zir_mender, zir_herald, zir_bladesinger, zir_myth | Held | Platzhalter (Eldmyrdur) |
| zir_footman, zir_spearman, zir_spirit_blade | Truppe | Platzhalter |
| myr_imp, myr_hexer, myr_gargoyle, myr_wraith, myr_colossus, myr_demon_lord | Gegner | Platzhalter |
| zir_ballista, zir_sun_spire, 2 Kasernen-Skins | Gebäude | fehlt (Block-Grafik) |
| Zireal-Tileset | Kacheln | fehlt (prozedural) |
| Referenzeinheit Iso-Stiltest | Held | 🧑 offen (M1) |
