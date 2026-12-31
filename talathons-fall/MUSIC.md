# Musik

40 Stücke, mit fertigen Prompts für **Suno**. Stil ✅ (31.12.2026): **Jedes Land hat sein eigenes Genre**, verbunden durch Motive und dunkle Stimmung. So wie das Artbook die Bilder zusammenhält, hält dieses Dokument
den Klang zusammen. Effekte, Umgebung und Stimmen: `SOUND.md`. Was noch fehlt und welche Szene welches Stück nutzt: `docs/AUDIO_LIST.md`.

⚠️ **Umbau läuft.** Die Prompts in Abschnitt 6 sind noch die alten, bitte nicht mehr benutzen. Erst `docs/MUSIC_PILOT.md` testen: fünf Stücke nach der neuen Regel.

✅ entschieden · 💡 Entwurf von Claude, bitte korrigieren. **Claude kann Musik nicht hören.** Ob ein Stück passt, entscheidest du.

## 1. So kommt ein Stück ins Spiel
1. In Suno **Custom** wählen, Prompt in das Feld **Style**, die Ausschlüsse in **Exclude**. Bei Stücken ohne Text **Instrumental** einschalten, auch wenn ein wortloser Chor vorkommt.
2. Steht im Rahmen ein **Motiv**, vorher die Vorlage aus `docs/motifs/` hochladen und das Stück daraus erzeugen (Abschnitt 4).
3. Mehrere Fassungen würfeln, in Ruhe anhören, **erst die beste herunterladen** (Abschnitt 2).
4. In Audacity Anfang und Ende auf einen Takt schneiden, bis die Schleife nicht mehr knackt. Lautheit auf **−16 LUFS** normalisieren (*Effekt → Loudness Normalization*). Als **OGG, Qualität 5** exportieren.
5. Ablegen als **`audio/music/<key>.ogg`**, Godot einmal öffnen, fertig. Kein Code nötig.
6. Anhören: Hauptmenü → Chronik → **Musik**. In Entwickler-Builds stehen dort auch neue Stücke, die man im Spiel noch nicht gehört hat.

Fehlt eine Datei, springt das nächstbeste Stück ein (`battle_dark` → `battle_zireal_2` → `battle_zireal_1`), ganz am Ende der Platzhalter aus Eldmyrdur.
Eigene Dateien gehen immer vor Platzhaltern. Schon mit Welle 1 klingt also fast alles neu.

**Eine Szene umstellen:** `data/cutscenes/<name>.tres` im Inspector öffnen, `music_key` ändern. Jedes Bild (`panels`) kann mit eigenem `music_key` das Stück wechseln, `music_far` macht
es dumpf und fern. **Karte:** `music_key` im WaveSet auf einen Key aus dieser Liste setzen. **Boss:** `music_key` an der Einheit.

## 2. Suno: Rechte und Budget
Stand der Bedingungen: gültig seit 3.9.2026, gelesen am 27.12.2026. Vor dem Release noch einmal prüfen, das ersetzt keine Rechtsberatung.
- Verkaufen darf man nur Stücke, die mit bezahltem Abo **offiziell heruntergeladen** wurden. Dieses Recht bleibt nach der Kündigung. Aufnehmen statt herunterladen ist verboten.
- **Pro: 20 Downloads im Monat, Premier: 60.** Würfeln und Anhören kostet nur Guthaben. 40 Stücke = zwei Monate Pro, ohne Reserve. Weitere Downloads lassen sich laut Preisseite kaufen.
- **Remixe durch andere Nutzer ausschalten.** Solche Remixe gehören beiden und dürfen nicht verkauft werden. Eigene Cover und eigene hochgeladene Melodien fallen nach dem Wortlaut nicht darunter.
- Suno garantiert **kein Urheberrecht** an den Stücken. Andere könnten sie also womöglich nachnutzen.
- Nur eigene Melodien hochladen, keine Künstlernamen in Prompts.
- Beim Release auf Steam muss KI-Musik angegeben werden (`ROADMAP.md`, M15).

**Beleg aufheben:** je Stück Link, Datum und Abo-Stufe in Abschnitt 7 eintragen.

| Welle 1 (20) | Welle 2 (20) |
|---|---|
| `main_theme` | `battle_zireal_2` |
| `base_zireal` | `battle_goldagath_2` |
| `base_goldagath` | `battle_azar_2` |
| `base_azar` | `battle_dark` |
| `battle_zireal_1` | `battle_chaos` |
| `battle_goldagath_1` | `boss_ascharam` |
| `battle_azar_1` | `boss_harkim` |
| `boss_zireal` | `boss_leviathan` |
| `boss_goldagath` | `battle_rift` |
| `boss_azar` | `boss_rift` |
| `boss_lorin` | `ritual` |
| `epilogue` | `memory` |
| `story` | `dragon` |
| `farewell` | `end_zireal_dark` |
| `night` | `end_zireal_chaos` |
| `choice` | `end_goldagath_dark` |
| `false_light` | `end_goldagath_chaos` |
| `song_zireal` | `end_azar_dark` |
| `song_goldagath` | `end_azar_chaos` |
| `song_azar` | `song_credits` |

💡 Anfangen mit **`main_theme`**, `base_goldagath` und `false_light`. Passen diese drei zusammen, steht der Stil.

## 3. Klangregel ✅
Das Gegenstück zur Lichtregel im Artbook: **Das Licht lügt, und man kann es hören.**

**Jeder Prompt muss sein Land in den ersten 150 Zeichen verraten.** Könnte das Stück auch in einem anderen Spiel laufen, ist es falsch.

| Kultur | Genre | Leitinstrumente 💡 | Stimme und Raum 💡 |
|---|---|---|---|
| **Zirael, Volk** | Söldner-Folk | Drehleier, Sackpfeife, Schalmei, gekratzte Fidel, Stampfen auf Holz | heisere Männer, Klagechor der Frauen · eng, trocken |
| **Zirael, Macht** | Sakral-Industrial, leicht elektronisch | riesige Orgel, Dampfhammer, Amboss, Uhrwerk, Röhrenglocken, verzerrter Subbass | Chor ohne Vibrato · trockener Chor, riesige Halle |
| **Gol'dagath** | Ritual-Folk | mannshohe Felltrommeln, Knochenhörner, Tagelharpa, dagegen eine einzelne Knochenflöte | Kehlgesang, sehr tiefe Stimmen · offene, eisige Luft |
| **Azar** | Wüsten-Cinematic | Oud, Kanun, Ney, Daf gegen Pipa, Guzheng, Shakuhachi, Taiko | gehaucht und heiser · trockene Trommeln, weiter Hall |

**Form eines Prompts:** Genre-Kreuzung → 3–4 Instrumente **mit Spielweise** → Tempo, Tonart, Takt → Stimme → Raum und Aufnahme → 2–3 Stimmungswörter. Keine Handlung, keine
Figuren, keine Vergleiche. Höchstens 600 Zeichen. Der Ablauf steht als Abschnitts-Tag im Feld „Lyrics“. Ausschlüsse kurz und passend zum Stück.

| Macht | So klingt sie | Woran man sie erkennt |
|---|---|---|
| **Myrkur als Licht** (Ascharam, Veredelung) | reiner hoher Chor, Glas, Glocken | Sie atmet nie und hat keinen Nachhall |
| **Myrkur als Finsternis** (Myrks, Schwarzes Wasser) | sehr tiefer, stehender Ton | Er verschluckt andere Instrumente |
| **Drache** (Alyria, Splitter, Verderbnis) | Herzschlag, glühende tiefe Streicher, Knurren | Sie ist warm |
| **Galdur** (Zitadelle, Ritual) | alte, leicht verstimmte Orgel | Es fehlen Töne |
| **Reich der Nebel** | Luft, Wasser, ferne Töne | kein Takt |

