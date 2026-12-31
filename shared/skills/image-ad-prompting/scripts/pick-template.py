#!/usr/bin/env python3
"""Pick still-ad templates for one shop, or show, list, search or lay out the whole library.

The library is one JSON line a template, each a finished ad for a made-up business. It is far too long to
read whole, and reading it whole is what makes every shop get the same three ads. This returns the few that
fit: made for that trade, for that day of the year, with what the person really has, each from another
family, and none this shop had before.

Usage:
  pick-template.py --trade clothes [--count 3] [--moment black-friday] [--has "price, review"] [--shop NAME]
                   (--trade takes several, with commas; --has "no photo" leaves out what shows the thing itself)
  pick-template.py --trade clothes --count 12 --short    twelve to choose from, a few lines each
  pick-template.py --show the-price-tag the-chat    whole recipes, by slug or title (--moment DAY: with that day's words)
  pick-template.py --list [--trade T] [--family F] [--moment M]
  pick-template.py --search "receipt"            finished ones, then ideas that are one line each
  pick-template.py --used the-chat --shop NAME   remember that this shop had it
  pick-template.py --gallery page.html [--trade T] [--moment M]
  add --json to any of the first four for a program

Exit codes: 0 printed, 1 the library is missing or broken, 2 a wrong word (the right ones are printed),
            3 nothing fits.
"""

from __future__ import annotations  # macOS ships Python 3.9, which cannot read "str | None" without it

import argparse
import datetime as dt
import difflib
import hashlib
import html
import json
import math
import re
import sys
import textwrap
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Fetched on its own, this file and the library lie in one folder; in the pack the library is next door.
LIBRARY = next((p for p in (HERE.parent / "library/templates.jsonl", HERE / "templates.jsonl") if p.exists()), HERE.parent / "library/templates.jsonl")
IDEAS = LIBRARY.parent / "ideas.jsonl"  # ideas nobody has written out yet, one line each
PICTURES = LIBRARY.parent / "pictures"
ROOT = next((p for p in HERE.parents if (p / "AGENTS.md").exists()), Path.cwd())
USED = ROOT / "logs" / "still-ad-templates-used.jsonl"

TRADES = {
    "health": "vitamins and health", "beauty": "creams, make-up, perfume", "hair": "hair", "clothes": "clothes and shoes",
    "jewellery": "jewellery, watches, bags", "home": "home, kitchen, cleaning", "gadgets": "gadgets, tools, car", "kids": "babies, children, toys, games",
    "pets": "pets", "food": "food and drink", "sport": "sport and gym", "law": "law, insurance, services for companies", "clinics": "clinics and salons",
    "repair": "repairs, building, garden, cleaning at home", "places": "restaurants, trips, events", "apps": "apps and software",
    "courses": "courses and coaching", "guides": "guides and e-books", "other": "anything else",
}
FAMILIES = "thing set offer compare proof person note place screen paper drawing joke words teach".split()
HAS = {
    "price": "", "old price": "", "deal": "a gift, a percentage, two for one, a free first call", "end date": "", "review": "", "number": "one they gave: sold, years, stars",
    "own photos": "of the place, the work, or people using it", "several products": "", "photo of a person": "", "before and after photos": "", "guarantee": "",
    "list of what is inside": "", "address or hours": "", "press": "", "event": "",
}
# One photo of the thing itself is what every ad starts from; "no photo" leaves out the ads that show the thing.
PLAIN = {"photo": "one of the thing itself, or a screenshot", "no photo": "they have none"}
# With one of these the first ad says it biggest. A bare price is none of them: it takes nothing off, and ads that
# only showed a price were no more often the ones many people saw.
DEAL = {"old price", "deal", "end date"}
MANY_SHOPS = 10
SHOWN_BESIDE = 6  # how many more are named under the ones picked
# Pairs of ads of one shop, one seen by many and one by few, say whether a kind of picture tends to be the
# one seen by many. Few pairs say little, so twenty made-up even ones stand beside the real ones.
EVEN_PAIRS = 20


def load(path: Path = LIBRARY) -> list[dict]:
    try:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, ValueError) as err:
        print(f"pick-template: cannot read {path}: {err}", file=sys.stderr)
        raise SystemExit(1)
    if not rows:
        print(f"pick-template: {path} is empty", file=sys.stderr)
        raise SystemExit(1)
    return rows


