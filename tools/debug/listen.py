"""Hear what a build plays without speakers: run a ROM from power-on in a libretro core (melonDS DS, DeSmuME) and
compare its sound with another run's. Nothing is played aloud; the sound is kept as a numpy array, not as a sound file.

    python -X utf8 tools/debug/listen.py run ROM --core melondsds_libretro.dll --out DIR [--frames 4600] [--shots 300]
        [--movie ending]
    python -X utf8 tools/debug/listen.py compare DIR_ORIGINAL DIR_BUILD

run: cold boot, no input; DIR gets sound.npy (stereo, int16), rate.txt and a PNG every --shots frames. The opening
film starts by itself. --movie ending puts the ending film in the opening's place (DIR/swapped.nds).
compare: lines the two up and prints, for each second, loudness and correlation; exit 1 if a second does not match.
The cores are not in the repo: https://buildbot.libretro.com/nightly/windows/x86_64/latest/ (melondsds_libretro.dll.zip,
desmume_libretro.dll.zip); both run with a built-in BIOS.
"""
import argparse
import ctypes as C
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

OPTIONS = {"melonds_console_mode": "ds", "melonds_boot_mode": "direct", "melonds_sysfile_mode": "builtin",
           "melonds_render_mode": "software", "melonds_show_cursor": "disabled", "melonds_jit_enable": "disabled",
           "melonds_audio_interpolation": "disabled", "desmume_cpu_mode": "jit",
           "desmume_opengl_mode": "disabled"}


class GameInfo(C.Structure):
    _fields_ = [("path", C.c_char_p), ("data", C.c_void_p), ("size", C.c_size_t), ("meta", C.c_char_p)]


class SystemInfo(C.Structure):
    _fields_ = [("name", C.c_char_p), ("version", C.c_char_p), ("ext", C.c_char_p), ("full", C.c_bool), ("noext", C.c_bool)]


class AVInfo(C.Structure):
    _fields_ = [("geometry", C.c_uint * 4), ("aspect", C.c_float), ("fps", C.c_double), ("rate", C.c_double)]


class Core:
    def __init__(self, dll, rom, tmp):
        self.lib, self.sound, self.pic, self.fmt = C.CDLL(str(dll)), [], None, 0
        self.dir = C.c_char_p(str(tmp).encode())
        self.vars = {k: C.create_string_buffer(v.encode()) for k, v in OPTIONS.items()}
        P = C.c_void_p
        self.log = C.CFUNCTYPE(None, C.c_int, C.c_char_p)(lambda level, text: None)
        self.cbs = {
            "environment": C.CFUNCTYPE(C.c_bool, C.c_uint, P)(self.env),
            "video_refresh": C.CFUNCTYPE(None, P, C.c_uint, C.c_uint, C.c_size_t)(self.video),
            "audio_sample": C.CFUNCTYPE(None, C.c_int16, C.c_int16)(
                lambda a, b: self.sound.append(np.array([a, b], np.int16).tobytes())),
            "audio_sample_batch": C.CFUNCTYPE(C.c_size_t, P, C.c_size_t)(self.batch),
            "input_poll": C.CFUNCTYPE(None)(lambda: None),
            "input_state": C.CFUNCTYPE(C.c_int16, C.c_uint, C.c_uint, C.c_uint, C.c_uint)(lambda *a: 0)}
        for name, cb in self.cbs.items():
            getattr(self.lib, "retro_set_" + name)(cb)
        info = SystemInfo()
        self.lib.retro_get_system_info(C.byref(info))
        self.name = f"{info.name.decode()} {info.version.decode()}"
        self.lib.retro_init()
        self.lib.retro_load_game.restype = C.c_bool
        self.rom = rom.read_bytes()
        game = GameInfo(str(rom.resolve()).encode(), C.cast(C.c_char_p(self.rom), P), len(self.rom), None)
        if not self.lib.retro_load_game(C.byref(game)):
            raise SystemExit("the core refused the ROM")
        av = AVInfo()
        self.lib.retro_get_system_av_info(C.byref(av))
        self.rate = av.rate

    def batch(self, data, n):
        self.sound.append(C.string_at(data, 4 * n))
        return n

    def env(self, cmd, data):
        cmd &= 0xFFFF
        if cmd in (9, 31):  # system / save directory
            C.cast(data, C.POINTER(C.c_char_p))[0] = self.dir
        elif cmd == 10:
            self.fmt = C.cast(data, C.POINTER(C.c_int))[0]
        elif cmd == 15:  # GET_VARIABLE
            v = C.cast(data, C.POINTER(C.c_void_p))
            key = C.cast(v[0], C.c_char_p).value.decode()
            if key not in self.vars:
                v[1] = None
                return False
            v[1] = C.addressof(self.vars[key])
        elif cmd == 17:
            C.cast(data, C.POINTER(C.c_bool))[0] = False
        elif cmd == 27:  # DeSmuME logs without asking whether it may
            C.cast(data, C.POINTER(C.c_void_p))[0] = C.cast(self.log, C.c_void_p).value
        elif cmd == 52:
            C.cast(data, C.POINTER(C.c_uint))[0] = 2
        elif cmd in (67, 68):  # core options v2 (68: the US one first): take the defaults
            opts = C.cast(data, C.POINTER(C.c_void_p))
            if cmd == 68:
                opts = C.cast(opts[0], C.POINTER(C.c_void_p))
            d, i = C.cast(opts[1], C.POINTER(C.c_void_p)), 0
            while d[i]:
                if d[i + 262]:
                    self.vars.setdefault(C.cast(d[i], C.c_char_p).value.decode(),
                                         C.create_string_buffer(C.cast(d[i + 262], C.c_char_p).value))
                i += 263
        elif cmd == 3:
            C.cast(data, C.POINTER(C.c_bool))[0] = True
        else:
            return False
        return True

    def video(self, data, w, h, pitch):
        if data:
            self.pic = (C.string_at(data, pitch * h), w, h, pitch)

    def shot(self, path):
        if self.pic:
            data, w, h, pitch = self.pic
            Image.frombuffer("RGB", (w, h), data, "raw", {0: "BGR;15", 1: "BGRX", 2: "BGR;16"}[self.fmt], pitch, 1).save(path)


