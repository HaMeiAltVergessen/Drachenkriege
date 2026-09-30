# Musik & SFX

Aktuell Platzhalter aus Eldmyrdur (`audio/music/`, `audio/sfx/`). Zuordnung in
`scripts/autoload/audio_manager.gd` (`MUSIC`); SFX werden per Kurzname aus `audio/sfx/<name>.ogg` geladen,
fehlende Dateien werden still ignoriert.

| Key | Verwendung | Datei (Platzhalter) |
|---|---|---|
| `main_theme` | Menü, Basis, Feldzug, Aufstellung | `music_maintheme.mp3` |
| `battle` | normale Karten (`WaveSet.music_key`) | `music_battle01.mp3` |
| `boss` | Boss-Karten | `music_boss01.mp3` |

Benötigt (M10, 🧑 beschaffen, Lizenz beachten): Zireal-Thema, 2–3 Kampftracks je Fraktion, Boss je Akt,
Basis-Ambient. SFX-Namen im Code: `ui_click`, `ui_confirm`, `scene_transition`, `attack`, `hit`, `heal`,
`summon`, `enemy_death`, `victory`, `defeat`, `equip`, `level_up`, `transform`, `dialog_advance`.
