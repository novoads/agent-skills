#!/usr/bin/env python3
"""The next days worth an ad, by country, worked out from each day's own rule, so the list never goes stale.

A shop that sells in several countries has several Mother's Days: the UK's in March, Spain's on the first
Sunday of May, Mexico's on the 10th, France's at the end of the month, Argentina's in October. This prints
the ones ahead, how many days are left, and whether it is time to have the ads running.

Usage:
  ad-moments.py [--country ES] [--days 90] [--today 2027-01-15] [--json]
  ad-moments.py --own           the shop's own moments, which have no date

Countries: AR BR CL CO DE ES FR GB IT MX PE PT US (anything else gets the days that every country has).

Exit codes: 0 printed, 2 a bad date or number of days.
"""

from __future__ import annotations  # macOS ships Python 3.9, which cannot read "str | None" without it

import argparse
import datetime as dt
import json
import sys

ALL = "AR BR CL CO DE ES FR GB IT MX PE PT US".split()


def easter(y: int) -> dt.date:
    """Easter Sunday, western churches (Meeus, Jones and Butcher)."""
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    m = (a + 11 * h) // 319
    r = (2 * e + 2 * i - k - h + m + 32) % 7
    n = (h - m + r + 90) // 25
    return dt.date(y, n, (h - m + r + n + 19) % 32)


