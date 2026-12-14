#!/usr/bin/env python3
"""The dead test's spoken words (8 Mbit cartridge): each word's recording,
src/deadtest/words/<name>.wav (Kokoro-82M's voice af_heart: tools/mkvoice.py;
or one's own), cleaned up as the "hello" recording is (tools/mkhello.py:
high-pass, the word only, presence, compression), low-passed at 0.45 x the
rate and resampled to one sample a scan line (15.7 kHz), rounded to 4 bits
(a POKEY voice's volume, 0-15), stored with holds (encode(), below), and
committed:

  python tools/mkwords.py            all the words (words.txt's)
  python tools/mkwords.py bank       just these (the preview: just these)

  src/deadtest/words/<name>.bin      the word's bytes: two samples a byte
                                     (high nibble first), or a hold ($F0
                                     and a count: the level stays that many
                                     scan lines). The samples are whole
                                     pages of 512 (the padding is level 0,
                                     kept, as holds: a word lasts as long
                                     as it did stored plain)
  build/words-preview.wav            every word as the Atari plays it (the
                                     rate, the 16 levels, the ramps: decoded
                                     from the files), 0.3 s between them

The holds (run lengths: Task W of the specific-diagnoses plan). Speech is
mostly waiting: between a vowel's pulses and in a stop's closure the level
sits still for 50 to 2,000 samples. A byte value no pair of samples makes,
$F0 (a step from level 15 to 0: the largest step in any word is 14), says
"the next byte is a count, 1-255: hold the level that many scan lines". The
samples that come out are the same, one for one, on the same scan lines.
encode()'s rules, which the player (src/deadtest/speak.asm), the build
(build.py's word_holds stops on a file that breaks one) and deadtest.py
--words rest on:
  - a hold is 6 samples or more;
  - a hold is never a page's last byte (its count would be the next page's
    first byte, which the page's loop can't reach). The pages are counted
    from the word's END: a word's first page is the short one (its loop
    starts X part-way), the others are whole, so a word can go on in the
    next bank at any page;
  - after a hold comes a plain byte (two samples), never another hold: the
    player looks at the keys after a plain byte only, so a key is seen 257
    scan lines (16 ms) after it went down at most.

The pin (the flow-first plan's Task 12: the words on the console speaker
too, F7). The player writes each sample's top bit (bit 3: level 8 or more)
to the speaker, CONSOL bit 3, after its AUDC1 write: a one-bit copy of the
word. The levels are rounded straight to 16, so silence sits on the line
between 7 and 8, and a word's faint stretches (between a vowel's pulses,
in a closure, its lead-in) flicker 7, 8, 7: on the speaker that is a
chatter in every silence (8,191 of the 36 words' 60,812 changes came
where the word is below 1/25 of full scale, measured). So, before the
holds, every stretch of PIN_RUN samples (1 ms) or more that stays within
levels 7-8 is pinned to 7 (the speaker's rest, its bit 3 clear; 7 changes
left there), and the ramps go to and from 7. POKEY plays those stretches
steady too: 11.4% of the samples change by one level (the stretches' 8s
made 7, and the ramps' tops), none where the word is louder; the bytes
12% fewer (the holds take the steady stretches). The gate of the specific-diagnoses
plan's Task W (the same stretches made 8, off since Mike took the plain
words) went with it: the pin does what it did, at 7.

The word list is src/deadtest/words/words.txt.

Every word starts and ends at level 0, the level of a voice that is off,
with a 5 ms ramp to and from 7 in its own samples, as the "hello" does
(mkhello.py), so it starts and stops without a click, on POKEY and on the
speaker (the ramps stay under 8: its bit never set): the player
(src/deadtest/speak.asm) never steps the level by itself.
tools/build.py packs the words into the word banks (word_layout).
Needs numpy (mkhello.py's own needs; the build needs neither).
"""
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mkhello import clean, lowpass, resample   # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
WORDS = ROOT / 'src' / 'deadtest' / 'words'
RATE = 15700.0                  # a sample every scan line (NTSC)
PIN = 7                         # the speaker's rest (bit 3 clear): the ramps' top, the pin's level
PAGE = 512                      # a word's samples: whole pages of this many
HOLD = 0xF0                     # a hold: this byte, then its count (speak.asm's WHOLD)
HOLD_MIN = 6                    # the shortest run stored as a hold
PIN_LO, PIN_HI, PIN_RUN = 7, 8, 16      # the pin: a stretch this long within these levels
PREV = 3                        # the preview: each sample this many times (47.1 kHz)


def wordlist():
    """words.txt's 'name: text' lines: the names."""
    return [line.split(':', 1)[0].strip()
            for line in (WORDS / 'words.txt').read_text(encoding='utf-8').splitlines()
            if line.strip() and not line.startswith('#')]


