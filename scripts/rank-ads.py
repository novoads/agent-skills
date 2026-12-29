#!/usr/bin/env python3
"""Order a competitor sweep and state the basis, from sweep.json.

Why this is a script and not an instruction: ordering is sort, truncate, and a
null check. That is the deterministic side of the line -- the same class as
"sort+dedupe" -- and asking prose to do it means the answer is right when the
model is paying attention and wrong when it is not. The judgement that stays in
the skill is which of these to actually clone, which no sort can decide.

It also holds three claims that are easy to get subtly wrong in prose:

  1. The SAMPLE is impressions-selected. The Ad Library is queried with
     sort_data[mode]=total_impressions descending, so every ad in a sweep is
     among Meta's highest-impression ads for that query. It belongs first.

  2. There is no NUMBER of views. The sweep carries none, so this script has no
     field to print and a number cannot leak from here. For an ad shown in the EU
     or the UK, its own Ad Library page says how many people it reached.

  3. The ORDER may not be Meta's. Meta gives the most seen ads first, and the API's
     own sort (collationCount, then newest) puts them in another order. In such a
     list position 1 is not Meta's #1. came_sorted_by_copies() sees which of the
     two came, and the basis names it.

What an order is worth, measured on 2026-12-24 at 18 shops in Europe, 53 picks each,
by how many picks were among the shop's most seen ads: Meta's own order 50, longest
running 27, most copies 11 to 21, picking blind 11. So a list that lost Meta's order
cannot name the winners, whatever sorts it. That is why the pages with the searched name
come with a link to Meta's own public list of their ads, most seen first.

Usage:
  rank-ads.py <sweep.json> [--top N] [--json]

Exit codes:
  0  ranked
  1  unreadable or unexpected input
  2  the sweep is empty (a charged, valid result -- not an error to retry)
"""

from __future__ import annotations  # macOS ships Python 3.9, which cannot read "str | None" without it

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

# 12 fills a 4x3 contact sheet in make-picker.py, which is how these are meant
# to be compared. A text list of 12 is long; a grid of 12 is one glance.
DEFAULT_TOP = 12

# collationCount is how many copies of this creative Meta counts: "12 ads use this
# creative and text". A value of 1 carries no more information than null: one is the
# floor, not a signal. Treating 1 as data is what let a corpus of all-1s look ranked.
NO_SIGNAL = (None, 0, 1)

# Meta's public list of one page's live ads, most seen first. The page id goes last.
MOST_SEEN = ("https://www.facebook.com/ads/library/?active_status=active&ad_type=all"
             "&country=ALL&media_type=all&search_type=page&sort_data[direction]=desc"
             "&sort_data[mode]=total_impressions&view_all_page_id=")

# brand.co.uk, brand.com.mx: the ending is two words, so the brand stands before both.
TWO_WORD_ENDINGS = {"co", "com", "net", "org", "gob", "gov", "edu"}


def load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
    except FileNotFoundError:
        print(f"error: no such file: {path}", file=sys.stderr)
        print("Pass the sweep.json written in step 3, not the media directory.",
              file=sys.stderr)
        raise SystemExit(1)
    except json.JSONDecodeError as e:
        print(f"error: {path} is not valid JSON ({e})", file=sys.stderr)
        print("A truncated sweep.json usually means curl was interrupted; the "
              "sweep was still charged, so recover it rather than re-sweeping.",
              file=sys.stderr)
        raise SystemExit(1)
    if not isinstance(data, dict) or "ads" not in data:
        print(f"error: {path} has no `ads` key — is this a sweep response?",
              file=sys.stderr)
        raise SystemExit(1)
    return data


def came_sorted_by_copies(ads: list) -> bool:
    """True when the list is in the API's own sort: most copies first, then newest.

    That sort has lost Meta's order. A list in any other order kept it, most seen
    first, and must not be sorted again.
    """
    def key(ad):
        cc = ad.get("collationCount")
        return (cc if isinstance(cc, (int, float)) else -1, str(ad.get("startDate") or ""))

    keys = [key(a) for a in ads]
    return all(a >= b for a, b in zip(keys, keys[1:]))


def sort_key(ad: dict):
    """For a list that lost Meta's order: collationCount descending, then longest-running.

    Both are weak signs (see the top). A count of 1 says no more than null, so the two
    sort alike. startDate is YYYY-MM-DD; lexical order is chronological, so the earliest
    string sorts first and that is the longest-running ad. A missing date sorts last
    rather than crashing or silently winning.
    """
    cc = ad.get("collationCount")
    cc = cc if isinstance(cc, (int, float)) and cc not in NO_SIGNAL else 0
    start = str(ad.get("startDate") or "9999-99-99")
    return (-cc, start)


def fold(text) -> str:
    """Letters and digits only, with no accents and no case: "Café Nº 5" -> "cafeno5"."""
    flat = unicodedata.normalize("NFKD", str(text or "")).casefold()
    return "".join(c for c in flat if c.isalnum())


def site_word(query: str) -> str | None:
    """`brand` in https://shop.brand.co.uk/products. None when the query is no address."""
    host = re.sub(r"^https?://", "", query.strip().lower())
    host = re.split(r"[/?#]", host)[0].lstrip("@")
    parts = [p for p in host.split(".") if p]
    if " " in host or len(parts) < 2:
        return None
    if len(parts) > 2 and parts[-2] in TWO_WORD_ENDINGS:
        return parts[-3]
    return parts[-2]


