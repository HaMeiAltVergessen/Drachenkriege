# Fraktionen — Gerüst und offene Fragen

Arbeitsdokument für 🧑 Sebastian (Lore/Fantasy) und 🤖 Claude (Umsetzung in `data/`). Alles mit `[PH]` ist
Platzhalter: **Werte und IDs bleiben, nur Namen/Texte werden ersetzt** (in `localization/text.csv`).
Gleiches Universum wie Eldmyrdur — Myrkur ist dieselbe Macht.

## Zireal (erster Feldzug, Demo)
**Farbe:** Gold `#DB9E47` · **Material:** Zireals Zorn (`mat_zireal`) · **Starter:** `zir_warden`

### Offene Fragen an dich
- Wer oder was ist Zireal (Volk, Orden, Reich, Drache)? Wie steht es zu Talathon?
- Grundstimmung der Fraktion (Licht/Sonne ist Platzhalter — passt das?).
- Was ist „Zireals Zorn" als Material (Splitter, Asche, Relikt)?
- Wie heißen die vier Städte der Basis und wofür stehen sie?
- Welche Rolle spielt Myrkur im ersten Feldzug, und welche zweite Feindfraktion taucht auf?

### Helden (Platzhalter)
| ID | Name `[PH]` | Tier | Klasse | Feld | Fähigkeit | Erwerb |
|---|---|---|---|---|---|---|
| `zir_warden` | Wächter von Zireal | Champion | Nahkampf, Block 3 | Pfad | Schildstoß (Betäubung) | Starter, kehrt nie unter 30 % LP zurück |
| `zir_archer` | Sonnenschützin | Champion | Fernkampf | Rand | Salve (Flächenschaden) | Anwerben 250 Gold + 2 Zorn |
| `zir_mender` | Lichtheilerin | Champion | Support (Heilung) | Rand | Heilendes Licht | Anwerben 300 Gold + 3 Zorn |
| `zir_herald` | Klingenruferin | Champion | Support (Beschwörung) | Rand | Klingenruf (2 Geisterklingen) | Anwerben 350 Gold + 4 Zorn |
| `zir_bladesinger` | Klingensänger | Legende | Mischklasse, Block 2 | Pfad | Klingentanz | Story: Boss Akt 1 |
| `zir_myth` | Mythos von Zireal | Mythos | Nahkampf | Pfad | Drachenschwur (Angriffs-Buff) | Story-Finale des Feldzugs |

Alle Helden: Veredelung → *Strahlender Segen*, Verderbnis → *Verzehrende Glut* (generisch, pro Held ersetzbar).

**Vorlage für deine Helden** (einfach ausfüllen, ich übertrage es):
```
Name:            Tier (Champion/Legende/Mythos):     Klasse:
Fantasy (1–2 Sätze):
Fähigkeit (Idee):                     Veredelt/Verderbt (optische Idee):
Erwerb (Anwerben/Story wo):           Referenzbild/Seed:
```

### Truppen, Türme
| ID | Typ | Rolle |
|---|---|---|
| `zir_barracks_footman` → `zir_footman` | Kaserne | robuster Blocker |
| `zir_barracks_spear` → `zir_spearman` | Kaserne | mehr Schaden, etwas Reichweite |
| `zir_ballista` | Turm | Einzelziel, lange Reichweite · Fähigkeit *Durchschlag* |
| `zir_sun_spire` | Turm | Flächenschaden · Fähigkeit *Sonneneruption* (Betäubung) |
| `zir_spirit_blade` | Beschwörung | kurzlebiger Blocker der Klingenruferin |

Jede Kaserne bekommt später ihren eigenen Skin (aktuell ein Platzhalter für alle).

## Myrkur (nur Gegner)
Gegner decken die Zielregel-Matrix ab: `myr_imp` (Nahkampf), `myr_hexer` (Fernkampf), `myr_gargoyle`
(Flieger), `myr_wraith` (Attentäter), `myr_colossus` (Belagerer), `myr_demon_lord` (Boss).
Bilder kommen vorläufig aus Eldmyrdur (`assets/units/enemies/`).

## Gol Dargath, Azar (M8)
Noch leer — gleiche Struktur wie Zireal: 4 Champions, 1–2 Legenden, 1 Mythos, 2 Kasernen, 2 Türme,
eigenes Material, 4 Städte. Fragen wie oben.