| Land | Darunter |
|---|---|
| **Zirael** | Orgel, Blech und Kirchenglocken der Macht. Von Akt 1 bis 3 überdecken sie das Lied immer mehr |
| **Gol'dagath** | Leere. Zwischen den Schlägen hört man die Kälte |
| **Azar** | der gleichmäßige Schritt der Toten, der nicht atmet |

## 4. Motive 💡
Vorlagen zum Hochladen liegen in `docs/motifs/` (erzeugt von `tools/gen_motifs.gd`). Sie klingen absichtlich schlicht, es geht nur um die Töne. Du kannst jederzeit deine eigene Melodie einsummen.

| Datei | Wer | Töne | Gedanke |
|---|---|---|---|
| `lorin_summen.wav` | Lorin | D F **E** D A · C D F G A F **E** | Einfach genug zum Summen. Endet auf dem E und kommt nie zu Hause an |
| `lorin_zu_schwarzer_sonne.wav` | Lorin → Myrkur | D F **Es** D A · C D F G A F **Es** D | Dieselbe Melodie, viel langsamer. Das E fällt um einen Halbton, und aus dem Lied wird die Sonnenfinsternis |
| `illya.wav` | Illya | A E D E G E · A E D C A | Ein großer Sprung nach oben, immer wieder. Sie fällt nur einmal |
| `ardavan.wav` | Ardavan | E F Gis A Gis F E · H A Gis F E F | Charmant, dreht sich im Kreis und bleibt am Ende einen Ton neben dem Ziel stehen |

**Wo sie wiederkehren:** Lorin in `main_theme`, `boss_lorin`, `epilogue`, `end_zireal_chaos`, `song_credits`. Illya in `song_goldagath` und ihren beiden Enden. Ardavan in seinen beiden Enden.

## 5. Drei erfundene Sprachen ✅
⚠️ **Überholt.** Die neuen Sprachen stehen in `LANGUAGES.md`. Alle 30 Lieder werden von Claude dorthin übersetzt, auch die vier fertigen ✅. Bis der Pilot abgenommen ist, zeigt das Spiel noch die alten Fassungen, darum bleiben sie hier stehen.

Fantasie mit vertrautem Klang, keine echten Sprachen. Geschrieben wie gesprochen, damit Suno sie trifft. Namen und Rufe aus dem Roman bleiben, wie sie sind.

| Sprache | Klang | Wörter |
|---|---|---|
| **Zirael**, das Latein der Straße | rund, gerolltes R, halb verschluckt | *argen* Silber · *star* warten, stehen · *morir* sterben · *pagar* zahlen · *plorar* weinen · *vetre* alt · *sape* weiß |
| **Norden** | hart, kurz, stolz | *thriar* drei · *vintra* Winter · *dautha veg* Weg der Toten · *hun lo* sie lachte · *ubrutin* unzerbrochen · *brast* brach · *mundu* erinnere dich |
| **Azar** | weich, viel Luft, Betonung hinten | *ahné* leise · *naravé* Liebster · *noumé* Name · *sahar* Nacht · *voshé* Stimme · *elué* geh · *navaré* ich halte dich nicht · *tarahé* es tut weh |

Lorins Lied im Abspann mischt alle drei. ⚠️ Keine echten Gebete und keine religiösen Formeln, vor allem nicht bei Azar. Ich habe die Wörter erfunden, aber nicht gegen alle Sprachen der Welt geprüft:
Falls dir eins bekannt vorkommt, tauschen wir es.

Die Texte stehen auch im Spiel (Chronik → Musik). Wer hier eine Zeile ändert, ändert sie auch in `localization/text.csv` (`SONG_…_TEXT`, `SONG_…_MEANING`).

## 6. Die Stücke

---

## Hauptthema

### `main_theme` · Sonnenfinsternis
**Welle 1** · **Wo:** Hauptmenü, Auftakt zum Prolog

Ein Mann summt allein im Dunkeln. Auf halber Strecke fällt ein einziger Ton um einen Halbton, und aus dem Summen wird die schwarze Sonne: tiefes Horn, Streicher, Männerchor. Am Ende ist nur noch das Summen da.

**Rahmen:** 66 BPM · d-Moll · 2:45 · Motiv `lorin_zu_schwarzer_sonne`

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `main_theme`

```text
Dark folk cinematic main theme, D minor, 66 BPM. Opens with a single weary low male voice humming a simple unresolved melody, very close, almost no reverb, faint wind. After one minute the same melody darkens: one note drops by a semitone, a deep sustained drone rises, low brass and bowed cellos take the tune very slowly, a distant wordless male choir swells like an eclipse. Heavy frame drum strokes far apart. Tragic, vast, ancient, not heroic. Ends by collapsing back to the lone humming voice. Raw organic instruments, tape warmth, dark oil painting mood, lots of silence.
```
**Ausschließen:** `EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, lyrics, triumphant fanfare`

**Gut, wenn:** Das Summen klingt müde und nah, nicht schön. Der Übergang darf wehtun, aber man erkennt die Melodie wieder.

---

## Zirael

### `base_zireal` · Taverne in Lassau
**Welle 1** · **Wo:** Basis, Feldzugkarte, Aufstellung und Helden im Zirael-Feldzug

Feldlager und Taverne, leicht angetrunken. Nur manchmal schlägt weit weg eine Glocke, als hörte jemand zu.

**Rahmen:** 84 BPM · d-dorisch · 2:30 · Schleife

```text
Instrumental medieval tavern folk, D dorian, 84 BPM, relaxed and slightly drunk. Worn lute and hurdy-gurdy trade a crooked little tune, soft hand drum, low viol, a squeaky wooden flute that enters late. Warm small room, creaking wood, dry close recording. Every now and then a single cold church bell rings far away and the players hesitate for a beat. Mercenary camp at night, dirty, friendly, a bit sad underneath. Loopable background music, even dynamics, no big climax, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, epic orchestra`

**Gut, wenn:** Man kann beim Heldensortieren zehn Minuten zuhören. Die Glocke stört kurz, und genau das soll sie.

### `battle_zireal_1` · Ein Silber fürs Warten
**Welle 1** · **Wo:** Zirael, Akt 1

Das Lied der Söldner gewinnt noch. Trommel und Drehleier vorn, das Blech der Macht nur als Schatten.

**Rahmen:** 104 BPM · d-Moll · 2:30 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_zireal_1`

```text
Instrumental dark medieval battle folk, D minor, 104 BPM, steady march. Buzzing hurdy-gurdy drone and riff in front, big rope-tensioned field drums, stomping boots, scraped fiddle, rough shawm. Muted low brass and one church bell stay in the background like a threat from above. Landsknecht mercenaries, mud, stubborn pride, rough humour. Gritty live ensemble, close and dry, steady energy suited for long battles, loopable, no long intro, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heroic Hollywood trailer`

**Gut, wenn:** Der Marsch trägt, ohne zu hetzen. Man möchte mitstampfen.

### `battle_zireal_2` · Zehntausend nach Norden
**Welle 2** · **Wo:** Zirael, Akt 2

Derselbe Marsch, aber das Blech übernimmt. Die Drehleier kämpft um ihren Platz und verliert ihn am Ende jedes Durchgangs.

**Rahmen:** 104 BPM · d-Moll · 2:30 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_zireal_2`

