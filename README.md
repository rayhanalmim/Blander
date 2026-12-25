# What if...? (3D shorts made with Blender by code)

| Place | What it is |
|---|---|
| `src/heroes.py` | Three hero designs, built only from code |
| `src/stick.py` | Round 2: the same kind of heroes in stickman style, with an ink outline |
| `src/pick.py` | Six more stickman heroes (not chosen) |
| `src/premium.py` | Film-style tools: sculpted shapes, real hair, cloth, eyes |
| `src/hero.py` | Heroic designs: Vela, Ember, Seer |
| `concepts/` | Pictures of the heroes, and Cycles against EEVEE |
| `docs/research.md` | What works in "What if" shorts, with links and what is not proven |
| `LICENSES.md` | The licence of everything we use |

## Set up
Python 3.13, then `pip install bpy==5.3.1`. Not tried on the Windows laptop yet.

## Make a hero picture
    python src/heroes.py quirk scene out.png 720x1280 eevee 16
Heroes: `quirk`, `lidd`, `orbo`. Pictures: `scene` or `sheet`. Engines: `eevee` or `cycles`.

## Steps
- [x] 1 Research
- [ ] 2 Hero: three designs made, then three more in stickman style, waiting for the pick
- [ ] 3 Idea and channel name: 10 ideas in `docs/ideas.md`, waiting for the pick
- [ ] 4 Script
- [ ] 5 Voice
- [ ] 6 Demo, 6-10 seconds
- [ ] 7 Full rough draft and checks
- [ ] 8 Final render on the laptop (only after permission)

## Cartoon look (newest)
`toon/` draws the heroes (newest: Wexby (first called Ace), Vale and Rook in black suits; before: Kade, Zuno, Jolt) with three.js: two-tone light, ink outline, sunny world.
`bash toon/all.sh concepts/formal 1080 1440 full` makes the pictures (`face` instead of `full` for close-ups).
The film-style heroes in `src/hero.py` were not chosen.
