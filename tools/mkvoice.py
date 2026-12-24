#!/usr/bin/env python3
"""The dead test's spoken words' recordings, src/deadtest/words/<name>.wav
(committed), made with Kokoro-82M (hexgrad/Kokoro-82M: Apache-2.0 weights;
the kokoro library and its G2P, misaki, Apache-2.0; misaki tags the text
with spaCy's en_core_web_sm, MIT), voice af_heart (Mike's pick, 2026-12-13,
for clarity), at the voice's own tempo (speed 1.0: "the tool makes the
tempo, not us"). tools/mkwords.py makes the cartridge's 4-bit words from
these files; the build needs neither tool.

  python tools/mkvoice.py [OUTDIR]     every word, to OUTDIR (default the
                                       words' folder), its phonemes printed

Run it with a Python that has kokoro 0.9.4 (pip install kokoro==0.9.4: it
brings torch and misaki 0.9.4; en_core_web_sm 3.8.0 is fetched on first use),
a venv kept outside the repo; the weights and the voice come from Hugging
Face into HF_HOME on first use. Kokoro's decoder draws random noise: the
seed is set to 0 before every utterance, so the same text gives the same
file, byte for byte (kokoro 0.9.4, torch 2.15 on a CPU: those it was made
with). Every word is in misaki's dictionary: its espeak-ng fallback is
never used.

The words: words.txt's names and texts, then D3's (below: not spoken yet,
so not in words.txt, which build.py packs whole). Each is the utterance
trimmed lightly (from 30 ms before its first 5 ms frame above -48 dB, re
its loudest, to 60 ms after its last: the attack and the release kept; a 3
ms fade where a cut lands), but:
  zero_page  "zero page" as words is "zero pay" and a faint j (Kokoro's
             j after "page" is about 30 dB under its vowel, cut by the
             4 bits): its phonemes given, the d and the zh two sounds
             (Mike, 2026-12-14: "pay + d + zh works!")
  not_atari  "not" and "atari" each said alone and joined, JOIN_GAP between
             (in the phrase the t of "not" turns into a flap: "nadda-tari";
             Kokoro's own pauses between words run 25-75 ms), the louder
             brought down to the quieter's loudest 10 ms, the first keeping
             its lead-in and the last its tail; "atari" pinned (every voice
             said its a as in cat)
  cant_test  "can't" and "test" the same way: in the phrase the t of "can't"
             runs into the next and is gone in the 4 bits, 30 ms of silence
             in its place: near enough to "can test", the opposite
  d6         "six" with a voiced murmur before its first s and after its
             last, louder than the s ("ih-s-ix-uh"): cut to run from its
             first s (S_ATTACK before) to its last, silence for the pads; an
             s is a 2 ms step's 5 ms window above S_LEVEL_DB (re the
             loudest) with S_SHARE_DB of its energy above 3 kHz, 3 or more
             in a row
"""
import sys
import wave
from pathlib import Path

import numpy as np
import torch
from kokoro import KPipeline

WORDS = Path(__file__).resolve().parent.parent / 'src' / 'deadtest' / 'words'
VOICE, SR = 'af_heart', 24000   # Kokoro's rate
TRIM_DB, PAD_ON, PAD_OFF, FADE = -48.0, 0.030, 0.060, 0.003
JOIN_GAP = 0.040
S_SHARE_DB, S_LEVEL_DB, S_ATTACK = -7.0, -30.0, 0.004
SAY = {                         # what Kokoro gets, where it isn't words.txt's text
    'zero_page': '[zero](/zˈɪɹO/) [page](/pˈAdʒ/)',
    'not_atari': ['not', '[atari](/ətˈɑɹi/)'],      # (a list: said alone, joined)
    'cant_test': ["can't", 'test'],
}
D3 = [('vcount', 'V count'), ('stuck', 'stuck'), ('early', 'early'), ('clock', 'clock'),
      ('missing', 'missing'), ('collisions', 'collisions'),
      ('register_select', 'register select'), ('r', 'R')]


