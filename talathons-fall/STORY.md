# Story — Dialog-Ledger

Workflow wie in Eldmyrdur: Story-Beats und Texte hier sammeln (🧑), dann werden sie in
`localization/text.csv` unter den angegebenen Keys eingetragen (🤖). Platzhalter tragen `[PH]`.
Dialoge sind `.tres` in `data/dialogs/` (Sprecher-Key, Text-Key, Porträt).

## Struktur je Feldzug
- 3 Akte (Akt 1: 9 Karten, Akt 2: 8, Akt 3: 7). **Demo = Zireal Akt 1.**
- Ende Akt 2: **Seitenwahl** Veredelung / Verderbnis → zwei Akt-3-Varianten mit eigener Energie.
- Akt-Bosse als Finale; das Feldzug-Finale schenkt den Mythos-Helden.

## Zireal — Akt 1 (Platzhalter)
| Karte | Beat `[PH]` | Dialog | Keys |
|---|---|---|---|
| `zir_a1_01` Grenzwacht | Myrkur rührt sich an der Grenze | `zir_a1_01_intro` (vor der Karte) | `DIALOG_ZIR_A1_01_INTRO_1..3` |
| `zir_a1_02` Zwei Pfade | Der Feind teilt sich | – | – |
| `zir_a1_03` Der Fürst erwacht | Erster Boss, Klingensänger schließt sich an | – | – |
| Karten 4–9 | *offen* | | |

## Hub-Dialoge (Basis)
| Stadt | Dialog | Keys |
|---|---|---|
| Zitadelle | `zir_hub_warden_1` — Wächter erklärt Heilung/Anwerben | `DIALOG_ZIR_HUB_WARDEN_1_1..3` |

## Offene Fragen an dich
- Wer erzählt? Gibt es eine Spielerfigur oder nur die Helden?
- Verbindung zu Eldmyrdur: Welche Figuren/Ereignisse dürfen als Cameo auftauchen?
- Rahmung der Seitenwahl: Was bedeutet Veredelung bzw. Verderbnis für Zireal?
- Ton: eher episch-ernst oder mit Humor?