```text
Instrumental dark battle march, D minor, 104 BPM. A folk band and a military brass section fight for the same tune: hurdy-gurdy, fiddle and field drums begin it, then cold heavy trombones, horns and church bells roll over them, stiff and too perfect. The hurdy-gurdy keeps breaking through, weaker each time. Snow, exhausted soldiers, a war nobody understands. Gritty folk below, imposing brass above, tense, unresolved, loopable, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, triumphant victory`

**Gut, wenn:** Man hört zwei Musiken, die sich nicht vertragen, und trotzdem ein Stück.

### `boss_zireal` · Der Streiter
**Welle 1** · **Wo:** Bosse im Zirael-Feldzug ohne eigenes Stück (Herold, Feuerkopf, Grom, Egon, Etrusial)

Zweikampf. Klingen als Rhythmus, die Glocken schlagen jetzt im Takt.

**Rahmen:** 126 BPM · d-Moll · 2:15 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `boss_zireal`

```text
Instrumental boss duel, dark medieval folk with orchestra, D minor, 126 BPM, driving 6/8. Ringing blade-like metal percussion, furious hurdy-gurdy ostinato, pounding field drums, stabbing low brass, church bells striking in rhythm, tremolo strings. One proud champion against exhausted friends. Aggressive, dangerous, clear pulse, short breaks of near silence before each new attack. Starts at full force immediately, loopable, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop`

**Gut, wenn:** Es beginnt sofort. Im Spiel geht eine Sekunde Stille voraus, ein Vorspiel würde verpuffen.

### `song_zireal` · Das Lied vom Silber
**Welle 1** · **Wo:** Feldlager (`zir_a1_08`), Aufbruch nach Norden (Akt 2)

Trinklied derer, die für ein Silber gekommen sind. Alle können es, keiner trifft es. Bei Finsternis fehlt es: „Die Männer singen nicht mehr.“

**Rahmen:** 96 BPM · d-dorisch · 2:15

```text
Rowdy medieval mercenary drinking song, D dorian, 96 BPM. A hoarse baritone sings the verses half-spoken, a crowd of drunk off-key men roars the chorus and stamps on wooden boards. Hurdy-gurdy, lute, hand drum, mugs banging on tables. Invented old Romance language, rolled r, rough pronunciation. Funny on the surface, fear underneath: the last verse is quieter and more honest, almost one voice alone, then the crowd saves it. Live room, campfire, no polish.
```
**Ausschließen:** `female lead, clean pop vocals, autotune, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, orchestra`

**Gut, wenn:** Der Chor klingt nach zwanzig Männern und nicht nach einem Studio.

**Text zum Hineinkopieren** (Feld „Lyrics“):
```text
[Verse 1]
Un argen per venir,
Un argen per star,
Nul argen per morir,
Qui va nos pagar?

[Chorus]
Marcha, marcha, pede tardo,
Vin avante, sol detro!
Capitan non sape nada,
E nos sapem men!

[Verse 2 - quieter]
Mater, mater, non plorar,
La bota es nova,
Lo pe es vetre,
La via es longa.

[Chorus]
Marcha, marcha, pede tardo,
Vin avante, sol detro!
Capitan non sape nada,
E nos sapem men!
```

| Gesungen | Bedeutung | Meaning |
|---|---|---|
| Un argen per venir, | Ein Silber fürs Kommen, | A silver for coming, |
| Un argen per star, | ein Silber fürs Warten, | a silver for waiting, |
| Nul argen per morir, | kein Silber fürs Sterben, | no silver for dying, |
| Qui va nos pagar? | wer bezahlt uns das? | who will pay us that? |
| | | |
| Marcha, marcha, pede tardo, | Marschier, marschier, mit müdem Fuß, | March on, march on, with weary foot, |
| Vin avante, sol detro! | der Wein voran, die Sonne im Rücken! | the wine ahead, the sun behind! |
| Capitan non sape nada, | Der Hauptmann weiß von gar nichts, | The captain hasn't got a clue, |
| E nos sapem men! | und wir wissen noch weniger! | and we have even less! |
| | | |
| Mater, mater, non plorar, | Mutter, Mutter, weine nicht, | Mother, mother, do not cry, |
| La bota es nova, | der Stiefel ist neu, | the boot is new, |
| Lo pe es vetre, | der Fuß ist alt, | the foot is old, |
| La via es longa. | der Weg ist lang. | the road is long. |
| | | |
| Marcha, marcha, pede tardo, | Marschier, marschier, mit müdem Fuß, | March on, march on, with weary foot, |
| Vin avante, sol detro! | der Wein voran, die Sonne im Rücken! | the wine ahead, the sun behind! |
| Capitan non sape nada, | Der Hauptmann weiß von gar nichts, | The captain hasn't got a clue, |
| E nos sapem men! | und wir wissen noch weniger! | and we have even less! |

---

## Gol'dagath

### `base_goldagath` · Das oberste Feuer
**Welle 1** · **Wo:** Basis und Bildschirme im Gol'dagath-Feldzug

Die große Halle: Feuer in der Mitte, drum herum Kälte. Fast nichts passiert, und das ist schön.

**Rahmen:** 60 BPM · a-Moll · 2:45 · Schleife

```text
Instrumental sparse Nordic folk, A minor, 60 BPM, very slow. Bowed tagelharpa plays long warm notes, a bone flute answers from far away, soft deep frame drum like a sleeping heart, quiet throat singing hum without words, crackling fire. A huge ice hall with one fire in it: warm in the centre, endless cold around it. Old friends, pipes, silence between the notes. Loopable background, gentle, intimate, no build-up, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, Viking metal, epic trailer`

**Gut, wenn:** Zwischen den Tönen ist Platz. Wenn es nach Wikinger-Trailer klingt: neu würfeln.

### `battle_goldagath_1` · Der Ansturm
**Welle 1** · **Wo:** Gol'dagath, Akt 1

Der monatliche Ansturm. Für die Leute an der Spalte ist das Arbeit, mit Rufen und Gelächter.

**Rahmen:** 112 BPM · a-Moll · 2:30 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_goldagath_1`

```text
Raw Nordic battle folk, A minor, 112 BPM. Huge skin drums played by many hands, growling throat singing used as a rhythm instrument, tagelharpa riff, short horn blasts, wordless shouts of a clan working together. Dry icy air, big gaps between the hits, no strings section. People who do this every month and laugh about it: fierce, physical, never pompous. Steady energy for long battles, loopable, starts right away, no fade out.
```
**Ausschließen:** `lyrics, melodic singing, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heavy metal, epic orchestra`

**Gut, wenn:** Die Trommeln klingen nach Händen und Fell. Kehlgesang ist Rhythmus, keine Melodie.

### `battle_goldagath_2` · Zwei Fronten
**Welle 2** · **Wo:** Gol'dagath, Akt 2

Zwei Fronten: Unter den Trommeln läuft der Marsch der Südländer mit, in einem anderen Takt.

**Rahmen:** 112 BPM · a-Moll · 2:30 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_goldagath_2`

```text
Raw Nordic battle folk under pressure, A minor, 112 BPM. Large skin drums, throat singing and tagelharpa hold one rhythm while a foreign southern march of field drums and a thin hurdy-gurdy pushes against it from the side, slightly out of phase. A very deep sub drone creeps in from below and swallows single drum hits. Fighting on two fronts, tired, defiant, colder and heavier than before. No heroic melody, loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heavy metal, triumphant brass`

**Gut, wenn:** Es fühlt sich an, als käme etwas von zwei Seiten.

