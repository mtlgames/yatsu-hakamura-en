"""English credits in the two movies: the staff roll of Movie/ending.mods and the author's credit in Movie/opening.mods.

The pictures are re-encoded with mobipeg (tools/mobipeg, see MOBIPEG); the sound is the original's, byte for byte,
and has to stand exactly where the player looks for it (same_sound; issue #1).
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
import gfx

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work" / "movie"
MOBIPEG = ROOT / "tools" / "mobipeg"
URL = "https://github.com/quatric/mobipeg/releases/download/v5.0/mobipeg-windows-x86_64.zip"
CREDITS = ROOT / "script" / "credits.txt"
FONT = ROOT / "fonts" / "OldStandardTT" / "OldStandard-Bold.ttf"
W, H = 256, 192
FRAME = W * H * 3 // 2
QUALITY = {"opening": 21, "ending": 24}  # x264 crf; the biggest frame must stay under the original opening's 5576 bytes
OPENING_END = 795  # frames before the opening's second key frame: only these are encoded again,
LOGO = 1623        # and those from the title logo's first frame to the end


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


def video_ends(path):
    """How many bytes the decoder reads of each picture: for files without sound, where video_sizes counts the padding too."""
    raw = run("ffprobe", "-select_streams", "v", "-show_entries", "frame_tags=mobiclip_consumed_bytes", "-of", "csv=p=0", path)
    return [int(line.strip(", ")) for line in raw.decode().split()]


def is_key(body):
    """Is this chunk's picture a key frame? The first bit of its first little-endian halfword."""
    return body[1] >> 7


def same_sound(old, new):
    """Raise unless the .mods file at `new` has the sound of the one at `old`, in every chunk where the player looks for
    it: right where the video ends, and 4 bytes on in a key frame."""
    a, b = (list(zip(chunks(p.read_bytes()), video_sizes(p), strict=True)) for p in (old, new))
    if len(a) != len(b):
        raise ValueError(f"{new.name}: {len(b)} chunks, the original has {len(a)}")
    bad = []
    for i, (((blocks, was), at), ((count, now), start)) in enumerate(zip(a, b)):
        sound, rest = was[at + 4 * is_key(was):], now[start + 4 * is_key(now):]
        if blocks != count or not rest.startswith(sound) or rest[len(sound):].strip(b"\0"):
            bad.append(i)
    if bad:
        raise ValueError(f"{new.name}: wrong sound in {len(bad)} of {len(a)} chunks, the first is {bad[0]}")


# The encoder turns every picture from YCbCr into YCgCo; this player wants YCbCr as it is in the file. Measured on flat
# patches (y, cb - 128, cr - 128 in; y - 16.5, u - 128, v - 128 out; error below 1): undone before encoding.
ENCODER = np.linalg.inv([[0.8563, 0.1488, 0.1557], [0, -0.5711, -0.5792], [0, -0.7224, 0.5032]])


def for_encoder(planes, i):
    """Picture i as the bytes that come out of the encoder as they are in `planes`."""
    y, u, v = (p[i].astype(np.float32) for p in planes)
    u, v = u - 128, v - 128
    light = ENCODER[0, 1] * u + ENCODER[0, 2] * v
    out = (ENCODER[0, 0] * (y - 16.5) + light.repeat(2, axis=0).repeat(2, axis=1),
           128 + ENCODER[1, 1] * u + ENCODER[1, 2] * v, 128 + ENCODER[2, 1] * u + ENCODER[2, 2] * v)
    return b"".join(p.round().clip(0, 255).astype(np.uint8).tobytes() for p in out)


def splice(data, path, planes, crf, first=0):
    """The .mods file (data, also at path) with len(planes[0]) pictures from `first` on encoded again."""
    count = len(planes[0])
    tmp = path.with_suffix(".tmp.mods")
    raw = b"".join(for_encoder(planes, i) for i in range(count))
    rate = struct.unpack_from("<I", data, 20)[0]
    run("ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", f"{rate}/{1 << 24}", "-i", "-",
        "-c:v", "mobiclip", "-mobiclip", "2", "-moflex", "0", "-crf", crf, "-g", "100000", "-sc_threshold", "0",
        "-an", "-mo_audio", "none", tmp, input=raw)
    # the encoder pads its pictures with zeros, but the player looks for the sound right where the picture's bits end
    video = [body[:end] for (_, body), end in zip(chunks(tmp.read_bytes()), video_ends(tmp), strict=True)]
    for i, (body, (_, was)) in enumerate(zip(video, chunks(data)[first:])):
        if is_key(body) and not is_key(was):  # the player skips a word before the sound of a key picture
            video[i] = body + bytes(4)
    sizes = video_sizes(path)
    old = chunks(data)
    if len(video) != count or len(sizes) != len(old):
        raise ValueError(f"{path.name}: {len(video)} pictures encoded of {count}, {len(sizes)} sizes of {len(old)}")
    room, = struct.unpack_from("<I", data, 0x20)  # what the player sets aside for one frame
    large = max(len(body) + 4 + len(old[first + i][1]) - sizes[first + i] for i, body in enumerate(video))
    if count < len(old) and large > room:
        raise ValueError(f"{path.name}: a frame of {large} bytes, the player has room for {room}")
    start = struct.unpack_from("<I", data, struct.unpack_from("<I", data, 0x28)[0] + 4)[0]
    out, where = bytearray(data[:start]), []
    for i, (blocks, body) in enumerate(old):
        if first <= i < first + count:
            body = video[i - first] + body[sizes[i]:]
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
    bases = [np.full((H, W), 16, np.float32)]  # black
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


