# Klänge

Effekte, Umgebungen und Stimmen. Die Musik steht in `MUSIC.md`, was noch fehlt in `docs/AUDIO_LIST.md`.
💡 Alle Beschreibungen sind Entwürfe von Claude, bitte korrigieren. **Claude kann Klänge nicht hören.**

## 1. So kommt ein Klang ins Spiel
1. Erzeugen, aufnehmen oder aus einer Sammlung nehmen (Abschnitt 2).
2. In Audacity: Stille am Anfang **ganz** wegschneiden, sonst wirkt der Kampf träge. Am Ende kurz ausblenden. Effekte in **Mono**, Umgebungen in Stereo.
3. Als **OGG** ablegen: Effekte und Stimmen in `audio/sfx/<name>.ogg`, Umgebungen in `audio/ambience/<name>.ogg`. Godot einmal öffnen, fertig.

Fehlt eine Datei, läuft der Ersatz aus der Spalte „Bis dahin“, oder es bleibt still.
Die vorhandenen Klänge stammen aus Eldmyrdur. Einfach mit gleichem Namen überschreiben.

## 2. Woher
| Weg | Gut für | Zu beachten |
|---|---|---|
| **Suno Sounds** (*One Shot* oder *Loop*) | Magie, Boss, Umgebung | Beta, nur mit Pro oder Premier. ⚠️ Offen: ob Klänge auf die 20 Downloads im Monat zählen. Vor dem ersten Download im Konto nachsehen |
| **Selbst aufnehmen** (Handy reicht) | Oberfläche, Leder, Münzen, Holz, **Stimmen** | Kleiner Raum mit Decken und Kleidung, nah ans Mikrofon |
| **CC0-Sammlungen**, z. B. Freesound mit Filter „Creative Commons 0“, Kenney | Treffer, Schritte, Wind | Lizenz **je Datei** prüfen und Link notieren. „CC BY“ braucht eine Nennung im Abspann, „NC“ ist tabu |

💡 Die 20 Musik-Downloads nicht für Klicks und Schläge verbrauchen: Kurzes selbst aufnehmen oder als CC0 holen, Suno Sounds für das Magische.

## 3. Regeln
- **Kampf ist trocken.** Kein Hall in Treffern, sonst wird aus 100 Gegnern Matsch. Hall haben nur Boss, Horn und Ritual.
- **Mitteltöne für Warnungen frei halten.** `life_lost`, `wave_start` und `boss_ability` muss man immer hören.
- **Lautheit:** Spitzen bei −3 dB. Treffer und Tode dürfen gleich laut sein wie alles andere, das Spiel senkt sie selbst ab (10 und 4 dB).
- **Umgebung** leise und ohne auffällige Einzelgeräusche, 30 bis 60 Sekunden, nahtlos. Regler: Einstellungen → Umgebung.
- Gleiche Klänge kurz hintereinander lässt das Spiel aus, Treffer variiert es leicht in der Tonhöhe.
- **Myrkur** saugt ein, statt zu knallen. **Drache** ist warm und knistert. Das ist dieselbe Klangregel wie in `MUSIC.md`.

**Welche Art ein Angriff hat,** leitet das Spiel aus den Daten ab (Brand, Klasse, Fernkampf, Volk). Ausnahmen stehen im Feld `sfx` an Held, Einheit oder Turm:
`blade`, `blunt`, `arrow`, `magic`, `fire` oder `claw`. Im Inspector änderbar.

## 4. Effekte (53)
Unter jedem Klang steht der Prompt für Suno Sounds.

