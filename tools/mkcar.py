#!/usr/bin/env python3
"""Build the cartridge: the 8 Mbit MaxFlash, 128 banks of 8K at
$A000-$BFFF, as the raw 1 MB image its flasher writes (--raw8m; Maxflash
Cartridge Studio: Cartridge, Program) and a .car of type 75 for the
simulator. The tests run from ROM (src/cart/romsum.asm has the layout):

  the code banks    one program each, assembled at $A000 (build.py):
                    0 the RAM test, 1 and 2 the system tests and the menu
                    (test 2 in a bank of its own: --kbbank, below)
  the next banks    the long memory test's boot image (the same kind
                    mkcas.py wraps as a tape), DATAPG pages to a bank; the
                    menu's loader copies it to RAM (src/cart/ldmem.asm)
  then              data banks (--data): one file each, from $A000, read
                    while that bank is switched in (src/cart/hello.asm)
  then              the dead test's banks (--deadbank, from --dead-at:
                    src/deadtest/main.asm), each a whole program at $A000
  then              the chips' bank (--chipbank at --chip-at, after the
                    dead test's: src/cart/chipbank.asm), a code bank
  then              test 2's bank (--kbbank at --kb-at, after the chips':
                    D3's FX9), a system bank as 1 and 2 are
  then              the dead test's banks after it (--deadafter, from
                    --deadafter-at: the speaker's bank, SPKBK, the
                    flow-first plan's Task 1, then the bad-PIA round's
                    NOPIABK and SPKNPBK, its Task 8), dead banks as the
                    others
  every bank        the same 32-byte tail at $BFE0 (all 128: the cartridge
                    powers up in bank 0, or bank 127 on older ones): the
                    power-on jump to bank 0, the bank's sum, the bank
                    switch (XBANK), a code bank's CRC32 ($A000-$BEFF, for
                    the ROM test's self-check) and the cartridge header
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mkcas import patch_boot   # noqa: E402

BANK = 0x2000
TAILAT = 0x1FE0                # $BFE0
CODEMAX = 0x1F00               # a code bank's code: $A000-$BEFF, which its
CRCAT = 0x1FF6                 # CRC32 at $BFF6 covers (t_rom.asm's selfchk)
DATAPG = 0x1F                  # image pages in a data bank ($A000-$BEFF)
CARTYPE8M = 75                 # AtariMax 1 MB (the 8 Mbit MaxFlash), new
NBANKS8M = 128
TAIL = bytes([0xA2, 0x00,              # $BFE0  ldx #0
              0x9D, 0x00, 0xD5,        #        sta $D500,x   (bank 0)
              0x4C, 0x00, 0xA0,        #        jmp $A000     its cold start
              0x60,                    # $BFE8  rts           (the OS's init)
              0xFF, 0xFF, 0xFF, 0xFF, 0xFF,
              0x00, 0x00,              # $BFEE  the bank's sum
              0x9D, 0x00, 0xD5,        # $BFF0  sta $D500,x   XBANK
              0x4C, 0x03, 0xA0,        #        jmp $A003     the warm entry
              0xFF, 0xFF, 0xFF, 0xFF,  # $BFF6  a code bank: the CRC32 of $A000-$BEFF
              0xE0, 0xBF,              # $BFFA  run address
              0x00,                    # $BFFC  a cartridge is in
              0x04,                    # $BFFD  start it, no disk boot
              0xE8, 0xBF])             # $BFFE  init address
assert len(TAIL) == BANK - TAILAT


def tail(deadbk, dead):
    """The tail with the dead test (the plan's table): $BFE8 selects the
    dead test's first bank and jumps to its cold start, which the OS's diag
    jump reaches from every bank but the dead ones; those carry an ordinary
    header whose init is the rts at $A006. The hand-over runs no OS start:
    it jumps to its dead bank's $BFE0, which switches to bank 0 and runs
    its $A000, as the OS's run address would (deadtest/main.asm's
    handover)."""
    t = bytearray(TAIL)
    t[0x08:0x0E] = bytes([0x8D, deadbk, 0xD5, 0x4C, 0x00, 0xA0])   # sta $D500+n, jmp $A000
    t[0x1D:0x20] = bytes([0x04, 0x06, 0xA0]) if dead else bytes([0x80, 0xE8, 0xBF])
    return bytes(t)


def std8k(car, rom, path):
    """The standalone dead test: one 8K bank, a diag header at $BFFA, no
    bank switching: a .car of type 1 (standard 8K) and the raw 8K."""
    code = Path(path).read_bytes()
    if len(code) > CODEMAX:
        sys.exit(f'{path}: {len(code)} bytes, the standalone holds {CODEMAX}')
    b = bytearray(code + b'\xff' * (BANK - len(code)))
    b[0x1FFA:0x2000] = bytes([0x00, 0xA0, 0x00, 0x80, 0x00, 0xA0])
    Path(rom).write_bytes(b)
    head = b'CART' + struct.pack('>II', 1, sum(b) & 0xFFFFFFFF) + bytes(4)
    Path(car).write_bytes(head + b)
    print(f'{car}: the standalone dead test, {len(code)} bytes of {CODEMAX}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('car')
    ap.add_argument('--bank', action='append', metavar='BIN',
                    help='a code bank, assembled at $A000 (in bank order)')
    ap.add_argument('--mem', nargs=2, metavar=('BIN', 'LAB'))
    ap.add_argument('--data', action='append', default=[], metavar='BIN',
                    help='a data bank, after the memory test')
    ap.add_argument('--data-at', type=int, help='the bank the first --data must land in')
    ap.add_argument('--raw8m', metavar='BIN', help="the raw 1 MB image (the .car's 128 banks "
                    'without its header)')
    ap.add_argument('--deadbank', action='append', default=[], metavar='BIN',
                    help="a dead test bank, assembled at $A000 (in bank order)")
    ap.add_argument('--dead-at', type=int, help='the bank the first --deadbank must land in')
    ap.add_argument('--chipbank', metavar='BIN', help="the chips' bank, a code bank assembled "
                    'at $A000 (src/cart/chipbank.asm)')
    ap.add_argument('--chip-at', type=int, help="the bank --chipbank goes in (after the dead "
                    "test's banks; the banks between are empty)")
    ap.add_argument('--kbbank', metavar='BIN', help="test 2's bank, a system bank assembled at "
                    '$A000 (src/system/main.asm with WANT_KB)')
    ap.add_argument('--kb-at', type=int, help="the bank --kbbank goes in (after the chips' bank; "
                    'the banks between are empty)')
    ap.add_argument('--deadafter', action='append', default=[], metavar='BIN',
                    help="a dead test bank after test 2's (in bank order: the speaker's, "
                    'SPKBK, then NOPIABK and SPKNPBK), a dead bank as --deadbank\'s')
    ap.add_argument('--deadafter-at', type=int, help='the bank the first --deadafter goes in '
                    "(after test 2's; the banks between are empty)")
    ap.add_argument('--std8k', metavar='ROM', help='the standalone dead test: the .car (type '
                    '1) and this raw 8K, from the one --deadbank')
    a = ap.parse_args()
    if a.std8k:
        std8k(a.car, a.std8k, a.deadbank[0])
        return
    if not a.bank or not a.mem or not a.raw8m:
        sys.exit('--bank, --mem and --raw8m are needed')
    nbanks = NBANKS8M

    banks = []
    for path in a.bank:
        code = Path(path).read_bytes()
        if len(code) > CODEMAX:
            sys.exit(f'{path}: {len(code)} bytes, a code bank holds {CODEMAX}')
        banks.append(bytearray(code + b'\xff' * (TAILAT - len(code))))
    ncode = len(banks)
    img, nrec, load, s = patch_boot(*a.mem)
    if load != 0x0800:
        sys.exit('the memory test must run at $0800')
    img += bytes(-len(img) % 256)
    membk = len(banks)
    for i in range(0, len(img), DATAPG * 256):
        part = img[i:i + DATAPG * 256]
        banks.append(bytearray(part + b'\xff' * (TAILAT - len(part))))
    if a.data and a.data_at is not None and a.data_at != len(banks):
        sys.exit(f'the first data bank is {len(banks)}, the code was built for {a.data_at}')
    for path in a.data:
        d = Path(path).read_bytes()
        if len(d) > TAILAT:
            sys.exit(f'{path}: {len(d)} bytes, a bank holds {TAILAT}')
        banks.append(bytearray(d + b'\xff' * (TAILAT - len(d))))
    deadbk = len(banks)
    if a.deadbank and a.dead_at is not None and a.dead_at != deadbk:
        sys.exit(f'the first dead bank is {deadbk}, the code was built for {a.dead_at}')
    for path in a.deadbank:
        code = Path(path).read_bytes()
        if len(code) > CODEMAX:
            sys.exit(f'{path}: {len(code)} bytes, a dead bank holds {CODEMAX}')
        banks.append(bytearray(code + b'\xff' * (TAILAT - len(code))))
    dead = range(deadbk, deadbk + len(a.deadbank))
    chipbk = None
    if a.chipbank:
        if a.chip_at is None or a.chip_at < len(banks):
            sys.exit(f"--chip-at {a.chip_at}: the chips' bank goes after bank {len(banks) - 1}")
        code = Path(a.chipbank).read_bytes()
        if len(code) > CODEMAX:
            sys.exit(f'{a.chipbank}: {len(code)} bytes, a code bank holds {CODEMAX}')
        while len(banks) < a.chip_at:
            banks.append(bytearray(b'\xff' * TAILAT))
        chipbk = len(banks)
        banks.append(bytearray(code + b'\xff' * (TAILAT - len(code))))
    kbbk = None
    if a.kbbank:
        if a.kb_at is None or a.kb_at < len(banks):
            sys.exit(f"--kb-at {a.kb_at}: test 2's bank goes after bank {len(banks) - 1}")
        code = Path(a.kbbank).read_bytes()
        if len(code) > CODEMAX:
            sys.exit(f'{a.kbbank}: {len(code)} bytes, a code bank holds {CODEMAX}')
        while len(banks) < a.kb_at:
            banks.append(bytearray(b'\xff' * TAILAT))
        kbbk = len(banks)
        banks.append(bytearray(code + b'\xff' * (TAILAT - len(code))))
    if a.deadafter:
        if a.deadafter_at is None or a.deadafter_at < len(banks):
            sys.exit(f"--deadafter-at {a.deadafter_at}: the dead banks after test 2's go after "
                     f'bank {len(banks) - 1}')
        while len(banks) < a.deadafter_at:
            banks.append(bytearray(b'\xff' * TAILAT))
        dead = [*dead, *range(len(banks), len(banks) + len(a.deadafter))]
        for path in a.deadafter:
            code = Path(path).read_bytes()
            if len(code) > CODEMAX:
                sys.exit(f'{path}: {len(code)} bytes, a dead bank holds {CODEMAX}')
            banks.append(bytearray(code + b'\xff' * (TAILAT - len(code))))
    if len(banks) > nbanks:
        sys.exit(f'the programs take {len(banks)} banks, the cartridge has {nbanks}')
    while len(banks) < nbanks:
        banks.append(bytearray(b'\xff' * TAILAT))
    for i, b in enumerate(banks):
        b += tail(deadbk, i in dead) if a.deadbank else TAIL
        if i < ncode or i in dead or i in (chipbk, kbbk):
            b[CRCAT:CRCAT + 4] = struct.pack('<I', zlib.crc32(bytes(b[:CODEMAX])))
        sm = sum(b) & 0xFFFF           # (the sum's own two bytes are 0 here)
        b[0x1FEE:0x1FF0] = struct.pack('<H', sm)

    rom = b''.join(bytes(b) for b in banks)
    head = b'CART' + struct.pack('>II', CARTYPE8M, sum(rom) & 0xFFFFFFFF) + bytes(4)
    open(a.car, 'wb').write(head + rom)
    open(a.raw8m, 'wb').write(rom)
    print(f'{a.raw8m}: 8 Mbit MaxFlash (1 MB raw), code banks 0-{membk - 1} ('
          + ', '.join(f'{len(Path(p).read_bytes())} bytes' for p in a.bank)
          + f' of {CODEMAX}), memtest {len(img) // 256} pages from bank {membk}'
          + ''.join(f', {Path(p).name} in bank {membk + -(-len(img) // 256 // DATAPG) + i}'
                    for i, p in enumerate(a.data))
          + (f", the chips' bank {chipbk} ({len(Path(a.chipbank).read_bytes())} bytes of "
             f'{CODEMAX})' if chipbk is not None else '')
          + (f", test 2's bank {kbbk} ({len(Path(a.kbbank).read_bytes())} bytes of "
             f'{CODEMAX})' if kbbk is not None else '')
          + ''.join(f', {Path(p).name} in bank {a.deadafter_at + i} '
                    f'({len(Path(p).read_bytes())} bytes of {CODEMAX})'
                    for i, p in enumerate(a.deadafter)))


if __name__ == '__main__':
    main()
