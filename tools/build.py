"""build.py: rom/ dump -> build/yatsu-hakamura_en.nds. No edits yet, so the output is byte-identical to the dump."""
from pathlib import Path

import ndspy.rom

import check_rom
import ndsrom

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Yatsu Hakamura.nds"
OUT = ROOT / "build" / "yatsu-hakamura_en.nds"


def build():
    check_rom.check()
    orig = ROM.read_bytes()
    return ndsrom.save(ndspy.rom.NintendoDSRom(orig), orig)


if __name__ == "__main__":
    data = build()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_bytes(data)
    print(f"wrote {OUT.relative_to(ROOT)} ({len(data)} bytes)")