### Treffer
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `hit` | Treffer ohne eigene Art | kurzer dumpfer Schlag | 0,3 s | Platzhalter da |
| | | `Short dull weapon impact on leather armor, dry, close, no music` | | |
| `hit_blade` | Schwert, Dolch, Axt | Stahl auf Kettenhemd, kein Klingeln | 0,3 s | `hit` |
| | | `Single sword cut hitting chainmail, short, gritty, medieval, dry, close, no music` | | |
| `hit_blunt` | Hammer, Ramme, Knochenkoloss | Holz und Knochen, schwer | 0,4 s | `hit` |
| | | `Heavy war hammer blow on shield and bone, deep thud, dry, close, no music` | | |
| `hit_arrow` | Bogen, Armbrust, Pfeilturm | Einschlag, nicht der Schuss | 0,25 s | `hit` |
| | | `Arrow impact into wood and leather, short snap, dry, close, no music` | | |
| `hit_magic` | Licht- und Eismagie, Heiler | gläsern, kühl | 0,35 s | `hit` |
| | | `Small glassy magic impact, cold shimmer, very short, dry, close, no music` | | |
| `hit_fire` | Brand, Drachenmagie, Azagor | Fauchen mit Glut | 0,4 s | `hit` |
| | | `Short burst of flame hitting a target, ember crackle, dry, close, no music` | | |
| `hit_claw` | Myrks und Drachenbrut | reißend, nass, nicht eklig | 0,3 s | `hit` |
| | | `Quick claw slash of a shadow beast, tearing cloth, dry, close, no music` | | |

### Tod der Gegner
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `enemy_death` | Gegner ohne eigene Art | Körper fällt | 0,5 s | Platzhalter da |
| | | `Armored body falls to the ground, short, dry, close, no music` | | |
| `death_myrk` | Myrks | Finsternis zerfällt, als würde Luft eingesaugt | 0,6 s | `enemy_death` |
| | | `Shadow creature dissolves into black mist, inhaled whisper, short, dry, close, no music` | | |
| `death_human` | Menschen: Söldner, Clans, Alar | Rüstung und ein letztes Ausatmen. Kein Schrei | 0,6 s | `enemy_death` |
| | | `Soldier collapses, armor rattle and one last exhale, restrained, dry, close, no music` | | |
| `death_undead` | Harkims Tote | Knochen und Sand, erleichtert | 0,6 s | `enemy_death` |
| | | `Skeleton collapses into dry bones and sand, soft sigh, dry, close, no music` | | |
| `death_dragon` | Drachenbrut | Glut verlischt zischend | 0,7 s | `enemy_death` |
| | | `Small fire creature dies, hissing embers going out, low growl, dry, close, no music` | | |

### Fähigkeiten
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `attack` | Schadensfähigkeit | großer Schwung mit Wucht | 0,6 s | Platzhalter da |
| | | `Powerful weapon swing with heavy impact, epic but short, dry, close, no music` | | |
| `dot` | Brand, Gift, Blutung | brodelnd | 0,8 s | Platzhalter da |
| | | `Simmering burn effect, bubbling embers, short, dry, close, no music` | | |
| `heal` | Heilung, Geschenk | warm, Atem und Kräuter statt Feenstaub | 0,8 s | Platzhalter da |
| | | `Gentle healing sound, warm breath, soft wooden chime, dry, close, no music` | | |
| `shield` | Schild, Schutzbann | Runen rasten ein | 0,7 s | Platzhalter da |
| | | `Magic ward closing, stone and low hum, solid, dry, close, no music` | | |
| `debuff` | Schwächung, Verlangsamung | etwas wird schwer | 0,7 s | Platzhalter da |
| | | `Curse effect, sinking low tone, muffled, dry, close, no music` | | |
| `summon` | Beschwörung | Rauch und Schritte | 0,8 s | Platzhalter da |
| | | `Spirit wolves appear, rush of air and low growl, short, dry, close, no music` | | |
| `transform` | Eisform, Seraph und andere Gestalten | ein Körper wird ein anderer | 1,2 s | Platzhalter da |
| | | `Body transformation, cracking ice and rising deep tone, dramatic, dry, close, no music` | | |
| `dive` | Falas Eistauchen, Schattenschritt | weg, und woanders wieder da | 0,8 s | `transform` |
| | | `Plunge through ice into deep water, muffled, quick, dry, close, no music` | | |

