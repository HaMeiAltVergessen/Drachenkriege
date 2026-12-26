# Story — Kampagnenbögen & Dialog-Ledger

Workflow wie in Eldmyrdur: Story-Beats und Texte hier sammeln (🧑), dann werden sie in
`localization/text.csv` unter den angegebenen Keys eingetragen (🤖). Platzhalter tragen `[PH]`.
Dialoge sind `.tres` in `data/dialogs/` (Sprecher-Key, Text-Key, Porträt). Die Lore steht in `LORE.md`.

**Kennzeichnung:** ✅ entschieden · 📖 Romanbeleg · 💡 Vorschlag von Claude · ❓ offen.

## Struktur ✅
- **Grundspiel = Roman Band 1** („Sonnenfinsternis"). Jede Fraktion spielt ihren Erzählstrang.
  **Band 2–7 kommen später als DLC** (neue Feldzüge oder Akte).
- Je Feldzug 3 Akte (Akt 1: 9 Karten, Akt 2: 8, Akt 3: 7). **Demo = Zirael Akt 1.**
- **Seitenwahl am Ende von Akt 2: Finsternis gegen Chaos.**
  - *Veredelung* = sich den „Göttern" (Myrkur) als **Avatar** unterwerfen. Das ist Knechtschaft, macht aber
    gemeinsam stark genug gegen den Drachen. Optik: starres Licht, leere Augen, Runen.
  - *Verderbnis* = Bund mit dem **Drachen** (Chaos, Feuer). Optik: Glut, Risse, Drachenfeuer.
  - ✅ Hintergrund: Es gibt nur einen Drachen, alles andere sind Splitter. Myrkur jagt die Splitter, um sich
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
**Gegenwart** in Lassau.

| Karte | Beat `[PH]` | Beleg | Dialog / Keys |
|---|---|---|---|
| `zir_a1_01` Grenzwacht → 💡 *Der Wärelf* (Rückblende) | Die Kinder geraten an den Wärelf, Lorin greift ein | 📖 Kap. 15 | `zir_a1_01_intro` · `DIALOG_ZIR_A1_01_INTRO_1..3` |
| `zir_a1_02` Zwei Pfade → 💡 *Die Reiter* (Rückblende) | Flucht vor den Reitern, der Weg teilt sich | 📖 Kap. 15 | – |
| `zir_a1_03` Der Fürst erwacht → 💡 *Im Tempel* (Rückblende) | Erster Boss im Tempel | 📖 Kap. 15 | – |
| `zir_a1_04` 💡 *Der Abgrund* | Etrusial stürzt, Lorin zieht ihn hoch | 📖 Kap. 15 | – |
| `zir_a1_05` 💡 *Aus der Dunkelheit* | Ausbruch ans Licht, Lorins Pakt mit dem Dämon wird angedeutet | 📖 Kap. 15 | – |
| `zir_a1_06` 💡 *Die Akademie* | Gegenwart: Thorgrimms letztes Jahr, Übung im Schildkampf | 📖 Kap. 2, 10 | – |
| `zir_a1_07` 💡 *Die Gassen* | Unruhe in Lassau, Lorin ist zurück | 📖 Kap. 15 | – |
| `zir_a1_08` 💡 *Das Feldlager* | Söldner strömen nach Lassau, Egon trifft auf Lorin | 📖 Kap. 18 | – |
| `zir_a1_09` 💡 *Der Kopf in der Truhe* | Akt-Boss. Kriegserklärung an Gol'dagath, Egons Pakt mit Ascharam → **Egon (Legende) schließt sich an** | 📖 Kap. 21, 22 | – |

✅ Egon schließt sich erst nach `zir_a1_09` an, wie im Roman. Der bisherige Platzhalter-Boss auf `zir_a1_03` schaltet ihn nicht mehr frei.

### Akt 2 — Der Marsch nach Norden (8 Karten) 💡
Thorgrimm wird Hauptmann, Lorin sein Berater. Das Heer zieht an Reich der Nebel und Slôd hima drauja vorbei
gegen Gol'dagath. Etrusials Warnung „Im Norden wartet ein Drache" bewahrheitet sich. Liliana schließt sich
an (Legende). **Akt-Boss** 💡: erste Begegnung mit dem Drachen bzw. Illya.
→ **Seitenwahl:** Thorgrimm und Egon vor der Frage — Ascharam (Avatar) oder Lorins Weg (Drache).

### Akt 3 — zwei Varianten (7 Karten) 💡
- *Finsternis:* Ziraels Heer als Werkzeug der „Götter" gegen den Drachen. Lorin wird zum Feind.
- *Chaos:* Bruch mit Ascharam, Lorin entfesselt die Siegel. Finale: **Lorin (Mythos)**.

---

## Gol'dagath — Illya und ihr Gefolge
**Feinde:** Myrks (Myrkur), Feuerkopfs Leute, ab Akt 2 Zirael. **Grundmotiv:** Eine, die kein Mensch mehr ist,
und die Frage, wofür sie kämpft.

### Akt 1 — Vom Ende der Welt nach Vatnsborg (9 Karten) 💡
| Karte | Beat | Beleg |
|---|---|---|
| `gol_a1_01` *Die Spalte* | Monatlicher Myrk-Ansturm, Tutorial mit Grom und Iskor | 📖 Kap. 3 |
| `gol_a1_02` *Das Schwarze Wasser* | Die Myrks sprechen zu Illya („Unser Herr naht") | 📖 Kap. 3 |
| `gol_a1_03` *Halle der Feuer* | Ein Bote meldet: Ein Nordmann wird in Lassau gefoltert, Zirael droht mit Krieg. Aufbruch | 📖 Kap. 6 |
| `gol_a1_04` *Der große Eiswall* | Feuerkopfs Handlanger greifen an | 📖 Kap. 6 |
| `gol_a1_05` *Am Fuß des Ìsnef* | 💡 Echo des Drachen | 📖 Kap. 6, Prolog |
| `gol_a1_06` *Die Holzstadt* | Bettler, arm und reich. Der Drache knurrt in Illya | 📖 Kap. 12 |
| `gol_a1_07` *Straße nach Vatnsborg* | 💡 Durch das Heerlager | 📖 Kap. 23 |
| `gol_a1_08` *Vatnsborg* | Blutsonne schwört die Namhaften auf den Krieg ein | 📖 Kap. 23 |
| `gol_a1_09` *Tempel des Eises* | Akt-Boss im Dracul-Modus. Begegnung mit Arnora („Dämon") | 📖 Kap. 23, 24 |

### Akt 2 und 3 💡
Krieg gegen Zirael, Illyas Plan, Blutsonne zu stürzen, Reithurs Suche nach dem Ursprung der Myrks
→ **Seitenwahl:** Myrkurs „Herr" (Finsternis) gegen den Drachen in ihr (Chaos). Finale: **Illya (Mythos)**.
Fala und Arnora werden als Legenden über die Story freigeschaltet.

---

## Azar — Ardavan gegen Harkim
**Feinde:** Harkims Erweckte und Besessene, Palastwachen des Prinzen. **Grundmotiv:** Ein Land fällt ohne
Blutvergießen, und keiner merkt es.

### Akt 1 — Der Fall des Walls (9 Karten) 💡
| Karte | Beat | Beleg |
|---|---|---|
| `aza_a1_01` *Auf der hohen Mauer* | Ardavan treibt Schabernack, Harkim greift an | 📖 Kap. 1 |
| `aza_a1_02` *Der Wall bricht* | Rückzugsgefecht, der Wall stürzt hinter Ardavan ein | 📖 Kap. 1 |
| `aza_a1_03` *Hütte des Schamanen* | Ardavan erwacht, die Erweckten breiten sich in Azar aus | 📖 Kap. 5 |
| `aza_a1_04` *Die Straße zur Hauptstadt* | 💡 erste Erweckte unter den Lebenden | 📖 Kap. 5, 8 |
| `aza_a1_05` *Die feiernde Stadt* | Auspeitschung des Friedensmannes, Harkims Einfluss | 📖 Kap. 8 |
| `aza_a1_06` *Vor dem Prinzen* | Gefangennahme, der Prinz ist besessen | 📖 Kap. 11 |
| `aza_a1_07` *Kerkerausbruch* | Feuergeist sprengt die Mauer, Massenausbruch | 📖 Kap. 16 |
| `aza_a1_08` *Das Regiment* | Mit dem Offizier und seinem Regiment in die Freiheit | 📖 Kap. 16 |
| `aza_a1_09` *Das Kontrollschiff* | Akt-Boss. Blutbad auf dem Schiff, Aufbruch in den blutroten Sonnenaufgang | 📖 Kap. 20 |

### Akt 2 und 3 💡
Ardavan in Zirael: Hilfe holen, während Zirael gegen den Norden zieht. Rückkehr gegen Harkim
→ **Seitenwahl** 💡: Harkim ist ein von Myrkur korrumpierter Splitterträger. Ardavan kann seinen Splitter
an Myrkur geben (Finsternis) oder ihn dem Drachen zuführen bzw. selbst nehmen (Chaos). Finale: **Ardavan (Mythos)**.

---

## Epilog (fraktionsübergreifend) 💡
Yskaria trifft Lorin im Reich der Träume. Teaser auf Band 2 und Alyria (DLC).

## Hub-Dialoge (Basis)
| Stadt | Dialog | Keys |
|---|---|---|
| Zitadelle → 💡 Lassau | `zir_hub_warden_1` — Thorgrimm erklärt Heilung und Anwerben | `DIALOG_ZIR_HUB_WARDEN_1_1..3` |

## Offene Fragen an dich
- Wer erzählt? 💡 Der jeweilige POV-Held des Feldzugs spricht Intro und Outro, Hub-Dialoge kommen von den Gefährten.
- Ton: 📖 Der Roman ist derb, humorvoll und düster (Grom, Lorin) — so übernehmen?
- Verbindung zu Eldmyrdur: Welche Figuren oder Ereignisse dürfen als Cameo auftauchen (Myrkur ist dieselbe Macht)?
- Weitere offene Lore-Fragen stehen in `LORE.md`, Abschnitt 9.
