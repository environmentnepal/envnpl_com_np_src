#!/usr/bin/env python3
"""Re-sort stored stories with the shared rules.

  python scripts/resort.py            # dry run: writes data/resort.json, changes nothing
  python scripts/resort.py --apply    # applies data/resort.json, including hand edits to "action"/"category"
"""
import json
import sys
from pathlib import Path

from classify import decide
from news_files import read, write
from snippets import clean_snippet

ROOT = Path(__file__).resolve().parent.parent
NEWS, REPORT = ROOT / "content/news", ROOT / "data/resort.json"


def plan():
    rows = []
    for path in sorted(NEWS.glob("*.md")):
        m, _ = read(path)
        if not m.get("Source"):
            rows.append(dict(file=path.name, title=m.get("Title", ""), source="", date=m.get("Date", ""), url="",
                             old=m.get("Category", ""), action="own", category=m.get("Category", ""), tags=[], reason="our own article"))
            continue
        d = decide(m["Title"], m.get("Snippet", ""), m["Source"], m.get("Source_URL", ""))
        rows.append(dict(file=path.name, title=m["Title"], source=m["Source"], date=m["Date"][:10], url=m.get("Source_URL", ""),
                         old=m.get("Category", ""), action=d.status, category=d.category, tags=d.tags, reason=d.reason))
    return rows


def apply(rows):
    for r in rows:
        path = NEWS / r["file"]
        if r["action"] == "drop" and path.exists():
            path.unlink()
        elif r["action"] == "keep":
            m, body = read(path)
            m["Category"] = r["category"]
            if r["tags"]:
                m["Tags"] = ", ".join(r["tags"])
            write(path, m, body)


if __name__ == "__main__":
    if "--apply" in sys.argv:
        apply(json.loads(REPORT.read_text(encoding="utf-8")))
    else:
        REPORT.parent.mkdir(exist_ok=True)
        rows = plan()
        REPORT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print({a: sum(r["action"] == a for r in rows) for a in ("keep", "drop", "review", "own")})