def speak(pipe, text):
    """One utterance (the seed set first): its samples and its phonemes."""
    torch.manual_seed(0)
    rs = list(pipe(text, voice=VOICE, speed=1.0))
    return (np.concatenate([r.audio.numpy().astype(np.float64) for r in rs if r.audio is not None]),
            ' | '.join(r.phonemes for r in rs))


def fade(x, head, tail):
    k = int(SR * FADE)
    r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))
    x = x.copy()
    if head:
        x[:k] *= r
    if tail:
        x[-k:] *= r[::-1]
    return x


def trim(y, lead=True, tail=True):
    """y from PAD_ON before its first 5 ms frame above TRIM_DB to PAD_OFF
    after its last (lead, tail False: cut at the sound's edge), faded where
    a cut lands."""
    f = int(SR * 0.005)
    n = len(y) // f
    rms = np.sqrt(np.mean(y[:n * f].reshape(n, f) ** 2, axis=1))
    on = np.where(rms > rms.max() * 10 ** (TRIM_DB / 20))[0]
    a = max(on[0] * f - (int(SR * PAD_ON) if lead else 0), 0)
    b = min((on[-1] + 1) * f + (int(SR * PAD_OFF) if tail else 0), len(y))
    return fade(y[a:b], a > 0 or not lead, b < len(y) or not tail)


def loudest10(y):
    F = SR // 100
    return np.sqrt(max(np.mean(y[i:i + F] ** 2) for i in range(0, len(y) - F, F // 2)))


def join(ys):
    ref = min(loudest10(y) for y in ys)
    out = [trim(y * ref / loudest10(y), i == 0, i == len(ys) - 1) for i, y in enumerate(ys)]
    gap = np.zeros(int(SR * JOIN_GAP))
    return np.concatenate([x for c in out for x in (c, gap)][:-1])


def cut_to_s(y):
    H, W = SR // 500, SR // 200
    f = np.fft.rfftfreq(W, 1 / SR)
    lv, sh = [], []
    for i in range(0, len(y) - W, H):
        x = y[i:i + W]
        X = np.abs(np.fft.rfft(x * np.hanning(W))) ** 2
        lv.append(np.sum(x ** 2))
        sh.append(X[f > 3000].sum() / (X.sum() + 1e-30))
    lv = 10 * np.log10(np.array(lv) / max(lv) + 1e-20)
    sh = 10 * np.log10(np.array(sh) + 1e-20)
    s = np.concatenate([[0], (sh >= S_SHARE_DB) & (lv > S_LEVEL_DB), [0]]).astype(int)
    on, off = np.where(np.diff(s) == 1)[0], np.where(np.diff(s) == -1)[0]
    runs = [(a, b) for a, b in zip(on, off) if b - a >= 3]
    a = max(runs[0][0] * H - int(SR * S_ATTACK), 0)
    b = (runs[-1][1] - 1) * H + W
    return np.concatenate([np.zeros(int(SR * PAD_ON)), fade(y[a:b], True, True),
                           np.zeros(int(SR * PAD_OFF))])


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else WORDS
    words = [tuple(s.strip() for s in ln.split(':', 1))
             for ln in (WORDS / 'words.txt').read_text(encoding='utf-8').splitlines()
             if ln.strip() and not ln.startswith('#')] + D3
    pipe = KPipeline(lang_code='a', repo_id='hexgrad/Kokoro-82M')
    out.mkdir(parents=True, exist_ok=True)
    for name, text in words:
        say = SAY.get(name, text)
        got = [speak(pipe, t) for t in (say if isinstance(say, list) else [say])]
        y = (join([g[0] for g in got]) if len(got) > 1 else
             cut_to_s(got[0][0]) if name == 'd6' else trim(got[0][0]))
        y = y / max(np.abs(y).max(), 1.0)           # (only if it would clip)
        with wave.open(str(out / f'{name}.wav'), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(np.round(np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
        print(f'{name:16} {len(y) / SR:5.3f} s  {say!r} -> {" + ".join(g[1] for g in got)}')


if __name__ == '__main__':
    main()
