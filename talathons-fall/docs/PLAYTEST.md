# Playtest — Version 0.15

## Welche Datei?
| Datei | Für wen |
|---|---|
| `builds/windows/TalathonsFall-Demo.exe` · `builds/android/TalathonsFall-Demo.apk` | Tester:innen, erster Eindruck. Endet nach Zirael Akt 1 |
| `builds/windows/TalathonsFall.exe` · `builds/android/TalathonsFall.apk` | Sebastian und enge Tester:innen. Alle drei Feldzüge sind offen |

- Demo und Vollversion lassen sich nebeneinander installieren und haben getrennte Spielstände.
- Android: APK aufs Handy kopieren, öffnen, „Installation aus unbekannter Quelle" erlauben. Eine Warnung ist normal, die App ist nur testsigniert.
- Das Feld ist fertig bebildert. Bei den Zwischensequenzen fehlen noch viele Bilder (geliehene Ausschnitte oder Bild-IDs in eckigen Klammern), die Musik ist Platzhalter.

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
- [ ] Hauptmenü → Performance-Test → **Messlauf**. Nach 45 Sekunden steht eine Tabelle da: abfotografieren oder einfügen (liegt in der Zwischenablage). Wichtig sind die Zeit je Bild (Ziel bei 120 Gegnern: unter 16,7 ms) und „MB Bilder“.
- [ ] Zurück-Taste: im Match Pause, in Menüs eine Ebene zurück, im Hauptmenü Rückfrage.
- [ ] Mitten im Match auf den Startbildschirm und zurück: Das Match ist pausiert.
- [ ] Sind Knöpfe und Texte groß genug? Sonst Einstellungen → Oberflächengröße.

**Heldenstufen** (neu in 0.15: Held auf dem Feld antippen → Aufwerten)
- [ ] Yskaria als Nahkämpferin: Passt sie jetzt zu ihrem Aussehen? Fehlt dir in Zirael eine Heilerin?
- [ ] Lohnt es sich, Helden aufzuwerten, oder baust du lieber Türme?
- [ ] Merkst du den Bonus auf Stufe 3? Welcher ist zu stark, welcher zu schwach?
- [ ] Der Rückzug kostet die Stufen: spannend oder ärgerlich?

**Bilder auf dem Feld** (neu in 0.14: passt die Figur, greifen die Hände, erkennt man sie im Getümmel?)
- [ ] Kessa
- [ ] Zirael Akt 2, der Norden: Clan-Gegner, Feuerkopf, Grom, Frau vom Ìsnef, Leviathan
- [ ] Rest von Zirael: Ziraels Heer, Drache mit Surt, Myrkur mit Ascharam
- [ ] Gol'dagath: Helden, Bosse, Truppen, Gebäude, Illyas Dracul-Gestalt
- [ ] Azar: Helden, Bosse, Alar, Erweckte, Feuergeister, Gebäude, Kacheln, Harkim als Drache

**Spielstände**
- [ ] Dein alter Spielstand liegt auf Platz 1.
- [ ] Neues Spiel auf Schwer landet auf einem freien Platz, der alte bleibt.

**Ton** (neu in 0.13.1, noch mit Platzhaltern: Es geht um das Verhalten, nicht um die Stücke)
- [ ] Musik vor Welle 1 gedämpft, geht mit dem Hornruf auf. In der Pause dumpf, bei Dialogen leiser: angenehm oder störend?
- [ ] Vor dem Boss ein Schlag und kurze Stille, dann sein Stück, nach seinem Tod wieder Kampfmusik.
- [ ] Szenen: Wechselt die Musik an den richtigen Stellen (z. B. Ende von Akt 2)? Liste: `docs/AUDIO_LIST.md`.
- [ ] Sind die Treffer im Kampf zu laut oder zu viel?
- [ ] Chronik → Musik: gehörte Stücke, Liedtexte mit Übersetzung.
- [ ] Eigene Stücke: Schleife ohne Knacken, gleiche Lautheit (`MUSIC.md` Abschnitt 1).

**Feldzüge** (Schalter zum Überspringen gibt es im Editor und in der Vollversion unter Einstellungen, in der Demo nicht)
- [ ] Zirael: beide Enden · Gol'dagath: beide Enden · Azar: beide Enden
- [ ] Epilog und Credits
- [ ] Schwierigkeit: Karten notieren, die zu leicht, zu schwer oder zu lang sind

**Endgame** (neu in 0.13, nur Vollversion)
Abkürzung: neues Spiel auf einem **freien Platz**, dann Einstellungen → [Entwickler] Endgame → „Alle Feldzüge gewinnen". Das gibt alle Helden,
Gold und 1000 Leerenkristalle und lässt sich auf diesem Spielstand nicht zurücknehmen.
- [ ] Schwellenwelt: Wie tief kommst du ohne Ritual? Der Bot schafft seit den Heldenstufen Welle 29 bis 54 (vorher 19 bis 30), aufgestiegen 54 bis 64 (vorher 35 bis 54). Zu leicht? Ein Lauf bis Welle 30 dauert etwa 16 Minuten bei 1×.
- [ ] Sind die Segen spannende Entscheidungen? Ist einer immer oder nie richtig?
- [ ] Ritual: Fühlen sich 180 und 480 Kristalle „extrem teuer", aber erreichbar an? Ein Lauf bis Welle 30 bringt 62.
- [ ] Die 17 neuen Fähigkeiten: Passt jede zur Figur?
- [ ] Texte: Auftakt, Wellen 10/20/30, St. Ohmear.

**Worauf der Bot hinweist** (`bash tests/balance_report.sh`)
- Zirael Akt 2 kostet auf Normal mehr Heilung (2736 Gold), als die Karten einbringen (1859), seit Yskaria nicht mehr dauernd heilt. Azar Akt 2 ebenso (2176 zu 1859). Kommst du mit Basis-Gold und Tränken hin?
- Auf Schwer haben Gegner seit 0.15 das 1,7-Fache an LP (vorher 1,35), damit es trotz Heldenstufen so schwer bleibt. Der Bot verliert 34 von 94 Karten, meist gegen Flieger oder in Akt 3. Er trägt akt-typische Ausrüstung, nutzt aber weder Truppenausbau noch Tränke.
- `zir_a1_03` ist auf Schwer jetzt die engste frühe Karte: 1 Stern.

## Offene Textkorrekturen
Direkt in `localization/text.csv` oder als Notiz. Die **Chronik** im Hauptmenü zeigt jede gesehene Szene noch einmal.

| Was | Wo |
|---|---|
| Prolog, Akt 1–3 von Zirael | `CS_ZIR_*`, `DIALOG_ZIR_*`, `TUT_P00_*` |
| Gol'dagath | `CS_GOL_*`, `DIALOG_GOL_*` |
| Azar, dazu die Namen „Madina …" und *Sahir* | `CS_AZA_*`, `DIALOG_AZA_*`, `CITY_AZA_*` |
| Epilog | `CS_EPILOGUE_1` bis `_60` |
| Schwellenwelt, Zitadelle, Segen, neue Fähigkeiten | `CS_RIFT_*`, `CS_RITUAL_*`, `DIALOG_RIFT_*`, `BLESSING_*`, `UI_RIFT_*`, `UI_RITUAL_*` |
| Gegner: Namen und Beschreibungen | `UNIT_*_NAME`, `UNIT_*_DESC` |
