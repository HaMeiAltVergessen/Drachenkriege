# Artbook — Bildwelt für Cutscenes, Poster und Social Media

Arbeitsdokument für die **Story-Bilder** von Talathons Fall: Cutscene-Bilder, Key Art, Poster und Flyer.
Spielgrafik (Iso-Einheiten, Kacheln) steht weiter in `ASSETS.md`. Die Welt kommt aus `LORE.md`, die Beats aus
`STORY.md`.
**Workflow:** 🤖 schreibt Prompts, 🧑 generiert mit **Nano Banana**, gute Treffer kommen in die Referenzliste
(Abschnitt 1.8) und dienen den nächsten Bildern als Vorlage. Korrekturen in Krita. Figuren, Gebäude und Kacheln auf dem
Spielfeld entstehen in Blender, siehe `ASSETS.md`.

**Kennzeichnung:** ✅ entschieden · 📖 Romanbeleg · 💡 Vorschlag von Claude · ❓ offen (Lore fehlt, Bild bleibt
bis dahin bewusst vage oder als Silhouette).

---

## 1. Art-Bibel

### 1.1 Grundstil ✅ dunkle Ölmalerei
- Gemalt, nicht gerendert: pastoser Farbauftrag, sichtbare Pinselstriche, Leinwandstruktur, alter Firnis.
- **Hell-Dunkel**: Der Schatten frisst den größten Teil des Bildes. Es gibt **eine** starke Lichtquelle, der Rest
  verschwindet.
- Gedeckte Erdfarben (Umbra, Aschgrau, Knochenweiß). Farbe kommt nur über das Licht: kaltes Gold oder Glut.
- **Monumentaler Maßstab**: kleine Figuren vor riesigen Dingen (Spalte, Türme, Statuen, Eiswände).
- Gesichter sind halb im Schatten. Ein Auge, eine Klinge oder ein Siegel bekommt das Licht.
- Der Ton ist düster, darf aber derb sein (Grom, Lorin). Hin und wieder ein Bild mit Humor, z. B. Grom mit Grog.

### 1.2 Leitmotiv „Sonnenfinsternis" ✅
Die zentrale Bildidee: **Das Licht lügt.** Myrkur erscheint als Licht, der Drache als Feuer. Daraus folgt eine
feste **Lichtregel** für alle Bilder:

| Lichtsorte | Bedeutung | So sieht es aus |
|---|---|---|
| **Kaltes Licht** | Myrkur, Ascharam, die Sechs, Veredelung | starres Weißgold, zu sauber, wirft **schwarze, harte Schatten**. Runen, leere weiße Augen. Es wärmt nichts. |
| **Glut** | Drache, Chaos, Dämonen, Verderbnis | Orange bis Blutrot, Risse in Haut und Stein, Funkenflug, Rauch |
| **Finsternis** | Myrks, Schwarzes Wasser | Pechschwarz, das das Licht schluckt. Ein **eishelles Auge** als einziger Glanzpunkt |
| **Grau** | Reich der Nebel, Tod, Erweckte | Nebelgrau, alles Leben herausgewaschen |

✅ **Zwei Ausnahmen:** Illyas Dracul-Form leuchtet **eisblau** statt glutrot. Außen Frost, innen der Drache.
Yskarias **Heilflamme** ist Gold mit rotem Rand und gehört nur ihr. 🔒 Warum der Rand rot ist, sagt das Spiel nie.

💡 Die wiederkehrende Bildformel ist eine **schwarze Sonne mit weißgoldenem Ring** (Sonnenfinsternis) am Himmel.
Sie taucht auf Key Art, Teasern und den Seitenwahl-Bildern auf und wird zum Erkennungszeichen der Marke.
Das Testcover zeigt die Sonne rot. ✅ Es gilt vorerst trotzdem (Hauptmenü), neue Bilder bleiben bei Weißgold.

### 1.3 Paletten
| Welt | Grundfarben | Akzent | Licht |
|---|---|---|---|
| **Zirael** | Sandstein, Ocker, staubiges Weiß | angelaufenes Gold, Purpur der Senatoren | Ascharams kaltes Weißgold von oben |
| **Gol'dagath** | Schwarzes Eis, Schwarzstahl, Knochen, Fell | Feuerschein der Hallen | Feuer von unten, sonst Dämmergrau (keine Sonne) |
| **Azar** | Basalt, rote Erde, Rauchbraun | Lampions, Messing | Feuerberge am Horizont, blutroter Sonnenaufgang |
| **Myrkur/Myrks** | Pechschwarz, nasses Schwarz | Eisweiß (das Auge), kaltes Violett | Licht wird geschluckt |
| **Drache** | Ruß, Obsidian | Glut, flüssiges Feuer | von innen, aus Rissen |
| **Reich der Nebel** | Grau in Grau, mattgrünes Gras | dunkel schimmernde Steine | diffus, keine Quelle |

**Typografie für Poster** 💡: Eine kantige Antiqua-Versalschrift für die Wortmarke (z. B. *Cinzel*, frei
nutzbar) und eine raue Buchschrift für Taglines (z. B. *IM Fell English*). Text immer in Knochenweiß oder kaltem
Gold, nie in reinem Weiß.

**Wortmarke** 💡: `TALATHONS FALL` mit der Unterzeile `Die Drachenkriege · Sonnenfinsternis` (❓ bestätigen,
ob der Romantitel aufs Poster soll).

### 1.4 Stilblock (an jeden Prompt anhängen)
Die Prompts sind englische Sätze, das versteht Nano Banana am besten. In den Prompts unten steht
**`[STIL]`** für diesen Block, **`[RÜCKBLENDE]`** für die Kindheitsszenen und **`[LORIN]`**, **`[ILLYA]`** usw.
für die Figurenblätter aus 1.5. Beim Generieren den Platzhalter durch den Text ersetzen.

```
[STIL]
Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish,
dramatic chiaroscuro where deep shadow swallows most of the frame, a single strong light source, muted earthy
palette of umber, ash grey and bone white with only a few glowing accents, monumental scale, epic dark fantasy,
painterly soft edges, museum masterpiece quality, no lettering anywhere in the image, no signature, no crosses.
```

```
[RÜCKBLENDE]
Faded memory, warm sepia and dusty amber tones, soft vignette darkening the corners, slightly blurred edges,
like an old cracked varnished painting seen by candlelight.
```

```
[CUTSCENE]   (nur bei Cutscene-Bildern, Format 16:9)
Cinematic wide composition, the lower quarter of the image stays dark and calm without important details.
```

```
[POSTER]     (nur bei Postern)
Vertical poster composition, strong central silhouette, the top fifth is empty dark sky for a title.
```

### 1.5 Figurenblätter
Feste Textbausteine, damit Figuren über viele Bilder gleich aussehen. Immer wörtlich einsetzen.

| Platzhalter | Status | Text |
|---|---|---|
| `[LORIN]` | 📖 | an extremely tall gaunt man, seven and a half feet, long matted brown hair and an unkempt beard, hollow cheeks, green eyes burning with wild golden fire, branded seal-runes burned into the skin of his chest and forearms, ragged dark travel clothes soaked through, a huge rusted two-handed greatsword on his back, three knives at his belt |
| `[LORIN_KIND]` | ✅ Bild | a tall skinny boy of about fourteen with tangled brown hair and fierce green eyes, a ragged brown hooded cloak over too-large mercenary clothes |
| `[ILLYA]` | 📖 | a young woman of about twenty, pale almost white skin, dark-blue hair, eyes that glow faintly, a black cuirass of strange dark metal from the black water, furs over her shoulders, twin swords, frost forming around her though she feels no cold, a fierce mocking grin |
| `[ILLYA_DRACUL]` | ✅ Bild | the same young woman transformed, white cracked skin with ice-blue light breaking through, small dark horns in her black-blue hair, glowing ice-blue eyes, the vague shape of vast wings of frost and smoke behind her |
| `[THORGRIMM]` | ✅ Bild | a big broad-shouldered young man with braided blond hair and short stubble, blue eyes, a scar on his cheek, steel shoulder plates and breastplate over fur and leather, bare muscular arms, a round wooden shield with an iron boss, a plain sword |
| `[LILIANA]` | ✅ Bild | a slender young woman with brown hair in a loose braid and bright green eyes, dark blue scholar's robe, a blue pendant, pale-green lightning crackling between her hands, frightened by her own power (in the north: the same robe with a thick fur collar) |
| `[EGON]` | ✅ Bild | a gaunt young man with ash-blond shoulder-length hair and burning, sleepless eyes, wrapped in linen, his body broken, bandaged and leaning on a crutch |
| `[EGON_STREITER]` | ✅ Bild | the same gaunt young man with ash-blond hair, his eyes empty and glowing white, golden light-runes branded into neck and cheek, white-gold armor covered in glowing runes, standing like a statue of a saint |
| `[FALA]` | ✅ Bild | a giant silent warrior a head taller than everyone, long pitch-black hair, dull violet eyes, bare tattooed chest, a dark fur over his shoulders, an enormous two-handed sword with red runes |
| `[GROM]` | ✅ Bild | a short man as broad as he is tall, iron-studded leather hood, braided brown beard, hot breath steaming, two axes on his back, a tower shield, a mug of grog |
| `[REITHUR]` | ✅ Bild | an old fat scarred warrior with a broad stern face, dark hair combed back, a grey-black beard, bones and fur on his scale armor, round wooden shield |
| `[ISKOR]` | ✅ Bild | a lean northern warrior with long white hair and one thin braid, a short well-kept white beard, ice-blue eyes, steel and fur, spear, bow and quiver |
| `[MYRK]` | 📖 | a massive pitch-black slime creature forming crude arms, with one huge single eye hard and pale like cracked ice, black blood darker than the night |
| `[DRACHENFRAU]` | 📖 | a woman lying on bloody ice, black hair, ice-blue eyes without pupils, pierced by four spears, still trying to fight |
| `[ASCHARAM]` | ✅ Bild | a colossal figure in ornate white-gold plate armor, a tall spiked crown, his face lost in blinding cold white-gold light bursting from the eye slits, a spear in his hand, long pitch-black shadows |
| `[MAKGORAX]` | ✅ Bild | an ancient demon of rust and obsidian, half man, half gigantic scorpion, a scarred bald human face, a fanged maw across his chest, one huge ember eye in his belly, bladed wings, many claws and a stinger tail |
| `[YSKARIA]` | ✅ Bild | a young war priestess with long red braided hair, freckles and grey-blue eyes, a white cloak over plate and chain mail, two flamberges (great swords with wavy, flame-shaped blades and wavy crossguards) crossed on her back, she heals with a small golden flame with a red rim |
| `[DAEMON]` | ✅ Vorgabe | a demon, one of many shapes (upright and horned, hound-like on all fours, or armored with rust and obsidian grown into the flesh), curved horns, burnt dark red skin, fire glowing through the cracks |
| `[DIENER_DES_LICHTS]` | ✅ Vorgabe | an empty suit of small ornate white-gold armor with nobody inside, only cold white-gold light where the face should be, wings of metal feathers, a rune-covered spear |
| `[HEER_ZIRAEL]` | ✅ Vorgabe | soldiers in chain mail and steel helmets with a nose guard, sand-white surcoats with a golden sun, purple shields and cloaks |
| `[ETRUSIAL]` | ✅ Bild | a silent pale young man of about twenty-five with long black curls and glowing violet eyes, a torn dark hood, battered black plate armor with large pauldrons, a long dark greatsword, thin violet lightning crawling over blade and gauntlets |
| `[ARNORA]` | ✅ Bild | a young northern priestess with blond braids and cold blue eyes, a pale fur cloak with a fresh blood stain over a dark embroidered robe, wounds on her arms closing by themselves |
| `[BLUTSONNE]` | ✅ Bild | a massive northern king with red war paint across his scarred face, a tall crown of iron, bone and skulls, a long braided dark beard, heavy furs |
| `[HARKIM]` | ✅ Bild | a gaunt smiling man with long black hair, dark violet veins spreading around his eyes, rich dark embroidered robes, a golden goblet in his hand, a carved throne behind him |
| `[ERWECKTE]` | 💡 | the risen dead living peacefully among the living, grey skin, calm vacant faces, still wearing their everyday clothes |
| `[ARDAVAN]` | ✅ Bild | a strikingly handsome southern man who looks thirty, short black hair, sun-dark skin, ember light deep in his eyes, a sand-colored cloak over leather, and far more weapons than he needs: a sword and a bow on his back, a curved knife in his hand |
| `[IBRAHAM]` | ✅ Bild | an old southern commander with grey hair, a grey beard and tired eyes, scars, worn plate armor with the insignia torn off, a dented shield |
| `[SHANYI]` | ✅ Bild | a quiet southern healer with dark hair tied back, plain undyed linen and a shawl, a calm sorrowful face, a small white flame in her cupped hands |
| `[KEVTHAR]` | ✅ Bild | a gaunt young man with shaved head and haunted eyes, old scars on his chest, a coarse linen shirt, a plain sword |
| `[NADARIN]` | ✅ Bild | a sharp-eyed southern woman of about thirty, captain of a smuggler ship, black wind-blown hair tied back, sun-dark skin, small scars on nose and cheek, gold hoop earrings, a worn leather sea coat full of throwing knives over a linen shirt, a mocking half smile |
| `[ALAR]` | 💡 | blood paladins of the desert in deep red cloaks and dark ornate armor, faces calm and fanatical |
| `[SCHAMANE]` | ✅ Bild | Azagor, an old drunk fire-spirit shaman with dark skin, curled ram horns, wild white hair and beard, small flames flickering in his hair and shoulders, beads, bones and charms |

