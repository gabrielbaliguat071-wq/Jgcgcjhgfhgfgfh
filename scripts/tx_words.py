import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
for f in sys.argv[1:]:
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, word_timestamps=True, language="en")
    W = [{"text": w.word.strip(), "startMs": round(w.start * 1000), "endMs": round(w.end * 1000)} for s in segs for w in s.words]
    json.dump(W, open(f[:-4] + ".words.json", "w"))
    print("==", f); line = []
    for w in W:
        line.append(f'{w["startMs"]/1000:.2f}:{w["text"]}')
        if w["text"][-1:] in '.?!': print(' '.join(line)); line = []
    print(' '.join(line))
