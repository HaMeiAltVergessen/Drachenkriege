# Fraktionen — Roster-Entwurf

Arbeitsdokument für 🧑 Sebastian (Lore/Fantasy) und 🤖 Claude (Umsetzung in `data/`). Die Lore-Grundlage steht in
`LORE.md` (Quelle: Roman Band 1). Alles mit `[PH]` ist ein Platzhalter. **Werte und IDs bleiben, nur Namen und
Texte werden ersetzt** (in `localization/text.csv`). 💡 = Vorschlag von Claude, ❓ = offen.

**Schreibweise:** ✅ wie im Roman — **Zirael**, **Gol'dagath**, **Azar**. Die Code-IDs bleiben gleich
(`zir_` für Zirael; für den Norden wird `gol_`, für den Süden `aza_` vorgeschlagen).

**Schema je Fraktion:** 4 Champions (Anwerben), 1–2 Legenden (Story), 1 Mythos (Feldzug-Finale),
2 Kasernen, 2 Türme, eigenes Material, 4 Städte in der Basis.

## Machtgefüge ✅
| Macht | Wesen | Rolle im Spiel |
|---|---|---|
| **Myrkur** | Herrscher der „Götter", Finsternis, die als Licht erscheint. Myrks aus dem Schwarzen Wasser, Armee des Lichts, Ascharam und die Sechs (💡 als Maske) | Gegner in allen Feldzügen. **Veredelung** = sich ihm als Avatar unterwerfen |
| **Der Drache** | Chaos und Feuer, eigene Fraktion | Gegner bzw. Macht. **Verderbnis** = Bund mit dem Drachen |
| Zirael / Gol'dagath / Azar | die drei spielbaren Reiche | stehen sich in Band 1 auch gegenseitig gegenüber (Zirael ↔ Gol'dagath im Krieg, Azar unter Harkim) |

---

## Zirael (erster Feldzug, Demo)
**Farbe:** Gold `#DB9E47` · **Material:** *Ziraels Zorn* (`mat_zireal`; 💡 Splitter geweihter Waffen bzw.
Runen Ascharams) · **Starter:** `zir_warden`
**Basis-Städte** 💡: Lassau (Hauptstadt) · Samron · ❓ · ❓

