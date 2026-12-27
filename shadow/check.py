"""Listens to the recordings: python check.py raw/1N0.mp3 ...  Compares what a listener program hears with the script. Free, runs here."""
import sys, json, re, difflib, subprocess, numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2)
W = {'1': 'one', '51': 'fiftyone'}; n = lambda s: [W.get(w, w) for w in re.sub(r"[^a-z0-9' ]", ' ', re.sub(r'fifty[- ]one', '51', s.lower())).split()]
for f in sys.argv[1:]:
    d = json.load(open(f[:-3] + 'json')); a = n(' '.join(d['lines'])); S = list(m.transcribe(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32), beam_size=5)[0]); b = n(' '.join(s.text for s in S)); q = difflib.SequenceMatcher(None, a, b)
    print(f, f'{q.ratio():.0%}', [(' '.join(a[i:j]), '->', ' '.join(b[k:l])) for o, i, j, k, l in q.get_opcodes() if o != 'equal'], flush=True)
