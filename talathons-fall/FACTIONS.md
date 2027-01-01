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

## Heldenstufen im Match ✅
Jeder Held auf dem Feld lässt sich wie ein Turm zweimal aufwerten: Stufe 2 gibt 20 % mehr LP und Angriff (80 % der Aufstellkosten), Stufe 3 40 % (120 %) und den Bonus.
Ein Rückzug kostet die Stufen. Zahlen in `tools/gen_passives.gd`, entschieden am 01.01.2027.

| Held | Bonus auf Stufe 3 |
|---|---|
| Yskaria | **Flammenklingen:** Hiebe setzen leicht in Brand |
| Thorgrimm | **Ein Gegner mehr:** Block 4 |
| Kessa | **Kopfgeld:** 1 Ressource extra je getötetem Gegner |
| Egon | **Tanzschritt:** weicht 20 % der Nahkampftreffer aus |
| Etrusial | **Henker:** +50 % Schaden gegen Gegner unter 30 % Leben |
| Liliana | **Beherrschung:** überlädt erst nach 8 Wellen |
| Lorin | **Glut des Drachen:** Hiebe setzen in Brand |
| Illya | **Blutdurst:** jeder getötete Gegner heilt sie um 5 % |
| Grom | **Häuptling:** Verbündete auf Nachbarfeldern +15 % Angriff |
| Fala | **Grimms Hunger:** +3 % Angriff je getötetem Gegner, bis 45 % |
| Iskor | **Großwildjäger:** +30 % Schaden gegen Bosse und Elite |
| Reithur | **Erschütterung:** jeder fünfte Hieb betäubt 1 s |
| Arnora | **Eisige Luft:** Gegner in der Nähe 15 % langsamer |
| Thora | **Blut der Ahnen:** Geheilte 3 s lang +15 % Angriff |
| Ardavan | **Weiße Glut:** +25 % Schaden gegen brennende Gegner |
| Azagor | **Weltenbrand:** Fläche +40 % |
| Nadarin | **Wunder Punkt:** jeder vierte Wurf doppelt |
| Kevthar | **Letzter Schwur:** unter 40 % Leben 40 % schneller |
| Ibraham | **Zäher Hund:** unter 50 % Leben 30 % weniger Schaden |
| Shanyi | **Wärme:** Heilung wirkt 3 s nach, zusammen +30 % |

---

## Zirael (erster Feldzug, Demo)
**Farbe:** Gold `#DB9E47` · **Material:** *Ziraels Zorn* (`mat_zireal`; 💡 Splitter geweihter Waffen bzw.
Runen Ascharams) · **Starter:** `zir_warden`
**Basis-Städte** (✅ nur Orte aus dem Roman): Lassau (Heilen, Anwerben) · Feldlager (Truppen) · Samron (Rüstkammer) · 💡 Senatsviertel (Kartentisch)

### Helden (Entwurf)
| ID (bleibt) | Figur | Tier | Klasse / Feld | Fähigkeit (bestehend → Fantasy) | Erwerb |
|---|---|---|---|---|---|
| `zir_warden` | **Thorgrimm** | Champion | Nahkampf, Block 3 / Pfad | Schildstoß (Betäubung) — Akademie-Schildkämpfer | Starter, kehrt nie unter 30 % LP zurück |
| `zir_archer` | 💡 **Kessa**, Söldnerschützin aus dem Feldlager | Champion | Fernkampf / Rand | Salve (Fläche) | Anwerben |
| `zir_mender` | **Yskaria** (Priesterin des Lichts) | Champion | ✅ Nahkampf, Block 2, breite Hiebe / Pfad | Heilende Flamme (Gold mit rotem Rand) | Anwerben 💡 oder Story |
| `zir_etrusial` | **Etrusial** — der schwarze Schwertkämpfer, Myrkurs versiegelte Waffe | Legende | Nahkampf, Block 1 / Pfad | ✅ **Seelenklinge**: ein sehr harter Treffer, heilt ihn um einen Teil des Schadens | Story: Gast in den Rückblenden, fest nach `zir_a1_05`. Geht bei Finsternis verloren (Boss) |
| `zir_bladesinger` | **Egon Lund** — Sohn des Klingenmeisters, Streiter Ascharams | Legende | Mischklasse, Block 2 / Pfad | Klingentanz | Story: nach dem Pakt mit Ascharam (✅ nach `zir_a1_09`). Verlässt das Team bei Chaos (Boss) |
| `zir_liliana` | **Liliana** — Wunderkind-Magierin | Legende | Fernkampf (Fläche) / Rand | ✅ Schaden **wächst mit jeder Welle** auf dem Feld. Bleibt sie zu lange, **überlädt** sie und schadet auch Verbündeten. Rückzug setzt alles zurück | Story: nach `zir_a2_04`. Geht bei Finsternis |
| `zir_myth` | **Lorin Rin** | Mythos | Nahkampf (Zweihänder) / Pfad | ✅ **Tauchen**: stapelt Angriff für die ganze Karte, jeder Einsatz kostet LP | Feldzug-Finale (Finsternis: als veredelter Avatar) |