def logo(planes):
    """The opening's last picture with the English title of the title screen (gfx/misc.tsv), flying in as the original's."""
    f = len(planes[0]) - 1
    was = Image.merge("YCbCr", [Image.fromarray(planes[0][f]), *(Image.fromarray(p[f]).resize((W, H), Image.BILINEAR)
                                                                  for p in planes[1:])]).convert("RGBA")
    im = was.copy()
    gfx.clean(im, "28,52,202,82=soft@#000000,#100000,#d00000,#e00000,#900000,#600000,#ff8080,#ffb0b0:44+5", None)
    touched = (np.asarray(im) != np.asarray(was)).any(axis=2)
    grey = np.asarray(im.convert("L"), np.float32)
    two = 82 + 152 / (1 + np.exp((150 - grey) / 9))  # the drawing has two tones: harden what the fill left in between
    y, x = np.mgrid[:H, :W]
    two[(y > 70) & (y < 130) & (x > 175 + (y - 75) * 0.36)] = 234  # paper, right of her shoulder
    im = Image.fromarray(np.where(touched, two, grey).astype(np.uint8)).convert("RGBA")
    for text, box, size, ink in (("The Village of", "42,56,130,28", 20, "#d00000"), ("The Village of", "41,55,130,28", 20, "#181818"),
                                 ("Eight Graves", "18,82,224,60", 46, "#d00000"), ("Eight Graves", "16,80,224,60", 46, "#181818")):
        gfx.letter(im, text, box, "brush", size, ink, "aa")
    still = np.asarray(im.convert("RGB").convert("YCbCr"), np.float32)
    paper = np.array([234, 128, 128], np.float32)
    for f in range(LOGO, len(planes[0])):
        left = max(LOGO + 11 - f, 0) / 11
        frame = still
        if left:  # rays out of the middle, and out of the white the scene before ends on
            zooms = [1 + left * k / 6 for k in range(13)]
            frame = np.mean([np.asarray(Image.fromarray(still.astype(np.uint8)).transform(
                (W, H), Image.AFFINE, (1 / z, 0, 128 * (1 - 1 / z), 0, 1 / z, 96 * (1 - 1 / z)), Image.BILINEAR), np.float32)
                for z in zooms], axis=0)
            frame = frame * (1 - left ** 2) + paper * left ** 2
        frame[:14], frame[178:] = still[:14], still[178:]  # the black bars stand still
        planes[0][f] = frame[..., 0]
        for p, c in zip(planes[1:], (1, 2)):
            p[f] = frame[..., c].reshape(H // 2, 2, W // 2, 2).mean(axis=(1, 3))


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
                logo(planes)
                done.write_bytes(splice(data, source, [p[:OPENING_END] for p in planes], QUALITY[name]))
                part = splice(done.read_bytes(), done, [p[LOGO:] for p in planes], QUALITY[name], LOGO)
            else:
                part = splice(data, source, planes, QUALITY[name])
            done.write_bytes(part)
            same_sound(source, done)
            back = decode(done)
            for f in range(0, len(back[0]), 50):  # levels and colours came through the encoder
                off = max(np.abs(b[f].astype(int) - p[f]).mean() for b, p in zip(back, planes))
                if off > 9:  # compression alone costs up to 6, wrong colours 11
                    raise ValueError(f"{name}: picture {f} is off by {off:.1f} on average")
            stamp.write_text(key)
        out[f"Movie/{name}.mods"] = done.read_bytes()
    return out


def main():
    for path, data in edits().items():
        sizes = [len(b) for _, b in chunks(data)]
        name = Path(path).stem
        luma = decode(WORK / f"{name}_en.mods")[0]
        print(f"{path}: {len(luma)} frames, {len(data)} bytes, largest frame {max(sizes)}")
        frames = [*range(150, 330, 18), *range(LOGO - 2, LOGO + 13)] if name == "opening" else range(0, len(luma), len(luma) // 24)
        sheet = Image.new("L", (W * 5, H * 5))
        for i, f in enumerate(frames):
            sheet.paste(Image.fromarray(luma[f]), (i % 5 * W, i // 5 * H))
        sheet.save(WORK / f"{name}_en.png")


if __name__ == "__main__":
    main()
