# Playtest — Version 0.12

## Welche Datei?
| Datei | Für wen |
|---|---|
| `builds/windows/TalathonsFall-Demo.exe` · `builds/android/TalathonsFall-Demo.apk` | Tester:innen, erster Eindruck. Endet nach Zirael Akt 1 |
| `builds/windows/TalathonsFall.exe` · `builds/android/TalathonsFall.apk` | Sebastian und enge Tester:innen. Alle drei Feldzüge sind offen |

- Demo und Vollversion lassen sich nebeneinander installieren und haben getrennte Spielstände.
- Android: APK aufs Handy kopieren, öffnen, „Installation aus unbekannter Quelle" erlauben. Eine Warnung ist normal, die App ist nur testsigniert.
- Die Grafik ist Platzhalter: Medaillons, Farbflächen, Bild-IDs in eckigen Klammern.

## Fragen an Tester:innen (Demo, etwa 1–2 Stunden)
1. Wo wusstest du nicht, was du tun sollst?
2. Auf welcher Karte hast du verloren, und war dir klar, warum?
3. Hattest du genug Gold, um Helden zu heilen und neue anzuwerben? Musstest du warten?
4. Hast du die Geschichte gelesen oder übersprungen? Ab wann?
5. Was hat genervt? Was hat Spaß gemacht?
6. Würdest du nach Akt 1 weiterspielen wollen?

Bitte dazu notieren: Gerät, Schwierigkeit, Karte (Name reicht), Versionsnummer unten rechts im Hauptmenü.

## Checkliste für Sebastian
**Handy**
- [ ] Hauptmenü → Performance-Test → **Messlauf**. Nach 35 Sekunden steht eine Tabelle da: abfotografieren oder einfügen (liegt in der Zwischenablage).
- [ ] Zurück-Taste: im Match Pause, in Menüs eine Ebene zurück, im Hauptmenü Rückfrage.
- [ ] Mitten im Match auf den Startbildschirm und zurück: Das Match ist pausiert.
- [ ] Sind Knöpfe und Texte groß genug? Sonst Einstellungen → Oberflächengröße.

**Spielstände**
- [ ] Dein alter Spielstand liegt auf Platz 1.
- [ ] Neues Spiel auf Schwer landet auf einem freien Platz, der alte bleibt.

**Ton**
- [ ] Passt die Stimmung der Stücke? Sie sind nach Dateinamen verteilt (`MUSIC.md`).
- [ ] Sind die Treffer im Kampf zu laut oder zu viel?

**Feldzüge** (Schalter zum Überspringen gibt es im Editor und in der Vollversion unter Einstellungen, in der Demo nicht)
- [ ] Zirael: beide Enden · Gol'dagath: beide Enden · Azar: beide Enden
- [ ] Epilog und Credits
- [ ] Schwierigkeit: Karten notieren, die zu leicht, zu schwer oder zu lang sind

**Worauf der Bot hinweist** (`bash tests/balance_report.sh`)
- Azar Akt 2 kostet auf Normal mehr Heilung (2301 Gold), als die Karten einbringen (1859). Kommst du mit Basis-Gold und Tränken hin?
- `gol_a2_03` ist auf Normal die knappste Karte: 1 Stern, Falken fliegen durch.
- Auf Schwer verliert er 32 von 94 Karten, meist gegen Flieger oder am Ende von Akt 3. Er trägt akt-typische Ausrüstung, nutzt aber weder Truppenausbau noch Tränke.

## Offene Textkorrekturen
Direkt in `localization/text.csv` oder als Notiz. Die **Chronik** im Hauptmenü zeigt jede gesehene Szene noch einmal.

| Was | Wo |
|---|---|
| Prolog, Akt 1–3 von Zirael | `CS_ZIR_*`, `DIALOG_ZIR_*`, `TUT_P00_*` |
| Gol'dagath | `CS_GOL_*`, `DIALOG_GOL_*` |
| Azar, dazu die Namen „Madina …" und *Sahir* | `CS_AZA_*`, `DIALOG_AZA_*`, `CITY_AZA_*` |
| Epilog | `CS_EPILOGUE_1` bis `_60` |
| Gegner: Namen und Beschreibungen | `UNIT_*_NAME`, `UNIT_*_DESC` |
| Zwei Dämonen-Beschreibungen passen nicht mehr zur neuen Lore | Vorschläge in `STORY.md`, Abschnitt Epilog |
| Dein Name in den Credits | `[PH Name]` in `UI_CREDITS_STORY_BY`, `_TEXTS_BY`, `_DESIGN_BY` |