✅ Die Klingenruferin (`zir_herald`) ist gestrichen, ohne Ersatz.

**Seitenwahl-Optik** 💡: Veredelt = goldene Runen und ein starres Leuchten, „Avatar" mit leerem Blick ·
Verderbt = Glut, Risse und Drachenfeuer.

### Truppen, Türme (bestehend)
| ID | Typ | Rolle | Lore 💡 |
|---|---|---|---|
| `zir_barracks_footman` → `zir_footman` | Kaserne | robuster Blocker | Söldner aus dem Feldlager |
| `zir_barracks_spear` → `zir_spearman` | Kaserne | mehr Schaden, etwas Reichweite | Akademie-Speerträger |
| `zir_ballista` | Turm | Einzelziel, lange Reichweite · *Durchschlag* | Ballista der Stadtwache |
| `zir_sun_spire` | Turm | Fläche · *Sonneneruption* (Betäubung) | Lichtturm mit Runen Ascharams |

---

## Gol'dagath (Norden)
**Farbe** 💡: Eisblau/Schwarz · **Material** 💡: *Myrk-Augen* — die Clans nehmen die Augen erschlagener Myrks
mit (Kap. 3) · **Starter** 💡: Grom
**Basis-Städte** 💡: **Thorg i dalkum** · **Holzstadt** · **Vatnsborg** · **Furu Borg** (genau vier Orte aus Band 1)

### Helden (Entwurf)
| ID 💡 | Figur | Tier | Klasse / Feld | Fähigkeits-Fantasy 💡 | Erwerb |
|---|---|---|---|---|---|
| `gol_grom` | **Grom Schwarzwasser** | Champion | Nahkampf, Block 3 / Pfad | *Axtwirbel*: trifft alle um ihn | Starter |
| `gol_iskor` | **Iskor Hvitur dautha** | Champion | Fernkampf / Rand | *Weißer Tod*: ein Speerwurf, fünffacher Schaden | Anwerben |
| `gol_reithur` | **Reithur ej gor** | Champion | Nahkampf, Block 2 / Pfad | *Keine Feinde, die leben*: betäubt aus Furcht | Anwerben |
| `gol_thora` | ✅ **Thora** vom Plateau der Geister | Champion | Support (Heilung) / Rand | *Ruf der Geister*: große Flächenheilung | Anwerben |
| `gol_fala` | **Fala** mit Grimm | Legende | Nahkampf, Block 2 / Pfad | *Grimm erwacht*: Fläche mit Lebensraub | nach `gol_a1_05` |
| `gol_arnora` | **Arnora** | Legende | Fernkampf mit Fläche / Rand | *Eisige Stimme*: Schaden und Selbstheilung | nach `gol_a1_09` ✅ |
| `gol_illya` | **Illya frá myrkur og eldur** — Drachenmutter (Halbdrache) | Mythos | Nahkampf, Doppelklingen, Block 2 / Pfad | **Dracul-Modus**: lädt durch 12 gefallene Gegner, dann 10 s doppelter Angriff, Fläche und Lebensraub. ✅ Eigene Gestalt auf dem Feld | Feldzug-Finale |

