"""One voice sample of the opening: python3 voice/sample.py NAME VOICE_ID. The proxy adds the key; no key is kept here."""
import sys, json, base64, subprocess, pathlib, re, urllib.request
name, vid = sys.argv[1:3]; root = pathlib.Path(__file__).parent
L = (root.parent / 'script/deleted-day-voice-only.txt').read_text().split('\n\n')[0].splitlines()[1:]
text = '\n\n'.join(L)
q = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128', json.dumps(dict(text=text, model_id='eleven_multilingual_v2', seed=7, voice_settings=dict(stability=.42, similarity_boost=.8, style=.25, speed=.97))).encode(), {'Content-Type': 'application/json'})
try: d = json.load(urllib.request.urlopen(q, timeout=90))
except urllib.error.HTTPError as e: sys.exit(f'{name} {e.code} {e.read()[:300]}')
out = root / 'samples' / f'{name}.mp3'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '-', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', '44100', '-b:a', '160k', out], input=base64.b64decode(d['audio_base64']), check=True)
e = d['alignment']['character_end_times_seconds'][-1]; print(f'{name}: {e:.1f} s, {len(text)} letters, {len(text.split()) / e * 60:.0f} words a minute')