def load_ideas() -> list[dict]:
    try:
        return [json.loads(line) for line in IDEAS.read_text(encoding="utf-8").splitlines() if line.strip()]
    except (OSError, ValueError):
        return []


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text.lower().replace("’", "").replace("'", ""))
    return re.sub(r"[\W_]+", "-", "".join(c for c in text if not unicodedata.combining(c))).strip("-")


SALES = {"cyber-monday": "black-friday", "buen-fin": "black-friday", "cyber-days": "hot-sale"}  # days that share a pack


def day_key(text: str, moments: set) -> str:
    """The key of a day as the calendar or a person writes it: "Valentine's Day", "El Buen Fin", "Easter Sunday"."""
    key = norm(text)
    inside = [m for m in moments | set(SALES) if set(m.split("-")) <= set(key.split("-"))]
    if key not in moments and key not in SALES and len(inside) == 1:
        key = inside[0]
    return SALES.get(key, key)


def strength(t: dict, trade: set[str] | None) -> float:
    """How much stands behind a template. Shops of the same trade count most, then other shops, then the
    number of other collections that hold it: many collections repeat one another, so they count least."""
    seen = t.get("seen") or {}
    here = sum((seen.get("by") or {}).get(x, 0) for x in trade or ())
    ahead, behind = seen.get("ahead", 0), seen.get("behind", 0)
    lead = (ahead + EVEN_PAIRS / 2) / (ahead + behind + EVEN_PAIRS) - 0.5
    shops = seen.get("shops", 0) + seen.get("like", 0) / 4  # one form of a plain card stands behind the card itself
    return 2 * math.log2(1 + here) + math.log2(1 + shops) + 0.4 * math.log2(1 + seen.get("collections", 0)) + 6 * lead


def used_by(shop: str) -> set[str]:
    try:
        lines = USED.read_text(encoding="utf-8").splitlines()
    except OSError:
        return set()
    out = set()
    for line in lines:
        try:
            row = json.loads(line)
        except ValueError:
            continue
        if row.get("shop") == norm(shop):
            out.add(row.get("slug"))
    return out


def day(t: dict, moment: str | None) -> dict | None:
    """What this template shows on that day, when it stands in the day's own pack."""
    return (t.get("days") or {}).get(moment) if moment else None


def fits(t: dict, trade: set[str] | None, moment: str | None) -> bool:
    if t["moment"] and t["moment"] != moment:
        return False  # a picture of one time of the year looks wrong at any other
    if not trade:
        return True
    d = day(t, moment)
    if d:
        return "all" in d["who"] or bool(trade & set(d["who"]))
    # An idea seen at a shop of this trade fits it, whatever its list says; a plain card shows a thing, so only its list counts.
    return "all" in t["fits"] or bool(trade & set(t["fits"])) or (not t.get("card") and bool(trade & set((t.get("seen") or {}).get("by") or {})))


def turn(t: dict, shop: str, weight: float) -> float:
    """This shop's own draw for a template: the heavier it is the likelier it comes first, and the same shop
    always draws the same. Sorting by strength alone would hand every shop of a trade the same three."""
    who = norm(shop) or dt.date.today().isoformat()  # no name given: at least not the same three every day
    draw = (int(hashlib.sha256(f"{who}/{t['slug']}".encode()).hexdigest()[:12], 16) + 1) / 2**48
    return math.log(draw) / weight