✅ **Fraktionsidentität Feuerblut** (`HeroData.blood_rage`): Je weniger Leben, desto mehr Angriff. Illya, Fala und Thora bis +60 %,
Truppen +50 %, Arnora und die Nordmänner aus anderen Clans +30 %. Heilen kühlt das Blut also ab.

**Truppen/Türme** 💡: Kaserne „Wellenbrecher" (Blocker), Kaserne „Eisbeißer" (Schaden) · Turm „Pfahlwall"
(Einzelziel) · Turm „Feuerstelle der Halle" (Fläche). Eigene Beute: Klinge aus dem Schwarzen Wasser, Walrossmantel, Trinkhorn der Halle.

---

## Azar (Süden)
**Farbe:** Glutrot · **Material:** *Feuergeist-Glut* · **Starter** ✅: Ibraham
**Basis-Städte** 💡: Madina an-Nar · Madina as-Sur · Madina ar-Ramad · Madina al-Bahr
**Spielgefühl** ✅: Gefallene eigene Einheiten kämpfen 8 Sekunden als **Feuergeist** weiter (auf dem Pfad als Blocker, am Rand als Schütze,
höchstens 6 zugleich). Dazu **Brand**, der beim Tod überspringt. Brennende Tote stehen nicht wieder auf.

### Helden ✅ (Zahlen in `tools/campaign_aza.gd`, Fähigkeiten 💡)
| ID | Figur | Tier | Klasse / Feld | Fähigkeit | Erwerb |
|---|---|---|---|---|---|
| `aza_ibraham` | **Ibraham** | Champion | Nahkampf, Block 3 / Pfad | *Zu mir, Regiment!*: ruft drei Blocker | Starter |
| `aza_shanyi` | **Shanyi** | Champion | Heilung / Rand | *Reinigendes Feuer*: Brand in der Fläche | Anwerben |
| `aza_kevthar` | **Kevthar** | Champion | schneller Nahkampf / Pfad | *Blutschwur*: harter Hieb gegen eigene LP | Anwerben (fehlt bei Chaos) |
| `aza_nadarin` | **Nadarin** | Champion | Fernkampf / Rand | *Messerfächer*: Fläche | Anwerben |
| `aza_azagor` | **Azagor** | Legende | Fernkampf, Fläche, Brand / Rand | *Entfesselt*: gewaltige Fläche gegen eigene LP | nach `aza_a1_03` |
| `aza_etrusial`, `aza_liliana` | wie in Zirael, eigene Stufe | Legende | wie in Zirael | wie in Zirael | nach `aza_a2_02` / `aza_a2_03` (gehen bei Finsternis) |
| `aza_ardavan` | **Ardavan** | Mythos | Feuermagier im Nahkampf, Block 2, Fläche, Brand / Pfad | *Agamoths Flamme*: Feuersturm | Feldzug-Finale |

**Truppen/Türme:** Regiment in Ungnade (Blocker), Lager der Glutklingen (Schaden, Brand) · Wallschütze (Einzelziel), Feuerschale (Fläche, Brand).

---

## Gegnerfraktionen
Seit M8 sind die Gegner als **Roster** in `data/rosters/` hinterlegt (erzeugt von `tools/gen_enemies.gd`). Jedes Roster deckt
die 5 Zielklassen ab, dazu kommen 2–3 Elite-Einheiten ab Akt 2/3 und Bosse. Alle Namen und Beschreibungen sind 💡-Entwürfe
in `localization/text.csv` (`UNIT_<ID>_NAME/_DESC`).

**Traits** (Baukasten, `UnitTrait`): Zerfall, Heilaura, Gepanzert (weniger Turmschaden), Regeneration, Brand,
Totenruf, Getarnt (für Türme unsichtbar, bis er geblockt oder getroffen wird oder selbst zuschlägt), Raserei.

