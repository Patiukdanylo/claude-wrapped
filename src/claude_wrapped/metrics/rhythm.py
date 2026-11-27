"""When: hours, weekdays (Monday first), months, days, night owl share."""
from collections import Counter

from ..model import Dataset
from .common import share


def compute(ds: Dataset) -> dict:
    T = ds.typed
    hours, weekdays = [0] * 24, [0] * 7
    months: Counter[str] = Counter()
    days: Counter[str] = Counter()
    for p in T:
        hours[p.when.hour] += 1
        weekdays[p.when.weekday()] += 1
        months[p.when.strftime("%Y-%m")] += 1
        days[p.when.date().isoformat()] += 1
    busiest = max(days.items(), key=lambda kv: (kv[1], kv[0])) if days else None
    return {
        "hours": hours,
        "weekdays": weekdays,
        "months": dict(sorted(months.items())),
        "days": dict(sorted(days.items())),
        "peak_hour": hours.index(max(hours)) if T else None,
        "peak_month": months.most_common(1)[0][0] if months else None,
        "busiest_day": {"date": busiest[0], "prompts": busiest[1]} if busiest else None,
        "after_midnight": sum(hours[0:5]),
        "weekend_share": share(weekdays[5] + weekdays[6], len(T)),
    }
