#!/usr/bin/env python3
"""The whole daily job in one command: update, scrape, check, build, commit and (with --push) publish.

  python scripts/daily.py           # everything except publishing; the commit stays on this computer
  python scripts/daily.py --push    # the same, then publishes

Nothing is committed unless every check passes. If one fails, this run's stories are removed again.
Exit code: 0 = fine (including "no new stories"), 1 = stopped, read the last line.
"""
import re
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify import CATEGORIES  # noqa: E402
from news_files import read  # noqa: E402
from review import waiting  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from digest import _sunday, weekly  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
NEWS, REVIEW = ROOT / "content/news", ROOT / "data/review.jsonl"
MAX_STORIES, MAX_WEATHER = 12, 3  # per run; the rest are picked up next time if still listed


def run(*cmd, timeout=600):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)


def stop(message):
    print(f"\nSTOPPED: {message}")
    sys.exit(1)


def problem(path):
    """Why a new story file can't be published, or None."""
    m, body = read(path)
    for key in ("Title", "Date", "Source", "Slug"):
        if not m.get(key):
            return f"no {key}"
    if m.get("Category") not in CATEGORIES:
        return f"unknown category {m.get('Category')!r}"
    if not re.match(r"https?://", m.get("Source_URL", "")):
        return "no link to the publisher"
    if len(m.get("Snippet", "")) > 200:
        return "summary too long"
    if body:
        return "contains article text"
    return None


def choose(paths):
    """Newest first, with a limit on routine forecasts and on the whole batch."""
    keep, weather = [], 0
    for path in sorted(paths, key=lambda p: read(p)[0]["Date"], reverse=True):
        is_weather = read(path)[0]["Category"] == "Weather"
        if len(keep) < MAX_STORIES and not (is_weather and weather >= MAX_WEATHER):
            keep.append(path)
            weather += is_weather
    return keep