| Roster | Nahkampf / Fernkampf / Flieger / Attentäter / Belagerer | Elite | Bosse |
|---|---|---|---|
| **Myrkur** `myr_` | Myrk, Schleimwerfer, Diener des Lichts, Schemen (getarnt), Großer Myrk (einäugig) | Myrk-Brut (Zerfall), Lichtpriester (Heilaura), Tiefen-Myrk (Regeneration, Akt 3) | Herold des Lichts, Myrk-Fürst, Etrusial, Ascharam (Helm zerspringt), Myrk-Fürstling, **Fala** |
| **Der Drache** `drc_` | Dämonenwichtel, Glutspeier (Brand), Wyver (`drc_whelp`), Az Ar Gull (`drc_shard_bearer`), Feuerbrut (Zerfall in Glutlinge) | Ke Baché (`drc_awakened_shard`, Raserei), Höllenhund (Brand) | Dämonenfürst, Mak'gorax, Surt, Drachenfrau (wird zum Leviathan), Leviathan, Azagor, Lorin (`drc_boss_lorin`, Finsternis-Finale; `_robbed` und `_friend` im Gol'dagath-Feldzug) |
| **Gol'dagath-Clans** `gol_` | Clankrieger, Speerwerfer, Eisgeist, Klippenspringer, Rammtrupp | Hallenwächter (gepanzert), Berserker (Raserei) | Feuerkopf, Grom, Iskor (getarnt), Arnora, Blutsonne, Regin Skorrisson, Reithur |
| **Heer von Zireal** `zir_` | Landwehr, Armbrustschütze, Geweihter Falke, Klingenläufer, Ballista | Speerträger, Templer (gepanzert), Feldheiler (Heilaura) | Thorgrimm, Egon Lund, Lorin Rin, Hauptmann Thorgrimm (`zir_boss_captain`, zieht ab) |
| **Harkims Erweckte** `hrk_` | Erweckter, Grabschütze, Aasvogel, Besessener (Raserei), Knochenkoloss | Palastwache (gepanzert), Totenbeschwörer (Totenruf) | Hauptmann der Palastwache, Knochenfürst, Sahir, der Prinz, Kevthar, Harkim (`_coast` zieht ab, im Finale 3 Phasen mit Drachensplitter) |

**Die Alar** (`hrk_alar_blade/_judge/_monk`): fast Mini-Bosse ohne Boss-Leiste. Der Wellen-Generator zieht sie nie selbst, die Karten
setzen sie einzeln (`guards` in `campaign_aza.gd`).

✅ Es gibt nur **einen** Drachen und genau **vier Splitter** (`LORE.md` §2), gewöhnliche Gegner tragen keinen. ✅ **Dämonen haben viele Formen**, Horn, verbrannte Haut und Feuer verbinden sie (der Wichtel erscheint im Spiel in drei Gestalten). ✅ **Dämonen folgen nur der Macht**: Sie zählen zum Drachen,
aber die meisten wollen ihn stürzen (`LORE.md` §2). ✅ `myr_imp`/`myr_demon_lord` heißen jetzt `drc_imp`/`drc_demon_lord`.
✅ Der Drache ist nur Gegner, nicht spielbar. ✅ Helden der Spielfraktionen treten als **benannte Bosse** auf (eigene Einheiten, teamneutral).

### Weitere Feinde je Feldzug 💡
| Feldzug | Feind |
|---|---|
| Zirael | Myrkur, Dämonen in den Rückblenden, ab Akt 2 Gol'dagath-Clans |
| Gol'dagath | Myrks an der Spalte, Feuerkopfs Leute (Gol'dagath-Roster), ab Akt 2 Zireal |
| Azar | Harkims Erweckte und Besessene, Palastwachen, ab Akt 2 die Alar. ✅ Harkim = einst Myrkurs Diener, mit dem Splitter abtrünnig, will selbst der Drache werden → Boss mit Drachensplitter-Phase (im Finale eigenes Bild) |


---

**Vorlage für deine Helden** (einfach ausfüllen, ich übertrage es):
```
Name:            Tier (Champion/Legende/Mythos):     Klasse:
Fantasy (1–2 Sätze):
Fähigkeit (Idee):                     Veredelt/Verderbt (optische Idee):
Erwerb (Anwerben/Story wo):           Referenzbild/Seed:
```