def nth(y: int, month: int, weekday: int, n: int) -> dt.date:
    """The n-th weekday of a month (Monday is 0); n = -1 is the last one."""
    if n > 0:
        first = dt.date(y, month, 1)
        return first + dt.timedelta((weekday - first.weekday()) % 7 + 7 * (n - 1))
    last = dt.date(y + month // 12, month % 12 + 1, 1) - dt.timedelta(1)
    return last - dt.timedelta((last.weekday() - weekday) % 7)


def fixed(month: int, day: int):
    return lambda y: dt.date(y, month, day)


def on(month: int, weekday: int, n: int):
    return lambda y: nth(y, month, weekday, n)


def french_mothers(y: int) -> dt.date:
    last = nth(y, 5, 6, -1)
    return nth(y, 6, 6, 1) if last == easter(y) + dt.timedelta(49) else last


def french_january(y: int) -> dt.date:
    second = nth(y, 1, 2, 2)
    return second - dt.timedelta(7) if second.day > 12 else second


def black_friday(y: int) -> dt.date:
    return nth(y, 11, 3, 4) + dt.timedelta(1)


# key, name, days before to have the ads running, {country or *: rule}. "*" is every country not named.
MOMENTS = [
    ("new-year", "New Year", 14, {"*": fixed(1, 1)}),
    ("three-kings", "Three Kings' Day", 14, {c: fixed(1, 6) for c in "ES MX AR CO PE".split()}),
    ("january-sales", "January sales", 7, {"ES": fixed(1, 7), "FR": french_january, "IT": fixed(1, 5), "GB": fixed(12, 26), "US": fixed(12, 26), "DE": fixed(1, 2), "PT": fixed(1, 2)}),
    ("valentines", "Valentine's Day", 21, {"*": fixed(2, 14), "BR": fixed(6, 12), "CO": on(9, 5, 3)}),
    ("womens-day", "Women's Day", 14, {"*": fixed(3, 8)}),
    ("mothers-day", "Mother's Day", 28, {"*": on(5, 6, 2), "ES": on(5, 6, 1), "PT": on(5, 6, 1), "MX": fixed(5, 10), "FR": french_mothers, "AR": on(10, 6, 3), "GB": lambda y: easter(y) - dt.timedelta(21)}),
    ("fathers-day", "Father's Day", 28, {"*": on(6, 6, 3), "ES": fixed(3, 19), "IT": fixed(3, 19), "PT": fixed(3, 19), "BR": on(8, 6, 2), "DE": lambda y: easter(y) + dt.timedelta(39)}),
    ("easter", "Easter", 21, {"*": easter}),
    ("childrens-day", "Children's Day", 21, {"MX": fixed(4, 30), "CO": on(4, 5, -1), "CL": on(8, 6, 2), "AR": on(8, 6, 3), "PE": on(8, 6, 3), "BR": fixed(10, 12), "ES": fixed(11, 20), "US": on(6, 6, 2)}),
    ("back-to-school", "Back to school", 35, {"*": fixed(9, 1), "US": fixed(8, 15), "MX": fixed(8, 31), "AR": fixed(3, 1), "CL": fixed(3, 3), "PE": fixed(3, 8), "BR": fixed(2, 1), "CO": fixed(1, 25)}),
    ("halloween", "Halloween", 21, {"*": fixed(10, 31)}),
    ("singles-day", "Singles' Day (11.11)", 7, {"*": fixed(11, 11)}),
    ("black-friday", "Black Friday", 21, {"*": black_friday}),
    ("cyber-monday", "Cyber Monday", 4, {"*": lambda y: black_friday(y) + dt.timedelta(3)}),
    ("thanksgiving", "Thanksgiving", 14, {"US": on(11, 3, 4)}),
    ("christmas", "Christmas", 28, {"*": fixed(12, 25)}),
]
# Sales whose days a trade body names each year. The month is when they usually fall: look the days up.
NAMED_EACH_YEAR = [
    ("hot-sale", "Hot Sale", {"MX": "late May", "AR": "May", "CO": "March and October"}),
    ("cyber-days", "CyberDay, CyberMonday, CyberWow", {"CL": "around 1 June and early October", "AR": "early November", "PE": "April, July and November"}),
    ("buen-fin", "El Buen Fin", {"MX": "the long weekend before 20 November"}),
]
OWN = [
    ("launch", "Something new arrives"), ("back-in-stock", "Back in stock"), ("last-units", "The last ones"), ("price-goes-up", "The price goes up"),
    ("shop-birthday", "The shop's birthday"), ("new-shop", "The shop opens, or moves"), ("milestone", "The thousandth order"), ("giveaway", "A giveaway"),
    ("end-of-season", "End of season"), ("hiring", "Looking for people"), ("closed-days", "Closed for a few days"), ("quiet-week", "Free hours or empty tables this week"),
]
ESTIMATE = {("back-to-school", c) for c in ALL} | {("january-sales", c) for c in ("GB", "US", "DE", "PT", "ES", "IT")}


LOCAL = {"mothers-day", "fathers-day", "childrens-day", "back-to-school"}  # another day in each country
LASTS = {"january-sales": 21}  # days a sale still runs after its first; any other day is over once it has passed


def ahead(country: str, today: dt.date, days: int) -> list[dict]:
    rows = []
    for key, name, lead, rules in MOMENTS:
        rule = rules.get(country) or rules.get("*")
        if not rule or (key in LOCAL and country not in ALL):
            continue
        still = today - dt.timedelta(LASTS.get(key, 0))
        day = next(d for d in (rule(today.year - 1), rule(today.year), rule(today.year + 1)) if d >= still)
        left = (day - today).days
        if left <= days:
            rows.append(dict(moment=key, name=name, day=day.isoformat(), days_left=left, ads_from=max(today, day - dt.timedelta(lead)).isoformat(),
                             start_now=left <= lead, about=(key, country) in ESTIMATE))
    return sorted(rows, key=lambda r: r["days_left"])


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--country", default="US")
    p.add_argument("--days", type=int, default=90)
    p.add_argument("--today")
    p.add_argument("--own", action="store_true")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    if a.own:
        print(json.dumps([dict(moment=k, name=n) for k, n in OWN], ensure_ascii=False) if a.json else "\n".join(f"{k:16} {n}" for k, n in OWN))
        return 0
    try:
        today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    except ValueError:
        print(f"ad-moments: {a.today} is no date, write it like 2027-01-15", file=sys.stderr)
        return 2
    if a.days < 1:
        print("ad-moments: --days must be 1 or more", file=sys.stderr)
        return 2
    c = {"UK": "GB"}.get(a.country.upper(), a.country.upper())
    rows = ahead(c, today, a.days)
    named = [dict(moment=k, name=n, usually=m[c]) for k, n, m in NAMED_EACH_YEAR if c in m]
    if a.json:
        print(json.dumps(dict(country=c, today=today.isoformat(), ahead=rows, named_each_year=named, look_up_yourself=sorted(LOCAL) if c not in ALL else []), ensure_ascii=False))
        return 0
    if c not in ALL:
        print(f"{c}: only the days that fall together everywhere; look up Mother's, Father's and Children's Day, back to school and the sales yourself.")
    for r in rows:
        when = "ads should be running" if r["start_now"] else f"ads from {r['ads_from']}"
        wait = f"{r['days_left']:3} days" if r["days_left"] >= 0 else "  on now"
        print(f"{r['day']}  {'about ' if r['about'] else ''}{wait}  {r['name']:22} {when:28} {r['moment']}")
    if not rows:
        print(f"no day of the year in the next {a.days} days; the next ones: --days {a.days + 90}. Their own moments: --own")
    for n in named:
        print(f"look the days up: {n['name']}, usually {n['usually']}  {n['moment']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
