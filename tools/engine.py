"""engine.py: ARM9 patches for English text (docs/re/engine.md). `patch(arm9)` returns the patched image, same size."""
import re
import struct

import keystone

import formats

BASE = 0x2000000
HOOKS, HOOKS_END = 0x2017B94, 0x2018440  # C++ exception unwinder: only a `throw` reaches it, and the game has none

# Balloon routine 0x20566E8: r8 = balloon style (0 = narration, no balloon), stack: +38 x, +3A y, +3C text width,
# +3E text height, then the distance from the text's top to the balloon's centre.
CODE = """
balloon_centre:                 @ r0 = text height -> distance from its top to the balloon's centre
    cmp   r0, #0x20
    movle r0, #0xc              @ 2 lines, as the original
    bxle  lr
    mov   r0, r0, lsr #1
    sub   r0, r0, #1
    bx    lr

balloon_height:                 @ -> r1 = vertical scale; the original draws every balloon at 1.0
    ldrsh r2, [sp, #0x3e]
    mov   r1, #0x1000
    cmp   r2, #0x10
    bxle  lr
    add   r2, r2, #1
    mov   r3, #0x13c            @ 0x1000 / 13: the 2-line balloon is drawn for 26 px of text
    mul   r1, r2, r3
    bx    lr

keep_on_screen:                 @ r1 = text x, r0 = where x and y are kept -> r2 = text y
    ldrsh r2, [sp, #0x3c]
    rsb   r2, r2, #0xf4
    cmp   r1, r2
    movgt r1, r2
    cmp   r1, #0xc
    movlt r1, #0xc
    strh  r1, [r0, #0x30]
    ldrsh r2, [sp, #0x3a]
    ldrsh r3, [sp, #0x3e]
    cmp   r3, #0x40             @ long narration has the full height here, everything else half of it
    movlt r3, r3, lsl #1
    cmp   r3, #0x22
    cmpge r8, #1                @ a balloon of 3 lines grows up as much as down
    subge r2, r2, #6
    rsb   r3, r3, #0xb6
    cmp   r2, r3
    movgt r2, r3
    cmp   r2, #8
    movlt r2, #8
    bx    lr

two_letters_a_tick:             @ r5 = text box -> r0 = ticks until its next letter
    ldr   r0, [r5, #0xa8]       @ next character; English needs twice the letters, so only every other one waits
    tst   r0, #2
    ldrbeq r0, [r5, #0xad]
    movne r0, #0
    bx    lr

line_limit:                     @ r9 = text box -> r1 = where its lines must break
    ldrsh r1, [r9, #0x36]       @ the game kept 4 px of the box free for kanji and broke a longer line in mid-word;
    add   r1, r1, #4            @ the value itself stays, because centred lines are placed by it
    bx    lr

number:                         @ r0 = buffer, r1 = 0..999: writes "12" where the original wrote kanji digits
    mov   r2, #0x2f
hundreds:
    add   r2, r2, #1
    subs  r1, r1, #100
    bpl   hundreds
    add   r1, r1, #100
    cmp   r2, #0x30
    strbne r2, [r0], #1
    mov   r3, #0x30             @ a leading 0 is skipped...
    movne r3, #0                @ ...but not after a hundreds digit
    mov   r2, #0x2f
tens:
    add   r2, r2, #1
    subs  r1, r1, #10
    bpl   tens
    cmp   r2, r3
    strbne r2, [r0], #1
    add   r1, r1, #0x3a
    strb  r1, [r0], #1
    mov   r1, #0
    strb  r1, [r0]
    bx    lr
"""

# address: (original word, new one: a word, or a hook's label for a BL to it on the original's condition, "=label" a B)
SITES = {
    0x20190F0: (0xE92D43F0, "=number"),
    0x2038CC4: (0xE3A06802, 0xE3A06002),  # crossword handwriting: capital letters instead of katakana...
    **{0x2038D00 + 0x10 * k: (0xEB00A119 - 4 * k, 0xE1A00000) for k in range(11)},  # ...and no extra katakana shapes
    0x207FA9C: (0xE28D0028, 0xE28D0008),  # chapter label of a key quote: 48 bytes of buffer instead of 16
    0x207FAAC: (0xE28D1028, 0xE28D1008),
    0x2027580: (0x05D500AD, "two_letters_a_tick"),
    0x2056880: (0xE3A0000C, "balloon_centre"),
    0x2056C10: (0xE3A01A01, "balloon_height"),
    0x2056BC0: (0xE1C013B0, "keep_on_screen"),
    0x2056BC4: (0xE1DD23FA, 0xE1A00000),  # nop
    0x2024F20: (0xE1D913F6, "line_limit"),
}


def assemble():
    """(hook bytes, {label: address})"""
    ks = keystone.Ks(keystone.KS_ARCH_ARM, keystone.KS_MODE_ARM)
    out, labels = b"", {}
    for line in CODE.splitlines():
        line = line.split("@")[0].strip()
        if line.endswith(":"):
            labels[line[:-1]] = HOOKS + len(out)
        elif line:
            op, _, arg = line.partition(" ")
            arg = arg.strip()
            out += bytes(ks.asm(f"{op} {labels[arg]:#x}" if arg in labels else line, HOOKS + len(out))[0])
    return out, labels


def writes(arm9, strings=None):
    """[(offset in arm9, old bytes, new bytes, name)]: everything the patch changes, planned from the original.
    `strings`: {literal address in hex: English} for formats.CODE_STRINGS, stored after the hooks."""
    code, labels = assemble()
    out = []

    def write(at, new, name):
        out.append((at - BASE, bytes(arm9[at - BASE:at - BASE + len(new)]), new, name))

    old = {key: jp for key, jp, _, _ in formats.code_strings(arm9)}
    for key, text in (strings or {}).items():
        if re.findall("%.*?([sd])", text) != re.findall("%.*?([sd])", old[key]):
            raise ValueError(f"arm9:{key}: {text!r} takes other arguments than {old[key]!r}")
        encoding = formats.CODE_STRINGS[int(key, 16)][0]
        code += b"\0" * (-len(code) % 4)
        write(int(key, 16), struct.pack("<I", HOOKS + len(code)), f"arm9:{key}")
        code += text.encode(encoding) + b"\0\0"
    if len(code) > HOOKS_END - HOOKS:
        raise ValueError("hooks and strings do not fit")
    write(HOOKS, code, "hooks")
    for at, (want, new) in SITES.items():
        found = struct.unpack_from("<I", arm9, at - BASE)[0]
        if found != want:
            raise ValueError(f"{at:#x} holds {found:#010x}, not {want:#010x}")
        if isinstance(new, str):
            branch = 0x0A000000 if new[0] == "=" else 0x0B000000
            new = want & 0xF0000000 | branch | (labels[new.lstrip("=")] - at - 8) >> 2 & 0xFFFFFF
        write(at, struct.pack("<I", new), f"site {at:#x}")
    end = 0
    for at, _, new, name in sorted(out):
        if at < end:
            raise ValueError(f"{name}: overlaps an earlier write")
        end = at + len(new)
    return out


def patch(arm9, strings=None):
    out = bytearray(arm9)
    for at, _, new, _ in writes(arm9, strings):
        out[at:at + len(new)] = new
    return bytes(out)