def drive_responds():
    """The project sits on an external drive that sometimes stalls. Test it in a process we can give up on."""
    probe = subprocess.Popen(["ls", str(NEWS)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        return probe.wait(timeout=20) == 0
    except subprocess.TimeoutExpired:
        return False


def digest_report(today=None):
    """Which story leads the digest that is online, and which would lead the next one."""
    today = today or datetime.now(ZoneInfo("Asia/Kathmandu")).date()
    stories = []
    for path in NEWS.glob("*.md"):
        m, _ = read(path)
        if m.get("Source") and m.get("Status", "published") == "published":
            stories.append(SimpleNamespace(title=m["Title"], date=datetime.fromisoformat(m["Date"]), category=m["Category"],
                                           source=m["Source"], snippet=m.get("Snippet", ""), top_story=m.get("Top_Story", "")))
    now, following = weekly(stories, today), weekly(stories, _sunday(today) + timedelta(days=7))
    lines = []
    if now:
        lines.append(f"Digest online now ({now['label']}): top story is \"{now['lead'].title}\"")
    if following and following["start"] == _sunday(today):
        lines.append(f"Next digest ({following['label']}, appears Sunday): {len(following['stories'])} stories so far. Top story would be \"{following['lead'].title}\"")
        lines += [f"  other choice: {a.title} ({a.source})" for a in following["stories"] if a is not following["lead"]]
    else:
        lines.append("Next digest: no stories yet this week.")
    return lines


def main(push):
    if not drive_responds():
        stop("the drive holding the site is not responding. Replug it or restart the Mac.")
    if run("git", "branch", "--show-current", timeout=30).stdout.strip() != "main":
        stop("this folder is not on the main branch.")
    changes = run("git", "status", "--porcelain", timeout=60).stdout.strip()
    if changes:
        stop(f"there are unsaved or extra files in this folder. Someone needs to look at them first:\n{changes[:500]}")
    pulled = run("git", "pull", "--ff-only", timeout=120)
    if pulled.returncode:
        stop(f"could not get the latest version from GitHub: {pulled.stderr.strip()[-300:]}")

    before = set(NEWS.glob("*.md"))
    old_review = REVIEW.read_text(encoding="utf-8") if REVIEW.exists() else None

    def undo():
        for path in set(NEWS.glob("*.md")) - before:
            path.unlink()
        if old_review is None:
            REVIEW.unlink(missing_ok=True)
        else:
            REVIEW.write_text(old_review, encoding="utf-8")

    try:
        scrape = run(sys.executable, "scripts/scraper.py")
        if scrape.returncode:
            undo()
            stop(f"the scraper crashed: {scrape.stderr.strip()[-300:]}")
        found = set(NEWS.glob("*.md")) - before
        bad = {p: why for p in found if (why := problem(p))}
        keep = choose(found - set(bad))
        for path in found - set(keep):
            path.unlink()

        tests = run(sys.executable, "-m", "pytest", "-q", "tests")
        if tests.returncode:
            undo()
            stop(f"tests failed:\n{tests.stdout[-600:]}")
        with tempfile.TemporaryDirectory() as out:
            build = run(sys.executable, "-m", "pelican", "content", "-s", "publishconf.py", "-o", out, "--fatal", "errors")
            if build.returncode or not (Path(out) / "index.html").exists():
                undo()
                stop(f"the site did not build:\n{(build.stdout + build.stderr)[-600:]}")
    except subprocess.TimeoutExpired as e:
        undo()
        stop(f"a step took too long: {' '.join(map(str, e.cmd))[:120]}")

    quiet, source = [], None
    for line in scrape.stdout.splitlines():
        if line.startswith("[FETCH]"):
            source = line[8:].strip()
        elif "[ERROR]" in line or "Found 0 articles" in line:
            quiet.append(source)

    print("REPORT")
    print(f"New stories: {len(keep)}")
    for topic, n in Counter(read(p)[0]["Category"] for p in keep).most_common():
        print(f"  {topic}: {n}")
    for path in keep:
        m, _ = read(path)
        print(f"  - {m['Title']} ({m['Source']})")
    if len(found) - len(keep) - len(bad):
        print(f"Left for another run: {len(found) - len(keep) - len(bad)}")
    for path, why in bad.items():
        print(f"Not published, {why}: {path.name}")
    print(f"Sources that returned nothing: {', '.join(dict.fromkeys(quiet)) or 'none'}")
    print("\n".join(digest_report()))
    todo = waiting()
    print(f"Waiting for the owner's decision: {len(todo)}")
    for row in todo:
        print(f"  {row['id']}  {row['title']} ({row['source']})")

    run("git", "add", "content/news", "data/review.jsonl") if REVIEW.exists() else run("git", "add", "content/news")
    if run("git", "diff", "--cached", "--quiet").returncode:
        day = datetime.now(ZoneInfo("Asia/Kathmandu")).strftime("%Y-%m-%d")
        done = run("git", "commit", "-m", f"content: auto news scrape {day}")
        if done.returncode:
            stop(f"could not commit: {done.stderr.strip()[-300:]}")
    if not push:
        print("\nDONE: checked and saved on this computer. Not published.")
        return
    if not run("git", "log", "--oneline", "@{upstream}..").stdout.strip():
        print("\nDONE: nothing new to publish.")
        return
    sent = run("git", "push")
    if sent.returncode:
        stop(f"saved on this computer, but publishing failed: {sent.stderr.strip()[-300:]}")
    print("\nDONE: published. GitHub updates the site in a few minutes.")


if __name__ == "__main__":
    try:
        main("--push" in sys.argv[1:])
    except subprocess.TimeoutExpired as e:
        stop(f"a step took too long: {' '.join(map(str, e.cmd))[:120]}")
    except Exception as e:  # the agent needs a STOPPED line, not a traceback
        stop(f"unexpected error: {type(e).__name__}: {e}")
