"""view.py ID.. [--rom BUILT] [--out DIR] [--frames N] : show any string in the game's own dialogue box.

ID = FILE:KEY, FILE a GameData.narc path ending .mtb (KEY = message record number) or .fmg (KEY = string id),
or text:ANY SCRIPT STRING (markup as in script/).
Builds DIR/view.nds, a copy of the ROM whose HOST script has its spoken lines repointed at the requested strings
(the host's speaker and box style stay), warps there and taps "next", shooting every step into DIR.
"""
import argparse
import struct
import subprocess
import sys
from pathlib import Path

import ndspy.narc
import ndspy.rom

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))
import formats  # noqa: E402
import ndsrom  # noqa: E402
import skill  # noqa: E402

HOST = "s05_01_00"  # 23 spoken lines: the most strings one run can show
HOST_PATH = f"Scenario/s05/{HOST}.mtb"
HOST_FIRST = 15  # the record the host shows first


def lookup(files, ref):
    if ref.startswith("text:"):
        return formats.unshow(ref[5:])
    path, _, key = ref.rpartition(":")
    if path not in files:
        raise SystemExit(f"view.py: no file {path!r} in GameData.narc")
    if path.endswith(".mtb"):
        text = formats.mtb(files[path])[int(key)][1]
    elif path.endswith(".fmg"):
        text = formats.fmg(files[path]).get(int(key))
    else:
        raise SystemExit(f"view.py: {ref}: only .mtb and .fmg strings")
    if text is None:
        raise SystemExit(f"view.py: {ref} has no string")
    return text


def repoint(mtb, texts):
    """The MTB with `texts` appended and its first spoken records pointing at them, in order."""
    out = bytearray(mtb)
    count, table = struct.unpack_from("<H", out, 14)[0], formats.u32(out, 20)
    slots = [table + 16 * k for k in range(count) if formats.u32(out, table + 16 * k + 12)]
    # the host's commands show record 15 first (not table order), so fill from there and wrap
    first = next(i for i, rec in enumerate(slots) if rec >= table + 16 * HOST_FIRST)
    slots = slots[first:] + slots[:first]
    if len(texts) > len(slots):
        raise SystemExit(f"view.py: {len(texts)} strings, the host script has {len(slots)} lines")
    for rec, text in zip(slots, texts):
        struct.pack_into("<I", out, rec + 12, len(out))
        out += text.encode("utf-16le") + b"\0\0"
    struct.pack_into("<I", out, 4, len(out))
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--rom", default=str(TOOLS.parent / "build" / "yatsu-hakamura_en.nds"))
    ap.add_argument("--out", default=str(TOOLS.parent / "work" / "qa" / "view"))
    ap.add_argument("--frames", type=int, help="default: enough to tap through every requested line")
    a = ap.parse_args()

    orig = Path(a.rom).read_bytes()
    rom = ndspy.rom.NintendoDSRom(orig)
    fid = rom.filenames.idOf("GameData.narc")
    narc = ndspy.narc.NARC(rom.files[fid])
    files = dict(formats.walk(narc, narc.filenames))
    texts = [lookup(files, ref) for ref in a.ids]
    narc.files[narc.filenames.idOf(HOST_PATH)] = repoint(files[HOST_PATH], texts)
    rom.files[fid] = narc.save()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    view = out / "view.nds"
    view.write_bytes(ndsrom.save(rom, orig))
    route = out / "route.txt"
    route.write_text("900 -\n6 t224,180\n" + "200 -\n6 t128,96\n" * (len(texts) + 3), encoding="utf-8")
    # string k is fully drawn just before the tap that dismisses it
    shots = [1100 + 206 * k for k in range(len(texts))]
    frames = a.frames or shots[-1] + 60
    return subprocess.call([sys.executable, "-X", "utf8", str(TOOLS / "skill.py"), "emu.py", str(view), "--out", str(out),
                            "--script", str(TOOLS / "debug" / "warp.lua"), "--var", f"SCENE='{HOST}'",
                            "--route", str(route), "--frames", str(frames),
                            "--shots", ",".join(map(str, shots))])


if __name__ == "__main__":
    sys.exit(main())
