# People that look alive (rules for every film from number 4 on)

Films 1 to 3 are finished and stay as they are. Every new film must follow these rules.

## 1. Walking
- Never bend the legs by hand. Use `step(x, k)`, `run(x, k)`, `arrive(x, X, k, stand)` from `toon/move.js` (Wexby) and `life.gait` from `toon/life.py` (the people in Blender).
- `x` is the way he has really gone, not the time. So the foot that stands never slides.
- He always moves in the direction he looks: `way(x, z, ry, w)`. Never slide him sideways or backwards.
- A turn or a side step on the spot: `man(s, t, { at, ry, from: { at, ry }, k })`, k from 0 to 1. He lifts his feet; he never turns like on ice.
- No picture of a walk with fewer than 12 steps in one round (8 for people who are very far away).
- Test: `node tools/walkcheck.js` (foot slides, foot under the floor, leg too long). See it: `tools/walkscene.js`.
- Test a film: `node tools/feet.js ../pyramid/scenes L.json 1 0/1 slide 6 34 181.5` (seconds of the shots where somebody walks), then `python3 tools/slide.py L.json`. Every line must say `good`.

## 2. Feet on the ground
- Wexby: give the film a height function (`FILM.ground` in `pyramid/kit.js`, `under` in `troy/kit.js`). Each foot then stands on the ground under it.
- Small people: their place comes from the finished 3D ground (`stand5` in `troy/land5.py`), never from the formula alone.
- Roads, carpets, slabs and sand on top of the ground must be less than 2 cm high where people walk, or the people must stand on them.
- Test, before every render (no picture is drawn):
  1. `node tools/feet.js ../troy/scenes LIST0.json 3 0/2` and the same with `1/2`
  2. `FILM_FEET=LIST0.json,LIST1.json FILM_PLACES=places5 PYTHONPATH=troy:pyramid python shadow/film.py EMPTY_FOLDER OUT 64 36 1 0/1 -`
  3. Every line with `BAD` must be repaired or have a reason (in the water, in the air).

## 3. Living faces
- The mouth follows the recorded voice: `python3 tools/lips.py FILM` writes `lips.js` from the times of our own recording.
- The eyes move, look at what the shot is about, blink, and sometimes blink twice. The head follows the eyes a little later. The brows go up on strong words. The chest breathes.
- All this comes from `eyesAt, lidAt, headAt, lipsAt` (`toon/move.js`) and `eyes, lid, head` (`toon/life.py`). `Live` in `pyramid/places4.py` and `living` in `troy/cast6.py` put it on the people.
- Somebody who is stone, asleep or has shut eyes gets none of it (`noblink` for Wexby).
