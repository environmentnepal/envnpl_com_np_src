"""Pick the stories for the weekly digest: the last full Sunday-to-Saturday week that has news.

The lead story is, in order:
  1. a story marked "Top_Story: yes" in its file
  2. the story reported by the most publishers (at least two)
  3. the newest story, preferably with a summary, in the busiest topic. A topic does not lead
     a third week in a row when another topic has at least two stories.
"""
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NOT_NEWS = ("Parks", "Books")
COMMON = set("nepal nepali nepals after over with from that this into amid says their more than have been will what when about".split())


def news_only(articles):
    return [a for a in articles if str(a.category) not in NOT_NEWS]


def _sunday(day):
    return day - timedelta(days=(day.weekday() + 1) % 7)


def _words(a):
    return {w for w in re.findall(r"[a-z]{4,}", str(a.title).lower()) if w not in COMMON}


def _same_story(a, b):
    x, y = _words(a), _words(b)
    shared = len(x & y)
    return shared >= 3 and shared / min(len(x), len(y)) >= 0.5


def _coverage(a, week):
    return len({b.source for b in week if b is a or _same_story(a, b)})


def _pick(week, recent):
    """week: stories, newest first. recent: topics that led the previous weeks, oldest first."""
    def best(a):
        return (bool(getattr(a, "snippet", "")), a.date)
    marked = [a for a in week if str(getattr(a, "top_story", "")).lower() in ("yes", "true")]
    if marked:
        return marked[0]
    most = max(_coverage(a, week) for a in week)
    if most >= 2:
        return max((a for a in week if _coverage(a, week) == most), key=best)
    topics = Counter(str(a.category) for a in week).most_common()
    topic = topics[0][0]
    if recent[-2:] == [topic, topic]:
        topic = next((t for t, n in topics[1:] if n >= 2), topic)
    return max((a for a in week if str(a.category) == topic), key=best)


def weekly(articles, today=None):
    news = sorted((a for a in news_only(articles) if getattr(a, "source", "")), key=lambda a: a.date, reverse=True)
    today = today or datetime.now(ZoneInfo("Asia/Kathmandu")).date()
    weeks = defaultdict(list)
    for a in news:
        if a.date.date() < _sunday(today):  # leave out the current, unfinished week
            weeks[_sunday(a.date.date())].append(a)
    if not weeks:
        return None
    recent = []
    for start in sorted(weeks):
        lead = _pick(weeks[start], recent)
        recent.append(str(lead.category))
    week, end = weeks[start], start + timedelta(days=6)
    topics = Counter(str(a.category) for a in week).most_common()
    first = f"{start.day} {start:%B}" if start.month != end.month else str(start.day)
    if start.year != end.year:
        first += f" {start.year}"
    order = sorted(topics, key=lambda t: t[0] != str(lead.category))  # the lead's topic comes first
    return dict(start=start, label=f"{first} to {end.day} {end:%B %Y}", lead=lead, stories=week, topics=topics,
                also=[a for a in week if a is not lead and a.category != lead.category][:2],
                groups=[(t, sorted((a for a in week if str(a.category) == t), key=lambda a: a is not lead)) for t, _ in order],
                publishers=len({a.source for a in week}))