def choose(rows: list[dict], trade: set[str] | None, moment: str | None, has: set[str], count: int, shop: str, skip: set[str]) -> tuple[list[dict], list[dict]]:
    """The picked ones, and strong ones that wait for something. A set is one plain card (close to half of what
    shops are seen with has no trick at all), then, in turn, an idea that several shops are seen with and one
    that few have made yet, each another kind of picture. On a day of the year its own pack comes first."""
    pool = [t for t in rows if fits(t, trade, moment) and t["slug"] not in skip]
    if "no photo" in has:
        pool = [t for t in pool if not t.get("shows")]
    ready = [t for t in pool if all(n == "nothing" or n in has for n in t["needs"])]

    def weight(t: dict) -> float:
        d = day(t, moment)
        of_the_day = 2 ** (10 - (d["place"] - 1) / 6) if d else 2**5 if moment and t["moment"] == moment else 1
        # What the person gave is worth showing: a deal, a review or a number of their own beats a bare idea.
        return 2 ** (strength(t, trade) / 3) * 3 ** sum(n in has for n in t["needs"]) * of_the_day

    ready.sort(key=lambda t: (-turn(t, shop, weight(t)), t["slug"]))
    seen = lambda t: (t.get("seen") or {}).get("shops", 0) > 1
    cards, ideas = [t for t in ready if t.get("card")], [t for t in ready if not t.get("card")]
    if has & DEAL:
        # The deal is what the first one is for: a plain card built around it or an offer that many shops are
        # seen with, and where a trade has neither, any offer that several shops are seen with.
        about = lambda t: t["family"] == "offer" and bool((DEAL | {"price"}) & set(t["needs"]))
        many = lambda t: (t.get("seen") or {}).get("shops", 0) >= MANY_SHOPS
        built = [t for t in ready if about(t) and (t.get("card") or many(t))] or [t for t in ideas if about(t) and seen(t)]
        cards = built + [t for t in cards if t not in built]
    if moment:  # on a day of the year its own pack comes first, and a deal they gave stays on the first ad
        with_deal = [t for t in cards if has & DEAL and (DEAL | {"price"}) & set(t["needs"])]
        cards = [t for t in with_deal if of_day(t, moment)] or with_deal or [t for t in cards if of_day(t, moment)]
    picked: list[dict] = cards[:1 + count // 8] if count > 1 or has & DEAL else []
    first = len(picked)
    while len(picked) < count:
        want_seen = (len(picked) - first) % 2 == 0
        left = [t for t in ideas if t not in picked] or [t for t in cards if t not in picked]
        if not left:
            break
        other_family = lambda t: all(t["family"] != p["family"] for p in picked)
        other_look = lambda t: count > 5 or all(t["look"] != p["look"] for p in picked)
        right_kind = lambda t: moment or seen(t) == want_seen
        rules = (lambda t: right_kind(t) and other_family(t) and other_look(t), lambda t: right_kind(t) and other_family(t),
                 lambda t: other_family(t), lambda t: True)
        if moment:  # all of the day's own before anything from an ordinary day
            rules = tuple((lambda t, rule=rule: of_day(t, moment) and rule(t)) for rule in rules) + rules
        picked.append(next(t for rule in rules for t in left if rule(t)))
    waiting = sorted((t for t in pool if t not in ready), key=lambda t: (-weight(t), t["slug"]))
    return picked, waiting[:SHOWN_BESIDE]


def seen_line(t: dict) -> str:
    s = t.get("seen") or {}
    if s.get("shops", 0) > 1:
        trades = len(s.get("by") or {})
        return f"seen among the most shown ads of {s['shops']} shops in {trades} trade{'s' * (trades != 1)}"
    if s.get("shops") == 1:
        return "seen among the most shown ads of one shop"
    if s.get("like"):
        return f"one way to make a plain card that is among the most shown ads of {s['like']} shops"
    return f"offered by {s['collections']} other collections" if s.get("collections", 0) > 1 else "rare: nobody has shown yet how it does"


MADE_UP = "The shop is made up, and so is all that is said of it (name, prices, deal, numbers, reviews, guarantee): put theirs in its place, or leave it out."


def whole(t: dict, moment: str | None = None) -> str:
    wrap = lambda label, text: textwrap.fill(f"{label}: {text}", 110, subsequent_indent="  ", break_long_words=False, break_on_hyphens=False)
    lines = [f"## {t['title']}  ({t['slug']})", t["what"], "", wrap("Keep", t["keep"]), wrap("Needs", ", ".join(t["needs"]) + (f". Ask: {t['ask']}" if t["ask"] else "")),
             wrap("Other businesses", t["change"])]
    if t["not_for"]:
        lines.append(wrap("Not for", t["not_for"]))
    d = day(t, moment)
    if d:
        lines.append(wrap(f"On that day ({moment})", f"{d['how']} The words, for {d['for']}: \u201c{d['words']}\u201d"))
    lines += [wrap("Behind it", seen_line(t)), "", f"A finished one, for {t['for']}:", textwrap.fill(t["example"], 110, break_long_words=False, break_on_hyphens=False), "", textwrap.fill(MADE_UP, 110)]
    return "\n".join(lines)


def brief(t: dict, moment: str | None = None) -> str:
    """Enough to choose by: what the picture is, what makes it work, what it needs."""
    d = day(t, moment)
    text = f"{t['title']} ({t['slug']}): {d['how'] if d else t['what']} Keep: {t['keep']}"
    if t["needs"] != ["nothing"]:
        text += f" Needs: {', '.join(t['needs'])}."
    if t["not_for"]:
        text += f" Not for: {t['not_for']}"
    return textwrap.fill(f"- {text} [{seen_line(t)}]", 110, subsequent_indent="  ", break_long_words=False, break_on_hyphens=False)


def short(t: dict, moment: str | None = None) -> str:
    d = day(t, moment)
    notes = ([] if t["needs"] == ["nothing"] else [f"needs: {', '.join(t['needs'])}"]) + ([f"not for: {t['not_for'].rstrip('.')}"] if t["not_for"] else [])
    note = f"  [{'; '.join(notes)}]" if notes else ""
    if d:
        return f"{t['title']} ({t['slug']}), for {d['for']}: {d['how']} \u201c{d['words']}\u201d{note}"
    return f"{t['title']} ({t['slug']}): {t['what']}{note}"


def find(rows: list[dict], name: str) -> dict | None:
    key = norm(name)
    return next((t for t in rows if t["slug"] == key), None) or next((t for t in rows if norm(t["title"]) == key), None)


def of_day(t: dict, moment: str) -> bool:
    return t["moment"] == moment or bool(day(t, moment))


def in_order(rows: list[dict], trade: set[str] | None, moment: str | None) -> list[dict]:
    """A day's own pack first, in its order, then the rest by what stands behind them."""
    return sorted(rows, key=lambda t: ((day(t, moment) or {}).get("place", 999), -strength(t, trade), t["slug"]))


def ideas_in(text: str, count: int = 8) -> list[dict]:
    """Ideas in one line that hold those words, the best known first."""
    want = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2]
    hit = []
    for n, i in enumerate(load_ideas()):
        points = sum(3 * (w in i["title"].lower()) + (w in i["idea"].lower()) for w in want)
        if points:
            hit.append((-points, n, i))
    return [i for _, _, i in sorted(hit, key=lambda x: x[:2])][:count]


