# Film 5: "What If You Woke Up as a Giant in Troy?" (9:56)
State: script version 3 approved, voices recorded, sound finished. All 255 shots are written, they are being checked now. **No final render before the owner says yes.**

| File | What |
|---|---|
| `story.txt` | The script: who speaks, how, and the pause after each line. `story-to-read.md` is the easy version |
| `length.py` | Estimate of the length, writes `story-to-read.md` |
| `say.py` | Records missing voices (costs credits, only with the owner's OK). `raw/` = the recordings |
| `sound.py` | Voices + effects + music = `story.mp3`, and `lines.json` with the time of every line |
| `hear.py` | Listens to the finished sound: is every word clear? |
| `clay` (from `pyramid/`), `fig.py` | Soft shapes from numbers, hands, poses, cloth, helmets, feathers |
| `real5.py`, `cast6.py`, `wear6.py` | The real people: faces, skin, hair, clothes; Medusa and her snakes. `cast5.py` = shields, spears, older parts |
| `land5.py`, `sky5.py`, `wild6.py` | The land with roads and fields, the seven hours of the day, meadows, trees, mountains, beach |
| `troy5.py`, `city6.py` | The city: wall, gate, palace, square, houses, windmills, old tower; plants, flags, market, people |
| `horse5.py`, `horse6.py`, `ships5.py`, `ships6.py`, `sea6.py`, `giants5.py` | The wooden horse, the ships, the sea, the seven hills that are giants |
| `props5.py` | Things that move: horse in his hand, cloth, cows, plates, dust, fire, fingers |
| `places5.py` | Joins everything for the drawing program `shadow/film.py` (set `FILM_PLACES=places5` and `PYTHONPATH=troy` and `pyramid`): the giant, stone and flour on him, light on faces |
| `kit.js`, `ground.js` | Tools for the shots; the heights of the land (made by `ground.py`) |
| `part1.js` to `part12.js`, `scenes.js` | All shots, and the list that joins them. `test.js`, `test2.js` = test pictures |
| `models.txt` | The scanned models this film needs (polyhaven.com, CC0): `python hiccup/get_models.py FOLDER/ph 1k` and the names of this list |
| `shots.js`, `captions.py`, `make.py` | The same as in film 4 |

## Make the film on the computer with the graphics card
The set-up is the same as in `shadow/README.md` (part "Once"), and after it `python hiccup/get_models.py C:/film2/ph 1k` with the names of `troy/models.txt`. Then, in Git Bash:
1. `export HIC_DATA=C:/film2`
2. Measure first: `python troy/make.py C:/film5/test 1920 1080 48 24 OPTIX 565 566` (the square with many people, the heaviest place), the same with `541 542` (seven giants) and `589 590` (night sea). Look at the pictures and tell the owner the hours BEFORE the full run. The film has about 14,330 pictures.
3. Only after the owner says yes: `python troy/make.py C:/film5/full 1920 1080 48 24 OPTIX`. Ctrl+C stops it, the same command goes on.
4. Film with sound: `python troy/make.py C:/film5/full 1920 1080 48 24 film C:/film5/film5.mp4`

Good to know: people, houses and ships are calculated once and kept in the folder `troy5` of the temp folder (about 4 GB): the first run is slow at the start. In the small tests the heaviest picture needed 3.2 GB for the drawing itself and about 10 GB of normal memory. If the card says "out of memory": `export CINE_TEX=1024` and start again. `FILM_STAT=1` prints what is heavy in a picture. One worker only on a 6 GB card.

The cover: `channel/cover-5.jpg` (1920x1080). To make it again: `export FILM_PLACES=places5 PYTHONPATH=$PWD/troy:$PWD/pyramid`, `node cine/dump.js ../troy/cover OUT 1`, `python shadow/film.py OUT PICS 1920 1080 80 0/1 -`, `python tools/grade.py PICS/000024.jpg channel/cover-5.jpg .38 1.2`. Its place is `pic5.py` (the war horse with burning eyes, the fire in the city). It needs about 9 GB of memory.

**Voices are recorded and approved in text. Do not record again.** All words are clear (the "Neigh" of the king was taken again once, with the OK of the owner: `raw/12A1`).
Music for `sound.py`: get the files from incompetech.com, name them `m_<title without spaces and signs>.mp3`.

## Text for the video description (needed)
```
Music by Kevin MacLeod (incompetech.com):
"Temple of the Manes", "Umbrella Pants", "Royal Coupling", "Master of the Feast", "Adventures in Adventureland", "Morning", "Call to Adventure", "Hidden Wonders", "Teller of the Tales", "Heavy Heart", "Midnight Tale", "Mary Celeste", "Private Reflection", "Hidden Agenda", "Five Armies", "For the Fallen", "The Parting", "Long Road Ahead", "The Forest and the Trees", "Ranz des Vaches"
Edited for this video. Licensed under Creative Commons: By Attribution 4.0
https://creativecommons.org/licenses/by/4.0/
```
Upload as "not made for kids" (reason in `docs/ideas-video-5.md`).

## Walking, feet and faces

The rules and the tests are in `toon/PEOPLE.md`. `lips.js` (made by `tools/lips.py`) moves the mouths with the voice. Run the test of the feet after every change of a shot or of the ground.
