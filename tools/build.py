"""build.py: rom/ dump -> build/yatsu-hakamura_en.nds. No edits yet, so the output is byte-identical to the dump."""
from pathlib import Path

import ndspy.rom

import check_rom
import ndsrom
import pack

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Yatsu Hakamura.nds"
OUT = ROOT / "build" / "yatsu-hakamura_en.nds"


def build(edits=None):
    """ROM bytes with `edits` {path in GameData.narc: bytes} applied (paths as in pack.repack)."""
    check_rom.check()
    orig = ROM.read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    gamedata = rom.filenames.idOf("GameData.narc")
    left = dict(edits or {})
    rom.files[gamedata] = pack.repack(bytes(rom.files[gamedata]), left)
    if left:
        raise ValueError(f"not in GameData.narc: {sorted(left)}")
    return ndsrom.save(rom, orig)


if __name__ == "__main__":
    data = build()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(data)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(data)} bytes)")
