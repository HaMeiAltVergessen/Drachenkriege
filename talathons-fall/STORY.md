# Story — Kampagnenbögen & Dialog-Ledger

Workflow wie in Eldmyrdur: Story-Beats und Texte hier sammeln (🧑), dann werden sie in
`localization/text.csv` unter den angegebenen Keys eingetragen (🤖). Platzhalter tragen `[PH]`.
Dialoge sind `.tres` in `data/dialogs/` (Sprecher-Key, Text-Key, Porträt). Die Lore steht in `LORE.md`.

**Kennzeichnung:** ✅ entschieden · 📖 Romanbeleg · 💡 Vorschlag von Claude · ❓ offen.

## Struktur ✅
- **Grundspiel = Roman Band 1** („Sonnenfinsternis"). Jede Fraktion spielt ihren Erzählstrang.
  ✅ **Kein DLC.** Teil 2 wird ein eigenes Spiel (Aufbaustrategie in der Vorzeit).
- Je Feldzug 3 Akte (Akt 1: 9 Karten, Akt 2: 8, Akt 3: 7). **Demo = Zirael Akt 1.**
- **Seitenwahl am Ende von Akt 2: Finsternis gegen Chaos.**
  - *Veredelung* = sich den „Göttern" (Myrkur) als **Avatar** unterwerfen. Das ist Knechtschaft, macht aber
    gemeinsam stark genug gegen den Drachen. Optik: starres Licht, leere Augen, Runen.
  - *Verderbnis* = Bund mit dem **Drachen** (Chaos, Feuer). Optik: Glut, Risse, Drachenfeuer.
  - ✅ Hintergrund: Es gibt nur einen Drachen und genau vier Splitter von ihm. Myrkur jagt die Splitter, um sich
    die Macht des Drachen anzueignen, der Drache will sich wieder zusammensetzen. 💡 Die Wahl lautet also:
    Splitter an Myrkur ausliefern (oder als sein Avatar tragen) oder dem Drachen zur Rückkehr verhelfen.
- Akt-Bosse als Finale. Das Feldzug-Finale schenkt den Mythos (Lorin / Illya / Ardavan).

💡 Band 1 erzählt vor allem den Aufbruch in den Krieg. Akt 1 folgt dem Roman deshalb eng, Akt 2 und 3 führen
die Handlung im Sinne des Romans weiter und dürfen mit späteren Bänden abgeglichen werden.

---

## Zirael — Thorgrimm, Egon, Liliana, Lorin
**Feinde:** Myrkur (über Rückblenden und Dämonen), ab Akt 2 Gol'dagath. **Grundmotiv:** Freundschaft,
die an Lorin zerbricht, und ein Krieg, den keiner gewinnen kann.

### Prolog ✅ (eine Karte vor Akt 1 = Tutorial)
| Karte | Beat | Beleg |
|---|---|---|
| `zir_p_00` Reich der Nebel | 💡 Texte entworfen (`CS_ZIR_P_00_*`, `DIALOG_ZIR_P_00_SEAL_*`, `TUT_P00_*`). ✅ **Tutorial-Karte.** Lorin auf dem Weg ins Tal von Isora, mit voller Macht kurz **spielbar** (Teaser auf den Mythos), dann greifen die Siegel. Thorgrimm führt durch die Grundlagen (Setzen, Blocken, Rückzug, Turm, Fähigkeit). | 📖 Prolog |

❓ Im Roman ist Lorin im Prolog allein. Thorgrimm steht als zweiter Held auf der Karte, damit das Tutorial Blocken mit
zwei Helden zeigen kann. 💡 Alternativen: Prolog als Erinnerung an einen gemeinsamen Kampf, oder ein namenloser Söldner statt
Thorgrimm. Die Tutorial-Hinweise haben bewusst keinen Sprecher.

### Akt 1 — Lassau (9 Karten)
💡 Kartennamen und Untertitel (`MAP_ZIR_A1_0x_NAME/_SUB`) sind eingetragen. Akt-1-Boss ist der 💡
**Herold des Lichts** (Ascharams Stimme, Myrkurs helles Gesicht). Die Rückblenden-Karten zeigen Dämonen (`drc_`), die Gegenwart Myrkur.
💡 Wechsel aus **Rückblenden** auf die Kinderabenteuer, in denen Lorin die Gruppe rettet (Kap. 15), und der
**Gegenwart** in Lassau. ✅ Orte der Rückblenden auf der Karte: Westwald, Kollsburg, Fuß des Falkengebirges, zwei Stellen darin.

| Karte | Beat `[PH]` | Beleg | Dialog / Keys |
|---|---|---|---|
| `zir_a1_01` Grenzwacht → 💡 *Der Wärelf* (Rückblende) | Die Kinder geraten an den Wärelf, Lorin greift ein | 📖 Kap. 15 | `zir_a1_01_intro` · `DIALOG_ZIR_A1_01_INTRO_1..3` |
| `zir_a1_02` Zwei Pfade → 💡 *Die Reiter* (Rückblende) | Flucht vor den Reitern, der Weg teilt sich | 📖 Kap. 15 | – |
| `zir_a1_03` Der Fürst erwacht → 💡 *Im Tempel* (Rückblende) | Erster Boss im Tempel | 📖 Kap. 15 | – |
| `zir_a1_04` 💡 *Der Abgrund* | ✅ Etrusial ist Gast-Held, stürzt mitten im Kampf, Lorin zieht ihn hoch | 📖 Kap. 15 | – |
| `zir_a1_05` 💡 *Aus der Dunkelheit* | Ausbruch ans Licht, Lorins Pakt mit dem Dämon wird angedeutet → ✅ **Etrusial (Legende) schließt sich an** | 📖 Kap. 15 | – |
| `zir_a1_06` 💡 *Die Akademie* | Gegenwart: Thorgrimms letztes Jahr, Übung im Schildkampf | 📖 Kap. 2, 10 | – |
| `zir_a1_07` 💡 *Die Gassen* | Unruhe in Lassau, Lorin ist zurück | 📖 Kap. 15 | – |
| `zir_a1_08` 💡 *Das Feldlager* | Söldner strömen nach Lassau, Egon trifft auf Lorin | 📖 Kap. 18 | – |
| `zir_a1_09` 💡 *Der Kopf in der Truhe* | Akt-Boss. Kriegserklärung an Gol'dagath, Egons Pakt mit Ascharam → **Egon (Legende) schließt sich an** | 📖 Kap. 21, 22 | – |

✅ Egon schließt sich erst nach `zir_a1_09` an, wie im Roman. Der bisherige Platzhalter-Boss auf `zir_a1_03` schaltet ihn nicht mehr frei.

### Akt 2 — Der Marsch nach Norden (8 Karten)
✅ Akt 2 spielt schon im Norden. Thorgrimm ist Hauptmann, Lorin sein Berater. Beats sind 💡, Namen und Texte in `text.csv`.

| Karte | Beat 💡 | Gegner / Besonderes |
|---|---|---|
| `zir_a2_01` *Aufbruch* | ✅ Durch das Falkengebirge nach Northham zu den Schiffen, Thorgrimm führt zum ersten Mal | Gol'dagath |
| `zir_a2_02` *Reich der Nebel* | ✅ Landung am Nebelrand, das verbotene Land, Lorin kennt den Weg | Myrkur, ✅ Gast Lorin |
| `zir_a2_03` *Slôd hima drauja* | Drei Pfade ins ewige Eis | Gol'dagath |
| `zir_a2_04` *Der Grenzfluss* | Liliana folgt dem Heer | ✅ **Liliana** schließt sich an |
| `zir_a2_05` *Die Heerstraße* | Der Nachschub muss durch | Überleben |
| `zir_a2_06` *Der große Eiswall* | Feuerkopfs Festung | Boss Feuerkopf |
| `zir_a2_07` *Die Holzstadt* | Bettler statt Barbaren, Zweifel am Krieg | Gol'dagath |
| `zir_a2_08` *Im Norden wartet ein Drache* | Küste. Lorin erkennt die Frau vom Ìsnef wieder | ✅ Boss **Drachenfrau → Leviathan**, flieht ins Meer. Gast Lorin |

→ **Seitenwahl** ✅: Ascharam (Avatar) oder Lorins Weg (Drache). Nach dem Finale öffnet sich auch die andere Seite.

### Akt 3 — zwei Varianten (je 7 Karten)
💡 Die Überfahrt führt über den Fjord nach Vatnsborg.

| | Finsternis `zir_a3n_*` | Chaos `zir_a3c_*` |
|---|---|---|
| 01 | *Die leeren Augen*: Das Heer wird zum Werkzeug. ✅ **Liliana geht** | *Fahnenflucht*: Bruch mit Ascharam. ✅ **Egon geht** |
| 02 | *Die Jagd*: ✅ Boss **Leviathan**, Ascharam nimmt den Splitter | *Die Überfahrt*: ✅ Der Leviathan ist Verbündeter, Myrkur greift an (überleben) |
| 03 | *Vatnsborg* fällt | *Vatnsborg*: durch die Stadt, nicht gegen sie |
| 04 | *Tempel des Eises*: Boss Grom | *Der Streiter der Menschen*: ✅ Boss **Egon** |
| 05 | *Die letzte Wache*: letzte Nacht mit Etrusial (überleben) | *Das Schwarze Wasser*: Etrusial gegen seinen Meister |
| 06 | *Die Waffe erwacht*: ✅ Boss **Etrusial** | *Die Siegel brechen*: Armee des Lichts |
| 07 | *Dann wird Geschichte geschrieben*: ✅ Boss **Lorin** → Mythos als veredelter Avatar | *Der Drachentöter*: ✅ Boss **Ascharam**, sein Helm zerspringt → **Lorin (Mythos)** |

---

## Gol'dagath — Illya und ihr Gefolge
**Feinde:** Myrks (Myrkur), Feuerkopfs Leute, ab Akt 2 Zirael. **Grundmotiv:** Eine, die kein Mensch mehr ist,
und die Frage, wofür sie kämpft. ✅ Es ist **derselbe Krieg wie in Zirael**, von der anderen Seite und an **zwei Fronten**:
Myrkurs Invasion aus dem höchsten Norden und Ziraels Heer aus dem Süden. Illya ist deshalb nur an Schlüsselstellen Gast.
Hintergrund (Eldglodi, Surt, Vargo, Relikt): `LORE.md` §4. Umgesetzt in M10, alle Texte sind 💡 bis zur Korrektur.

### Akt 1 — Vom Ende der Welt nach Vatnsborg (9 Karten) 💡
| Karte | Beat | Beleg |
|---|---|---|
| `gol_a1_01` *Die Spalte* | Monatlicher Myrk-Ansturm, Gast Illya | 📖 Kap. 3 |
| `gol_a1_02` *Das Schwarze Wasser* | Die Myrks sprechen zu Illya („Unser Herr naht") | 📖 Kap. 3 |
| `gol_a1_03` *Halle der Feuer* | Ein Bote meldet: Ein Nordmann wird in Lassau gefoltert, Zirael droht mit Krieg. Aufbruch | 📖 Kap. 6 |
| `gol_a1_04` *Der große Eiswall* | Feuerkopfs Handlanger greifen an | 📖 Kap. 6 |
| `gol_a1_05` *Am Fuß des Ìsnef* | 💡 Echo des Drachen. Grimm erwacht → **Fala** kämpft mit. ✅ In der Nacht holt Illya allein ihren Splitter vom Gipfel, nur Fala sieht es | 📖 Kap. 6, Prolog |
| `gol_a1_06` *Die Holzstadt* | Bettler, arm und reich. ✅ Das Knurren in Illya antwortet zum ersten Mal | 📖 Kap. 12 |
| `gol_a1_07` *Straße nach Vatnsborg* | 💡 Durch das Heerlager | 📖 Kap. 23 |
| `gol_a1_08` *Vatnsborg* | Blutsonne schwört die Namhaften auf den Krieg ein | 📖 Kap. 23 |
| `gol_a1_09` *Tempel des Eises* | Gast Illya. ✅ Boss **Arnora** unterliegt, unterwirft sich und kommt mit | 📖 Kap. 23, 24 |

### Akt 2 — Zwei Fronten (8 Karten)
| Karte | Beat |
|---|---|
| `gol_a2_01` *Surts Schatten* | ✅ Die Nachricht vom Tod des Vaters, dann bricht die Spalte auf (überleben, Gast Illya) |
| `gol_a2_02` *Die Pässe* | Ziraels Heer kommt |
| `gol_a2_03` *Slôd hima drauja* | Illya muss zurück an die Spalte, Grom hält drei Pfade allein |
| `gol_a2_04` *Plateau der Geister* | ✅ Thoras Heimat. „Einer aus deinem Kreis flüstert mit dem Wasser." (Gast Illya) |
| `gol_a2_05` *Die Heerstraße* | Überfall auf den Nachschub, Mehl für die Holzstadt |
| `gol_a2_06` *Der verlorene Eiswall* | ✅ Boss **Thorgrimm**, zieht ab. Fala und Etrusial sehen sich an |
| `gol_a2_07` *Die Holzstadt brennt* | Zwischen zwei Heeren, der König schickt keine Hilfe |
| `gol_a2_08` *Thûr Dråck* | ✅ Boss **Blutsonne** (Gast Illya). Danach kommt Lorin und erzählt, wie er seinen Splitter an den Drachen verlor. Myrkur darf Illyas nicht bekommen. Sie träumt vom Schwarzen Wasser → **Seitenwahl** |

### Akt 3 — zwei Varianten (je 7 Karten)
| | Finsternis `gol_a3n_*` | Chaos `gol_a3c_*` |
|---|---|---|
| 01 | *Die geraubte Glut*: ✅ Illya nahm Lorin die Glut seines Splitters. Boss **Lorin**, flieht | *Das Knurren*: Der Drache redet, Zirael greift an |
| 02 | *Die Flotte*: Myrks kämpfen auf unserer Seite | *Der Fjord*: auf dem Leviathan (überleben, Gast Lorin). ✅ „Zwei lagen im Eis.“ |
| 03 | *Verschlossene Tore*: Die Clans fürchten ihre Königin | *Falsche Sonne*: Armee des Lichts, ✅ **Falas Verrat** |
| 04 | *Der Aufstand*: Boss **Regin Skorrisson** | *Der Streiter*: ✅ Boss **Egon** (Gast Illya) |
| 05 | *Die letzten Feuer*: Die Gefährten versuchen es noch einmal (überleben) | *Heimkehr*: zurück zur Spalte, Tjosen hat das Feuer gehütet |
| 06 | *Die Schwester*: Boss **Leviathan**. ✅ Danach gehen **Grom, Iskor und Reithur** gemeinsam | *Thorg i dalkum*: Die Mauer hält (überleben, Gast Illya) |
| 07 | *Vier Männer auf dem Eis*: ✅ Bosse **Reithur, Iskor, Grom, Lorin** → Illya (Mythos, veredelt) | *Der Ertrunkene*: ✅ Boss **Fala** mit Myrk-Armee (Gäste Illya und Lorin) → Illya (Mythos, verderbt) geht ins Schwarze Wasser |

✅ Arnora bleibt in beiden Enden, Fala nur bei Finsternis, 💡 Thora in beiden. Das Ei wird in beiden Enden nur angedeutet.

---

## Azar — Ardavan gegen Harkim
**Feinde:** Harkims Erweckte und Besessene, Palastwachen des Prinzen, ab Akt 2 die Alar. ✅ Harkim ist Myrkur mit dem Splitter davongelaufen und will eine Welt ohne Tod. Das erfährt man auf beiden Seiten kurz (Akt-2-Ende, Finale), die Alar erfahren es nie. **Grundmotiv:** Ein Land fällt ohne
Blutvergießen, und keiner merkt es. Dazu Ardavan, der die Rache zu lange aufgeschoben hat. Er ist nur an Schlüsselstellen Gast
oder kommt mitten im Kampf zur Rettung. Hintergrund: `LORE.md` §5 und §6. Umgesetzt in M11, alle Texte sind 💡 bis zur Korrektur.
Wie der Nordkrieg ausging, bleibt hier offen 💡.

### Akt 1 — Der Fall des Walls (9 Karten) 💡
| Karte | Beat | Beleg |
|---|---|---|
| `aza_a1_01` *Auf der Hohen Mauer* | Ardavan kommt zu spät und aus dem falschen Zelt (Gast) | 📖 Kap. 1 |
| `aza_a1_02` *Der Wall bricht* | Rückzug, Ardavan hält Harkim allein auf, Shanyi entkommt | 📖 Kap. 1 |
| `aza_a1_03` *Azagors Hütte* | Boss **Knochenfürst**, danach kommt **Azagor** mit | 📖 Kap. 5 |
| `aza_a1_04` *Straße nach Madina an-Nar* | Tote sitzen mit am Tisch | 📖 Kap. 5, 8 |
| `aza_a1_05` *Die feiernde Stadt* | Auspeitschung des Friedensmannes, keiner glaubt ihnen | 📖 Kap. 8 |
| `aza_a1_06` *Vor dem Prinzen* | Harkim spricht durch ihn. Ketten | 📖 Kap. 11 |
| `aza_a1_07` *Kerkerausbruch* | Azagor „fällt" ins Wachfeuer, Kevthar und Shanyi. Ardavan kommt zur Rettung | 📖 Kap. 16 |
| `aza_a1_08` *Das Regiment* | Ibrahams Männer und Nadarins Schiff | 📖 Kap. 16 |
| `aza_a1_09` *Das Kontrollschiff* | Boss **Hauptmann der Palastwache** (Gast Ardavan), blutroter Sonnenaufgang | 📖 Kap. 20 |

### Akt 2 — Fremde Küste (8 Karten)
| Karte | Beat |
|---|---|
| `aza_a2_01` *Unter dem Kiel* | Die Toten gehen über den Meeresgrund (überleben). Nadarin gibt Ardavan den Laufpass |
| `aza_a2_02` *Fremde Küste* | Leere Kasernen. ✅ **Etrusial** kommt, Ardavan verstummt |
| `aza_a2_03` *Die leeren Bänke* | Tote Senatoren. ✅ **Liliana** und ihre Visionen |
| `aza_a2_04` *Bettler und Schüler* | Das letzte Aufgebot, Ardavan am falschen Tor (Rettung) |
| `aza_a2_05` *Das Leuchtfeuer* | Flüchtlinge aus Azar (überleben) |
| `aza_a2_06` *Zwölf Reiter in Rot* | Boss **Sahir**, zieht ab (Gast Ardavan) |
| `aza_a2_07` *Die Nacht davor* | Liliana und Ardavan auf der Mauer |
| `aza_a2_08` *Der Himmel bricht auf* | Boss **Harkim**, zieht ab. ✅ **Lorin** kommt mitten in der Schlacht → **Seitenwahl** |

### Akt 3 — zwei Varianten (je 7 Karten)
| | Finsternis `aza_a3n_*` | Chaos `aza_a3c_*` |
|---|---|---|
| 01 | *Geliehenes Licht*: ✅ Liliana und Etrusial gehen | *Der letzte Pakt*: ✅ Kevthar geht |
| 02 | *Madina al-Bahr*: Die Armee des Lichts landet | *Nadarins Flotte*: Landung (überleben) |
| 03 | *Der Wall*: Keiner jubelt | *Lebewohl*: Lebende nehmen Abschied von ihren Toten |
| 04 | *Der Thron*: ✅ Boss **Prinz**, stirbt | *Der Knappe*: ✅ Boss **Prinz**, wird befreit |
| 05 | *Baracke neun*: das alte Lager (überleben) | *Baracke neun*: Er befreit die Kinder |
| 06 | *Azagors Vision*: ✅ Boss **Azagor** | *Der Gebrochene*: 💡 Boss **Kevthar** |
| 07 | *Der Heilige von Kazuun*: Boss **Harkim** mit Alar. ✅ Danach bricht Lorin Ardavan das Herz → Mythos, veredelt | Boss **Harkim** mit Sahir, Lorin kommt dazu. ✅ Sieg mit Schatten → Mythos, verderbt |

✅ **Nachträge in den anderen Feldzügen:** Thorgrimm und Arnora begegnen sich in `gol_a2_06` und `zir_a3c_03` und finden in beiden
Chaos-Enden zusammen. Hinweise darauf, dass Lorin Lilianas Vater ist, stehen in `zir_a2_04` und `zir_a3c_06`.

---

## Epilog (fraktionsübergreifend) ✅
Läuft einmal, sobald alle drei Feldzüge mit einer Seite beendet sind, danach die Credits. Szene `epilogue`, Texte `CS_EPILOGUE_*` 💡.
Hintergrund: `LORE.md` §2 (drei Mächte, Noron) und §6 (Epilog).

| Teil | Beat |
|---|---|
| 1 *Zusammengesetzt* | Noron, die Stimme, setzt Lorin im Reich der Träume neu zusammen |
| 2 *Narben* | Beide ordnen das Geschehene ein: je Feldzug ein Bild, passend zur gewählten Seite (3 × 2 Varianten) |
| 3 *Die Laterne* | Yskaria begegnet Lorin und nimmt das Ei an |
| 4 *Der Weg hinab* | Vision vom Thron des Drachen, vorbei an Dämonen, die ihn stürzen wollen. Sie bricht auf |

⚠️ Nicht aussprechen: Murum, und dass Yskaria das Schwert des Drachen wird. Es fallen die Namen Noron und Alyria.

✅ Die Beschreibungen von Imp und Dämonenfürst sind an die Dämonen-Lore angepasst (M13).

## Schwellenwelt und Ritual (M13) 💡
Alle Texte sind Entwürfe. Struktur: `tools/campaign_story_endgame.gd`.

| Szene | Inhalt | Keys |
|---|---|---|
| Auftakt | Vor der Tür am Grund der Spalte laufen die Zeitströme zusammen. Darum kämpfen Helden aller Enden gemeinsam, auch tote. Eldur und Galdur segnen sie | `CS_RIFT_INTRO_1` bis `_12` |
| Wellen 10 / 20 / 30 | Myrkurs Stimme, je einmal | `DIALOG_RIFT_WAVE_*` |
| Erstes Ritual | St. Ohmear in Galdurs Zitadelle. „Ich darf nicht gehen." | `CS_RITUAL_INTRO_1` bis `_14` |

💡 Die Bosse anderer Feldzüge sind Erinnerungen der Spalte („er vergisst nichts"). ⚠️ Murum wird nicht genannt.

## Hub-Dialoge (Basis)
| Stadt | Dialog | Keys |
|---|---|---|
| Zitadelle → 💡 Lassau | `zir_hub_warden_1` — Thorgrimm erklärt Heilung und Anwerben | `DIALOG_ZIR_HUB_WARDEN_1_1..3` |

## Offene Fragen an dich
- ✅ Ton: **eins zu eins wie im Roman** (derb, humorvoll, düster). In den Rückblenden sind die Figuren Kinder, dort keine sexuellen Sprüche.
- ✅ Textmenge: Intro 4–6 Zeilen, Outro 2–3, lange Szenen bei Bossen, Akt-Grenzen und der Seitenwahl.
- Wer erzählt? 💡 Thorgrimm trägt den Zirael-Feldzug, ein Erzähler rahmt. Hub-Dialoge kommen von den Gefährten.
- Verbindung zu Eldmyrdur: Welche Figuren oder Ereignisse dürfen als Cameo auftauchen (Myrkur ist dieselbe Macht)?
- Weitere offene Lore-Fragen stehen in `LORE.md`, Abschnitt 9.
