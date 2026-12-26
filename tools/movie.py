"""English credits in the two movies: the staff roll of Movie/ending.mods and the author's credit in Movie/opening.mods.

The pictures are re-encoded with mobipeg (tools/mobipeg, see MOBIPEG); the sound is the original's, byte for byte.
`python tools/movie.py` encodes both into work/movie/ (about a minute; build.py takes them from there while nothing
they depend on changes) and writes a sheet of each. Format of a .mods file: docs/re/graphics.md, "Movies".
"""
import hashlib
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import formats

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work" / "movie"
MOBIPEG = ROOT / "tools" / "mobipeg"
URL = "https://github.com/quatric/mobipeg/releases/download/v5.0/mobipeg-windows-x86_64.zip"
CREDITS = ROOT / "script" / "credits.txt"
FONT = ROOT / "fonts" / "OldStandardTT" / "OldStandard-Bold.ttf"
W, H = 256, 192
FRAME = W * H * 3 // 2
QUALITY = {"opening": 21, "ending": 24}  # x264 crf; the biggest frame must stay under the original opening's 5576 bytes
OPENING_END = 795  # frames before the opening's second key frame: only these are encoded again


def run(tool, *args, **kw):
    exe = MOBIPEG / f"{tool}.exe"
    if not exe.exists():
        sys.exit(f"{exe} is missing: unpack {URL} into {MOBIPEG}")
    return subprocess.run([exe, "-v", "error", *map(str, args)], check=True, stdout=subprocess.PIPE, **kw).stdout


