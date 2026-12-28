# Film 2: "What If Every Hiccup Threw You 2x Farther?" (6:35)

How to make the full film on the computer with the graphics card. Written for the person or the Claude that runs it.

## Once
1. Python 3.13: `pip install bpy==5.3.1 pillow scipy numpy` (the same Python as for film 1 is fine).
2. In the repo: `npm install` and `npx playwright install chromium` (the browser that poses the hero; already there if film 1 was made here), and `ffmpeg` must work in the terminal.
3. `python hiccup/setup.py C:/film2` loads models, clothes and hair (about 4 GB, all CC0) and calculates the galaxy and the black hole. It ends with READY. If it says NOT READY, start it again.
4. `export HIC_DATA=C:/film2` (Git Bash; needed in every new window).

## Measure first (a few minutes)
`python hiccup/make.py C:/film2/test 1920 1080 48 24 OPTIX 19 20` (cafe, the heaviest place) and
`python hiccup/make.py C:/film2/test 1920 1080 48 24 OPTIX 150 151` (black hole).
Each prints the seconds for one picture. The film has 9,480 pictures. Tell the owner the hours BEFORE the full run and look at the pictures.
If the card has too little memory in the cafe, close other programs that use the card. Do not run two workers on a 6 GB card.

## The full run (only after the owner says yes)
`python hiccup/make.py C:/film2/full 1920 1080 48 24 OPTIX`
Ctrl+C stops it. The same command goes on where it stopped. It prints the hours that are left after every part.

## Film with sound
`python hiccup/make.py C:/film2/full 1920 1080 48 24 film C:/film2/film2.mp4`

## Rules
- Do not record voices and do not use ElevenLabs. All sound is ready in `hiccup/story.mp3`.
- Do not change the story or the look. Report errors with the end of the `.log` file in the output folder.
- Never put a key or a password into the repo.

## The picture on YouTube
Ready to upload: `channel/cover-2.jpg` (1920x1080). To make it again: `node cine/dump.js ../hiccup/cover OUT 1`, then `python hiccup/film.py OUT PICS 1920 1080 96 0/1 -`.
