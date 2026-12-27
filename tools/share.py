"""Where the ROM share is: a folder with _sysroms/ (the ROM dumps), the
palettes ntsc.act and pal.act, and _diag/ (where a deploy goes). ATARI_SHARE
names it, or else tools/share.local, one line, not in git (list it in
.git/info/exclude). With neither SHARE is a folder that isn't there, named so
that whatever needs the share says what to set."""
import os
from pathlib import Path

_F = Path(__file__).with_name('share.local')
SHARE = (os.environ.get('ATARI_SHARE') or (_F.read_text(encoding='utf-8').strip() if _F.is_file() else '')
         or 'NO ROM SHARE (set ATARI_SHARE, or write its path in tools/share.local)')