„✅ Bild“ heißt: Der Text beschreibt das gemalte Porträt (§1.8), das bei jeder Szene als Referenz mitgegeben wird.
❓ Noch ohne Vorgabe: der Wärelf (bis dahin Silhouette).

### 1.6 Orte (Bausteine)
| Ort | Prompt-Baustein |
|---|---|
| Reich der Nebel | a dead land drowned in grey fog, ten steps of visibility, wet grey stones, dead trees with roots like claws of the earth |
| Scolarium | a fallen city of magic larger than all cities combined, colossal walls, five immense towers rising out of the mountains like a giant's spears and vanishing into the fog |
| Tal von Isora | a valley with a river and a lake, ringed by peaks like a giant's teeth, fog hanging like cobwebs |
| Die Spalte | a gigantic dark rift in the mountains, as wide as a mountain range, its edges rising higher than the clouds into the darkness beyond the world, no snow inside, stone walls and campfires along its floor |
| Schwarzes Wasser | a pitch-black sea under a dim grey sky, oily still water that swallows all light, black ice floes |
| Halle der Feuer | a cavern hall in black mountains, a man-made mountain of wood one hundred paces high covered in burning fires, at its peak a throne of bones |
| Ìsnef | the highest mountain in the world, a great wall of ice leading up to it, storms of snow |
| Lassau | a sun-baked sandstone capital with narrow filthy alleys, gilded domes, a giant statue of a god on the main square, the ruin of a colosseum and a crater where a temple stood |
| Vatnsborg | a northern capital of timber and black stone, an endless war camp before its walls, red sun banners |
| Azar | a southern kingdom of basalt and red earth, volcanic fire mountains on the horizon, a great defensive wall across the land |

### 1.7 Formate und Praxis mit Nano Banana
| Zweck | Seitenverhältnis | Generieren in | Text-Freiraum |
|---|---|---|---|
| Cutscene | 16:9 | 1920×1080 (Spiel: 1280×720) | unteres Viertel für den Dialograhmen |
| Insta-Feed | 4:5 | 1080×1350 | oben oder unten 20 % |
| Story / Reel / TikTok | 9:16 | 1080×1920 | oben 15 %, unten 20 % (UI der Apps) |
| Poster / Flyer | 2:3 | 1600×2400, für Druck hochskalieren | oberes Fünftel für die Wortmarke |
| X / Banner | 16:9 bzw. 3:1 | 1920×1080 bzw. 1500×500 | mittig frei |

