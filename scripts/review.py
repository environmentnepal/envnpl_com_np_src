#!/usr/bin/env python3
"""Stories the rules were unsure about, and the weekly top story. The site owner decides; this carries it out.

  python scripts/review.py                          # list waiting stories
  python scripts/review.py keep ID "Climate"        # publish it in that category
  python scripts/review.py drop ID                  # never show it again
  python scripts/review.py top "part of a headline" # make a story its week's digest headline
"""
import hashlib
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify import CATEGORIES  # noqa: E402
from news_files import read, write  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FILE, NEWS = ROOT / "data/review.jsonl", ROOT / "content/news"


def load():
    if not FILE.exists():
        return []
    rows = [json.loads(line) for line in FILE.read_text(encoding="utf-8").splitlines() if line.strip()]
    for row in rows:
        row["id"] = hashlib.md5(row["url"].encode()).hexdigest()[:6]
    return rows


def waiting():
    return [r for r in load() if not r.get("decision")]


def decide_row(story_id, decision, category=None):
    rows = load()
    row = next((r for r in rows if r["id"] == story_id and not r.get("decision")), None)
    if not row:
        sys.exit(f"No waiting story has the ID {story_id}.")
    if decision == "keep":
        category = category or row.get("category")
        if category not in CATEGORIES:
            sys.exit("Choose a category: " + ", ".join(CATEGORIES))
        from datetime import datetime

        from scraper import KATHMANDU, create_markdown
        parsed = datetime.strptime(row["date"], "%Y-%m-%d").replace(hour=12, tzinfo=KATHMANDU)
        create_markdown(dict(title=row["title"], url=row["url"], snippet=row.get("snippet", ""), source_name=row["source"],
                             category=category, tags=row.get("tags", []), date=row["date"], _parsed_date=parsed))
    row["decision"] = decision
    FILE.write_text("".join(json.dumps({k: v for k, v in r.items() if k != "id"}, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"{decision}: {row['title']}")


def plain(text):
    """Ignore capitals, curly quotes and odd spaces when looking for a headline."""
    return " ".join(text.translate(str.maketrans("‘’“”", "''\"\"")).lower().split())


def week_of(meta):
    """The Sunday that starts the story's digest week."""
    day = date.fromisoformat(meta["Date"][:10])
    return day - timedelta(days=(day.weekday() + 1) % 7)


def top(text):
    hits = [p for p in NEWS.glob("*.md") if plain(text) in plain(read(p)[0].get("Title", ""))]
    if len(hits) != 1:
        sys.exit(f"{len(hits)} headlines match. Use a longer part of the headline.")
    meta, body = read(hits[0])
    week = week_of(meta)
    for path in NEWS.glob("*.md"):  # a new choice replaces the old one for that week
        other, text_of = read(path)
        if path != hits[0] and other.get("Top_Story") and week_of(other) == week:
            del other["Top_Story"]
            write(path, other, text_of)
            print(f"No longer the top story: {other['Title']}")
    meta["Top_Story"] = "yes"
    write(hits[0], meta, body)
    print(f"Top story of its week: {meta['Title']}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        for r in waiting():
            print(f"{r['id']}  {r['date']}  {r['title']} ({r['source']}; {r['reason']}; suggested: {r['category'] or 'none'})")
        print(f"{len(waiting())} waiting")
    elif args[0] in ("keep", "drop") and len(args) >= 2:
        decide_row(args[1], args[0], args[2] if len(args) > 2 else None)
    elif args[0] == "top" and len(args) == 2:
        top(args[1])
    else:
        sys.exit(__doc__)