### Helden und Verbündete
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `hero_deploy` | Held wird gesetzt | Stiefel, Waffe, fertig | 0,5 s | still |
| | | `Warrior steps into position, boots on stone, weapon drawn, dry, close, no music` | | |
| `hero_retreat` | Held zieht sich zurück | schnelle Schritte | 0,5 s | `equip` |
| | | `Quick retreating footsteps with cloak rustle, dry, close, no music` | | |
| `hero_fall` | Held fällt | schwerer als bei Gegnern, danach kurz Stille | 1,2 s | still |
| | | `Heavy armored fall, single low drum, sense of loss, dry, close, no music` | | |
| `guest_arrive` | Verbündete kommen dazu | Hornruf von hinten: endlich | 1,8 s | `level_up` |
| | | `Distant war horn call, hopeful, two notes, no melody` | | |
| `potion` | Trank benutzt | Korken und Schluck | 0,6 s | Platzhalter da |
| | | `Cork pops and a quick gulp from a small bottle, dry, close, no music` | | |
| `overload` | Lorin überlädt sich | etwas in ihm will heraus | 1,4 s | still |
| | | `Unstable fire magic overloading, rising growl, crack at the end, dry, close, no music` | | |
| `spirit_rise` | Ein Gefallener kämpft als Feuergeist weiter (Azar) | Flamme steht auf | 0,7 s | still |
| | | `Ghostly flame ignites and rises, soft whoosh, breathy, dry, close, no music` | | |

### Eigenschaften der Gegner
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `split` | Gegner teilt sich | reißt entzwei | 0,5 s | still |
| | | `Creature tears in two, wet rip and flutter, short, dry, close, no music` | | |
| `berserk` | Gegner gerät in Rage | Brüllen aus der Brust | 0,9 s | still |
| | | `Berserker roar, one short angry burst, male, raw, dry, close, no music` | | |
| `raise_dead` | Nekromant weckt Tote | Knochen setzen sich zusammen | 1 s | still |
| | | `Bones rattle and assemble from sand, dark breath, dry, close, no music` | | |

### Gebäude
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `tower_place` | Turm gebaut | Balken und Hammer | 0,7 s | still |
| | | `Wooden tower beams locked into place, two hammer blows, dry, close, no music` | | |
| `barracks_place` | Kaserne gebaut | Zelt, Pflock, Fahne | 0,7 s | still |
| | | `Military tent raised, stake hammered, banner cloth flaps, dry, close, no music` | | |
| `building_upgrade` | Turm oder Kaserne ausgebaut | Handwerk, zufrieden | 0,7 s | `level_up` |
| | | `Blacksmith finishing touch, anvil ring and wood click, dry, close, no music` | | |
| `building_destroyed` | Gebäude zerstört | Holz bricht, Staub | 1,4 s | still |
| | | `Wooden tower collapses, splintering beams, dust, dry, close, no music` | | |

### Verlauf der Karte
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `wave_start` | Welle beginnt, die Musik geht auf | Kriegshorn, rau | 1,6 s | `taunt` |
| | | `Rough medieval war horn, one long blast, slightly cracked` | | |
| `life_lost` | Ein Gegner kommt durch | Glocke mit Sprung. Der wichtigste Warnton im Spiel | 0,9 s | `debuff` |
| | | `Cracked church bell struck once, alarming, short decay, dry, close, no music` | | |
| `boss_intro` | Kurz vor dem Boss, danach Stille | ein Schlag, der den Raum leert | 2 s | `summon_rare` |
| | | `Single gigantic drum hit with deep rumble tail, then silence` | | |
| `boss_phase` | Boss wechselt die Phase | etwas zerbricht | 1,4 s | still |
| | | `Huge crack like a stone mask breaking, low roar beneath` | | |
| `boss_ability` | Boss setzt eine Fähigkeit ein | Warnung mit Luft holen | 1 s | still |
| | | `Ominous intake of power, deep swelling whoosh, warning, dry, close, no music` | | |
| `boss_fled` | Boss entkommt | Umhang und Hohn | 1,2 s | still |
| | | `Dark figure vanishes, cloak sweep and fading rumble` | | |
| `victory` | Sieg | Trommelwirbel und ein Akkord auf der Drehleier | 2,5 s | Platzhalter da |
| | | `Short medieval victory sting, hurdy-gurdy chord and drums, weary, proud` | | |
| `defeat` | Niederlage | die Glocke, dann Wind | 2,5 s | Platzhalter da |
| | | `Defeat sting, one low bell, wind, falling string note` | | |
| `loot` | Beute | Münzen auf Holz | 0,6 s | Platzhalter da |
| | | `Handful of silver coins dropped on a wooden table, dry, close, no music` | | |

