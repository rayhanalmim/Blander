"""How long is story.txt? python3 pyramid/length.py [out.md] = estimate from the speaking speed of film 3; with a file name it also writes a version that is easy to read."""
import re, json, sys, pathlib
R = pathlib.Path(__file__).parent
q = [l for l in json.load(open(R.parent / 'shadow/lines.json'))['lines'] if l['who'] != 'FX']; rate = sum(len(l['text']) for l in q) / sum(l['end'] - l['start'] for l in q)
WHO = dict(W='WEXBY', M='PHARAOH', B='BOY', Y='SNAKE', T='THIEF')
FX = dict(quake='The ground shakes.', bigdoor='BOOM.', meow='Meow.', rise='A pyramid grows behind his back.', wind='Wind.', note='A note falls out.', lock='Click.', dooropen='The giant door opens.', ruin='The bus becomes a ruin.', roar='A giant roar. She steps between Wexby and the snake.', fight='Giant cat against giant snake.', breath='Wexby finally breathes out.', reveal='We see the giant pyramid he built.', tick='Tick, tick, tick.', push='A giant paw pushes.', boom='BOOM.', golden='Golden grains fly over the ruins.', kittenroar='The tiny kitten opens her mouth: the giant roar of the Sphinx. Everybody looks at her. END')
t = w = c = 0; part = 0; o = ['# What If a Pharaoh Secretly Trained You for 5,000 Years?', '', 'Lines without a name are the narrator.']; ch = {}
for x in (R / 'story.txt').read_text().splitlines():
    if x[0] == '#': part += 1; o += ['', f"## {x[2:].replace(' | ', '. ')} ({int(t // 60)}:{int(t % 60):02d})"]; print(o[-1][3:]); continue
    m = re.match(r'([NWMBYT]|FX) (\[[^\]]*\] )?(.*?) \| ([\d.]+)$', x)
    if not m: assert ' | ' not in x, x; o += [f'*({x})*', '']; continue
    p, a, s, g = m[1], (m[2] or '').strip(), m[3], float(m[4]); t += g
    if p == 'FX': o.append(f'*({FX[s]})*  '); continue
    t += len(s) / rate; w += len(s.split()); c += len(s) + len(a); ch[p] = ch.get(p, 0) + len(s) + len(a)
    n = 'VOICE' if p == 'Y' and part == 5 else WHO.get(p); o.append((f'**{n}:** ' if n else '') + s + '  ')
print(f'{int(t // 60)}:{int(t % 60):02d}', w, 'words', c, 'letters', ch)
if len(sys.argv) > 1: pathlib.Path(sys.argv[1]).write_text('\n'.join(o) + '\n')