### Helden (Entwurf)
| ID (bleibt) | Figur | Tier | Klasse / Feld | Fähigkeit (bestehend → Fantasy) | Erwerb |
|---|---|---|---|---|---|
| `zir_warden` | **Thorgrimm** | Champion | Nahkampf, Block 3 / Pfad | Schildstoß (Betäubung) — Akademie-Schildkämpfer | Starter, kehrt nie unter 30 % LP zurück |
| `zir_archer` | 💡 Söldnerschützin aus dem Feldlager `[PH]` | Champion | Fernkampf / Rand | Salve (Fläche) | Anwerben |
| `zir_mender` | **Yskaria** (Priesterin des Lichts) | Champion | Support (Heilung) / Rand | Heilendes Licht | Anwerben 💡 oder Story |
| `zir_herald` | **Etrusial** ❓ (Kräfte unklar) — sonst 💡 Magier des Okulars `[PH]` | Champion | Support (Beschwörung) / Rand | Klingenruf | Anwerben |
| `zir_bladesinger` | **Egon Lund** — Sohn des Klingenmeisters, Streiter Ascharams | Legende | Mischklasse, Block 2 / Pfad | Klingentanz | Story: nach dem Pakt mit Ascharam |
| *neu* `zir_liliana` | **Liliana** — Wunderkind-Magierin | Legende | Fernkampf (Fläche) / Rand | 💡 Arkane Entladung, die mit jeder Welle stärker wird („sie wird immer mächtiger") | Story |
| `zir_myth` | **Lorin Rin** | Mythos | Nahkampf (Zweihänder) / Pfad | Drachenschwur → 💡 **Tauchen**: stapelt Macht, kostet LP. Siegel als Stufen | Feldzug-Finale |

**Seitenwahl-Optik** 💡: Veredelt = goldene Runen und ein starres Leuchten, „Avatar" mit leerem Blick ·
Verderbt = Glut, Risse und Drachenfeuer.

### Truppen, Türme (bestehend)
| ID | Typ | Rolle | Lore 💡 |
|---|---|---|---|
| `zir_barracks_footman` → `zir_footman` | Kaserne | robuster Blocker | Söldner aus dem Feldlager |
| `zir_barracks_spear` → `zir_spearman` | Kaserne | mehr Schaden, etwas Reichweite | Akademie-Speerträger |
| `zir_ballista` | Turm | Einzelziel, lange Reichweite · *Durchschlag* | Ballista der Stadtwache |
| `zir_sun_spire` | Turm | Fläche · *Sonneneruption* (Betäubung) | Lichtturm mit Runen Ascharams |
| `zir_spirit_blade` | Beschwörung | kurzlebiger Blocker | — |

---

## Gol'dagath (Norden)
**Farbe** 💡: Eisblau/Schwarz · **Material** 💡: *Myrk-Augen* — die Clans nehmen die Augen erschlagener Myrks
mit (Kap. 3) · **Starter** 💡: Grom
**Basis-Städte** 💡: **Thorg i dalkum** · **Holzstadt** · **Vatnsborg** · **Furu Borg** (genau vier Orte aus Band 1)

### Helden (Entwurf)
| ID 💡 | Figur | Tier | Klasse / Feld | Fähigkeits-Fantasy 💡 | Erwerb |
|---|---|---|---|---|---|
| `gol_grom` | **Grom Schwarzwasser** | Champion | Nahkampf, Block 3 / Pfad | Turmschild-Wall, Axtwirbel | Starter |
| `gol_iskor` | **Iskor Hvitur dautha** | Champion | Fernkampf / Rand | Speerwurf mit Durchschlag | Anwerben |
| `gol_reithur` | **Reithur ej gor** | Champion | Support (Aura) / Rand oder Pfad | „Der Mann ohne lebende Feinde": Kopfgeld-Bonus und Furcht-Aura | Anwerben |
| `gol_shaman` | Eisgeist-Schamane `[PH]` | Champion | Support (Heilung oder Verlangsamung) / Rand | Schneesturm | Anwerben |
| `gol_fala` | **Fala** mit Grimm | Legende | Mischklasse / Pfad | Die Runen erwachen: Lebensraub, Finsternis trieft | Story |
| `gol_arnora` | **Arnora** | Legende | Fernkampf/Support / Rand | Eisige Stimme: Fluch, Selbstheilung | Story ❓ (Verbündete oder Gegnerin?) |
| `gol_illya` | **Illya frá myrkur og eldur** — Drachenmutter (Halbdrache) | Mythos | Nahkampf, Doppelklingen / Pfad | Sprung hinter die Linie, **Dracul-Modus** (der Drache in ihr bricht kurz hervor) | Feldzug-Finale |

**Truppen/Türme** 💡: Kaserne „Clankrieger" (Blocker), Kaserne „Klippenspringer" (Schaden) · Turm „Pfahlwall"
(Einzelziel) · Turm „Feuerstelle der Halle" (Fläche oder Furcht). ❓

---

## Azar (Süden)
**Farbe** 💡: Glutrot/Sand · **Material** 💡: *Feuergeist-Glut* · **Starter** 💡: der Offizier
**Basis-Städte** 💡: Hauptstadt ❓ · Der Wall · Hafen ❓ · ❓

### Helden (Entwurf)
| ID 💡 | Figur | Tier | Klasse / Feld | Fähigkeits-Fantasy 💡 | Erwerb |
|---|---|---|---|---|---|
| `aza_officer` | ehemaliger Kriegsoffizier ❓ Name | Champion | Nahkampf, Block 3 / Pfad | Ruft sein Regiment (Beschwörung von Blockern) | Starter |
| `aza_companion_1..3` | Ardavans Gefährten aus dem Kerker ❓ | Champion | ❓ | ❓ | Anwerben |
| `aza_shaman` | **oberster Feuergeist-Schamane** ❓ Name | Legende | Support (Beschwörung) / Rand | Feuergeist einverleiben: Explosion oder Beschwörung | Story |
| `aza_ardavan` | **Ardavan** | Mythos | ❓ | ❓ (Schabernack/Trickster?) | Feldzug-Finale |

**Truppen/Türme:** ❓ — 💡 „Regiment in Ungnade" als Kaserne passt zum Offizier.

---

## Gegnerfraktionen
### Myrkur (bestehende Einheiten, Bilder aus Eldmyrdur)
Die Gegner decken die Zielregel-Matrix ab: `myr_imp` (Nahkampf), `myr_hexer` (Fernkampf), `myr_gargoyle`
(Flieger), `myr_wraith` (Attentäter), `myr_colossus` (Belagerer), `myr_demon_lord` (Boss).
💡 Umdeutung nach Band 1: kleiner Myrk (Nahkampf), großer einäugiger Myrk (Belagerer), Schleimwerfer
(Fernkampf), Diener der Armee des Lichts (Flieger/Attentäter — Myrkurs „helles" Gesicht).
**Boss** 💡: ein Myrk-Fürst aus der Tiefe des Schwarzen Wassers.

### Der Drache ❓
Chaos und Feuer, eigene Fraktion. ✅ Es gibt nur **einen** Drachen, alles andere sind **Splitter**, die sich
wieder zusammensetzen wollen. Myrkur jagt die Splitter. ✅ **Die Dämonen dienen dem Drachen** und bringen ihm
die Splitter (u. a. Mak'gorax, Surt). Einheiten 💡: Dämonen, Splitterträger, erwachte Splitter (Feuerbrut),
Drachenkinder. ❓ Nur Gegner, oder als DLC spielbar?

⚠️ **Konflikt mit den Platzhaltern:** `myr_imp` und `myr_demon_lord` sind Dämonen (Bilder aus Eldmyrdur),
stehen aber bei Myrkur. 💡 Entweder werden sie zu Myrks umgedeutet (IDs bleiben, nur Namen und Bilder ändern
sich), oder sie wandern später in eine eigene Drachen-Fraktion (`drc_`).

### Weitere Feinde je Feldzug 💡
| Feldzug | Feind |
|---|---|
| Zirael | Gol'dagath (Krieg ab Band 1) + Myrkur |
| Gol'dagath | Myrks an der Spalte, Feuerkopfs Leute, später Zirael |
| Azar | Harkims erweckte Tote und Besessene. ✅ Harkim = von Myrkur korrumpierter Splitterträger → 💡 Gegner unter Myrkur, Boss mit Drachensplitter-Phase |

---

**Vorlage für deine Helden** (einfach ausfüllen, ich übertrage es):
```
Name:            Tier (Champion/Legende/Mythos):     Klasse:
Fantasy (1–2 Sätze):
Fähigkeit (Idee):                     Veredelt/Verderbt (optische Idee):
Erwerb (Anwerben/Story wo):           Referenzbild/Seed:
```