### Schwellenwelt und Ritual
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `blessing_offer` | Segenswahl öffnet sich | zwei Kräfte warten: Glut und Orgel | 1,6 s | `level_up` |
| | | `Mystic choice appears, ember crackle left, faint old organ tone right` | | |
| `favour` | Gunst oder Bündnis erreicht | jemand Altes nickt | 1,6 s | `victory` |
| | | `Ancient power grants a favour, warm low tone, one soft bell` | | |
| `whisper_myrkur` | Myrkur spricht in der Schwellenwelt | ohne Worte. Lädt ein, droht nicht | 2 s | still |
| | | `Wordless whisper close to the ear, many voices as one, calm, underwater` | | |
| `ascend` | Ritual gelingt | Orgel findet für einen Moment den richtigen Ton | 3 s | `summon_rare` |
| | | `Ritual completes, old organ chord swells and tunes itself, rush of light` | | |

### Oberfläche
| Name | Wann | Klingt wie / Prompt | Länge | Bis dahin |
|---|---|---|---|---|
| `ui_click` | Knopf | Finger auf Holz | 0,08 s | Platzhalter da |
| | | `Soft tap on old wood, UI click, dry, close, no music` | | |
| `ui_confirm` | Auswahl bestätigt | Siegel auf Pergament | 0,2 s | Platzhalter da |
| | | `Wax seal pressed on parchment, soft, UI confirm, dry, close, no music` | | |
| `dialog_advance` | Dialog weiter | Seite | 0,12 s | Platzhalter da |
| | | `Tiny paper flick, dry, close, no music` | | |
| `scene_transition` | Szenenwechsel | Buchseite, langsam | 0,6 s | Platzhalter da |
| | | `Slow turn of a large parchment page, dry, close, no music` | | |
| `equip` | Ausrüstung angelegt | Schnalle und Leder | 0,4 s | Platzhalter da |
| | | `Leather strap and buckle fastened, dry, close, no music` | | |
| `level_up` | Held steigt auf | kurzer Lautenlauf | 0,9 s | Platzhalter da |
| | | `Short rising lute figure, three notes, warm` | | |

**Zuerst** 💡: `life_lost`, `wave_start`, `boss_intro`, die sechs Treffer, die vier Tode, `hero_fall`. Damit klingt der Kampf schon anders.

## 5. Umgebungen (8)
| Name | Wo | Klingt wie / Prompt |
|---|---|---|
| `city` | Basis Zirael, Karten in Lassau | Marktplatz am Abend, Karren, Hunde. **Alle paar Sekunden eine ferne Glocke** |
| | | `Medieval town at dusk, distant crowd murmur, cart wheels, dog far away, occasional distant church bell, seamless loop, no music` |
| `camp` | Feldlager, Nacht vor der Schlacht | Feuer, leise Männer, Pferde |
| | | `Mercenary camp at night, campfire, low indistinct voices, horses, canvas in wind, seamless loop, no music` |
| `ice` | Karten in Gol'dagath | Wind, und tief unten arbeitet das Eis |
| | | `Arctic wind over a glacier, deep ice groans far below, sparse, seamless loop, no music` |
| `hall` | Basis Gol'dagath, Halle der Feuer | großes Feuer in einem Raum aus Eis, Wind draußen |
| | | `Large fire in a huge ice hall, slow crackle, wind outside, faint drips, seamless loop, no music` |
| `harbour` | Basis Azar, Küsten- und Seekarten | Wasser an Holz, Taue, eine Möwe |
| | | `Night harbour, water lapping on hulls, creaking ropes, one distant gull, seamless loop, no music` |
| `desert` | Karten in Azar | heißer Wind, Sand auf Stein |
| | | `Hot desert wind, fine sand hissing over stone, empty, seamless loop, no music` |
| `fog` | Reich der Nebel, Ritual | Luft und Wasser ohne Ort |
| | | `Dreamlike mist, soft air movement, distant water drops without place, seamless loop, no music` |
| `black_water` | Schwarzes Wasser, Schwellenwelt | unter der Oberfläche. Fast nichts, und das ist zu viel |
| | | `Deep black water from below the surface, very low pressure hum, rare slow bubbles, seamless loop, no music` |

Eine Karte umstellen: Feld `ambience` im WaveSet. Ein Bild in einer Szene: `ambience` am Panel.

