"""How long is story.txt? python3 troy/length.py [read.md [prompt.txt]] : estimate from the speaking speed of film 3; writes the version that is easy to read, and the one for a reviewer."""
import re, json, sys, pathlib
R = pathlib.Path(__file__).parent
q = [l for l in json.load(open(R.parent / 'shadow/lines.json'))['lines'] if l['who'] != 'FX']; rate = sum(len(l['text']) for l in q) / sum(l['end'] - l['start'] for l in q)
WHO = dict(N='NARRATOR', W='WEXBY', M='MEDUSA', L='SNAKE LEFT', R='SNAKE RIGHT', K='KEVIN', G='GENERAL', C='CASSANDRA', A='KING', S='GREEK CAPTAIN', D='CHILD', U='VERY DEEP VOICE')
FX = dict(fingers='Two giant white fingers come down from the sky and pick up the horse.', shake='Rattle, rattle.', sneeze='ACHOO!', blow='WHOOOSH!', gust='A gust of wind.', stone='A quiet crack.', bigsneeze='AAACHOOO!', mirrors='Light flashes everywhere.', crack='CRACK.', catch='A deep rumble. Stone on stone. Then silence.', shieldfall='A shield falls on the stones.', tie='The end of the tie moves.', lastsneeze='...CHOOO!', mountains='The ground shakes. The mountains stand up.', sea='The sea at night.', shipshake='Two fingers, as big as towers, lift the ship. And shake it.')
T = 'What If You Woke Up as a Giant in Troy?'
t = w = c = 0; part = 0; o = [f'# {T}', '', 'Lines without a name are the narrator. Text in brackets is what we see or hear.']; z = []; ch = {}
for x in (R / 'story.txt').read_text().splitlines():
    if x[0] == '#': part += 1; k = f"{x[2:].replace(' | ', '. ')} ({int(t // 60)}:{int(t % 60):02d})"; o += ['', '## ' + k]; z += ['', 'PART ' + k.replace('. ', ': ', 1)]; print(k); continue
    m = re.match(r'([A-Z]|FX) (\[[^\]]*\] )?(.*?) \| ([\d.]+)$', x)
    if not m: assert ' | ' not in x, x; o += ['', f'*({x})*', '']; z.append(f'(Picture: {x})'); continue
    p, a, s, g = m[1], (m[2] or '').strip(), m[3], float(m[4]); t += g
    if p == 'FX': o.append(f'*({FX[s]})*  '); z.append(f'({FX[s]})'); continue
    t += len(s) / rate; w += len(s.split()); c += len(s) + len(a); ch[WHO[p]] = ch.get(WHO[p], 0) + len(s) + len(a)
    o.append((f'**{WHO[p]}:** ' if p != 'N' else '') + s + '  '); z.append(WHO[p] + (f' ({a[1:-1]})' if a else '') + ': ' + s)
o += ['', '**END**']; print(f'{int(t // 60)}:{int(t % 60):02d}', w, 'words', c, 'letters', ch)
if len(sys.argv) > 1: pathlib.Path(sys.argv[1]).write_text('\n'.join(o) + '\n')
if len(sys.argv) > 2: pathlib.Path(sys.argv[2]).write_text((R / 'review-head.txt').read_text().rstrip() + '\n' + '\n'.join(z) + '\n')