def decode(path):
    """All frames as (y, u, v) arrays."""
    raw = run("ffmpeg", "-i", path, "-an", "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-")
    a = np.frombuffer(raw, np.uint8).reshape(-1, FRAME).copy()
    n = len(a)
    return (a[:, :W * H].reshape(n, H, W), a[:, W * H:W * H * 5 // 4].reshape(n, H // 2, W // 2),
            a[:, W * H * 5 // 4:].reshape(n, H // 2, W // 2))


def chunks(data):
    """[(audio blocks, chunk body)] of a .mods file."""
    count, = struct.unpack_from("<I", data, 8)
    pos, out = struct.unpack_from("<I", data, struct.unpack_from("<I", data, 0x28)[0] + 4)[0], []
    for _ in range(count):
        info, = struct.unpack_from("<I", data, pos)
        out.append((info & 0x3FFF, data[pos + 4:pos + 4 + (info >> 14)]))
        pos += 4 + (info >> 14)
    return out


def video_sizes(path):
    raw = run("ffprobe", "-select_streams", "v", "-show_entries", "packet=size", "-of", "csv=p=0", path)
    return [int(line.strip(", ")) for line in raw.decode().split()]


def splice(data, path, planes, crf):
    """The .mods file with its first len(planes[0]) pictures encoded again."""
    count = len(planes[0])
    tmp = path.with_suffix(".tmp.mods")
    raw = b"".join(p[i].tobytes() for i in range(count) for p in planes)
    rate = struct.unpack_from("<I", data, 20)[0]
    run("ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", f"{rate}/{1 << 24}", "-i", "-",
        "-c:v", "mobiclip", "-mobiclip", "2", "-moflex", "0", "-crf", crf, "-g", "100000", "-sc_threshold", "0",
        "-an", "-mo_audio", "none", tmp, input=raw)
    video = [body for _, body in chunks(tmp.read_bytes())]
    sizes = video_sizes(path)
    old = chunks(data)
    if len(video) != count or len(sizes) != len(old):
        raise ValueError(f"{path.name}: {len(video)} pictures encoded of {count}, {len(sizes)} sizes of {len(old)}")
    start = struct.unpack_from("<I", data, struct.unpack_from("<I", data, 0x28)[0] + 4)[0]
    out, where = bytearray(data[:start]), []
    for i, (blocks, body) in enumerate(old):
        if i < count:
            body = video[i] + body[sizes[i]:]
            body += bytes(-len(body) % 4)
        where.append(len(out))
        out += struct.pack("<I", len(body) << 14 | blocks) + body
    books, keys, nkeys = struct.unpack_from("<III", data, 0x24)
    struct.pack_into("<I", out, 0x20, max(len(b) + 4 for b in (video[i] + old[i][1][sizes[i]:] for i in range(count)))
                     if count == len(old) else struct.unpack_from("<I", data, 0x20)[0])
    struct.pack_into("<II", out, 0x24, len(out), len(out) + keys - books)
    out += data[books:keys]
    for k in range(nkeys):
        frame, _ = struct.unpack_from("<II", data, keys + 8 * k)
        out += struct.pack("<II", frame, where[frame])
    return bytes(out + data[keys + 8 * nkeys:])


def font(size):
    return ImageFont.truetype(str(FONT), size)


def centred(draw, y, text, size, ink):
    f = font(size)
    if f.getlength(text) > W - 12:
        raise ValueError(f"credit too wide: {text}")
    draw.text(((W - f.getlength(text)) / 2, y), text, ink, f)


def blend(planes, i, mask, light):
    """Paint the 0-255 mask in a grey of this brightness on frame i."""
    a = mask.astype(np.float32) / 255
    planes[0][i] = planes[0][i] * (1 - a) + light * a
    half = a.reshape(H // 2, 2, W // 2, 2).mean(axis=(1, 3))
    for p in planes[1:]:
        p[i] = p[i] * (1 - half) + 128 * half


def roll():
    """(the staff roll as a tall 0-255 mask, the last block as a screen mask)."""
    blocks = [b.split("\n") for b in "\n".join(line for line in CREDITS.read_text("utf-8").splitlines()
                                              if not line.startswith("#")).strip().split("\n\n")]
    lines, y = [], 0
    for b in blocks:
        for line in b:
            job = line.startswith("> ")
            lines.append((y, line.removeprefix("> "), 13 if job else 16, 175 if job else 255))
            y += 16 if job else 18
        y += 14
    tall = Image.new("L", (W, y))
    d = ImageDraw.Draw(tall)
    for at, *rest in lines:
        centred(d, at, *rest)
    return np.array(tall), lines[-2][0]


def ending(planes):
    """19 still backdrops, 200 frames each, with 40-frame crossfades; the text is gone from their medians."""
    n = len(planes[0])
    luma = planes[0]
    bases = [np.zeros((H, W), np.float32)]
    for k in range(19):
        span = luma[92 + 200 * k:228 + 200 * k:3]
        # the letters are lighter than nearly everything behind them: a low percentile leaves no trace of them
        bases.append(np.percentile(span, 35, axis=0).astype(np.float32))
    bases.append(bases[0])
    tall, last = roll()
    first, stop = 90, 3790  # the last block comes to rest in the middle of the screen
    travel = H + last - (H // 2 - 20)
    padded = np.zeros((H + len(tall) + H, W), np.float32)
    padded[H:H + len(tall)] = tall
    for f in range(n):
        k = min(max((f - 36) // 200, 0), 19)
        t = min(max((f - 36 - 200 * k) / 40, 0), 1) if f >= 36 else 0
        luma[f] = bases[k] * (1 - t) + bases[min(k + 1, 20)] * t
        at = round(travel * min(max((f - first) / (stop - first), 0), 1))
        fade = min(max((n - 12 - f) / 40, 0), 1)
        a = padded[at:at + H] / 255 * fade
        shade = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)), np.float32) / 255
        luma[f] = luma[f] * (1 - shade) * (1 - a) + 215 * a
    planes[1][:], planes[2][:] = 128, 128


def opening(planes):
    """Take the upright author's credit off the road and set it in English with the same fades."""
    glyphs = Image.fromarray(np.where(planes[0][230] > 40, 255, 0).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))
    mask = np.asarray(glyphs) > 0
    half = mask.reshape(H // 2, 2, W // 2, 2).any(axis=(1, 3))
    text = Image.new("L", (W, H))
    d = ImageDraw.Draw(text)
    centred(d, 72, "Original Story", 15, 255)
    centred(d, 92, "Seishi Yokomizo", 22, 255)
    for f in range(152, 312):
        for p, m in zip(planes, (mask, half, half)):
            if f < 246:
                p[f][:] = np.median(p[f])  # black screen
                continue
            for y in np.flatnonzero(m.any(axis=1)):
                x = np.arange(m.shape[1])
                p[f][y] = np.interp(x, x[~m[y]], p[f][y][~m[y]])
        come, go = min(max((f - 156) / 42, 0), 1), min(max((304 - f) / 44, 0), 1)
        soft = text.filter(ImageFilter.GaussianBlur(3 * (1 - come))) if come < 1 else text
        blend(planes, f, np.asarray(soft) * come * go, 250)


def edits(files=None):
    """{path in GameData.narc: new bytes}, from work/movie/ when it is up to date."""
    files = files or formats.gamedata(ROOT / "rom" / "Yatsu Hakamura.nds")
    WORK.mkdir(parents=True, exist_ok=True)
    out = {}
    for name, draw in (("opening", opening), ("ending", ending)):
        data = bytes(files[f"Movie/{name}.mods"])
        key = hashlib.sha1(data + Path(__file__).read_bytes() + CREDITS.read_bytes()).hexdigest()
        done, stamp = WORK / f"{name}_en.mods", WORK / f"{name}_en.sha1"
        if not (done.exists() and stamp.exists() and stamp.read_text() == key):
            source = WORK / f"{name}.mods"
            source.write_bytes(data)
            planes = decode(source)
            draw(planes)
            if name == "opening":
                planes = [p[:OPENING_END] for p in planes]
            done.write_bytes(splice(data, source, planes, QUALITY[name]))
            stamp.write_text(key)
        out[f"Movie/{name}.mods"] = done.read_bytes()
    return out


def main():
    for path, data in edits().items():
        sizes = [len(b) for _, b in chunks(data)]
        name = Path(path).stem
        luma = decode(WORK / f"{name}_en.mods")[0]
        print(f"{path}: {len(luma)} frames, {len(data)} bytes, largest frame {max(sizes)}")
        frames = range(150, 330, 9) if name == "opening" else range(0, len(luma), len(luma) // 24)
        sheet = Image.new("L", (W * 5, H * 5))
        for i, f in enumerate(frames):
            sheet.paste(Image.fromarray(luma[f]), (i % 5 * W, i // 5 * H))
        sheet.save(WORK / f"{name}_en.png")


if __name__ == "__main__":
    main()