## 6. Stimmen (20 Figuren, je 2 Laute)
Nur Laute, keine Worte ✅. **`…_call`** beim Setzen und bei der Fähigkeit, **`…_hurt`** beim Fallen. Unter einer Sekunde, denn man hört sie sehr oft.
Etrusial und Liliana gibt es in zwei Feldzügen, sie brauchen nur eine Stimme.

💡 Hier lohnt sich das eigene Mikrofon am meisten: ein Abend mit zwei, drei Freunden, die sich einig sind, dass das niemand auf Video festhält. Ihr Einverständnis zur Nutzung im Spiel kurz schriftlich geben lassen.

Prompt-Anfang für alle: `Wordless voice sound effect, no words, dry, close, no music, under one second:` und dann:

| Figur | Stimme | `voice_<id>_call` | `voice_<id>_hurt` |
|---|---|---|---|
| **Thorgrimm** `voice_zir_warden_…` | tiefer Bass, schwer, gutmütig | deep older male, one short grunt of effort | deep older male, heavy pained groan |
| **Lorin** `voice_zir_myth_…` | müde, rau, halb belustigt | weary rough male, short amused exhale turning into a snarl | weary rough male, sharp breath, bitter laugh |
| **Yskaria** `voice_zir_mender_…` | ruhig und bestimmt | calm adult female, short focused exhale | calm adult female, suppressed gasp |
| **Kessa** `voice_zir_archer_…` | jung, schnell, frech | young adult female, quick cheeky "ha" | young adult female, short surprised yelp |
| **Egon Lund** `voice_zir_bladesinger_…` | geschult, elegant | trained male fencer, sharp crisp battle shout | trained male fencer, clipped cry of pain |
| **Liliana** `voice_zir_liliana_…` | warm, entschlossen | adult female, determined battle breath | adult female, soft shaken gasp |
| **Etrusial** `voice_zir_etrusial_…` | hell, ohne hörbares Atmen | bright male voice, one pure sustained tone, no breath | bright male voice, tone cracks and stops |
| **Illya** `voice_gol_illya_…` | laut, lachend, stolz | fierce adult female, laughing war cry, one syllable | fierce adult female, angry growl of pain |
| **Fala** `voice_gol_fala_…` | leise, kalt | quiet cold female, single icy exhale | quiet cold female, short choked breath |
| **Thora** `voice_gol_thora_…` | kräftig, trocken | strong female, dry short grunt | strong female, hard exhale through teeth |
| **Grom Schwarzwasser** `voice_gol_grom_…` | riesig, dröhnend | huge male, booming single shout | huge male, long rumbling groan |
| **Reithur** `voice_gol_reithur_…` | alt, schwer, gefürchtet | old heavy male, deep threatening bark | old heavy male, coughing grunt, annoyed rather than hurt |
| **Iskor** `voice_gol_iskor_…` | kühl, beherrscht, gebildet | cool composed male, short exhale while throwing a spear | cool composed male, quiet clenched groan |
| **Arnora** `voice_gol_arnora_…` | schüchtern, darunter etwas Eisiges | timid female whisper turning into one icy inhuman tone | timid female gasp, icy echo right after |
| **Ardavan** `voice_aza_ardavan_…` | charmant, ein Lachen darin | charming male, short playful laugh with effort | charming male, laugh breaking into pain |
| **Shanyi** `voice_aza_shanyi_…` | knapp, beherrscht | controlled female, short sharp exhale | controlled female, stifled cry |
| **Nadarin** `voice_aza_nadarin_…` | Kapitänin: rau, spöttisch | salty female captain, mocking short "ha" with effort | salty female captain, angry hiss of pain |
| **Kevthar** `voice_aza_kevthar_…` | rau, ausgetrocknet | gravelly male, dry battle grunt | gravelly male, dry gasp |
| **Ibraham** `voice_aza_ibraham_…` | alt, würdevoll | dignified old male, firm short shout | dignified old male, tired sigh of pain |
| **Azagor** `voice_aza_azagor_…` | tief, glühend, etwas Drache darin | very deep male with ember growl, short roar | very deep male, growl collapsing into embers |

Myrkurs Flüstern steht oben als `whisper_myrkur`.

## 7. Belege
| Datei | Herkunft / Link | Lizenz | Datum |
|---|---|---|---|
| | | | |
