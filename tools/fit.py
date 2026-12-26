"""fit.py: break English lines to the pixel width of the box they land in, with the built fonts' own widths."""
import re

CODE = re.compile(r"\[/?[xw]\d*\]|\[r\]")


def width(text, advances):
    """Pixels of one line; markup draws nothing. KeyError: the font has no such character."""
    return sum(advances[c] for c in CODE.sub("", text))


def fill(line, limit, advances):
    """One paragraph as lines of at most `limit` pixels, each as full as it can be."""
    out, now = [], None
    for word in line.split(" "):
        longer = word if now is None else f"{now} {word}"
        if now and width(longer, advances) > limit:
            out.append(now)
            now = word
        else:
            now = longer
    return out + [now]


def balance(line, limit, advances):
    """`fill` with the same number of lines at even lengths, so that no word is left alone on the last one. Past 4
    lines (newspaper columns) the lines stay full and only a lone last word is avoided."""
    rows = fill(line, limit, advances)
    if len(rows) == 1 or len(rows) > 4 and " " in rows[-1]:
        return rows
    low, high = limit // 2, limit  # `high` always gives len(rows) lines; fewer pixels never give fewer lines
    while high - low > 1:
        px = (low + high) // 2
        tighter = fill(line, px, advances)
        if len(tighter) > len(rows):
            low = px
        else:
            high, rows = px, tighter
            if len(rows) > 4 and " " in rows[-1]:
                break
    return rows


def wrap(text, limit, advances):
    """`text` (script markup, \\n = forced break) with breaks added so that no line passes `limit` pixels."""
    return "\\n".join(row for line in text.split("\\n") for row in balance(line, limit, advances))