def readwav(f):
    with wave.open(str(f)) as w:
        sr, n, ch, sw = w.getframerate(), w.getnframes(), w.getnchannels(), w.getsampwidth()
        d = np.frombuffer(w.readframes(n), dtype={1: np.uint8, 2: np.int16}[sw]).astype(float)
    if sw == 1:
        d -= 128
    if ch > 1:
        d = d.reshape(-1, ch).mean(axis=1)
    return d / np.abs(d).max(), sr


def pin(q):
    """The pin: every stretch of PIN_RUN samples or more within levels
    PIN_LO-PIN_HI set to PIN (a stretch that runs into a ramp too: the
    ramps' own samples there are PIN already)."""
    q = [int(x) for x in q]
    i = 0
    while i < len(q):
        j = i
        while j < len(q) and PIN_LO <= q[j] <= PIN_HI:
            j += 1
        if j - i >= PIN_RUN:
            q[i:j] = [PIN] * (j - i)
        i = max(j, i + 1)
    return q


def encode(q):
    """The samples q (levels 0-15, an even count) as the word's bytes: pairs
    and holds by the rules above, the fewest bytes they allow. Worked out
    from the end, since the pages are counted from there: best[i] is the
    fewest bytes for q[i:], plain[i] the fewest if it starts with a plain
    byte (what must follow a hold)."""
    n, inf = len(q), float('inf')
    run = [0] * (n + 1)                 # q[i:i + run[i]] all at the level before q[i]
    for i in range(n - 1, -1, -1):
        if q[i] == (q[i - 1] if i else 0):
            run[i] = run[i + 1] + 1
    best, plain, pick = [inf] * (n + 2), [inf] * (n + 2), [0] * (n + 1)
    best[n] = plain[n] = 0
    for i in range(n - 1, -1, -1):
        if i + 2 <= n and (q[i] << 4 | q[i + 1]) != HOLD:
            best[i] = plain[i] = 1 + best[i + 2]
        m = min(run[i], 255)
        for k in (m, m - 1):            # (either: a hold of an odd count shifts the pairs)
            # the hold's own byte is byte plain[i + k] + 1 from the word's end:
            # a page's last when that is a multiple of 256
            if k >= HOLD_MIN and (plain[i + k] + 1) % 256 and 2 + plain[i + k] < best[i]:
                best[i], pick[i] = 2 + plain[i + k], k
    if best[0] == inf:
        sys.exit('encode: no way to store these samples (a pair that makes $F0?)')
    out, i, held = [], 0, False
    while i < n:
        k = 0 if held else pick[i]
        if k:
            out += [HOLD, k]
        else:
            out.append(q[i] << 4 | q[i + 1])
        held, i = bool(k), i + (k or 2)
    return bytes(out)


def decode(data):
    """A word's bytes back to its samples."""
    q, i = [], 0
    while i < len(data):
        if data[i] == HOLD:
            q += [q[-1] if q else 0] * data[i + 1]
            i += 2
        else:
            q += [data[i] >> 4, data[i] & 15]
            i += 1
    return q


def make(d, sr):
    """4-bit levels at RATE: from 0 up to PIN, the word, and back down to 0;
    pinned (pin()); whole pages. Returns the word's bytes (encode) and its
    samples."""
    y = clean(d, sr)
    y = resample(lowpass(y, 0.45 * RATE, sr), sr, RATE)
    y = y / np.abs(y).max()
    y = np.tanh(1.3 * y) / np.tanh(1.3)
    q = np.clip(np.round((y + 1) * 7.5), 0, 15).astype(int)
    n = int(RATE * 0.005)
    q = np.concatenate([np.round(np.linspace(0, PIN, n)).astype(int),
                        np.round(np.linspace(PIN, q[0], 4)).astype(int)[1:-1], q,
                        np.round(np.linspace(q[-1], PIN, 4)).astype(int)[1:-1],
                        np.round(np.linspace(PIN, 0, n)).astype(int)])
    q = np.array(pin(q))
    q = np.concatenate([q, np.zeros(-len(q) % PAGE, int)])    # whole pages, at 0
    packed = encode(q.tolist())
    if decode(packed) != q.tolist():
        sys.exit('make: the bytes do not decode to the samples')
    return packed, q


def main():
    pick = set(sys.argv[1:])
    preview, total = [], 0
    for name in wordlist():
        if pick and name not in pick:
            continue
        packed, q = make(*readwav(WORDS / f'{name}.wav'))
        (WORDS / f'{name}.bin').write_bytes(packed)
        preview.append(np.array(decode(packed)))
        total += len(packed)
        print(f'{name:12s} {len(q) / RATE:.2f} s  {len(q) // 2:6d} bytes plain, '
              f'{len(packed):6d} with holds')
    print(f'{len(preview)} words, {total} bytes, pinned')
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
