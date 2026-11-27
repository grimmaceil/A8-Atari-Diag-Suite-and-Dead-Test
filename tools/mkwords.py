#!/usr/bin/env python3
"""The dead test's spoken words (8 Mbit cartridge): each word made once with
the espeak-ng speech synthesizer (its output is free to use), cleaned up as
the "hello" recording is (tools/mkhello.py: high-pass, the word only,
presence, compression), low-passed at 0.45 x the rate and resampled to one
sample a scan line (15.7 kHz), rounded to 4 bits (a POKEY voice's volume,
0-15), two samples a byte (high nibble first), and committed:

  python tools/mkwords.py            all the words, with espeak-ng
  python tools/mkwords.py bank       just these (the preview: just these)

  src/deadtest/words/<name>.bin      the packed samples (whole pages, 512
                                     samples each: the player plays them
                                     all; the padding is level 0)
  build/words-preview.wav            every word as the Atari plays it (the
                                     rate, the 16 levels, the ramps), 0.3 s
                                     between them

A word's WAV may be put at src/deadtest/words/<name>.wav to use instead of
the synthesizer (Mike's own recording, say): it is cleaned up the same way.
The word list and the synthesizer's settings are src/deadtest/words/words.txt.

Every word starts and ends at level 0, the level of a voice that is off,
with a 5 ms ramp to and from the middle (8: silence) in its own samples, as
the "hello" does (mkhello.py), so it starts and stops without a click: the
player (src/deadtest/speak.asm) never steps the level by itself.
tools/build.py packs the words into the word banks (word_layout).
Needs numpy (mkhello.py's own needs; the build needs neither).
"""
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mkhello import clean, lowpass, resample   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WORDS = ROOT / 'src' / 'deadtest' / 'words'
ESPEAK = Path(r'C:\Program Files\eSpeak NG\espeak-ng.exe')
RATE = 15700.0                  # a sample every scan line (NTSC)
MID = 8                         # the middle level: silence
PAGE = 512                      # samples in a page (256 bytes)
PREV = 3                        # the preview: each sample this many times (47.1 kHz)


def wordlist():
    """words.txt: '# settings: ...' then 'name: text' lines."""
    out, opts = [], []
    for line in (WORDS / 'words.txt').read_text(encoding='utf-8').splitlines():
        if line.startswith('# espeak-ng:'):
            opts = line.split(':', 1)[1].split()
        elif line.strip() and not line.startswith('#'):
            name, text = (s.strip() for s in line.split(':', 1))
            out.append((name, text))
    return out, opts


def synth(text, opts):
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / 'w.wav'
        subprocess.run([str(ESPEAK), *opts, '-w', str(f), text], check=True)
        return readwav(f)


def readwav(f):
    with wave.open(str(f)) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        d = np.frombuffer(w.readframes(n), dtype={1: np.uint8, 2: np.int16}[sw]).astype(float)
    if sw == 1:
        d -= 128
    if ch > 1:
        d = d.reshape(-1, ch).mean(axis=1)
    return d / np.abs(d).max(), sr


def make(d, sr):
    """4-bit levels at RATE: from 0 up to the middle, the word, and back
    down to 0; whole pages."""
    y = clean(d, sr)
    y = resample(lowpass(y, 0.45 * RATE, sr), sr, RATE)
    y = y / np.abs(y).max()
    y = np.tanh(1.3 * y) / np.tanh(1.3)
    q = np.clip(np.round((y + 1) * 7.5), 0, 15).astype(int)
    n = int(RATE * 0.005)
    q = np.concatenate([np.round(np.linspace(0, MID, n)).astype(int),
                        np.round(np.linspace(MID, q[0], 4)).astype(int)[1:-1], q,
                        np.round(np.linspace(q[-1], MID, 4)).astype(int)[1:-1],
                        np.round(np.linspace(MID, 0, n)).astype(int)])
    q = np.concatenate([q, np.zeros(-len(q) % PAGE, int)])    # whole pages, at 0
    packed = bytes((a << 4) | b for a, b in zip(q[0::2].tolist(), q[1::2].tolist()))
    return packed, q


def main():
    words, opts = wordlist()
    pick = set(sys.argv[1:])
    preview = []
    for name, text in words:
        if pick and name not in pick:
            continue
        own = WORDS / f'{name}.wav'
        d, sr = readwav(own) if own.exists() else synth(text, opts)
        packed, q = make(d, sr)
        (WORDS / f'{name}.bin').write_bytes(packed)
        preview.append(q)
        print(f'{name:10s} {len(q) / RATE:.2f} s  {len(packed) // 256} pages')
    if preview:
        # level 0 is the wave's 0: a voice that is off, so the gaps are silent
        gap = np.zeros(int(RATE * 0.3), int)
        pv = np.repeat(np.concatenate([x for p in preview for x in (p, gap)]), PREV) / 15.0
        (ROOT / 'build').mkdir(exist_ok=True)
        with wave.open(str(ROOT / 'build' / 'words-preview.wav'), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(int(RATE * PREV))
            w.writeframes((pv * 24000).astype('<i2').tobytes())
        print(f"build/words-preview.wav: {len(pv) / RATE / PREV:.1f} s")


if __name__ == '__main__':
    main()
