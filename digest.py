"""Pick the stories for the weekly digest: the last full Sunday-to-Saturday week that has news."""
from collections import Counter
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NOT_NEWS = ("Parks", "Books")


def news_only(articles):
    return [a for a in articles if str(a.category) not in NOT_NEWS]


def weekly(articles, today=None):
    news = sorted((a for a in news_only(articles) if getattr(a, "source", "")), key=lambda a: a.date, reverse=True)
    today = today or datetime.now(ZoneInfo("Asia/Kathmandu")).date()
    sunday = today - timedelta(days=(today.weekday() + 1) % 7)  # start of the current, unfinished week
    past = [a.date.date() for a in news if a.date.date() < sunday]
    if not past:
        return None
    start = past[0] - timedelta(days=(past[0].weekday() + 1) % 7)
    end = start + timedelta(days=6)
    week = [a for a in news if start <= a.date.date() <= end]
    topics = Counter(str(a.category) for a in week).most_common()
    # Lead with the busiest topic, preferring a story that has a summary.
    lead = max((a for a in week if str(a.category) == topics[0][0]), key=lambda a: (bool(getattr(a, "snippet", "")), a.date))
    first = f"{start.day} {start:%B}" if start.month != end.month else str(start.day)
    return dict(label=f"{first} to {end.day} {end:%B %Y}", lead=lead, stories=week, topics=topics,
                also=[a for a in week if a is not lead and a.category != lead.category][:2],
                groups=[(t, sorted((a for a in week if str(a.category) == t), key=lambda a: a is not lead)) for t, _ in topics],
                publishers=len({a.source for a in week}))
