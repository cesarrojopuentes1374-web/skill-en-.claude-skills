"""Tiempos palabra a palabra de una locución. Uso: python3 tiempos.py voz.wav tiempos.json  (requiere: pip install faster-whisper)"""
import sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel
# ffmpeg lee el audio: el lector de faster-whisper falla con versiones nuevas de PyAV
audio = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32)
seg, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(audio, language="es", word_timestamps=True)
P = [dict(palabra=w.word.strip(), inicio=round(w.start, 2), fin=round(w.end, 2)) for s in seg for w in s.words]
json.dump(P, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
print(len(P), "palabras:", " ".join(p["palabra"] for p in P))