- **Keine Schrift aus der Bild-KI**: Wortmarke und Taglines kommen nachträglich in Krita drauf.
- Das Seitenverhältnis ausdrücklich einstellen oder dazuschreiben („wide 16:9 image").
- Pro Prompt **ein paar Varianten** erzeugen, die beste behalten und **im selben Gespräch verbessern**: „same image, but …" ändert
  nur das Genannte. Lieber drei kleine Änderungen nacheinander als ein neuer Prompt.
- Wenn ein Bild zu sauber wirkt: „rough unfinished brushwork" ergänzen. Wenn es zu bunt wird: „almost
  monochrome".
- **Referenz statt Seed:** Jede benannte Figur bekommt zuerst ihr Porträt. In jeder Szene mit ihr wird es hochgeladen, dazu der Satz
  „The man is the person in the reference image, keep his face, hair and scars." Der Textbaustein aus 1.5 bleibt zusätzlich im Prompt.
- **Stil festhalten:** Ein gelungenes Bild derselben Welt als zweite Referenz mitgeben („match the painting style of the second image").
- Kleine Fehler (Hände, Augen, Säume) in Krita übermalen statt neu würfeln.
- ⚠️ Vor dem Release die **Nutzungsbedingungen von Nano Banana** prüfen (M15, zusammen mit der KI-Angabe auf Steam). Auf Social Media verlangen
  Instagram, TikTok und YouTube eine **KI-Kennzeichnung**. 💡 Offen damit umgehen („KI-gestützt, Welt und
  Geschichte aus unserem Roman"). Die eigene Story ist das Alleinstellungsmerkmal, nicht die Technik.

### 1.8 Referenzliste ✅ (31.12.2026)
Rohbilder in `art_source/raw/`, den Zuschnitt fürs Spiel macht `tools/import_art.gd`.

| Figur | Rohbild | Im Spiel |
|---|---|---|
| Lorin | `Lorin.jpeg`, als Junge `Lorin_Kind.jpeg` | `zir_myth`, `_child` in den Rückblenden |
| Thorgrimm | `Gemini_Generated_Image_a2921a0754e0d0ce.jpeg`, Runenschwert `Thorgrimm.jpeg` | `zir_warden`, `_rune` auf der Chaos-Seite |
| Egon | `Egon_Streiter.jpeg`, vor dem Pakt `Egon.jpeg` | `zir_bladesinger`, `_maimed` bis `zir_a1_09` |
| Liliana | `Liliana.jpeg`, im Norden `Liliana_north.jpeg` | `zir_liliana`, `_winter` ab Akt 2 |
| Yskaria | `yskaria.jpeg` | `zir_mender` |
| Etrusial | `etrusial.jpeg` | `zir_etrusial`, dasselbe Gesicht in Azar und als Boss. Vorlage der Blender-Figur |
| Illya | `Illya.jpeg`, Dracul-Form `Illya_dracul.jpeg` | `gol_illya`, die Form ist noch nicht eingebaut |
| Arnora, Fala, Grom, Iskor, Reithur | `arnora`, `Fala`, `Grom`, `Iskor`, `Reithur` (alle `.jpeg`) | `gol_…` |
| Blutsonne | `blutsonne.jpeg` | `gol_boss_blutsonne` |
| Ardavan, Ibraham, Azagor, Shanyi, Kevthar | `ardavan`, `Ibrahim`, `schamane`, `shanyi`, `kevthar` (alle `.jpeg`) | `aza_…` |
| Nadarin | `nadarin.jpeg` | `aza_nadarin` |
| Ascharam | `Ascharam.jpeg` | `myr_ascharam` |
| Harkim | `harkim.jpeg` (die schmale Fassung, `harkim2.jpeg` gilt nicht) | `hrk_harkim` |
| Mak'gorax, Myrk | `makgorax.jpeg`, `MyrkTest.jpeg` | Vorlage für Szenen, `cs_zir_a1_05_1`; Mak'gorax' Porträt im Spiel ist ein Ausschnitt daraus |
| Alar, Erweckte | `alar.jpeg`, `erweckte.jpeg` | Vorlage für die Blender-Figuren |
| Orte | Scolarium, Isora, Nebel, Lassau (2), Spalte, Schwarzes Wasser, Halle der Feuer, Ìsnef, Vatnsborg, Azar (2) | Szenenbilder ohne Figuren, bis die gemalte Szene kommt |
| Zirael-Karte | `zirael/Zirael.jpg` | Basis und Feldzugkarte Akt 1. Vorbild für die Karten von Gol'dagath und Azar |
| Cover | `CoverTest.jpeg` | Hauptmenü |

### 1.8b Nächste Porträts: fertig zum Kopieren
Jeweils in Nano Banana **`Lorin.jpeg` als Stilvorlage hochladen**. Seitenverhältnis 1:1. Zuerst Kessa, damit sind die Porträts der Demo komplett.
Fertiges Bild nach `art_source/raw/` legen, Claude schneidet es zu.

**1. Kessa** (`zir_archer`)
```
Square 1:1 image. Match the painting style of the reference image, but this is a different person. Half-length portrait, dark empty background. A tough young woman, a mercenary scout from the poor quarters, short dark hair, a crooked broken nose, watchful brown eyes, a worn leather jerkin with a faded purple scarf, a heavy crossbow resting on her shoulder. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```
**2. Frau vom Ìsnef** (`drc_dragon_woman`)
```
Square 1:1 image. Match the painting style of the reference image, but this is a different person. Half-length portrait, dark empty background. A proud ageless woman with long black hair and ice-blue eyes without pupils, wet pale skin with faint dark scales along her neck, wrapped in a heavy dark cloak soaked with sea water, old spear scars at her shoulder, ember light glowing deep in her throat as if she were about to breathe fire. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```
**3. Feuerkopf** (`gol_boss_feuerkopf`)
```
Square 1:1 image. Match the painting style of the reference image, but this is a different person. Half-length portrait, dark empty background. A huge northern lord with a wild flaming-red mane and beard, a flushed scarred face, a furious grin, blackened steel and bear fur, a massive war hammer over his shoulder, lit by a hall fire from below. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```
**4. Thora** (`gol_thora`)
```
Square 1:1 image. Match the painting style of the reference image, but this is a different person. Half-length portrait, dark empty background. A northern shaman woman of about forty with ash-blond hair full of small bones and feathers, calm pale-grey eyes, faded blue ritual paint across her brow, layers of wolf fur and leather, a gnarled staff hung with charms, faint grey spirit shapes drifting like breath in the cold air behind her. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```
**5. Regin Skorrisson** (`gol_boss_regin`)
```
Square 1:1 image. Match the painting style of the reference image, but this is a different person. Half-length portrait, dark empty background. A cunning northern nobleman of about forty with sleek dark hair, a trimmed beard and a cold false smile, a fine fur-lined cloak with a silver clasp over polished mail, one hand on a dagger. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```
**6. Der Prinz** (`hrk_boss_prince`)
```
Square 1:1 image. Match the painting style of the reference image, but this is a different person. Half-length portrait, dark empty background. A beautiful young southern prince in gold-embroidered red silk and a thin golden crown, his skin greyish, dark violet veins around his eyes, an empty borrowed smile that does not belong to him, a shadow behind him that has a different shape. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```
**7. Sahir** (`hrk_boss_sahir`)
```
Square 1:1 image. Match the painting style of the reference image, but this is a different person. Half-length portrait, dark empty background. A southern paladin of about fifty with a shaved head and a short black beard, a calm fanatical face, dark ornate armor under a deep red cloak, a curved sword held upright before him, blood running down the blade. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```
**8. St. Ohmear** (`st_ohmear`)
```
Square 1:1 image. Match the painting style of the reference image, but this is a different person. Half-length portrait, dark empty background. A very old northern priest, wise and unsettling, long thin white beard, deep-set dark eyes that have seen too much, a heavy black hooded robe with worn silver embroidery, bony hands resting on a tall black staff, an unnatural darkness gathering around his shoulders as if the shadows leaned towards him, one weak cold candle as the only light. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```
**Wunschbild: Etrusial, die Waffe** (`myr_boss_etrusial`, Finsternis Akt 3; ohne eigenes Bild gilt sein normales Gesicht), hier **`etrusial.jpeg` als Vorlage**
```
Square 1:1 image. The same man as in the reference image, same painting style, same armor and hood. His weapon has taken him over: eyes filled completely with cold violet light, black veins spreading from them, the face empty and calm, violet lightning breaking out of every crack in the black armor, black smoke rising from his shoulders, the greatsword raised in front of him. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, epic dark fantasy, museum masterpiece quality. No lettering, no signature, no crosses.
```

💡 Kessa, Thora, Feuerkopf, Regin, Sahir und St. Ohmear haben im Roman kein festes Aussehen, die Beschreibungen sind Vorschläge.

### 1.8c Danach: Szenenbilder der Demo
Prompt aus §2.0 nehmen, Platzhalter ersetzen und die Porträts als Referenz hochladen. An jeden Prompt anhängen: `No signature, no crosses.`

| Reihenfolge | Bild-ID | Referenzen aus `art_source/raw/` |
|---|---|---|
| 1 | `cs_zir_p_00_2`, `cs_zir_p_00_3` | `Lorin.jpeg` |
| 2 | `cs_zir_a1_01_1`, `cs_zir_a1_02_1`, `cs_zir_a1_03_1`, `cs_zir_a1_03_2`, `cs_zir_a1_04_2` | `Lorin_Kind.jpeg` |
| 3 | `cs_zir_a1_05_2` | `Lorin_Kind.jpeg` |
| 4 | `cs_zir_a1_05_3` | `Gemini_Generated_Image_a2921a0754e0d0ce.jpeg` (Thorgrimm), `etrusial.jpeg` |
| 5 | `cs_zir_a1_06_1` | Thorgrimm, `MyrkTest.jpeg` |
| 6 | `cs_zir_a1_08_1` | `Lorin.jpeg`, `Egon.jpeg` |
| 7 | `cs_zir_a1_09_1` | `Lassau.png` als Stil und Ort |
| 8 | `cs_zir_a1_09_2` | `Egon_Streiter.jpeg`, `Ascharam.jpeg` |

Schon belegt, später mit Figuren neu malen: `cs_zir_p_00_1`, `cs_zir_p_00_4`, `cs_zir_p_00_5`, `cs_zir_a1_05_1`, `cs_zir_a1_07_1`, `cs_zir_a1_09_3`.

### 1.8d Übermal-Test: Feldfigur Yskaria 🧑
**Frage:** Lohnt es sich, wichtige Blender-Figuren mit Nano Banana zu übermalen? Einmal ausprobieren, dann auf dem Feld vergleichen.

1. Zwei Bilder hochladen: zuerst `art_source/vorlagen/zir_mender.png` (Pose), dann `art_source/raw/yskaria.jpeg` (Aussehen).
2. Diesen Prompt einfügen:
```
Repaint the first image as a dark fantasy oil painting. The second image shows the same woman: take her face, hair,
armor details and painting style from it. Keep the first image exactly as it is in pose, proportions, camera angle,
size and position in the frame: full body, both feet visible, two wavy flamberge swords crossed on her back, her left
hand raised with a small golden healing flame with a red rim. Visible brush strokes, worn steel, rough cloth, strong
readable shapes, because the figure will be shown very small in a game. Keep the background one flat, even magenta
colour without any shadow, gradient, glow or texture. No ground, no text, no signature, no frame. Square image.
```
3. Ergebnis als `art_source/raw/figuren/yskaria.png` ablegen. Freistellen und anpassen: `ASSETS.md`, „Übermalte Figuren“.

### 1.9 Stiltest — die drei ersten Bilder ✅ bestanden (31.12.2026)
Diese drei Bilder zuerst generieren und damit Stilblock und Figurenblätter justieren. Die Platzhalter sind hier schon eingesetzt,
also einfach kopieren:

`test_lorin` — Porträt, 4:5
```
Tall 4:5 image. Half-length portrait of an extremely tall gaunt man, seven and a half feet, long matted brown hair and an unkempt beard, hollow cheeks, green eyes burning with wild golden fire, branded seal-runes burned into the skin of his chest and forearms, ragged dark travel clothes soaked through, a huge rusted two-handed greatsword on his back, three knives at his belt, standing in grey fog, rain dripping from his hair, the branded seals on his
chest glowing faintly gold as if hot iron, his green eyes with golden fire staring past the viewer with a crooked
mad grin, light from one side only. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro where deep shadow swallows most of the frame, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, monumental scale, epic dark fantasy, painterly soft edges, museum masterpiece quality, no lettering anywhere in the image.
```
`test_myrk` — 16:9
```
Wide 16:9 image. A massive pitch-black slime creature forming crude arms, with one huge single eye hard and pale like cracked ice, black blood darker than the night rising out of a pitch-black sea of oily still water, only its glistening black body and the single huge pale eye
catching a thin grey light, black ice floes around it, tiny warrior silhouettes with torches on the distant shore
for scale. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro where deep shadow swallows most of the frame, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, monumental scale, epic dark fantasy, painterly soft edges, museum masterpiece quality, no lettering anywhere in the image.
```
`test_keyart` — 2:3
```
Tall 2:3 image. A black sun with a thin ring of cold white-gold fire hangs in a dark sky; beneath it three tiny silhouettes stand
on a ridge: a giant gaunt man with a huge greatsword, a slender woman with twin swords, and a lean figure with a
curved blade; behind them on the left a golden sandstone city, on the right black ice mountains, below a land of
fire mountains; the light of the black sun casts their long shadows forward. Vertical poster composition, strong central silhouette, the top fifth is empty dark sky for a title. Dark oil painting on canvas, heavy impasto brushwork, visible brush strokes and canvas weave, aged varnish, dramatic chiaroscuro where deep shadow swallows most of the frame, a single strong light source, muted earthy palette of umber, ash grey and bone white with only a few glowing accents, monumental scale, epic dark fantasy, painterly soft edges, museum masterpiece quality, no lettering anywhere in the image.
```

---

## 2. Cutscene-Shotlist

**ID-Schema:** `cs_<karte>_<nr>` (z. B. `cs_zir_a1_01_1`). Eine Cutscene = 2–4 Bilder vor der Karte (Intro),
dazu Schlüsselbilder für Akt-Enden. Alle Prompts bekommen am Ende `[CUTSCENE] [STIL]`, Rückblenden zusätzlich
`[RÜCKBLENDE]`.
**Bildsprache:** Gegenwart in harter Ölmalerei, Rückblenden sepia und weich. Erinnerungen in Lorins Kopf (Ìsnef)
kalt und blaustichig.

### 2.0 Was wird wirklich gemalt? ✅ Schlüsselbilder zuerst
Das Spiel kennt 240 Bild-IDs. **102 davon sind Schlüsselbilder** und werden mit Nano Banana erzeugt. Die übrigen 138 zeigen
vorerst einen Ausschnitt oder eine andere Lichtstimmung eines Schlüsselbilds. Welche ID was ausleiht, steht in
`tools/campaign_art.gd`; `tools/gen_art_links.gd` schreibt es in die Szenen.
**Ein eigenes Bild geht immer vor:** Wer später `assets/cutscenes/<id>.png` ablegt, ersetzt die Leihgabe ohne weitere Änderung.
Alle anderen Prompts in 2.1 bis 2.5 sind damit Kür.

Reihenfolge = Reihenfolge der Tabellen. „§“ verweist auf einen fertigen Prompt weiter unten.

**Demo: Prolog und Zirael Akt 1** (19)

| Bild-ID | Prompt |
|---|---|
| `cs_zir_p_00_1` | § 2.1 Prolog, Bild 1 |
| `cs_zir_p_00_2` | § 2.1 Prolog, Bild 2 |
| `cs_zir_p_00_3` | § 2.1 Prolog, Bild 3 |
| `cs_zir_p_00_4` | § 2.1 Prolog, Bild 4 |
| `cs_zir_p_00_5` | § 2.1 Prolog, Bild 5 |
| `cs_zir_a1_01_1` | § 2.1 `zir_a1_01`, Bild 1 |
| `cs_zir_a1_02_1` | § 2.1 `zir_a1_02`, Bild 1 |
| `cs_zir_a1_03_1` | § 2.1 `zir_a1_03`, Bild 1 |
| `cs_zir_a1_03_2` | `An ancient armored lord crumbling to ash in a ruined temple hall, bending down in his last moment to whisper into the ear of [LORIN_KIND], one glowing eye still open. [RÜCKBLENDE] [CUTSCENE] [STIL]` |
| `cs_zir_a1_04_2` | § 2.1 `zir_a1_04`, Bild 1 |
| `cs_zir_a1_05_1` | § 2.1 `zir_a1_05`, Bild 1 |
| `cs_zir_a1_05_2` | § 2.1 `zir_a1_05`, Bild 3 |
| `cs_zir_a1_05_3` | `A captain's room in a sandstone city at dawn, [THORGRIMM] at the window rubbing his face, in the dark doorway behind him leans [ETRUSIAL]. [CUTSCENE] [STIL]` |
| `cs_zir_a1_06_1` | § 2.1 `zir_a1_06`, Bild 1 |
| `cs_zir_a1_07_1` | § 2.1 `zir_a1_07`, Bild 1 |
| `cs_zir_a1_08_1` | § 2.1 `zir_a1_08`, Bild 1 |
| `cs_zir_a1_09_1` | § 2.1 `zir_a1_09`, Bild 1 |
| `cs_zir_a1_09_3` | § 2.1 `zir_a1_09`, Bild 3 |
| `cs_zir_a1_09_2` | § 2.1 `zir_a1_09`, Bild 4 |

**Seitenwahl und Enden** (23)

| Bild-ID | Prompt |
|---|---|
| `cs_zir_a2_choice` | `An army camp at night squeezed between an ice wall and a black sea, hundreds of small fires, nobody asleep, [THORGRIMM] sitting alone at the front with his shield beside him. [CUTSCENE] [STIL]` |
| `cs_zir_a2_choice_light` | `A colossal faceless figure of cold white-gold light bending down from a black sky over a sleeping army, its open hand offered, hard black shadows running from every tent. [CUTSCENE] [STIL]` |
| `cs_zir_a2_choice_fire` | `Split light: [THORGRIMM] stands in the middle, his left half lit by cold white-gold light, his right half by red embers, behind the embers [LORIN] waits with cracking seals. [CUTSCENE] [STIL]` |
| `cs_zir_a3_dark` | `[THORGRIMM] kneeling in the snow, cold white-gold light resting on his shoulders like a hand, behind him thousands of kneeling soldiers whose eyes begin to turn white. [CUTSCENE] [STIL]` |
| `cs_zir_a3n_end` | `Close-up of [LORIN] with seals burned fresh and golden into his skin, his eyes just opened and completely empty, cold light on his face. [CUTSCENE] [STIL]` |
| `cs_zir_a3_chaos` | § 2.1 Akt 2 und 3 |
| `cs_zir_a3c_end` | `A calm morning in a fjord, a gigantic sea dragon resting its head on the shore, a warm ember glow deep in its chest, a few exhausted people sitting beside it. [CUTSCENE] [STIL]` |
| `cs_gol_a2_choice` | § 2.2 Akt 2 und 3 |
| `cs_gol_a3_dark` | § 2.2 Akt 2 und 3 |
| `cs_gol_a3n_end` | § 2.2 Akt 2 und 3 |
| `cs_gol_a3_chaos` | § 2.2 Akt 2 und 3 |
| `cs_gol_a3c_end` | § 2.2 Akt 2 und 3 |
| `cs_gol_a3c_egg` | `An empty timber bed chamber, a round black egg with faintly glowing cracks lying in the furs, [ARNORA] in the doorway with a candle, frozen in surprise. [CUTSCENE] [STIL]` |
| `cs_aza_a3_dark` | `[ARDAVAN] kneeling on a beach at night before a wall of cold white-gold light, his flames going out in his hands. [CUTSCENE] [STIL]` |
| `cs_aza_a3n_lorin` | `A hall of glass and frozen sand, [LORIN] walking through ranks of radiant faceless soldiers, every rank he passes goes dark. [CUTSCENE] [STIL]` |
| `cs_aza_a3n_end` | `A dead man rising slowly in a dark temple, golden light shining through a hole in his chest, his face peaceful and wrong, seen from behind his shoulder. [CUTSCENE] [STIL]` |
| `cs_aza_a3_chaos` | `[ARDAVAN] reaching into a fire while a burning hand reaches back for his, on the dark beach behind him a thousand ember eyes open. [CUTSCENE] [STIL]` |
| `cs_aza_a3c_harbour` | `A southern harbor at night, a lantern burning on a ship with a new mast, on the quay wall [LILIANA] and [ARDAVAN] sit side by side, he warms her hands. [CUTSCENE] [STIL]` |
| `cs_epilogue_1` | § 2.4, Bild 1 |
| `cs_epilogue_2` | `[LORIN] sitting on the edge of a floating fog island, legs dangling into the void, looking down at his own scarred hands, seen slightly from the side with much empty space around him. [CUTSCENE] [STIL]` |
| `cs_epilogue_3` | § 2.4, Bild 3 |
| `cs_epilogue_4` | § 2.4, Bild 4 |
| `cs_epilogue_5` | `A colossal dark stairway without end leading down into the burning heart of hell, armies of demons camped around a sealed palace far below, a tiny young priestess at the first step holding a glowing egg to her chest. [CUTSCENE] [STIL]` |

**Zirael Akt 2 und 3** (17)

| Bild-ID | Prompt |
|---|---|
| `cs_zir_a2_intro` | § 2.1 Akt 2 und 3 |
| `cs_zir_a2_01_1` | `A single mountain road climbing in hairpin turns through snow-dusted cliffs, a long column in gold and sandstone colors on it, on the rocks above the first northern warriors stand and wait. [CUTSCENE] [STIL]` |
| `cs_zir_a2_04_1` | `The bank of a half-frozen border river, between supply wagons [LILIANA] gets down from a tired horse, soldiers turning around, black mountains behind the river. [CUTSCENE] [STIL]` |
| `cs_zir_a2_08_1` | `A northern fjord under storm clouds, [DRACHENFRAU] without any wounds, standing knee-deep in the surf and waiting, on the far shore a city of black stone, in the foreground the backs of soldiers. [CUTSCENE] [STIL]` |
| `cs_zir_a2_boss` | `A gigantic sea dragon with ice-blue eyes rearing out of a fjord, bleeding fire into the water, a huge wave breaking over a fleet of wooden ships. [CUTSCENE] [STIL]` |
| `cs_zir_a3n_01_1` | `Rigid ranks of soldiers in gold armor marching in perfect step through snow, all eyes white as milk, [LILIANA] at the roadside with a hand over her mouth. [CUTSCENE] [STIL]` |
| `cs_zir_a3n_02_2` | `A black rock reef in a grey sea, a woman with long black hair lying still under a dark cloak, four spears standing upright in the rock around her, a tiny boat leaving. [CUTSCENE] [STIL]` |
| `cs_zir_a3n_05_1` | `Night inside a temple of blue-black ice, a lean young man with black hair and a black sword sits at a small fire holding both hands in the flames, they do not burn. [CUTSCENE] [STIL]` |
| `cs_zir_a3n_06_1` | `The innermost circle of an ice temple, a lean young man with black hair whose right arm has become a long black blade, darkness streaming from it, white-eyed soldiers stepping back. [CUTSCENE] [STIL]` |
| `cs_zir_a3n_06_2` | `[EGON_STREITER] kneeling on bare ice holding an empty black shirt with both hands, a last thread of light rising from it. [CUTSCENE] [STIL]` |
| `cs_zir_a3n_07_1` | `[LORIN] waiting at the foot of the highest mountain in the world before a burning horizon, behind him the silhouettes of horned demons and burning beasts. [CUTSCENE] [STIL]` |
| `cs_zir_a3n_07_2` | `[LORIN] lying in melted snow and laughing, [EGON_STREITER] standing over him with a raised sword of light that does not fall. [CUTSCENE] [STIL]` |
| `cs_zir_a3c_02_1` | `[LORIN] standing neck-deep in a black sea at night, in front of him under the surface a single ice-blue dragon eye opens, larger than a house. [CUTSCENE] [STIL]` |
| `cs_zir_a3c_04_1` | `[EGON_STREITER] standing alone on a snowy crossroads before a northern city, the snow melting in a wide circle around him. [CUTSCENE] [STIL]` |
| `cs_zir_a3c_06_1` | `The sky tearing open in a line of cold white-gold light, an army of faceless radiant soldiers descending on a black shore, in the foreground the bare scarred back of [LORIN] with glowing seals. [CUTSCENE] [STIL]` |
| `cs_zir_a3c_06_2` | `A black sun over a black sea, snow burning on the shore, [LORIN] with arms spread, the last seal on his chest breaking apart into sparks. [CUTSCENE] [STIL]` |
| `cs_zir_a3c_07_1` | `[ASCHARAM] walking over a black sea toward the shore, his spear throwing a hard black shadow across the ice, a handful of tiny warriors waiting for him. [CUTSCENE] [STIL]` |

**Gol'dagath** (20)

| Bild-ID | Prompt |
|---|---|
| `cs_gol_a1_intro` | § 2.2 `gol_a1_01`, Bild 1 |
| `cs_gol_a1_02_1` | § 2.2 `gol_a1_02`, Bild 1 |
| `cs_gol_a1_03_1` | § 2.2 `gol_a1_03`, Bild 1 |
| `cs_gol_a1_04_1` | § 2.2 `gol_a1_04` |
| `cs_gol_a1_05_1` | § 2.2 `gol_a1_05` |
| `cs_gol_a1_06_1` | § 2.2 `gol_a1_06`, Bild 1 |
| `cs_gol_a1_07_1` | § 2.2 `gol_a1_07` |
| `cs_gol_a1_08_1` | § 2.2 `gol_a1_08` |
| `cs_gol_a1_09_1` | § 2.2 `gol_a1_09`, Bild 1 |
| `cs_gol_a1_09_2` | `The great hall of an ice temple, [ILLYA] and [ARNORA] circling each other like lionesses, steam rising from the cracked ice floor between them. [CUTSCENE] [STIL]` |
| `cs_gol_a2_01_2` | § 2.2 Akt 2 und 3 |
| `cs_gol_a2_04_1` | § 2.2 Akt 2 und 3 |
| `cs_gol_a2_08_1` | § 2.2 Akt 2 und 3 |
| `cs_gol_a2_guest` | `A great northern hall at night, [LORIN] standing in the middle dripping with melted snow, the guards at the doors have not noticed him, [ILLYA] on her throne leans forward. [CUTSCENE] [STIL]` |
| `cs_gol_a3n_01_1` | `[LORIN] with tears on his face drawing his huge rusted greatsword in a dark timber hall, the air around him catching fire, [ILLYA] with white glowing eyes facing him calmly. [CUTSCENE] [STIL]` |
| `cs_gol_a3n_02_1` | `A fjord at night full of large southern war ships at anchor, between the hulls dozens of pale single eyes float in the black water and wait. [CUTSCENE] [STIL]` |
| `cs_gol_a3n_03_1` | `The closed iron-bound gates of a northern city of timber and black stone at noon, archers on the wall, a silent army with torches in the snow before it. [CUTSCENE] [STIL]` |
| `cs_gol_a3n_07_1` | § 2.2 Akt 2 und 3 |
| `cs_gol_a3n_07_2` | `Empty ice after a fight, a tower shield, a spear and a tipped-over small barrel lying in the snow, footprints ending beside them, no people. [CUTSCENE] [STIL]` |
| `cs_gol_a3c_07_1` | § 2.2 Akt 2 und 3 |

**Azar** (21)

| Bild-ID | Prompt |
|---|---|
| `cs_aza_a1_intro` | `A southern land of red earth and black basalt, burning mountains on the horizon, a great wall crossing the plain, in the far distance a pale desert under a dark haze. [CUTSCENE] [STIL]` |
| `cs_aza_a1_01_1` | § 2.3 `aza_a1_01`, Bild 2 |
| `cs_aza_a1_02_1` | `Night at a great defensive wall, [HARKIM] without any weapon laying one hand on the stone, cracks running from his palm to the top of the wall, the silent grey army behind him. [CUTSCENE] [STIL]` |
| `cs_aza_a1_03_1` | § 2.3 `aza_a1_03` |
| `cs_aza_a1_04_1` | `A family at the supper table in a small southern house, mother and three children eating, the father sitting still with a calm grey face and a dark hole in his shirt, [ARDAVAN] in the doorway. [CUTSCENE] [STIL]` |
| `cs_aza_a1_05_1` | `A southern capital celebrating at night, a thousand lanterns, drummers and dancers, in the middle of the crowd some calm grey faces that do not move. [CUTSCENE] [STIL]` |
| `cs_aza_a1_06_1` | § 2.3 `aza_a1_06` |
| `cs_aza_a1_07_1` | `A dungeon without light except one thin ray, [ARDAVAN] chained to the wall, in the neighboring cell [SHANYI] sitting upright with closed eyes. [CUTSCENE] [STIL]` |
| `cs_aza_a1_07_3` | § 2.3 `aza_a1_07` |
| `cs_aza_a1_08_2` | `A southern harbor quay at night, women and children standing close together with lanterns, watching a small ship that has no room for them. [CUTSCENE] [STIL]` |
| `cs_aza_a1_09_1` | `A small smuggler ship at night, a lantern flaring up on a large patrol ship right in front of it, [NADARIN] at the helm, men hiding between bales of silk. [CUTSCENE] [STIL]` |
| `cs_aza_a2_intro` | `Twelve small southern ships on an open grey sea, behind them a coastline of fire mountains disappearing in smoke, [ARDAVAN] at the stern looking back. [CUTSCENE] [STIL]` |
| `cs_aza_a2_05_1` | `A great signal fire on a sandstone coast at night, fishing boats, rafts and floating doors full of refugees drifting toward its light. [CUTSCENE] [STIL]` |
| `cs_aza_a2_06_1` | `Twelve riders in deep red cloaks standing in a line on a pale beach, no army behind them, [ALAR]. [CUTSCENE] [STIL]` |
| `cs_aza_a2_08_1` | `Sunrise over a sea completely covered with the heads of walking dead men up to the horizon, a thin line of defenders with torches on the beach. [CUTSCENE] [STIL]` |
| `cs_aza_a2_08_2` | `[HARKIM] turning his back and walking calmly into the sea, behind him a coast of ash and smoking glass, [ARDAVAN] on his knees in the foreground. [CUTSCENE] [STIL]` |
| `cs_aza_a3n_06_1` | `[SCHAMANE] waiting in a desert hollow before a dark temple, sober and upright, the sand around him melted to glowing glass. [CUTSCENE] [STIL]` |
| `cs_aza_a3c_03_1` | `Ruins of a great wall at sunset, living people standing hand in hand with calm grey dead relatives, small fires being lit, a quiet farewell. [CUTSCENE] [STIL]` |
| `cs_aza_a3c_05_1` | `A long empty desert barrack seen from the open door, small iron chains hanging on the wall, a beam of sun falling in, no people. [CUTSCENE] [STIL]` |
| `cs_aza_a3c_06_2` | `[SHANYI] sitting on temple steps holding the head of [KEVTHAR] in her lap, a red cloak spread around them, a small white flame going out. [CUTSCENE] [STIL]` |
| `cs_aza_a3c_07_1` | `A desert temple with wide stairs, [HARKIM] sitting tiredly on the steps on a silk cushion between two ranks of [ALAR]. [CUTSCENE] [STIL]` |

**Schwellenwelt und Ritual** (2)

| Bild-ID | Prompt |
|---|---|
| `cs_rift_1` | § 2.5 |
| `cs_ritual_1` | § 2.5 |

### 2.1 Zirael

#### Prolog `zir_p_00` — Reich der Nebel 📖 Prolog
**1 · Die graue Wand.** Lorin winzig im Nebel, Blick folgt dem Pfad.
```
A gaunt giant of a man seen from behind, walking a narrow path into a wall of grey fog, the path disappearing after
ten steps, dead trees with roots like claws, wet stones, shadows of unknown shapes forming in the fog.
[CUTSCENE] [STIL]
```
**2 · Erinnerung: Ìsnef.** Der Hammer hebt sich über der Drachenfrau, die Runen auf den Waffen leuchten.
```
Memory in cold blue tones: [DRACHENFRAU] on cracked ice at the top of the world, warriors around her raise a huge
war hammer and spears, holy runes glowing cold white-gold on their weapons, her pupilless eyes flare with rage;
in the foreground the back of a tall young man frozen in place. [CUTSCENE] [STIL]
```
**3 · Scheiß auf die Siegel.** Nahaufnahme: Lorin spuckt Blut, die Siegel glimmen.
```
Close-up of [LORIN] on one knee on a wet mountain ledge, spitting blood onto pale grass, the branded seals on his
forearm glowing like embers held down by cold light, a defiant grin. [CUTSCENE] [STIL]
```
**4 · Das Scolarium.** Der Nebel hebt sich über dem Tal von Isora.
```
The fog lifts like a curtain over a valley with a river and a lake ringed by peaks like a giant's teeth; in the
distance an immense dead city with colossal walls and five towers rising like a giant's spears into the grey fog;
a tiny gaunt figure stands at the edge of the valley. [CUTSCENE] [STIL]
```
**5 · Fünf Türme.** Lorin vor den Mauern des Scolariums.
```
[LORIN] kneeling in wet grass before the colossal ruined walls of a dead city, five broken towers rising into the fog
behind them, the seals on his chest still smoking. [CUTSCENE] [STIL]
```

#### Akt 1 — Lassau (Rückblenden 01–05, Gegenwart 06–09)

**`zir_a1_01` Der Wärelf** 📖 Kap. 15 · ❓ Aussehen des Wärelfs
1. Fünf Kinder im nächtlichen Wald, etwas Großes zwischen den Bäumen.
```
Five children huddled with a single lantern in an ancient forest at night, between the trees a towering shape
with pale eyes, only its outline visible, the children frozen in fear. [RÜCKBLENDE] [CUTSCENE] [STIL]
```
2. Lorin tritt dazwischen.
```
[LORIN_KIND] steps between the frightened children and a huge shadow in the forest, his knife raised, lantern light
on his face, his eyes flickering with a hint of gold. [RÜCKBLENDE] [CUTSCENE] [STIL]
```

**`zir_a1_02` Die Reiter** 📖 Kap. 15
1. Fackeln jagen durch das Dunkel.
```
A line of riders with torches thundering over a hill at night, seen from below through tall grass where children
hide, torchlight cutting through the darkness. [RÜCKBLENDE] [CUTSCENE] [STIL]
```
2. Der Weg teilt sich.
```
Children running along a path that splits in two at an old waystone, one path into dark forest, one along a
cliff, the tall boy at the front pointing the way, torches behind them. [RÜCKBLENDE] [CUTSCENE] [STIL]
```

**`zir_a1_03` Im Tempel** 📖 Kap. 15
1. Der verfallene Tempel.
```
Children entering a ruined underground temple through a broken door, a beam of dusty light falls on rows of
faceless statues. [RÜCKBLENDE] [CUTSCENE] [STIL]
```
2. Der Fürst erwacht.
```
On a stone throne at the end of the temple hall an ancient armored lord opens his glowing eyes, dust falling from
his crown, the children tiny at the bottom of the stairs. [RÜCKBLENDE] [CUTSCENE] [STIL]
```

**`zir_a1_04` Der Abgrund** 📖 Kap. 15
1. Etrusial stürzt, Lorins Hand fängt ihn.
```
Looking down into a bottomless abyss: a boy hangs over the void, his wrist caught by the hand of a tall boy lying
flat on the edge, the other children reaching behind him, small stones falling into darkness.
[RÜCKBLENDE] [CUTSCENE] [STIL]
```

**`zir_a1_05` Aus der Dunkelheit** 📖 Kap. 15 · Prolog
1. In der Finsternis öffnen sich Augen.
```
Total darkness inside a cave, only two huge ember eyes opening and the glint of a gigantic scorpion tail,
[LORIN_KIND] standing alone before it, his friends unconscious behind him. [RÜCKBLENDE] [CUTSCENE] [STIL]
```
2. Der Pakt.
```
[LORIN_KIND] presses his palm against the claw of [MAKGORAX], ember light spreading from the touch into his arm
like burning veins. [RÜCKBLENDE] [CUTSCENE] [STIL]
```
3. Ans Licht.
```
The tall boy carries a friend on his back out of a cave mouth into blinding daylight, the other children
stumbling behind him, the darkness behind them full of watching eyes. [RÜCKBLENDE] [CUTSCENE] [STIL]
```

**`zir_a1_06` Die Akademie** 📖 Kap. 2, 10
1. Schildkampf im Hof.
```
[THORGRIMM] in a sandstone training yard, raising his round shield against three cadets, sunlight cutting
through dust, golden statues of the gods looking down from the arcades. [CUTSCENE] [STIL]
```
2. Liliana sieht zu.
```
[LILIANA] watching from the shadow of a sandstone arcade, a faint green glow around her fingers she hides behind
her back, in the bright yard behind her a young man with a tower shield. [CUTSCENE] [STIL]
```

**`zir_a1_07` Die Gassen** 📖 Prolog, Kap. 15
1. Er ist zurück.
```
A narrow filthy alley in a sandstone city, the crowd parting in fear around a hooded figure two heads taller than
everyone, a rusted greatsword on his back, gilded domes above. [CUTSCENE] [STIL]
```
2. Der Krater.
```
On a hill above the city of Lassau, a giant crater where a great temple of light once stood and the broken ring of
a colossal colosseum, a tall lone figure looking down at it at dusk. [CUTSCENE] [STIL]
```

**`zir_a1_08` Das Feldlager** 📖 Kap. 18
1. Söldner strömen nach Lassau.
```
A sprawling mercenary camp before golden city walls at dusk, a clerk paying out silver coins at a table, endless
lines of rough soldiers, banners and campfires. [CUTSCENE] [STIL]
```
2. Egon sieht Lorin.
```
[EGON] carried on a litter through a war camp, his eyes locked on a giant gaunt man across the crowd, hatred in
his face. [CUTSCENE] [STIL]
```

**`zir_a1_09` Der Kopf in der Truhe** 📖 Kap. 21, 22 · Akt-Boss
1. Die Truhe im Senat.
```
A marble senate hall full of senators in purple and gold recoiling from an open wooden chest on the floor, cold
light falling into it, its contents hidden in shadow, horror on their faces. [CUTSCENE] [STIL]
```
2. Kriegserklärung.
```
A senator raises his fist on a balcony over a roaring crowd in a golden city, war banners unfurling, a giant
statue of a god glowing on the square. [CUTSCENE] [STIL]
```
3. Ascharam spricht zu Egon.
```
Night on an empty great square, the colossal statue of [ASCHARAM] comes alive with cold white-gold light that
pours down onto [EGON] lying on the stones, the light casting long black shadows. [CUTSCENE] [STIL]
```
4. Der Streiter der Menschen.
```
[EGON_STREITER] rising to his feet on the square at dawn, his limbs of rigid light glowing, his shadow on the
stones pitch-black and far too long. [CUTSCENE] [STIL]
```

#### Akt 2 und 3 — Schlüsselbilder 💡
| ID | Moment | Prompt |
|---|---|---|
| `cs_zir_a2_intro` | Das Heer zieht nach Norden | `An endless army in gold and sandstone colors marching north along the edge of a wall of grey fog, a giant gaunt advisor riding beside a young captain with a tower shield. [CUTSCENE] [STIL]` |
| `cs_zir_a2_boss` | Im Norden wartet ein Drache | `Snow storm in the mountains: the soldiers look up as a gigantic shape of wings and fire moves above the clouds, its glow lighting the snow red, a young woman with dark-blue hair stands on a cliff above them. [CUTSCENE] [STIL]` |
| `cs_zir_a2_choice` | Seitenwahl | `Split composition: on the left [EGON_STREITER] in cold white-gold light holding out his hand, on the right [LORIN] wreathed in embers with seals cracking, between them [THORGRIMM] in shadow, his shield half lit by both. [CUTSCENE] [STIL]` |
| `cs_zir_a3_dark` | Finsternis: Lorin wird zum Feind | `An army of soldiers with empty white glowing eyes and runes on their armor stands in rigid ranks in front of a burning horizon where a single giant figure with a greatsword waits. [CUTSCENE] [STIL]` |
| `cs_zir_a3_chaos` | Chaos: Die Siegel brechen | `[LORIN] screaming as the seals burst from his skin in fountains of fire, the ground cracking, glass and stone shattering around him, a black sun above. [CUTSCENE] [STIL]` |

### 2.2 Gol'dagath

**`gol_a1_01` Die Spalte** 📖 Kap. 3
1. Der Riss.
```
A gigantic rift splitting a range of black mountains, its edges vanishing above the clouds into darkness, snow
stopping at its rim, inside stone walls and glowing fires, a tiny column of warriors marching in. [CUTSCENE] [STIL]
```
2. Der Ansturm.
```
Hundreds of [MYRK] creatures pouring like black oil over a stone wall inside a dark rift, warriors with torches and
axes holding the line, a young woman with dark-blue hair leaping high above them with twin swords. [CUTSCENE] [STIL]
```
3. Das Auge.
```
[ILLYA] standing on a dead Myrk, a sword driven through its huge ice-like eye which cracks like a frozen lake,
black blood spraying, she is grinning. [CUTSCENE] [STIL]
```

**`gol_a1_02` Das Schwarze Wasser** 📖 Kap. 3
1. Die Küste.
```
A pitch-black sea under a dying grey light, oily still water, black ice floes, on the shore a few northern
warriors with torches look small; far out a single pale eye opens in the water. [CUTSCENE] [STIL]
```
2. „Unser Herr naht."
```
[ILLYA] kneeling at the edge of the black water, face to face with a [MYRK] that rises before her, its single
pale eye fixed on her, cold violet light shimmering under the surface. [CUTSCENE] [STIL]
```

**`gol_a1_03` Halle der Feuer** 📖 Kap. 3, 6
1. Die Halle.
```
A vast cave hall in black mountains, a man-made mountain of wood one hundred paces high covered in roaring
fires, on its peak a throne of bones where a young woman with dark-blue hair lounges, warriors drinking below.
[CUTSCENE] [STIL]
```
2. Der Bote.
```
A frost-covered messenger kneeling at the foot of a burning wooden mountain, holding up a sealed letter, the
giant warriors around him silent, firelight on their faces. [CUTSCENE] [STIL]
```

**`gol_a1_04` Der große Eiswall** 📖 Kap. 6
```
A colossal wall of ice leading up toward the highest mountain in the world, in a snowstorm armed men with red
torches ambush a small group of northern warriors, a young woman leaping off the ice wall. [CUTSCENE] [STIL]
```

**`gol_a1_05` Am Fuß des Ìsnef** 📖 Prolog, Kap. 6 · 💡 Echo des Drachen
```
At the foot of the highest mountain in the world, the storm clouds above the peak form the shape of a gigantic
dragon made of fire and shadow, a lone young woman with dark-blue hair looking up, her eyes glowing in answer.
[CUTSCENE] [STIL]
```

**`gol_a1_06` Die Holzstadt** 📖 Kap. 12
1. Arm und reich.
```
A muddy timber town in the north, beggars in rags sitting in the slush while rich merchants in thick furs pass by,
a young woman with dark-blue hair watching with clenched fists. [CUTSCENE] [STIL]
```
2. Der Drache knurrt.
```
[ILLYA] in a dark alley, firelight behind her throws her shadow on a timber wall, but the shadow has the shape of a
dragon with spread wings, her eyes glowing. [CUTSCENE] [STIL]
```

**`gol_a1_07` Straße nach Vatnsborg** 📖 Kap. 23
```
A road through an endless northern war camp at dusk, thousands of tents and fires, banners with a red sun,
warriors stopping to stare at a small group passing: a giant silent swordsman, a broad short man with two axes,
and a young woman at the front. [CUTSCENE] [STIL]
```

**`gol_a1_08` Vatnsborg** 📖 Kap. 23
```
A great hall of black stone and timber, [BLUTSONNE] raising a drinking horn before a long table of famed warriors
swearing an oath of war, one chair at the table left empty and draped in black, red sun banners. [CUTSCENE] [STIL]
```

**`gol_a1_09` Tempel des Eises** 📖 Kap. 23, 24 · Akt-Boss
1. Das Innerste.
```
Inside a temple carved from blue-black ice, a corridor leading to a glowing red heart frozen deep inside the ice
wall, [ILLYA] walking toward it as if drawn. [CUTSCENE] [STIL]
```
2. Dracul.
```
[ILLYA_DRACUL] in a shattered ice temple, ice exploding into steam around her, terrified priests fleeing.
[CUTSCENE] [STIL]
```
3. „Dämon."
```
[ARNORA] facing a young woman with dark-blue hair in the ruins of the ice temple, pointing at her, both lit from
below by dying embers, fascination and fear in her eyes. [CUTSCENE] [STIL]
```

#### Akt 2 und 3 — Schlüsselbilder 💡
| ID | Moment | Prompt |
|---|---|---|
| `cs_gol_a2_intro` | Zwei Fronten | `Two armies on a frozen plain at dawn, golden banners on one side, red sun banners and bone standards on the other, a young woman with twin swords walking alone into the space between, far behind her a black rift in the mountains. [CUTSCENE] [STIL]` |
| `cs_gol_a2_01_2` | Surts Axt im Feuer | `A huge ancient battle axe lying in the topmost fire of a wooden mountain, its iron glowing but not melting, [ILLYA] sitting beside it with her knees drawn up. [CUTSCENE] [STIL]` |
| `cs_gol_a2_04_1` | Plateau der Geister | `A high ice plateau with a circle of standing stones, translucent spirits of ice screaming in the wind, an old shaman woman holding a staff against black creatures climbing over the cliff edge. [CUTSCENE] [STIL]` |
| `cs_gol_a2_08_1` | Thûr Dråck | `A circle of famed northern warriors shoulder to shoulder in a great dark hall, in the middle [ILLYA] facing [BLUTSONNE], torches, breath steaming. [CUTSCENE] [STIL]` |
| `cs_gol_a2_choice` | Seitenwahl | `[ILLYA] standing waist-deep in black water, before her a giant pale Myrk eye offering cold violet light, behind her the shadow of a dragon of fire, she has to choose. [CUTSCENE] [STIL]` |
| `cs_gol_a3_dark` | Der Raub | `A cold morning in a timber chamber, [ILLYA] fully dressed in furs standing at the window, her eyes glowing white, embers flowing into her hand, in the background [LORIN] in his cloak sitting slumped against the wall, exhausted. [CUTSCENE] [STIL]` |
| `cs_gol_a3n_07_1` | Vier Männer auf dem Eis | `Four men walking across endless ice toward the viewer: a gaunt giant with a rusty greatsword, a short very broad man with a tower shield carrying a small barrel, a white-haired man with a spear, an old one-eyed man with a round shield. [CUTSCENE] [STIL]` |
| `cs_gol_a3n_end` | Das Ei (Finsternis) | `A throne of bones in a dark hall, a round black egg with a faint inner glow lying on it, [ILLYA] with white eyes standing protectively in front of it. [CUTSCENE] [STIL]` |
| `cs_gol_a3_chaos` | Schnee schmilzt | `Night over a northern city of black stone, snow sliding from all roofs at once, steam rising, warm orange light behind one window high in the palace. [CUTSCENE] [STIL]` |
| `cs_gol_a3c_07_1` | Fala im Wasser | `A giant black-haired warrior standing knee-deep in black water, a greatsword with burning red runes in his hand, behind him hundreds of pale eyes opening in the dark sea. [CUTSCENE] [STIL]` |
| `cs_gol_a3c_end` | Ins Schwarze Wasser | `[ILLYA] walking alone into a black sea without looking back, the water around her steaming, small figures on the shore behind her. [CUTSCENE] [STIL]` |
| `cs_gol_a3_myth` | Poster: Illya (Mythos) | `[ILLYA_DRACUL] on top of the burning wooden mountain in the hall of fires, her clan raising weapons below. [CUTSCENE] [STIL]` |

💡 Alle übrigen Bild-IDs der 31 Karten stehen in `tools/campaign_story_gol.gd` (je Karte Intro `_1` und Outro `_2`).

### 2.3 Azar

**`aza_a1_01` Auf der hohen Mauer** 📖 Kap. 1 
1. Zu spät.
```
[ARDAVAN] strolling along the top of a great defensive wall at sunset, fastening his robe with a careless smile, [IBRAHAM]
shouting at him, fire mountains glowing on the horizon. [CUTSCENE] [STIL]
```
2. Etwas kommt.
```
From the top of a great wall at dusk: across the red plain an army walks toward the wall in total silence, no
torches, no war cries, their faces calm and grey. [CUTSCENE] [STIL]
```

**`aza_a1_02` Der Wall bricht** 📖 Kap. 1
```
A great defensive wall collapsing into a cloud of dust and fire, [ARDAVAN] standing alone in the breach with fire in both
hands, facing the silent grey army. [CUTSCENE] [STIL]
```

**`aza_a1_03` Hütte des Schamanen** 📖 Kap. 5
```
Inside a smoky hut full of charms and bones, [SCHAMANE] leaning over a young man waking on a fur bed, small fire
spirits dancing in the embers of the hearth. [CUTSCENE] [STIL]
```

**`aza_a1_04` Die Straße zur Hauptstadt** 📖 Kap. 5, 8
```
A peaceful southern village on a road: farmers working in the fields side by side with [ERWECKTE], children
playing around a dead grey man who smiles emptily, a traveller staring in horror. [CUTSCENE] [STIL]
```

**`aza_a1_05` Die feiernde Stadt** 📖 Kap. 8
```
A southern capital celebrating at night with lanterns and music, while in the middle of the square a man who called
for peace is whipped at a post, the crowd cheering; in a window above, a calm man in fine robes watches, his
shadow moving wrongly. [CUTSCENE] [STIL]
```

**`aza_a1_06` Vor dem Prinzen** 📖 Kap. 11
```
A throne room of basalt and brass, a young prince on the throne with an empty smile, behind him on the wall a
second shadow that is not his; a young man and an old shaman in chains kneeling before him. [CUTSCENE] [STIL]
```

**`aza_a1_07` Kerkerausbruch** 📖 Kap. 16
```
A prison wall bursting apart in a giant blast of living fire shaped like a roaring spirit, prisoners in rags
pouring out through the breach into the night. [CUTSCENE] [STIL]
```

**`aza_a1_08` Das Regiment** 📖 Kap. 16
```
A disgraced regiment in torn uniforms kneeling at night before a scarred officer, torches lifted, ready to march,
a young man with a red scarf at the officer's side. [CUTSCENE] [STIL]
```

**`aza_a1_09` Das Kontrollschiff** 📖 Kap. 20 · Akt-Boss
1. Das Blutbad.
```
The deck of a ship after a battle, bodies and blood under torn sails, [ARDAVAN] standing among them with smoking
hands, breathing hard. [CUTSCENE] [STIL]
```
2. Blutroter Sonnenaufgang.
```
A small ship sailing out of a harbor toward a blood-red sunrise over the sea, the burning city behind it, the
survivors at the railing looking ahead. [CUTSCENE] [STIL]
```

#### Akt 2 und 3 — Schlüsselbilder 💡
| ID | Moment | Prompt |
|---|---|---|
| `cs_aza_a2_intro` | Ankunft in Zirael | `A small southern ship arriving at a golden sandstone harbor where soldiers are marching north, nobody looking at the ragged newcomers. [CUTSCENE] [STIL]` |
| `cs_aza_a2_choice` | Seitenwahl | `[HARKIM] holding out a cracked glowing shard of dragon fire in his palm, cold violet light pulling at it from above and red embers from below, [ARDAVAN] looking at it. [CUTSCENE] [STIL]` |
| `cs_aza_a3_myth` | Finale: Ardavan (Mythos) | `[ARDAVAN] standing on the broken great wall at dawn, fire spirits circling him, the grey army retreating. [CUTSCENE] [STIL]` |

💡 Alle übrigen Bild-IDs der 31 Karten stehen in `tools/campaign_story_aza.gd` (je Karte Intro `_1` und Outro `_2`). Das Lager in
Kazuun und Ardavans Tod nur andeuten, keine ausgemalte Grausamkeit.

### 2.4 Epilog — Reich der Träume 📖 Epilog ✅
Bild-IDs in Klammern (Struktur in `tools/campaign_story.gd`). Noron ist nur eine Stimme und wird nie gezeigt.
1. Zusammengesetzt (`cs_epilogue_1`).
```
Fragments of a giant gaunt man drifting together in a starless void above floating fog islands, threads of black
shadow and golden fire stitching [LORIN] back into one body, his eyes just opening. [CUTSCENE] [STIL]
```
2. Narben (`cs_epilogue_zir_n/_c`, `cs_epilogue_gol_n/_c`, `cs_epilogue_aza_n/_c`): dieselbe Einstellung, nur die Narbe wechselt.
```
[LORIN] sitting on the edge of a fog island, looking down at a scar on his body: [NARBE]. [CUTSCENE] [STIL]
```
| ID | [NARBE] |
|---|---|
| `zir_n` | golden seals burned into his chest, cold and faintly glowing |
| `zir_c` | broken black seals on his arms, ember light in the cracks |
| `gol_n` | a hollow, frost-rimmed wound over his ribs where power was torn out |
| `gol_c` | a wet black tide mark around his legs that never dries |
| `aza_n` | his right hand stained dark to the wrist |
| `aza_c` | his right hand closed around nothing, warm light between the fingers |
3. Die Begegnung (`cs_epilogue_3`).
```
A dreamscape of floating fog islands under a starless sky, [YSKARIA] with her lantern meeting [LORIN] who sits on
the edge of the void, her light and his ember eyes the only colors. [CUTSCENE] [STIL]
```
4. Das Ei (`cs_epilogue_4`).
```
Close-up of a young priestess's hands holding a dark egg with glowing cracks of dragon fire, her lantern lying
forgotten beside her, the light of the egg on her face. [CUTSCENE] [STIL]
```
5. Der Weg hinab (`cs_epilogue_5`).
```
A colossal empty-looking throne of black glass in the burning heart of hell, seen from far above, armies of demons
camped around a sealed palace, silent armored guards at its gates, no dragon visible. [CUTSCENE] [STIL]
```
6. Aufbruch (`cs_epilogue_6`).
```
[YSKARIA] seen from behind walking down an endless dark stairway, no lantern, only the glow of the egg held against
her chest. [CUTSCENE] [STIL]
```

### 2.5 Schwellenwelt und Zitadelle (M13) 💡
Struktur in `tools/campaign_story_endgame.gd`. Der Herr hinter der Tür wird nie gezeigt.
| ID | Prompt |
|---|---|
| `cs_rift_1` | `A freestanding open doorway of black stone at the bottom of a colossal ice chasm, beyond it nothing but starless void, black water seeping over the threshold. [CUTSCENE] [STIL]` |
| `cs_rift_2` | `Silhouettes of warriors from three different lands stepping out of thick fog onto black ground, faint golden and pale blue sigils glowing under their feet. [CUTSCENE] [STIL]` |
| `cs_ritual_1` | `A vast ruined citadel frozen in the middle of collapsing, broken towers and floating rubble beside a snowy plateau, one tiny robed old man sweeping its steps. [CUTSCENE] [STIL]` |
| `cs_ritual_2` | `An old gaunt priest in dark worn vestments, wise calm eyes, standing in a stone circle of violet crystals, his shadow on the wall behind him bent in a different pose. [CUTSCENE] [STIL]` |

**St. Ohmear** (Porträt `assets/units/heroes/st_ohmear_portrait.png`): `Portrait of an ancient gaunt priest, dark heavy vestments with worn silver thread, deep calm knowing eyes, pale skin like wax, a faint violet black aura. [STIL]`

### 2.6 Allgemeine Seitenwahl-Bilder (fraktionsübergreifend) 💡
| ID | Prompt |
|---|---|
| `cs_veredelung` | `A warrior kneeling as cold white-gold light pours into him from a black sun above, runes burning into his armor, his eyes turning empty white, his shadow becoming a chain. [CUTSCENE] [STIL]` |
| `cs_verderbnis` | `A warrior standing as the ground cracks open with molten fire, embers rising into his skin, scars glowing, a shadow of vast wings spreading behind him. [CUTSCENE] [STIL]` |

---

## 3. Poster und Flyer

Grundregel: Jedes Poster erzählt **ein Stück eigene Welt**, kein Gameplay. Format 2:3. Ein Poster gibt es in den
Varianten 4:5 und 9:16, indem man denselben Prompt im anderen Format erneut generiert. Prompts enden auf
`[POSTER] [STIL]`.
**Layout:** Wortmarke oben, Tagline unten mittig und klein, unten rechts in der Ecke das Logo der Fraktion bzw.
die schwarze Sonne. CTA („Demo spielen", Link) gibt es nur in der Ankündigungsphase.

| ID | Thema | Tagline DE / EN | Prompt |
|---|---|---|---|
| `p_keyart` | **Key Art** | Das Licht lügt. / *The light lies.* | siehe `test_keyart` (1.9) |
| `p_teaser_sonne` | Teaser: schwarze Sonne | Vor tausend Jahren fiel der Drache. / *A thousand years ago, the dragon fell.* | `A black sun with a thin ring of cold white-gold fire over an endless grey sea of fog, nothing else. [POSTER] [STIL]` |
| `p_teaser_auge` | Teaser: Myrk-Auge | Unser Herr naht. / *Our lord approaches.* | `A single huge pale eye like cracked ice opening in pitch-black water, filling the frame, a faint violet shimmer around it. [POSTER] [STIL]` |
| `p_teaser_siegel` | Teaser: Siegel | Sie brannten ihm Siegel ins Fleisch. Es hat nicht gereicht. / *They branded seals into his flesh. It wasn't enough.* | `Extreme close-up of a scarred forearm with branded seal-runes glowing like embers, a rusted greatsword hilt in the hand, drops of rain on the skin. [POSTER] [STIL]` |
| `p_teaser_drache` | Teaser: Splitter | Es gibt nur einen Drachen. / *There is only one dragon.* | `A shard of glowing dragon fire floating in darkness, cracked like obsidian, the reflection of an eye visible inside it. [POSTER] [STIL]` |
| `p_zirael` | Fraktion Zirael | Ein Reich aus Gold. Ein Gott aus Licht. Ein Krieg, den keiner gewinnt. | `A golden sandstone capital at dusk dominated by a colossal glowing statue of [ASCHARAM], its cold light throwing the city into black shadows, war banners on the walls. [POSTER] [STIL]` |
| `p_goldagath` | Fraktion Gol'dagath | Im Norden zählt man nicht in Jahren. Man zählt in Anstürmen. | `The gigantic dark rift in black mountains, a line of fires along its stone walls, northern warriors with axes and furs on the wall looking into the darkness where countless pale eyes glow. [POSTER] [STIL]` |
| `p_azar` | Fraktion Azar | Ein Land fällt ohne einen Tropfen Blut. Und keiner merkt es. | `A southern city celebrating with lanterns under a red sky of fire mountains, but every second person in the crowd is a grey smiling dead man. [POSTER] [STIL]` |
| `p_lorin` | Held Lorin | Ich bin, was ich will. / *I am what I will.* | `[LORIN] standing in grey fog holding his rusted greatsword point down, seals glowing on his chest, the five towers of a dead city behind him. [POSTER] [STIL]` |
| `p_illya` | Heldin Illya | Die Unzerstörbare. / *The Unbreakable.* | `[ILLYA] seated on a throne of bones on top of a burning wooden mountain, twin swords across her knees, frost and firelight on her face. [POSTER] [STIL]` |
| `p_ardavan` | Held Ardavan ❓ | Einer muss es ja merken. / *Someone has to notice.* | `The dark silhouette of a man with fire in his hands on a broken great wall, a blood-red sunrise behind him, a silent grey army below. [POSTER] [STIL]` (bewusst Silhouette, solange sein Aussehen offen ist) |
| `p_egon` | Legende Egon | Ascharam hat ihn geheilt. Was hat er dafür verlangt? | `[EGON_STREITER] standing in a dark cathedral, his limbs of light the only source of light. [POSTER] [STIL]` |
| `p_fala` | Legende Fala | Er lacht nie. Grimm schon. / *He never laughs. Grimm does.* | `[FALA] in deep darkness, only the red runes of his greatsword lighting his face, black liquid dripping from the blade. [POSTER] [STIL]` |
| `p_harkim` | Schurke Harkim | Er erobert ohne Schwert. Die Toten danken es ihm. | `[HARKIM] sitting at a banquet table surrounded by [ERWECKTE] guests, raising a cup, his shadow on the wall a monstrous shape. [POSTER] [STIL]` |
| `p_seite` | **Wähle deine Seite** (Doppelposter) | Werde sein Licht. Oder sein Feuer. / *Become his light. Or its fire.* | Linke Hälfte: `cs_veredelung`, rechte Hälfte: `cs_verderbnis`, je als 1:2 generieren und mittig an einer Bruchkante aus Licht und Glut zusammensetzen. |
| `p_demo` | Demo-Ankündigung | Lassau ruft zu den Waffen. Demo jetzt spielen. | `[THORGRIMM] and [LILIANA] on a sandstone balcony above a city going to war, behind them in the shadow a giant gaunt man with a greatsword. [POSTER] [STIL]` + CTA-Leiste unten |

**Flyer (A6/A5, Messe oder Con)** 💡: vorne `p_keyart`, hinten ein Lore-Absatz (Kosmologie in fünf Sätzen:
der eine Drache, die Splitter, das lügende Licht, drei Reiche, deine Wahl), dazu Plattformen und ein QR-Code.

---

## 4. Social-Media-Plan 💡

Etwa 8 Wochen, 3 Posts pro Woche (Mo/Mi/Fr). Kanäle: Instagram (Feed 4:5 + Story 9:16), TikTok/Reels (9:16,
Zoom- oder Pan-Fahrt über ein Bild mit Musik aus `MUSIC.md`), X/Bluesky (16:9).
Captions sind **Lore-Häppchen**: 2–4 Sätze aus der Welt, kein Werbesprech. Schluss mit einer Frage an die
Community, wo es passt.
**Hashtags (Basis):** `#TalathonsFall #DieDrachenkriege #darkfantasy #fantasyart #indiegame #gamedev
#towerdefense`. Dazu pro Post 2–3 thematische Hashtags.

### Phase 1 — Mysterium (Woche 1–2): nur Bilder, keine Spielinfos
| # | Bild | Caption (DE) |
|---|---|---|
| 1 | `p_teaser_sonne` | Vor tausend Jahren fiel der Drache über die Welt her. Er rang mit Licht und Schatten — und besiegte beide. |
| 2 | `p_teaser_auge` | Jeden Monat kriechen sie aus dem Schwarzen Wasser. Im Norden nennt man einen Monat deshalb nur: Ansturm. |
| 3 | `p_teaser_siegel` | Ascharam selbst brannte ihm die Siegel ins Fleisch. Fünf Jahre Verbannung. Er hat sich nicht daran gehalten. |
| 4 | `cs_zir_p_00_4` | Das erste Gebot der heiligen Schrift: Betritt niemals das Reich der Nebel. Hinter dem Nebel stehen fünf Türme. |
| 5 | `p_teaser_drache` | Es gibt nur einen Drachen. Alles andere sind Splitter. Und jemand sammelt sie. |
| 6 | `p_keyart` | **Enthüllung:** Talathons Fall. Ein Tower Defense aus der Welt der Drachenkriege. Das Licht lügt. |

### Phase 2 — Drei Reiche (Woche 3–4)
| # | Bild | Caption (DE) |
|---|---|---|
| 7 | `p_zirael` | Zirael. Gold, Senat und der Götterkönig Ascharam. Magie ist verboten. Wer Frieden fordert, ist ein Narr. |
| 8 | `cs_zir_a1_07_2` | In Lassau stand einst das größte Kolosseum der Welt. Heute ist dort ein Krater. Ein Mann hat das getan. |
| 9 | `p_goldagath` | Gol'dagath. Ewiges Eis, keine Sonne. Die Südländer sagen „Barbaren". Sie selbst sagen: die Verfluchten aus dem Norden. |
| 10 | `cs_gol_a1_03_1` | Die Halle der Feuer: ein Berg aus Holz, hundert Schritt hoch, voller Feuer. Ganz oben ein Thron aus Knochen. |
| 11 | `p_azar` | Azar. Hier fällt ein Land ohne Blutvergießen. Die Toten stehen wieder auf — und leben einfach weiter. |
| 12 | `cs_aza_a1_04` | Welche Seite würdest du wählen? Gold, Eis oder Feuer? 👇 |

### Phase 3 — Die Mythen (Woche 5–6)
| # | Bild | Caption (DE) |
|---|---|---|
| 13 | `p_lorin` | Lorin Rin. Siebeneinhalb Fuß, grüne Augen mit goldenem Feuer, eine Stimme in seinem Kopf. Drachentöter. Drachenretter. |
| 14 | `cs_zir_a1_05_2` | Für seine Freunde verkaufte er als Kind seine Seele. Sie wissen bis heute nichts davon. |
| 15 | `p_illya` | Illya, die Unzerstörbare. Drei Jahre auf dem Weg der Toten — und zurückgekehrt. Sie spürt weder Kälte noch Feuer. |
| 16 | `cs_gol_a1_06_2` | Manchmal knurrt etwas in ihr. Sie weiß nicht, was es ist. Wir schon. |
| 17 | `p_ardavan` | Ardavan. Er stand auf dem Wall, als der Süden fiel. Und er hat als Einziger gemerkt, dass er fällt. |
| 18 | `p_harkim` | Harkim braucht keine Schwerter. Er braucht nur Geduld — und die Toten. |

### Phase 4 — Die Wahl (Woche 7)
| # | Bild | Caption (DE) |
|---|---|---|
| 19 | `cs_veredelung` | Veredelung: Werde ein Avatar der Götter. Stark genug gegen den Drachen. Der Preis: du. |
| 20 | `cs_verderbnis` | Verderbnis: Hilf dem Drachen, sich zusammenzusetzen. Der Preis: die Welt. |
| 21 | `p_seite` | Licht oder Feuer? Jeder Feldzug zwingt dich zur Wahl. Welche triffst du? (Umfrage in der Story) |

### Phase 5 — Ankündigung (Woche 8)
| # | Bild | Caption (DE) |
|---|---|---|
| 22 | `cs_zir_a1_09_1` | Der Kopf des Gesandten kam in einer Truhe zurück. Zirael erklärt dem Norden den Krieg. |
| 23 | `p_egon` | Ascharam versprach Egon Heilung. Er hat Wort gehalten. |
| 24 | `p_demo` | Die Demo ist da: Zirael, Akt 1 — Lassau. [Link] |

**Zwischendurch** (ohne festen Platz): Grom-Zitate als Humor-Posts, Vorher/Nachher Platzhalter → Ölbild,
„Welt-Fakten" als Karussell (Myrks, Spalte, Siegel).

---

## 5. Offene Punkte
- ❓ Aussehen fehlt: Harkim, Blutsonne, Ascharam, Mak'gorax, Wärelf, Dracul-Modus (→ `LORE.md` §9).
- ❓ Wortmarke: Kommt der Romantitel „Die Drachenkriege · Sonnenfinsternis" aufs Poster?
- ❓ Englische Captions parallel oder erst ab der Ankündigung?
- 🤖 Später (M7): Cutscene-System baut auf den IDs aus Abschnitt 2 auf (Bild + Dialogzeilen + Musik).