### `boss_goldagath` · Thûr Dråck
**Welle 1** · **Wo:** Bosse im Gol'dagath-Feldzug ohne eigenes Stück (Arnora, Thorgrimm, Blutsonne, Regin, Reithur, Iskor, Grom, Fala)

Thûr Dråck, der Zweikampf im Kreis. Der Clan steht drum herum und schlägt den Takt auf die Schilde.

**Rahmen:** 120 BPM · a-Moll · 2:15 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `boss_goldagath`

```text
Nordic ritual duel music, A minor, 120 BPM. A ring of warriors beats axes on wooden shields, deep skin drums, menacing low throat singing, tagelharpa scraping in short aggressive strokes, a cracked war horn. Breath and stomps as percussion. Two people in a circle, one will not leave it. Tension rises in waves, then drops to shield beats alone before it hits again. Immediate start, loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heavy metal, string orchestra`

**Gut, wenn:** Die Schildschläge allein tragen das Stück auch ohne alles andere.

### `song_goldagath` · Die Unzerstörbare
**Welle 1** · **Wo:** Halle der Feuer (`gol_a1_03`), Illya wird Königin (`gol_a2_08`), dumpf und fern in *Die letzten Feuer* (`gol_a3n_05`)

Das Skaldenlied über Illya aus dem Roman. Beim ersten Mal ein Fest, beim letzten Mal singt es in ihrer Erinnerung weiter, und sie erkennt es nicht.

**Rahmen:** 88 BPM · a-Moll · 2:30 · Motiv `illya`

```text
Nordic skald song, A minor, 88 BPM. An old male skald with a gravelly voice tells the verses over tagelharpa and frame drum, a hall full of men and women thunders the chorus in unison with fists on tables and drinking horns. Invented Old Norse sounding language, hard consonants, proud and playful. The last verse is slow and tender, nearly a lullaby, one voice and one string, the fire crackling. No modern production, huge wooden hall reverb.
```
**Ausschließen:** `clean pop vocals, autotune, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, Viking metal, orchestra`

**Gut, wenn:** Den Refrain kann man nach einmal Hören mitbrüllen. Die letzte Strophe tut leise weh.

**Text zum Hineinkopieren** (Feld „Lyrics“):
```text
[Verse 1]
Thriar vintra, dautha veg,
Eldglodi, Eldglodi!
Heim hun kvam, og heim hun lo,
Eldglodi, Eldglodi!

[Chorus - crowd]
Baraathan a'lendur!
Ubrutin, ubrutin!
Baraathan a'lendur!
Isen brast, og hun ikke!

[Verse 2]
Ein brodur slog hun ned,
ein brodur lot hun ga.
Thriar klan ok ein eldur,
sitja alle na.

[Outro - soft, slow]
Drekk, hovding, drekk,
natti er lang.
Drekk, hovding, drekk,
mundu var sang.
```

| Gesungen | Bedeutung | Meaning |
|---|---|---|
| Thriar vintra, dautha veg, | Drei Winter auf dem Weg der Toten, | Three winters on the road of the dead, |
| Eldglodi, Eldglodi! | Feuerblut, Feuerblut! | Fireblood, Fireblood! |
| Heim hun kvam, og heim hun lo, | Heim kam sie, und lachend kam sie heim, | Home she came, and laughing she came home, |
| Eldglodi, Eldglodi! | Feuerblut, Feuerblut! | Fireblood, Fireblood! |
| | | |
| Baraathan a'lendur! | Baraathan a'lendur! | Baraathan a'lendur! |
| Ubrutin, ubrutin! | Unzerbrochen, unzerbrochen! | Unbroken, unbroken! |
| Baraathan a'lendur! | Baraathan a'lendur! | Baraathan a'lendur! |
| Isen brast, og hun ikke! | Das Eis zerbrach, und sie nicht! | The ice broke, and she did not! |
| | | |
| Ein brodur slog hun ned, | Einen Bruder schlug sie nieder, | One brother she struck down, |
| ein brodur lot hun ga. | einen Bruder ließ sie gehen. | one brother she let go. |
| Thriar klan ok ein eldur, | Drei Stämme und ein Feuer, | Three clans and one fire, |
| sitja alle na. | alle sitzen nah daran. | all are sitting close. |
| | | |
| Drekk, hovding, drekk, | Trink, Häuptling, trink, | Drink, chieftain, drink, |
| natti er lang. | die Nacht ist lang. | the night is long. |
| Drekk, hovding, drekk, | Trink, Häuptling, trink, | Drink, chieftain, drink, |
| mundu var sang. | vergiss nicht unser Lied. | do not forget our song. |

---

## Azar

### `base_azar` · Lampen am Hafen
**Welle 1** · **Wo:** Basis und Bildschirme im Azar-Feldzug

Nacht am Hafen. Warm und sehnsüchtig, doch der tiefe Puls darunter atmet nicht mit.

**Rahmen:** 72 BPM · e-phrygisch-dominant · 2:45 · Schleife

```text
Instrumental desert harbour night music, E phrygian dominant, 72 BPM. Warm oud plays a longing melody, breathy ney flute drifts above, soft frame drum with fingertips, small brass bells, distant water. Beneath it an almost inaudible low pulse that never breathes and never changes, slightly wrong. Lanterns, wine, exile, a man who jokes too much. Sensual, calm, melancholy, dry and close recording. Loopable background, no climax, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, belly dance cliché, epic orchestra`

**Gut, wenn:** Man bemerkt den Puls erst nach einer Minute, dann hört man ihn immer.

### `battle_azar_1` · Der Wall bricht
**Welle 1** · **Wo:** Azar, Akt 1

Der Wall bricht. Heiße, schnelle Trommeln der Lebenden gegen den starren Schritt der Toten.

**Rahmen:** 116 BPM · e-phrygisch-dominant · 2:30 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_azar_1`

```text
Instrumental desert battle music, E phrygian dominant, 116 BPM. Hot fast hand drums, darbuka and big frame drums, biting oud riff, shrill double-reed horn calls, clapping. Underneath a second rhythm: dull, stiff, perfectly even footsteps that never speed up, with a breathless low choir tone. The living play wildly, the dead simply walk. Heat, sand, burning walls, desperate courage. Strong pulse, loopable, starts immediately, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, belly dance cliché, Hollywood orchestra`

**Gut, wenn:** Man kann beide Rhythmen getrennt mitklopfen.

### `battle_azar_2` · Unter dem Kiel
**Welle 2** · **Wo:** Azar, Akt 2

Fremde Küste. Die Toten gehen über den Meeresgrund. Die Hitze fehlt, Wasser und Kälte sind dazugekommen.

**Rahmen:** 108 BPM · e-phrygisch · 2:30 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_azar_2`

```text
Instrumental dark battle music, E phrygian, 108 BPM. Oud and frame drums from the desert sound lost in a cold sea fog: wet reverb, slow swells of low strings, creaking ship wood, muted bells. The even march of the dead has become louder and the hand drums have to play around it. A ney flute cries out in short phrases. Refugees on a foreign shore, few against many. Tense, driving, sorrowful, loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, belly dance cliché, triumphant brass`

**Gut, wenn:** Der Schritt der Toten ist jetzt vorn. Das ist der Unterschied zu Akt 1.

### `boss_azar` · Zwölf Reiter in Rot
**Welle 1** · **Wo:** Bosse im Azar-Feldzug ohne eigenes Stück (Knochenfürst, Hauptmann, Sahir, Prinz, Kevthar, Azagor)