def page_group(page, query: str) -> int:
    """0: the page has the name you searched. 1: its name holds it. 2: another page.

    It sees a name, not a brand: a stranger with the same name lands in 0 or 1 too, so
    the reader still checks the page.
    """
    name, typed, word = fold(page), fold(query), site_word(query)
    short = fold(word) if word else typed
    if name and name in (typed, short):
        return 0
    if any(len(q) >= 3 and q in name for q in (typed, short)):
        return 1
    if word and len(name) >= 4 and name in short:  # miraglowup.com is Mira Glow's address
        return 1
    return 2


def most_seen_link(ad: dict) -> str | None:
    """Meta's own list of this ad's page. The id is scraped, so only digits pass."""
    page_id = str(ad.get("pageId") or "")
    return MOST_SEEN + page_id if re.fullmatch(r"[0-9]+", page_id) else None


def rank(data: dict, top: int) -> dict:
    ads = data.get("ads") or []
    query = str(data.get("query") or "")
    usable = [a for a in ads if a.get("collationCount") not in NO_SIGNAL]
    signal_alive = bool(usable)

    if came_sorted_by_copies(ads):
        ordered = sorted(ads, key=sort_key)
        basis = "number of copies, then run length" if signal_alive else "run length only"
    else:
        ordered = list(ads)
        basis = "Meta's own order, most seen first"

    # Pages named like the search come first. The sort is stable, so the order above holds
    # inside each group, and nothing is taken out: a third party running the brand's
    # creative is signal.
    def group(ad):
        return page_group(ad.get("pageName"), query)

    # A page called exactly as you typed goes before one that only has the address's word.
    ordered.sort(key=lambda a: (group(a), fold(a.get("pageName")) != fold(query)))
    groups = {group(a) for a in ads}
    if len(groups) > 1:
        basis += ", with the pages named like your search on top"
    elif groups == {2} and query:
        basis += ", and no page here has the name you searched"
    picks = ordered[:top]

    # By id as well as name: six different pages can carry one name.
    pages = {}
    for a in ordered:
        name = a.get("pageName") or "(unnamed page)"
        page = pages.setdefault((name, str(a.get("pageId"))), {
            "name": name, "ads": 0, "named": group(a) < 2, "mostSeen": most_seen_link(a)})
        page["ads"] += 1

    return {
        "total": len(ads),
        "signalAlive": signal_alive,
        "withSignal": len(usable),
        "basis": basis,
        "picks": picks,
        "pages": sorted(pages.values(), key=lambda p: (not p["named"], -p["ads"])),
        "query": data.get("query"),
        "mediaType": data.get("mediaType"),
    }


def describe(ad: dict) -> str:
    bits = []
    if ad.get("startDate"):
        bits.append(f"live since {ad['startDate']}")
    cc = ad.get("collationCount")
    if cc not in NO_SIGNAL:
        bits.append(f"{cc} copies")
    if ad.get("isActive") is False:
        bits.append("no longer running")
    return ", ".join(bits) or "no dates reported"


def main() -> int:
    p = argparse.ArgumentParser(
        description="Order a competitor sweep and state the basis.")
    p.add_argument("sweep", type=Path, help="the sweep.json written in step 3")
    p.add_argument("--top", type=int, default=DEFAULT_TOP,
                   help=f"how many to name (default {DEFAULT_TOP})")
    p.add_argument("--json", action="store_true",
                   help="machine-readable, for a caller that formats its own")
    args = p.parse_args()

    data = load(args.sweep)
    r = rank(data, args.top)

    if args.json:
        print(json.dumps(r, indent=2))
        return 2 if r["total"] == 0 else 0

    if r["total"] == 0:
        # A charged, correct result. Say it in one line and stop -- this is the
        # rule the skill exists to hold, so the script must not dress it up.
        print(f"No live ads for {r['query']!r} in {r['mediaType']} right now.")
        print("This sweep was charged and this is the answer. Do not re-run it.")
        return 2

    # The sample claim goes first: it is stronger than anything computed below.
    print(f"{r['total']} ads, and all {r['total']} are among Meta's "
          f"highest-impression ads for this query.")
    print("(No number of views comes with them. An ad shown in the EU or the UK says on "
          "its own Ad Library page how many people it reached.)")
    print()

    print(f"Top {len(r['picks'])} by {r['basis']}:")
    for i, ad in enumerate(r["picks"], 1):
        print(f"  {i}. {ad.get('pageName') or '(unnamed page)'} — {describe(ad)}")
        print(f"     {ad.get('adLibraryUrl') or '(no library url)'}")

    print()
    print("Pages running these — read them before you clone; a third party "
          "running the brand's creative is signal, a same-name stranger is "
          "not the brand:")
    any_named = any(page["named"] for page in r["pages"])
    for page in r["pages"]:
        print(f"  {page['ads']:3d}  {page['name']}")
        # When no page carries the name, any of them may be the brand, so all get a link.
        if page["mostSeen"] and (page["named"] or not any_named):
            print(f"       most seen first: {page['mostSeen']}")
    print()
    print("A link opens Meta's own public list of that page. The films and pictures on its "
          "first five places are the ones the page shows the most. On a page with 20 live ads "
          "or more, that is a far better sign of a winner than copies or age. Skip any marked "
          "\"This ad has multiple versions\".")

    print()
    print("That is metadata, not craft. Nobody has watched these ads.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