def words_in(rows: list[dict], text: str) -> list[dict]:
    want = [w for w in re.findall(r"[a-z0-9]+", text.lower()) if len(w) > 2]
    hit = []
    for t in rows:
        title, rest = t["title"].lower(), f"{t['what']} {t['keep']} {t['change']}".lower()
        points = sum(3 * (w in title) + (w in rest) for w in want)
        if points:
            hit.append((points, strength(t, None), t))
    return [t for _, _, t in sorted(hit, key=lambda x: (-x[0], -x[1], x[2]["slug"]))]


PAGE = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ideas for a still ad</title><style>
:root{color-scheme:light dark;--bg:#fff;--fg:#17140e;--muted:#6b5d4c;--soft:#f6f6f8;--line:#e8e8ec}
@media(prefers-color-scheme:dark){:root{--bg:#17161e;--fg:#fafafa;--muted:#a9a3b5;--soft:#23212b;--line:#302e38}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.45 system-ui,sans-serif}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:16px 24px;z-index:2}
h1{font-size:22px;margin:0 0 10px}select,input{font:inherit;color:inherit;background:var(--soft);border:1px solid var(--line);border-radius:10px;padding:9px 12px;margin:0 8px 8px 0;max-width:100%}
input{min-width:220px}#n{color:var(--muted)}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px;padding:20px 24px 60px}
article{border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column;background:var(--bg)}
article img{width:100%;aspect-ratio:4/5;object-fit:cover;background:var(--soft);display:block}article div{padding:13px 15px 15px;display:flex;flex-direction:column;gap:7px;flex:1}
h2{font-size:17px;margin:0}p{margin:0}.m{color:var(--muted);font-size:14px}button{margin-top:auto;font:inherit;font-weight:600;border:0;border-radius:10px;padding:10px;background:var(--fg);color:var(--bg);cursor:pointer}
details{padding:0 24px 60px;max-width:900px}summary{cursor:pointer;font-weight:600;padding:12px 0}details p{padding:9px 0;border-top:1px solid var(--line)}
</style><header><h1>Ideas for a still ad</h1><select id="t"><option value="">Every business</option>TRADES</select><select id="m"><option value="">Any day</option>MOMENTS</select>
<input id="q" placeholder="Search" type="search"> <span id="n"></span></header><main>CARDS</main>MORE<script>
const a=[...document.querySelectorAll('article')],$=i=>document.getElementById(i),o=a.filter(c=>c.dataset.o=='1').length;function go(){const t=$('t').value,m=$('m').value,q=$('q').value.toLowerCase();let n=0;
for(const c of a){const ok=(!t||c.dataset.t=='all'||c.dataset.t.split(' ').includes(t))&&(m?c.dataset.m.split(' ').includes(m):c.dataset.o=='0')&&(!q||c.textContent.toLowerCase().includes(q));c.style.display=ok?'':'none';n+=ok;let d=0;for(const x of c.querySelectorAll('[data-d]')){x.hidden=x.dataset.d!=m;d+=!x.hidden}c.querySelector('.w').hidden=d>0}
$('n').textContent=n+(n==1?' idea':' ideas')+(m||q||t||!o?'':', '+o+' more under their own day of the year');for(const r of document.querySelectorAll('details p'))r.style.display=!q||r.textContent.toLowerCase().includes(q)?'':'none'}for(const i of['t','m','q'])$(i).oninput=go;go();
document.querySelector('main').onclick=async e=>{const b=e.target.closest('button');if(!b)return;const d=$('m'),w=b.dataset.c+(d.value?' It is for '+d.options[d.selectedIndex].text+' ('+d.value+').':'');try{await navigator.clipboard.writeText(w);b.textContent='Copied. Paste it to your AI'}catch{b.textContent=w}}
</script></html>"""


def day_name(moment: str) -> str:
    """mothers-day is Mother's day to whoever reads the page."""
    return re.sub(r"\b(mother|father|women|children|valentine)s\b", r"\1's", moment.replace("-", " ")).capitalize()


def gallery(rows: list[dict], out: Path, trade: str = "", moment: str = "") -> int:
    e = html.escape
    cards, moments = [], sorted({t["moment"] for t in rows if t["moment"]} | {m for t in rows for m in t.get("days") or {}})
    for t in sorted(rows, key=lambda t: (-strength(t, None), t["slug"])):
        pic = PICTURES / f"{t['slug']}.jpg"
        src = pic.resolve().as_uri() if pic.exists() else t.get("picture", "")
        days = " ".join(sorted(set(t.get("days") or {}) | ({t["moment"]} - {""})))
        trades = "all" if t["fits"] == ["all"] else " ".join(sorted(set(t["fits"]) | set((t.get("seen") or {}).get("by") or {})))
        needs = "" if t["needs"] == ["nothing"] else f'<p class="m">You need: {e(", ".join(t["needs"]))}</p>'
        of_days = "".join(f'<p data-d="{m}" hidden>{e(d["how"])} “{e(d["words"])}”</p>' for m, d in t["days"].items())
        ask = e("Make the still ad “{title}” ({slug}) for what I sell.".format(**t))
        cards.append(f'<article data-t="{e(trades)}" data-m="{e(days)}" data-o="{int(bool(t["moment"]))}">' + (f'<img loading="lazy" alt="" src="{e(src)}">' if src else "")
                     + f'<div><h2>{e(t["title"])}</h2><p class="w">{e(t["what"])}</p>{of_days}<p class="m">{e(seen_line(t)[0].upper() + seen_line(t)[1:])}</p>{needs}'
                     f'<button data-c="{ask}">Use this one</button></div></article>')
    page = PAGE.replace("TRADES", "".join(f'<option value="{k}"{" selected" * (k == trade)}>{e(v[0].upper() + v[1:])}</option>' for k, v in TRADES.items()))
    page = page.replace("MOMENTS", "".join(f'<option value="{m}"{" selected" * (m == moment)}>{e(day_name(m))}</option>' for m in moments)).replace("CARDS", "".join(cards))
    ideas = load_ideas()
    page = page.replace("MORE", f'<details><summary>{len(ideas):,} more ideas, one line each</summary>' + "".join(f'<p><b>{e(i["title"])}.</b> {e(i["idea"])}</p>' for i in ideas) + "</details>" if ideas else "")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"{len(rows)} ideas on {out.resolve().as_uri()}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--trade")
    p.add_argument("--moment")
    p.add_argument("--family")
    p.add_argument("--has", default="")
    p.add_argument("--count", type=int, default=3)
    p.add_argument("--shop", default="")
    p.add_argument("--skip", default="")
    p.add_argument("--short", action="store_true")
    p.add_argument("--show", nargs="+")
    p.add_argument("--list", action="store_true")
    p.add_argument("--search")
    p.add_argument("--used", nargs="+")
    p.add_argument("--gallery")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    rows = load()
    moments = {t["moment"] for t in rows if t["moment"]} | {k for t in rows for k in t.get("days", {})}
    if a.moment:
        a.moment = day_key(a.moment, moments)
    a.family = a.family and a.family.strip().lower()
    several = lambda text: {w.strip().lower() for w in (text or "").split(",") if w.strip()}
    has, trade = several(a.has), several(a.trade)
    wrong = []  # all of them at once, so that one more run is enough
    told = lambda words: [f"{k} ({v})" if v else k for k, v in words.items()]
    for word, values, allowed in (("--trade", trade, told(TRADES)), ("--has", has, told(HAS | PLAIN)), ("--family", several(a.family), FAMILIES), ("--moment", several(a.moment), sorted(moments))):
        off = values - {x.split(" (")[0] for x in allowed}
        if off:
            wrong.append(f"pick-template: {word} {', '.join(sorted(off))} is none of: {'; '.join(allowed)}")
    if wrong:
        print("\n".join(wrong), file=sys.stderr)
        return 2
    if not 1 <= a.count <= 30:
        print("pick-template: --count goes from 1 to 30", file=sys.stderr)
        return 2

    if a.show or a.used:
        names = a.show or a.used
        got = [(n, find(rows, n)) for n in names]
        missing = [n for n, t in got if not t]
        if missing:
            near = [s for n in missing for s in difflib.get_close_matches(norm(n), [t["slug"] for t in rows], 2)]
            near += [t["slug"] for n in missing for t in words_in(rows, n)[:3] if t["slug"] not in near]
            print(f"pick-template: no idea called {', '.join(missing)}" + (f"; near it: {', '.join(near)}" if near else ""), file=sys.stderr)
            return 2
        if a.used:
            if not a.shop:
                print("pick-template: --used needs --shop NAME", file=sys.stderr)
                return 2
            USED.parent.mkdir(parents=True, exist_ok=True)
            with USED.open("a", encoding="utf-8") as f:
                for _, t in got:
                    f.write(json.dumps(dict(shop=norm(a.shop), slug=t["slug"], day=dt.date.today().isoformat())) + "\n")
            print(f"{a.shop} had: {', '.join(t['slug'] for _, t in got)}")
            return 0
        print(json.dumps([t for _, t in got], ensure_ascii=False) if a.json else "\n\n".join(whole(t, a.moment) for _, t in got))
        return 0

    if a.search is not None or a.list or a.gallery:
        some = words_in(rows, a.search) if a.search is not None else rows
        more = ideas_in(a.search) if a.search is not None else []
        some = [t for t in some if (not trade or fits(t, trade, a.moment or t["moment"])) and (not a.moment or of_day(t, a.moment)) and (not a.family or t["family"] == a.family)]
        some = some[:20] if a.search is not None else some  # cut after the filters, not before
        if not some and not more:
            print("pick-template: nothing fits those words. The library is in English: try the English word, or a plainer one. A whiteboard, a Slack chat and other forms stand among the 40 by number: prompting/prompt-library.md", file=sys.stderr)
            return 3
        if a.gallery and Path(a.gallery).is_dir():
            a.gallery = str(Path(a.gallery) / "page.html")
        if a.gallery:
            return gallery(some, Path(a.gallery), "".join(trade) if len(trade) == 1 else "", a.moment or "")
        if a.search is None:
            some = in_order(some, trade, a.moment)
        if a.json:
            print(json.dumps(dict(templates=some, ideas=more) if a.search is not None else some, ensure_ascii=False))
            return 0
        print("\n".join(short(t, a.moment) for t in some) + (f"\n\n{MADE_UP}" if a.moment and some else ""))
        if more:
            print("\nIdeas in one line, with no finished ad yet. Write one the way the finished ones are written:")
            print("\n".join(f"- {i['title']}: {i['idea']}" for i in more))
        return 0

    if not trade:
        print("pick-template: say what they sell with --trade: " + "; ".join(f"{k} ({v})" for k, v in TRADES.items()), file=sys.stderr)
        return 2
    skip = {norm(s) for s in a.skip.split(",") if s.strip()} | (used_by(a.shop) if a.shop else set())
    picked, waiting = choose(rows, trade, a.moment, has, a.count, a.shop, skip)
    if not picked:
        print("pick-template: nothing fits; try --count 1, another --trade, or --list", file=sys.stderr)
        return 3
    if a.json:
        print(json.dumps(dict(picked=picked, with_one_more_thing=waiting), ensure_ascii=False))
        return 0
    if a.short:
        print("\n".join(brief(t, a.moment) for t in picked) + "\n\nThe finished ad of one: --show <name>")
        return 0
    print("\n\n".join(whole(t, a.moment) for t in picked))
    if waiting:
        print("\n---\nStrong ones that wait for something they did not give:\n" + "\n".join(f"- {short(t)}" for t in waiting))
    return 0


if __name__ == "__main__":
    sys.exit(main())
