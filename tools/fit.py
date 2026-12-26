"""fit.py: break English lines to the pixel width of the box they land in, with the built fonts' own widths."""
import re

CODE = re.compile(r"\[/?[xw]\d*\]|\[r\]")


def width(text, advances):
    """Pixels of one line; markup draws nothing. KeyError: the font has no such character."""
    return sum(advances[c] for c in CODE.sub("", text))


def wrap(text, limit, advances):
    """`text` (script markup, \\n = forced break) with breaks added so that no line passes `limit` pixels."""
    out = []
    for line in text.split("\\n"):
        now = None
        for word in line.split(" "):
            longer = word if now is None else f"{now} {word}"
            if now and width(longer, advances) > limit:
                out.append(now)
                now = word
            else:
                now = longer
        out.append(now)
    return "\\n".join(out)
