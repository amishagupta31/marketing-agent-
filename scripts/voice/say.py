#!/usr/bin/env python3
"""GoMax standard voice: human-like female Hindi voice (Kokoro 'hf_beta', Apache 2.0).
Usage: python3 scripts/voice/say.py out_prefix "line 1" "line 2" ...   (Devanagari)
Prints the phonemes of every line so wrong sounds can be caught BEFORE rendering.
Setup once: pip install --break-system-packages kokoro-onnx ;
model files from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0):
kokoro-v1.0.onnx and voices-v1.0.bin -> set KOKORO_DIR (default /home/claude/itts)."""
import os, sys, soundfile as sf
from kokoro_onnx import Kokoro
D = os.environ.get("KOKORO_DIR", "/home/claude/itts")
# Spellings that make the voice say English/site words correctly (add to this list).
FIX = {"बालकनी": "बाल्कनी", "एडहेसिव": "ऐडहीसिव", "फ्लेक्सिबल": "फ़्लेक्सिबल", "फ्लेक्स": "फ़्लेक्स"}
k = Kokoro(f"{D}/kokoro-v1.0.onnx", f"{D}/voices-v1.0.bin")
pre, lines = sys.argv[1], sys.argv[2:]
speed = float(os.environ.get("SPEED", "1.0"))
for i, t in enumerate(lines):
    for a, b in FIX.items(): t = t.replace(a, b)
    print(i, k.tokenizer.phonemize(t, "hi"))
    a, sr = k.create(t, voice="hf_beta", speed=speed, lang="hi")
    sf.write(f"{pre}{i}.wav", a, sr); print("   ", round(len(a) / sr, 2), "s")
