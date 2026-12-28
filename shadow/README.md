# Film 3: "What If Area 51 Was Protecting the World From You?" (8:18)

How to make the full film on the computer with the graphics card. Written for the person or the Claude that runs it.

## Once
1. Python 3.13: `pip install bpy==5.3.1 pillow scipy numpy` (the same Python as for film 1 or 2 is fine).
2. In the repo: `npm install` and `npx playwright install chromium` (the browser that poses the hero; already there if film 1 or 2 was made here), and `ffmpeg` must work in the terminal.
3. The models, clothes and hair are the same folder as for film 2 (`python hiccup/setup.py C:/film2`, about 4 GB, all CC0). Run it again also when film 2 was made here: it keeps what is there and loads the few models that are new in film 3.
4. `export HIC_DATA=C:/film2` (Git Bash; needed in every new window).

## Measure first (a few minutes)
`python shadow/make.py C:/film3/test 1920 1080 48 24 OPTIX 112 113` (the city of masks, a big crowd) and
`python shadow/make.py C:/film3/test 1920 1080 48 24 OPTIX 285 286` (the desert and the city).
Each prints the seconds for one picture. The film has 11,952 pictures. Tell the owner the hours BEFORE the full run and look at the pictures.
Do not run two workers on a 6 GB card.

## The full run (only after the owner says yes)
`python shadow/make.py C:/film3/full 1920 1080 48 24 OPTIX`
Ctrl+C stops it. The same command goes on where it stopped. It prints the hours that are left after every part.

## Film with sound
`python shadow/make.py C:/film3/full 1920 1080 48 24 film C:/film3/film3.mp4`

## Rules
- Do not record voices and do not use ElevenLabs. All sound is ready in `shadow/story.mp3`.
- Do not change the story or the look. Report errors with the end of the `.log` file in the output folder.
- Never put a key or a password into the repo.

## The files
- `scenes.js` joins the shots (`part1.js` to `part8.js`; part 6 also holds story part 7, part 8 also holds story part 9). `kit.js` has the tools for the shots.
- `film.py` draws. The places are in `halls.py`, `places3.py`, `deep.py`, `oldcity.py`, `lantern.py`, `dark4.py`, `desert.py`, `city3.py`, `sea3.py`, `hall2.py` (the machines of the hall), `cells.py` (rooms behind the corridor windows), `city4.py` (lantern city from above), `base5.py` (the desert base and the land around the city), `beach.py` (the beach and all clouds), `rich.py` (beams, pipes, galleries, stone work and other rich details for the halls), `wild.py` (red rock mountains, evening sky, dust and plants of the desert); people, metal, the living shadow and the small sun are in `stage.py`.
- After a change of the shots: `python shadow/shots.py`. After a change of the words: `python shadow/captions.py`.
- The cover is ready: `channel/cover-3.jpg` (1920x1080). To make it again: `export HIC_PLAIN=1`, `node cine/dump.js ../shadow/cover OUT 1`, `python shadow/film.py OUT PICS 1920 1080 72 0/1 -`, `python tools/grade.py PICS/000024.jpg channel/cover-3.jpg .45 1.25`.

## The Short (9:16, 19.7 seconds)
Needs the set-up above. 472 pictures. It can stop (Ctrl+C) and go on with the same command. Only after the owner says yes; measure the seconds for one picture first and tell the owner the time.
`python shadow/short.py C:/film3/short 1080 1920 48 24 OPTIX`
Then join pictures, voice and words: `python shadow/short.py C:/film3/short 1080 1920 48 24 film C:/film3/short.mp4`
The cut and the words are in `short.py`, the tall cameras in `short.js`. No new voice.
Title: "Why is it called Area 51? #WhatIf #Shorts". Related video: film 3. Post it when film 3 is online.
Picture for the Short: `channel/short-3.jpg` (1080x1920). To make it again: `export HIC_PLAIN=1`, `node cine/dump.js ../shadow/cover-short OUT 1`, `python shadow/film.py OUT PICS 1080 1920 56 0/1 -`, `python tools/grade.py PICS/000024.jpg G.jpg .40 1.25`, `python tools/words.py G.jpg channel/short-3.jpg "RUN!" 290 540 1640 4`.
