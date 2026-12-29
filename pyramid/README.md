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
| `boy6.py` | The boy king as he is in the film: a real face with skin, eyes, brows, hair and plait (uses `real5.py` and `cast6.py` of film 5, in `troy/`) |
| `boy.py` | The first, simple head of the boy (only used with `BOY6=0`) |
| `giza.py`, `inside.py` | The desert with pyramid, door, hut, city and sky; throne room, hall of gold, sand clock |
| `mural.py` | Our own painted walls: they tell the film. The pictures from before his time show other people; what the boy painted later shows the man with the wild hair and the red tie, the cat and the clock |
| `around.py` | Giant stone kings, obelisks, paved way, fire bowls, river with boats, cliffs, his things, his work place, and today's world: bus, road, lamps, a big city far away |
| `pharaoh.py`, `face.npz` | The golden mask with all its work, the great royal robe and the throne. The face was cut once from a MakeHuman head (`python pyramid/pharaoh.py face`) |
| `elephant.py` | The elephants of the army |
| `places4.py` | All places in one list for the drawing program `shadow/film.py` (set `FILM_PLACES=places4` and `PYTHONPATH=pyramid`) |
| `more.py` | Crowds, the army, the old bus, golden wind, bread with a candle, the box, coins, glowing eyes, the top stone |
| `kit.js` | Tools for the shots, also his tie: calm = floats softly, scared = shoots up, sad = sinks, danger = points at it |
| `part1.js` to `part4.js`, `scenes.js` | All 225 shots, and the list that joins them |
| `stills.js`, `ties.js` | The first eight test pictures, and the test of the five ties |
| `shots.js`, `captions.py` | After a change of the shots: `node pyramid/shots.js`. After a change of the words: `python pyramid/captions.py` |
| `make.py` | Makes the whole film (see below) |

## Make the film on the computer with the graphics card
The set-up is the same as in `shadow/README.md` (part "Once"). Then, in Git Bash:
1. `export HIC_DATA=C:/film2`
2. Measure first: `python pyramid/make.py C:/film4/test 1920 1080 48 24 OPTIX 5 6` and the same with `285 286`. Look at the pictures and tell the owner the hours BEFORE the full run. The film has 13,118 pictures.
3. Only after the owner says yes: `python pyramid/make.py C:/film4/full 1920 1080 48 24 OPTIX`. Ctrl+C stops it, the same command goes on.
4. Film with sound: `python pyramid/make.py C:/film4/full 1920 1080 48 24 film C:/film4/film4.mp4`

The cover: `channel/cover-4.jpg` (1920x1080). To make it again: `export FILM_PLACES=places4 PYTHONPATH=$PWD/pyramid`, `node cine/dump.js ../pyramid/cover OUT 1`, `python shadow/film.py OUT PICS 1920 1080 80 0/1 -`, `python tools/grade.py PICS/000024.jpg channel/cover-4.jpg .28 1.2`. Its place is `pic4.py`. The pharaoh keeps his mask on there: the boy is the secret of the film. All things in it are the ones of the film (see LICENSES.md).

**Voices are recorded and approved in text. Do not record again.** `raw/8B1` is the take from the casting for one line.

Music for `sound.py`: get the files from incompetech.com, name them `m_<title without spaces and signs>.mp3`.

## Text for the video description (needed)
```
Music by Kevin MacLeod (incompetech.com):
"Ibn Al-Noor", "Tabuk", "March of the Spoons", "Zanzibar", "The Other Side of the Door", "The Chamber", "Curse of the Scarab", "Arcadia", "Frozen Star", "Second Coming - no percussion", "Promises to Keep", "Impending Boom", "Relent", "The Escalation", "Procession of the King", "Dreamy Flashback"
Edited for this video. Licensed under Creative Commons: By Attribution 4.0
https://creativecommons.org/licenses/by/4.0/
```

## Walking, feet and faces

The rules and the tests are in `toon/PEOPLE.md`. `lips.js` (made by `tools/lips.py`) moves the mouths with the voice. Run the test of the feet after every change of a shot or of the ground.