Die Alar kommen zu zwölft und lächeln. Schnell, elegant, mörderisch.

**Rahmen:** 138 BPM · e-phrygisch-dominant · 2:15 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `boss_azar`

```text
Instrumental boss fight, desert ritual music, E phrygian dominant, 138 BPM, whirling 6/8. Razor-fast frame drums and darbuka, stabbing oud and qanun figures, blazing double-reed horns, metallic scrapes like curved swords, a breathless wordless male choir on one single note. Twelve riders in red silk, graceful and murderous. Sudden stops, then an even faster return. Starts at full speed, loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, belly dance cliché`

**Gut, wenn:** Es dreht sich wie ein Tanz, bei dem jemand stirbt.

### `song_azar` · Die Lampe im Fenster
**Welle 1** · **Wo:** *Lebewohl* (`aza_a3c_03`)

Eine Frau hat ein Jahr lang mit ihrem toten Bruder am Tisch gesessen. Heute lässt sie ihn gehen.

**Rahmen:** 58 BPM · e-phrygisch · 2:45

```text
Intimate lament, E phrygian, 58 BPM, very slow and free. One mature female voice, fragile and close, sings in an invented soft southern language, tiny ornaments, no belting. A single oud, later a low ney flute, a frame drum touched once per bar. In the last chorus a few other women join quietly, each slightly apart. Saying goodbye to someone who died long ago: no drama, only tenderness and exhaustion. Dry room, audible breath, long silence at the end.
```
**Ausschließen:** `male lead, choir pads, belting, autotune, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, orchestra, religious chant`

**Gut, wenn:** Man hört sie Luft holen. Sie weint nicht, sie ist fertig damit.

**Text zum Hineinkopieren** (Feld „Lyrics“):
```text
[Verse 1]
Ahné, ahné, naravé,
miravé sul kadré.
Una sahar va, una sahar né,
ta noumé sulavé.

[Chorus]
Elué, elué, navaré,
sova ne tarahé.
Elué, elué, navaré,
sova mi tarahé.

[Verse 2 - quieter]
Pané sul mesaré,
manu sin parolé.
Tuta sahar mi atendé
ta voshé, ta voshé.

[Chorus]
Elué, elué, navaré,
sova ne tarahé.
Elué, elué, navaré,
sova mi tarahé.
```

| Gesungen | Bedeutung | Meaning |
|---|---|---|
| Ahné, ahné, naravé, | Leise, leise, Liebster, | Softly, softly, dearest, |
| miravé sul kadré. | die Lampe steht im Fenster. | the lamp is in the window. |
| Una sahar va, una sahar né, | Eine Nacht geht, eine Nacht kommt, | One night goes, one night comes, |
| ta noumé sulavé. | dein Name bleibt warm. | your name stays warm. |
| | | |
| Elué, elué, navaré, | Geh, geh, ich halte dich nicht, | Go, go, I will not hold you, |
| sova ne tarahé. | es tut dir nicht weh. | it does not hurt you. |
| Elué, elué, navaré, | Geh, geh, ich halte dich nicht, | Go, go, I will not hold you, |
| sova mi tarahé. | es tut nur mir weh. | it only hurts me. |
| | | |
| Pané sul mesaré, | Das Brot steht auf dem Tisch, | The bread is on the table, |
| manu sin parolé. | die Hand hat keine Worte. | the hand has no words. |
| Tuta sahar mi atendé | Jede Nacht habe ich gewartet | Every night I waited |
| ta voshé, ta voshé. | auf deine Stimme, deine Stimme. | for your voice, your voice. |
| | | |
| Elué, elué, navaré, | Geh, geh, ich halte dich nicht, | Go, go, I will not hold you, |
| sova ne tarahé. | es tut dir nicht weh. | it does not hurt you. |
| Elué, elué, navaré, | Geh, geh, ich halte dich nicht, | Go, go, I will not hold you, |
| sova mi tarahé. | es tut nur mir weh. | it only hurts me. |

---

## Akt 3

### `battle_dark` · Geliehenes Licht
**Welle 2** · **Wo:** Akt 3 Finsternis, alle Feldzüge

Geliehenes Licht. Alles ist sauber, alles ist im Takt, niemand singt. Nur Marschtritt, Glas und ein Chor ohne Atem.

**Rahmen:** 100 BPM · fis-Moll · 2:45 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_dark`

```text
Instrumental cold ceremonial battle music, F sharp minor, 100 BPM, absolutely even march. Thousands of identical footsteps as percussion, glass harmonica, high pure wordless choir that never breathes and has no reverb, tubular bells, low brass in perfect unison. Beautiful, clean and wrong: an army with empty eyes under a cold golden light. No folk instruments, no human imperfection, no emotion. Slowly tightening, hypnotic, loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, warm strings, folk, heroic fanfare`

**Gut, wenn:** Es ist schön, und man möchte weg.

### `battle_chaos` · Glut
**Welle 2** · **Wo:** Akt 3 Chaos, alle Feldzüge

Glut. Instrumente aller drei Länder spielen zum ersten Mal zusammen, unordentlich und lebendig, darunter ein Drachenherz.

**Rahmen:** 124 BPM · d-Moll · 2:45 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_chaos`

```text
Instrumental wild ritual battle folk, D minor, 124 BPM. Hurdy-gurdy, tagelharpa and oud play together for the first time, untidy and burning, over massive heartbeat drums, growling low cellos and ember-like crackling percussion. Wordless shouts from different peoples. Bows scrape, skins nearly tear, the tempo pushes forward. Freedom that may burn the world down: ecstatic, dangerous, alive. Loopable, starts immediately, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heavy metal, clean orchestra, heroic trailer`

**Gut, wenn:** Es klingt wie Leute, die zusammengehören und kaum geprobt haben.

---

## Bosse mit eigenem Stück

### `boss_lorin` · Lorin singt
**Welle 1** · **Wo:** Boss Lorin in Zirael und Gol'dagath, Erinnerung in der Schwellenwelt

„Lorin singt. Die Welt fängt Feuer.“ Das Summen aus dem Menü kommt wieder, erst allein, dann als brennender Chor.

**Rahmen:** 118 BPM · d-Moll · 2:45 · Motiv `lorin_zu_schwarzer_sonne`

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `boss_lorin`

```text
Tragic boss battle, dark folk orchestra, D minor, 118 BPM. A weary male voice hums a simple tune for only a few seconds, then the same melody explodes as a roaring wordless male choir over heartbeat drums, blazing low strings, distorted hurdy-gurdy and heavy brass. In the middle everything drops away and the lone humming returns, off beat, almost laughing, before the fire comes back larger. Fighting a friend who could have won long ago. Enormous, sorrowful, frightening, loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, victorious fanfare`

**Gut, wenn:** Man erkennt die Melodie aus dem Menü. Der Moment in der Mitte ist der wichtigste.

### `boss_ascharam` · Der Drachentöter
**Welle 2** · **Wo:** Boss Ascharam (Zirael, Chaos)

Erst ein Gottesdienst, dann bricht die Maske: Derselbe Choral, nur ist jetzt zu hören, was die ganze Zeit darunter war.

**Rahmen:** 108 BPM · fis-Moll · 2:45

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `boss_ascharam`

```text
Boss battle in two faces, F sharp minor, 108 BPM. First half: majestic sacred hymn, radiant high wordless choir without breath, glass harmonica, bells, shining organ, too pure to trust. Then the mask cracks: the choir detunes, an immense sub-bass drone swallows the bells, the hymn continues backwards and black, wet scraping sounds, brutal slow drums. A god who was only ever a servant. Awe turning into horror, no folk instruments. Loopable, no fade out.
```
**Ausschließen:** `lyrics, latin words, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heroic fanfare`

