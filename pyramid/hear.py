"""Is every word clear in the finished sound? python hear.py part/parts   (listens to story.mp3, compares with lines.json)"""
import sys, json, re, difflib, subprocess, numpy as np
from faster_whisper import WhisperModel
i, n = map(int, sys.argv[1].split('/')); d = json.load(open('lines.json')); L = [l for l in d['lines'] if l['who'] != 'FX']; q = len(L); L = L[q * i // n:q * (i + 1) // n]; a0 = max(0, L[0]['start'] - .2)
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a0), '-t', str(L[-1]['end'] - a0 + .4), '-i', 'story.mp3', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
N = lambda s: re.sub(r"[^a-z0-9' ]", ' ', re.sub(r'five thousand', "5000", s.lower())).split(); H = [(w.start + a0, y) for s in WhisperModel('small.en', device='cpu', compute_type='int8', cpu_threads=2).transcribe(x, beam_size=2, word_timestamps=True, condition_on_previous_text=False)[0] for w in s.words for y in N(w.word)]
A = [(l, y) for l in L for y in N(l['text'])]; m = difflib.SequenceMatcher(None, [y for _, y in A], [y for _, y in H]); print(f'{m.ratio():.0%} of the words heard', flush=True)
for o, p, q, r, s in m.get_opcodes():
    if o != 'equal': at = A[min(p, len(A) - 1)][0]; print(f"  {at['start']:.1f}s {at['who']}: {' '.join(y for _, y in A[p:q])!r} -> {' '.join(y for _, y in H[r:s])!r}   in: {at['text'][:60]}")