def run(a):
    a.out.mkdir(parents=True, exist_ok=True)
    rom, a.out, a.core = a.rom.resolve(), a.out.resolve(), a.core.resolve()
    if a.movie == "ending":
        import ndspy.rom
        import formats
        import pack
        nds = ndspy.rom.NintendoDSRom(rom.read_bytes())
        at = nds.filenames.idOf("GameData.narc")
        film = formats.gamedata(rom)["Movie/ending.mods"]
        nds.files[at] = pack.repack(bytes(nds.files[at]), {"Movie/opening.mods": film})
        rom = a.out / "swapped.nds"
        rom.write_bytes(nds.save())
    core = Core(a.core, rom, a.out)
    for f in range(1, a.frames + 1):
        core.lib.retro_run()
        if f % a.shots == 0:
            core.shot(a.out / f"{f:05}.png")
    sound = np.frombuffer(b"".join(core.sound), np.int16).reshape(-1, 2)
    np.save(a.out / "sound.npy", sound)
    (a.out / "rate.txt").write_text(f"{core.rate} {core.name}\n")
    print(f"{core.name}: {a.frames} frames, {len(sound) / core.rate:.1f} s of sound at {core.rate:.0f} Hz")


def compare(a):
    rate = float((a.original / "rate.txt").read_text().split()[0])
    x, y = (np.load(d / "sound.npy").astype(np.float64).mean(axis=1) for d in (a.original, a.build))
    sec = int(rate)
    bad, offs = [], []
    print("second  original  build  correlation  shift")
    for at in range(0, min(len(x), len(y)) - 2 * sec, sec):
        p = x[at + sec // 2:at + sec // 2 + sec]  # a second of the original, looked for within half a second in the build
        q = y[at:at + 2 * sec]
        if np.sqrt((p ** 2).mean()) < 20:
            c, off = float(np.sqrt((q[sec // 2:sec // 2 + sec] ** 2).mean()) < 60), 0  # silence: silent there too
        else:
            m = 1 << int(np.ceil(np.log2(3 * sec)))
            cc = np.fft.irfft(np.fft.rfft(q, m) * np.conj(np.fft.rfft(p, m)), m)[:sec]
            sq = np.concatenate([[0], np.cumsum(q ** 2)])
            cc = cc / np.sqrt((p ** 2).sum() * (sq[sec:2 * sec] - sq[:sec]) + 1)
            off = int(cc.argmax())
            c, off = cc[off], off - sec // 2
        offs.append(off)
        if c < 0.95:
            bad.append(at // sec)
        print(f"{at // sec:6} {np.sqrt((p ** 2).mean()):9.0f} {np.sqrt((y[at + sec // 2:at + sec // 2 + sec] ** 2).mean()):6.0f} {c:12.3f} {off:6}")
    print(f"{len(bad)} of {len(offs)} seconds differ: {bad}")
    return bool(bad)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("rom", type=Path)
    r.add_argument("--core", type=Path, required=True)
    r.add_argument("--out", type=Path, required=True)
    r.add_argument("--frames", type=int, default=4600)
    r.add_argument("--shots", type=int, default=300)
    r.add_argument("--movie", choices=["opening", "ending"], default="opening")
    c = sub.add_parser("compare")
    c.add_argument("original", type=Path)
    c.add_argument("build", type=Path)
    a = ap.parse_args()
    sys.exit(run(a) if a.cmd == "run" else compare(a))
