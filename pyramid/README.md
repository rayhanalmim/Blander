# Film 4: "What If a Pharaoh Secretly Trained You for 5,000 Years?"
| File | What |
|---|---|
| `story.txt` | The script: who speaks, how, and the pause after each line. `story-to-read.md` is the easy version |
| `length.py` | Estimate of the length, writes `story-to-read.md` |
| `say.py` | Records missing voices (costs credits, only with the owner's OK). `raw/` = the recordings |
| `sound.py` | Voices + effects + music = `story.mp3`, and `lines.json` with the time of every line |
| `hear.py` | Listens to the finished sound: is every word clear? |
| `clay.py` | Soft shapes from numbers, and a skin around them (own tool, needs only numpy) |
| `cat.py`, `snake.py`, `king.py` | Biscuit in every size, the snake Yesterday, the boy with the mask and the people |
| `giza.py`, `inside.py` | The desert with pyramid, door, hut, city and sky; throne room, hall of gold, sand clock |
| `places4.py` | All places in one list for the drawing program `shadow/film.py` (set `FILM_PLACES=places4` and `PYTHONPATH=pyramid`) |
| `kit.js`, `stills.js` | Tools for the shots, and the first eight test pictures |

**Voices are recorded and approved in text. Do not record again.** `raw/8B1` is the take from the casting for one line.

Music for `sound.py`: get the files from incompetech.com, name them `m_<title without spaces and signs>.mp3`.

## Text for the video description (needed)
```
Music by Kevin MacLeod (incompetech.com):
"Ibn Al-Noor", "Tabuk", "March of the Spoons", "Zanzibar", "The Other Side of the Door", "The Chamber", "Curse of the Scarab", "Arcadia", "Frozen Star", "Second Coming - no percussion", "Promises to Keep", "Impending Boom", "Relent", "The Escalation", "Procession of the King", "Dreamy Flashback"
Edited for this video. Licensed under Creative Commons: By Attribution 4.0
https://creativecommons.org/licenses/by/4.0/
```
