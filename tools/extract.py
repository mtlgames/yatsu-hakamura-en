"""extract.py: GameData.narc text -> script/<path>.json, one file per container. Re-running keeps the English.

Entry: id "<file stem>:<key>", jp, en, speaker (Japanese name, "" for narration and messages), box (text group).
"""
import json
from pathlib import Path

import formats

ROOT = Path(__file__).resolve().parents[1]
ROM = ROOT / "rom" / "Yatsu Hakamura.nds"
SCRIPT = ROOT / "script"


def docs(files):
    """{script path relative to script/: {"file": path in GameData.narc, "entries": [...]}} from {path: bytes}."""
    names = formats.speakers(files["Scenario/NameData00.nmb"])
    out = {}
    for name, data in files.items():
        if not name.endswith(formats.TEXT) and name != formats.CODE_FILE:
            continue
        stem = name.rsplit("/", 1)[-1][:-4]
        entries = [{"id": f"{stem}:{key}", "jp": jp, "en": "", "speaker": names[who - 1] if who else "", "box": box}
                   for key, jp, who, box in formats.strings(name, data)]
        if entries:
            out[name[:-4] + ".json"] = {"file": name, "entries": entries}
    return out


def main():
    total = 0
    for rel, doc in docs(formats.gamedata(ROM)).items():
        path = SCRIPT / rel
        if path.exists():
            old = {e["id"]: e for e in json.loads(path.read_text(encoding="utf-8"))["entries"]}
            for e in doc["entries"]:
                if old.get(e["id"], {}).get("en"):
                    e.update({k: v for k, v in old[e["id"]].items() if k not in ("jp", "speaker", "box")})
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        total += len(doc["entries"])
    print(f"{total} strings in {SCRIPT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