**Gut, wenn:** Der Bruch in der Mitte ist unüberhörbar, die Melodie bleibt dieselbe.

### `boss_harkim` · Der Heilige von Kazuun
**Welle 2** · **Wo:** Boss Harkim (Azar)

Ein Gebet, das zum Befehl wird. Ein alternder Junge auf einem Seidenkissen, und ein ganzes Land von Toten antwortet ihm.

**Rahmen:** 112 BPM · e-phrygisch-dominant · 2:45

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `boss_harkim`

```text
Boss battle, dark desert ritual, E phrygian dominant, 112 BPM. A gentle, almost childlike wordless male voice sings a short phrase, and thousands of dead voices repeat it in flat unison without breath. Each repetition is louder and closer. Huge frame drums, stiff marching pulse, oud figures that turn to scraping metal, deep glowing strings, low growl of a dragon shard beating like a second heart. Seductive, then merciless. Loopable, no fade out.
```
**Ausschließen:** `lyrics, real religious chant, call to prayer, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, belly dance cliché`

**Gut, wenn:** Ruf und Antwort sind klar zu hören. ⚠️ Es darf nicht nach echtem Gebetsruf klingen, sonst neu würfeln.

### `boss_leviathan` · Die Frau vom Ìsnef
**Welle 2** · **Wo:** Boss Drachenfrau und Leviathan (Zirael, Gol'dagath)

Eine Frau im Wasser, dann etwas sehr Großes. Kein Bösewicht, sondern jemand, der noch einmal sterben soll.

**Rahmen:** 96 BPM · c-Moll · 2:45

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `boss_leviathan`

```text
Boss battle at sea, dark orchestral folk, C minor, 96 BPM, heavy swaying 6/8. A lonely wordless female voice over dark water, then the deep wakes: whale-like groans, colossal slow drums like waves against a cliff, glowing low strings, bass horns, ember crackle under water. The female voice stays above the storm, sorrowful, never evil. Vast scale, tidal rise and fall, majestic and tragic. Loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, pirate shanty, heroic fanfare`

**Gut, wenn:** Die Frauenstimme ist auch im größten Lärm noch zu hören.

---

## Stimmungen für Szenen

### `story` · Am Rand des Lichts
**Welle 1** · **Wo:** Rund 100 ruhige Szenen, Chronik

Bett für Dialoge. Es kommentiert nichts, es ist nur da.

**Rahmen:** 56 BPM · d-Moll · 3:00 · Schleife

```text
Instrumental quiet dark folk underscore, D minor, 56 BPM, extremely sparse. Single plucked lute notes, soft bowed viola da gamba, faint wind, a low warm drone. Long pauses, no melody that asks for attention, no percussion. Meant to lie under dialogue: neutral, thoughtful, a little cold, like dim light on an old oil painting. Even volume, seamless loop, no build-up, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, drums, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop`

**Gut, wenn:** Man kann dabei lesen und merkt hinterher nicht mehr, wie es ging.

### `memory` · Fünf Kinder
**Welle 2** · **Wo:** Alle Rückblenden: Karten 1–5 in Zirael, Falas Kindheit im Wasser

Fünf Kinder, ein geklauter Apfel. Warm und verstimmt, wie eine Erinnerung, die man zu oft angefasst hat.

**Rahmen:** 76 BPM · F-Dur · 2:30 · Schleife

```text
Instrumental nostalgic folk, F major with dark turns, 76 BPM. A small wooden music-box-like psaltery and a simple recorder play a childish tune, soft lute, one warm fiddle. Slightly out of tune and faded, as if remembered too often. Summer forest, stolen apples, five friends, and something breathing behind the trees: now and then a low note makes the tune stumble. Tender, bittersweet, light. Loopable, no drums, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, cute cartoon music`

**Gut, wenn:** Es ist hell, ohne niedlich zu sein.

### `night` · Die Nacht davor
**Welle 1** · **Wo:** Liliana und Ardavan, letzte Wachen, Gespräche am Feuer

Zwei Menschen reden leise, weil morgen alles vorbei sein kann.

**Rahmen:** 54 BPM · G-Dur/e-Moll · 2:45 · Schleife

```text
Instrumental intimate night music, E minor leaning to G major, 54 BPM. Soft solo cello and lute close together, like two people talking quietly, a breath of flute, embers crackling. Warm, vulnerable, hesitant; phrases end as questions. The night before a battle, a hand held for the first time. No drums, no swelling romance strings, no sweetness. Dry intimate recording, slow, gentle, loopable, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, drums, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, Hollywood love theme, piano ballad`

**Gut, wenn:** Zwei Stimmen, die einander zuhören. Kein Kitsch.

### `farewell` · Bis ans Ende der Welt
**Welle 1** · **Wo:** Die großen Abschiede und Todesszenen (rund 35 Szenen)

Jemand geht. Kein Schluchzen, sondern das Lied von jemandem, der danach das Lager aufräumen muss.

**Rahmen:** 50 BPM · a-Moll · 2:45 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `farewell`

```text
Instrumental dark folk elegy, A minor, 50 BPM. One solo fiddle with gut strings, raw and trembling, over a very low drone, later joined by a second fiddle that cannot quite follow. Sparse frame drum like slow footsteps in snow. Restrained grief, dignity, cold morning after a loss. Long silences, no choir, no swelling orchestra, no resolution at the end of the phrases. Loopable, quiet enough for dialogue, no fade out.
```
**Ausschließen:** `vocals, singing, lyrics, spoken word, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, piano ballad, epic strings`

**Gut, wenn:** Es trauert, ohne zu drängen. Nach zehn Szenen soll man es fürchten.

### `choice` · Licht oder Glut
**Welle 1** · **Wo:** Seitenwahl: Szene am Ende von Akt 2 und der Bildschirm mit der Entscheidung

Licht oder Glut. Zwei Klänge stehen sich gegenüber, und dazwischen ist kein Boden.

**Rahmen:** 60 BPM · d ohne Terz · 2:30 · Schleife

```text
Instrumental suspense, ritual and still, on open fifths over D, 60 BPM. Left side: cold glass tones and a pure breathless choir note. Right side: glowing low strings, ember crackle and a slow dragon heartbeat. They alternate and never play together, separated by silence. In the centre a single weary hurdy-gurdy tone that wavers and will not decide. Solemn, dangerous, hypnotic, no melody, no resolution. Seamless loop, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heroic fanfare, drums groove`

**Gut, wenn:** Beide Seiten locken. Keine klingt nach der richtigen Antwort.

### `false_light` · Fürchte dich nicht
**Welle 1** · **Wo:** Immer wenn Ascharam oder sein Licht spricht

„Fürchte dich nicht.“ Der schönste Klang im ganzen Spiel, und der einzige ohne Nachhall.

**Rahmen:** 52 BPM · fis-Dur, das nach Moll kippt · 2:30 · Schleife

```text
Instrumental sacred ambience, F sharp, 52 BPM. High boys-choir-like wordless voices, perfectly pure, never taking a breath, glass harmonica, soft bells, warm organ light. Heavenly and comforting, completely dry without any natural reverb, which feels wrong. Every so often the major chord turns to minor for one moment and a tone far below human hearing stirs. A god who says do not be afraid. Very slow, beautiful, uncanny, loopable, no drums, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, folk instruments, horror stingers`

**Gut, wenn:** Beim ersten Mal findet man es tröstlich, beim fünften nicht mehr.

### `dragon` · Sie schläft
**Welle 2** · **Wo:** Alyria, Splitter, Leviathan, Agamoth

Etwas sehr Altes schläft unter allem und träumt laut.

**Rahmen:** 48 BPM · c-Moll · 2:45 · Schleife

```text
Instrumental deep mythic ambience, C minor, 48 BPM. A colossal slow heartbeat, glowing low strings and bass clarinet, subterranean growls that almost form a melody, crackling embers, a faint warm wordless female voice deep inside the mountain. Ancient, wounded, dangerous but not evil; heat instead of darkness. It breathes in and out like a sleeping giant. No action rhythm, no jump scares, loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, horror stingers, heroic fanfare`

**Gut, wenn:** Es ist warm. Das unterscheidet den Drachen von Myrkur.

---

## Die sechs Enden

### `end_zireal_dark` · Drei Tage Glocken
**Welle 2** · **Wo:** Ende Zirael, Finsternis

Die Glocken läuten drei Tage lang. Lorin fragt nach Befehlen.

**Rahmen:** 63 BPM · fis-Moll · 2:15

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `end_zireal_dark`

```text
Instrumental hollow victory, F sharp minor, 63 BPM. Great church bells ring in celebration, bright brass and a pure breathless choir hold a perfect festive chord that never moves. Under it a lone weary hurdy-gurdy tries to start an old drinking song and stops after a few notes, again and again, until it gives up. The bells go on without anyone. Grand, empty, devastating. Slow ending on one bell and a deep drone.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, happy triumph`

**Gut, wenn:** Das Söldnerlied bricht ab, und der Jubel merkt es nicht.

### `end_zireal_chaos` · Ein Feuer am Fjord
**Welle 2** · **Wo:** Ende Zirael, Chaos

Am Ufer brennt ein Feuer. Hat jemand was zu essen? Vielleicht brennt morgen die Welt.

**Rahmen:** 72 BPM · d-dorisch · 2:30 · Motiv `lorin_summen`

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `end_zireal_chaos`

```text
Instrumental warm weary homecoming folk, D dorian, 72 BPM. Lute and hurdy-gurdy find their old crooked tavern tune again, tired hands, a hand drum on a knee, someone hums along with a low male voice. Far out on the water glows a deep, slow dragon heartbeat, friendly for now. Survivors around a fire by a fjord, too hungry to be solemn. Relief, humour, an uneasy horizon. Ends quietly with the humming alone.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, epic orchestra`

**Gut, wenn:** Es ist das Tavernenstück aus der Basis, nur müder und glücklicher.

### `end_goldagath_dark` · Keiner zählt mehr
**Welle 2** · **Wo:** Ende Gol'dagath, Finsternis

Das oberste Feuer ist aus. Es gibt nichts mehr zu zählen.

**Rahmen:** 44 BPM · a-Moll · 2:15 · Motiv `illya`

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `end_goldagath_dark`

```text
Instrumental frozen elegy, A minor, 44 BPM. A bone flute plays a proud hall song far too slowly, note by note, as if nobody remembers the words. No fire, no drums, only wind in an empty ice hall and a deep black drone that rises until it covers the flute. For a moment a tagelharpa answers, then breaks off. Absolute loneliness of a queen who no longer feels cold. Ends in the drone and silence.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, epic choir, heroic fanfare`

**Gut, wenn:** Wer „Die Unzerstörbare“ kennt, erkennt sie wieder. Illya nicht.

### `end_goldagath_chaos` · Runter
**Welle 2** · **Wo:** Ende Gol'dagath, Chaos

Sie geht ins Schwarze Wasser, ohne sich umzudrehen, und das Wasser beginnt zu dampfen.

**Rahmen:** 80 BPM · a-Moll · 2:30 · Motiv `illya`

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `end_goldagath_chaos`

```text
Instrumental Nordic descent, A minor, 80 BPM. Begins with one frame drum and footsteps, a proud tagelharpa theme rises with each step, throat singing and big drums join like a clan standing at the shore, glowing low strings beneath the water. At the peak everything sinks at once below the surface: muffled, warm, heartbeat only. Then a small lonely fiddle over embers. Defiant, heroic without triumph, open ending.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, victory fanfare`

**Gut, wenn:** Der Moment des Untertauchens ist zu hören.

### `end_azar_dark` · Der König ohne Herz
**Welle 2** · **Wo:** Ende Azar, Finsternis

Der König ohne Herz lächelt. Zum Frühstück gibt es keine Witze mehr.

**Rahmen:** 56 BPM · e-Moll · 2:15 · Motiv `ardavan`

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `end_azar_dark`

```text
Instrumental desolate royal music, E minor, 56 BPM. A charming oud melody is played perfectly and without any feeling, over the even footsteps of the dead and a breathless golden choir. Where the tune used to smile there is now a missing note, a small hole in every phrase. Cold bells, no heat, no drum with human hands. Polite, empty, heartbreaking. The melody ends exactly in time, mid-sentence.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, belly dance cliché, epic orchestra`

**Gut, wenn:** Die Lücke in der Melodie fällt jedes Mal auf.

### `end_azar_chaos` · Am Morgen backt jemand Brot
**Welle 2** · **Wo:** Ende Azar, Chaos

Die Toten setzen sich hin und schließen die Augen. Am Morgen backt jemand Brot. Und in ihm flüstert etwas.

**Rahmen:** 66 BPM · e-phrygisch, nach E-Dur öffnend · 2:30 · Motiv `ardavan`

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `end_azar_chaos`

```text
Instrumental dawn after a long night, E, 66 BPM. A breath of ney flute, then oud and frame drum begin gently, as if a city wakes up; soft hand claps, small bells, warm low strings. For the first time the stiff pulse of the dead is gone and the music can breathe. Joy with wet eyes. Near the end a deep ember-like whisper answers the oud with its own melody, friendly and wrong. Ends open on that answer.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, belly dance cliché, triumphant orchestra`

**Gut, wenn:** Man merkt, dass der tote Puls fehlt, bevor man weiß, warum.

---

## Epilog und Abspann

### `epilogue` · In ziemlich vielen Stücken
**Welle 1** · **Wo:** Epilog, Auftakt der Schwellenwelt

Reich der Träume. Jemand setzt Lorin wieder zusammen, Ton für Ton. Am Ende schlägt etwas in Yskarias Händen.

**Rahmen:** 50 BPM · ohne festen Takt, d · 3:30 · Motiv `lorin_summen`

```text
Instrumental floating dream music, free tempo around 50 BPM, centred on D. Fragments of a simple hummed melody drift through mist on single instruments: a lute note, a flute, a glass tone, a bowed string, never complete at first. Slowly the pieces find each other until a low male voice hums the whole tune once, very softly. Then a small warm heartbeat begins alone. Weightless, strange, tender, a little humorous, endless space, no drums. Ends on the heartbeat.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, epic choir, new age spa music`

**Gut, wenn:** Die Melodie setzt sich wirklich zusammen. Der Herzschlag kommt erst zum Schluss.

### `song_credits` · Was er summte
**Welle 2** · **Wo:** Abspann

Lorins Summen bekommt Worte. Er hat in allen drei Ländern gelebt, darum mischt sein Lied alle drei Sprachen.

**Rahmen:** 66 BPM · d-Moll · 3:00 · Motiv `lorin_summen`

```text
Dark folk ballad, D minor, 66 BPM. A weary low male voice, rough, close and unpolished, first only hums, then sings in an invented mixed old language, dry humour in the sadness. Lute alone at first, then tagelharpa, oud and hurdy-gurdy enter one by one like old friends sitting down at a fire. No drums until the last chorus, then only a soft frame drum. Ends as it began: humming, one breath, silence.
```
**Ausschließen:** `female lead, clean pop vocals, autotune, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, epic orchestra`

**Gut, wenn:** Er klingt wie einer, der nicht wusste, dass jemand zuhört.

**Text zum Hineinkopieren** (Feld „Lyrics“):
```text
[Intro - humming]
Hmm, hmm, hmm, hmm …

[Verse 1]
Un argen, ein eldur, una noumé,
thriar via, nul detro.
Mundu mi, elué mi,
ikke pagar, ikke plorar.

[Chorus]
Eldur drekk, myrkur drekk,
e mi sto, e mi sto.
Heim, heim, pede tardo,
natti es longa, e mi sto.

[Verse 2]
Una voshé sin manu,
una manu sin noumé.
Quel volo, quel so,
quel so, quel volo.

[Outro - humming]
Heim, heim, pede tardo,
sova ne tarahé.
Hmm, hmm, hmm, hmm …
```

| Gesungen | Bedeutung | Meaning |
|---|---|---|
| Hmm, hmm, hmm, hmm … | Hmm, hmm, hmm, hmm … | Hmm, hmm, hmm, hmm … |
| | | |
| Un argen, ein eldur, una noumé, | Ein Silber, ein Feuer, ein Name, | One silver, one fire, one name, |
| thriar via, nul detro. | drei Wege, keiner zurück. | three roads, and none leads back. |
| Mundu mi, elué mi, | Erinnert euch an mich, lasst mich gehen, | Remember me, let me go, |
| ikke pagar, ikke plorar. | nicht zahlen, nicht weinen. | do not pay, do not cry. |
| | | |
| Eldur drekk, myrkur drekk, | Das Feuer trinkt, das Dunkel trinkt, | The fire drinks, the darkness drinks, |
| e mi sto, e mi sto. | und ich stehe, und ich stehe. | and I stand, and I stand. |
| Heim, heim, pede tardo, | Heim, heim, mit müdem Fuß, | Home, home, with weary foot, |
| natti es longa, e mi sto. | die Nacht ist lang, und ich stehe. | the night is long, and I stand. |
| | | |
| Una voshé sin manu, | Eine Stimme ohne Hand, | A voice without a hand, |
| una manu sin noumé. | eine Hand ohne Namen. | a hand without a name. |
| Quel volo, quel so, | Was ich will, das bin ich, | What I want, that I am, |
| quel so, quel volo. | was ich bin, das will ich. | what I am, that I want. |
| | | |
| Heim, heim, pede tardo, | Heim, heim, mit müdem Fuß, | Home, home, with weary foot, |
| sova ne tarahé. | es tut nicht weh. | it does not hurt. |
| Hmm, hmm, hmm, hmm … | Hmm, hmm, hmm, hmm … | Hmm, hmm, hmm, hmm … |

---

## Schwellenwelt und Ritual

### `battle_rift` · Kein Grund
**Welle 2** · **Wo:** Schwellenwelt (bis zu 20 Minuten am Stück), fern auf ihrem Bildschirm

Hinab ohne Ende. Ein Puls, der nicht schneller wird und trotzdem näher kommt.

**Rahmen:** 92 BPM · d, ohne Tongeschlecht · 3:30 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `battle_rift`

```text
Instrumental hypnotic dark ritual battle music, D, 92 BPM. One deep steady pulse that never changes, layered frame drums that shift slowly against each other, low drone, distant fragments of hurdy-gurdy, tagelharpa and oud like echoes of older battles, breath and water. Very repetitive, trance-like, dark but not tiring, no big melody and no loud peaks, so it can play for twenty minutes. A descent without a floor. Seamless loop, no intro, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heroic fanfare, sudden climaxes`

**Gut, wenn:** Nach drei Durchläufen nervt es noch nicht. Das ist hier das einzige Kriterium, das zählt.

### `boss_rift` · Er vergisst nichts
**Welle 2** · **Wo:** Bosse der Schwellenwelt

Er vergisst nichts. Alte Feinde kommen zurück, und sie klingen fast wie damals.

**Rahmen:** 112 BPM · d-Moll · 2:15 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `boss_rift`

```text
Instrumental boss battle from a drowned memory, D minor, 112 BPM. War drums, brass and folk strings heard as if through black water, half reversed, then breaking the surface with full force. An enormous sub drone, a breathless choir, scraping ice, a rhythm that limps on purpose. Old enemies returning slightly wrong. Oppressive, powerful, relentless, short waves of clarity and drowning. Starts at full force, loopable, no fade out.
```
**Ausschließen:** `lyrics, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, heroic fanfare, dubstep`

**Gut, wenn:** Auftauchen und Untergehen wechseln sich ab.

### `ritual` · Ich darf nicht gehen
**Welle 2** · **Wo:** Galdurs Zitadelle, erstes Ritual

St. Ohmear fegt. Die Orgel ist verstimmt, seit ihr Herr versiegelt ist, und er spielt trotzdem jeden Tag.

**Rahmen:** 46 BPM · g-Moll · 3:00 · Schleife

**Gesungene Fassung:** `LYRICS.md`, Abschnitt `ritual`

```text
Instrumental sacred music in a ruin, G minor, 46 BPM. An ancient pipe organ, wheezing and slightly out of tune, plays a solemn slow chorale with missing notes, a few very low monk-like voices hum without words, dust and stone falling far away, faint magical shimmer. An old wise priest with a dark aura who may not leave. Reverent, patient, uncanny, deep cathedral reverb with an open roof. Loopable, no drums, no fade out.
```
**Ausschließen:** `lyrics, latin words, EDM, synthwave, trap, rock drum kit, electric guitar, modern pop, horror stingers, happy church music`

**Gut, wenn:** Die Orgel ist krank, nicht gruselig.

---

## 7. Belege
| Key | Suno-Link | Heruntergeladen am | Abo | Passt? |
|---|---|---|---|---|
| `main_theme` | | | | |
| `base_zireal` | | | | |
| `base_goldagath` | | | | |
| `base_azar` | | | | |
| `battle_zireal_1` | | | | |
| `battle_zireal_2` | | | | |
| `battle_goldagath_1` | | | | |
| `battle_goldagath_2` | | | | |
| `battle_azar_1` | | | | |
| `battle_azar_2` | | | | |
| `battle_dark` | | | | |
| `battle_chaos` | | | | |
| `boss_zireal` | | | | |
| `boss_goldagath` | | | | |
| `boss_azar` | | | | |
| `boss_lorin` | | | | |
| `boss_ascharam` | | | | |
| `boss_harkim` | | | | |
| `boss_leviathan` | | | | |
| `battle_rift` | | | | |
| `boss_rift` | | | | |
| `ritual` | | | | |
| `epilogue` | | | | |
| `story` | | | | |
| `memory` | | | | |
| `farewell` | | | | |
| `night` | | | | |
| `choice` | | | | |
| `false_light` | | | | |
| `dragon` | | | | |
| `end_zireal_dark` | | | | |
| `end_zireal_chaos` | | | | |
| `end_goldagath_dark` | | | | |
| `end_goldagath_chaos` | | | | |
| `end_azar_dark` | | | | |
| `end_azar_chaos` | | | | |
| `song_zireal` | | | | |
| `song_goldagath` | | | | |
| `song_azar` | | | | |
| `song_credits` | | | | |
