#!/usr/bin/env bash
# Tests for the library of still ads and the two scripts that read it. Spends nothing, touches no network.
#
# L1 to L8 read every line of the library and what the pages say of it: a template with a missing field, a
# word in the wrong form or no finished ad is found here and not by the person who asked for it. P1 to P16
# are the picker's promises: a plain card first, never two alike, nothing the person cannot fill, another set
# for another shop, a deal on the first ad, no drawn product for somebody without a photo, a day that brings
# its own ads. P0 reads the scripts with the Python of a Mac. M1 to M5 hold the calendar against known dates.
set -uo pipefail
cd "$(dirname "$0")/.."

S=shared/skills/image-ad-prompting/scripts
P="python3 $S/pick-template.py"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

pass=0; fail=0
ok()  { printf '  ok    %-5s %s\n' "$1" "$2"; pass=$((pass+1)); }
bad() { printf '  FAIL  %-5s %s\n' "$1" "$2"; fail=$((fail+1)); }
want(){ if [ "$2" = "$3" ]; then ok "$1" "$4"; else bad "$1" "$4 (want '$3', got '$2')"; fi }
has() { if grep -qF -- "$2" "$3"; then ok "$1" "$4"; else bad "$1" "$4"; fi }

echo "the Python that macOS ships"
old=""
for py in /usr/bin/python3 python3.9 python3; do
  if command -v "$py" >/dev/null && "$py" -c 'import sys; sys.exit(sys.version_info >= (3, 12))'; then old=$py; break; fi
done
if [ -z "$old" ]; then echo "  skip  P0    no Python older than 3.12 here"; else
  for f in $S/pick-template.py $S/ad-moments.py $S/check_library.py scripts/brand-context.py scripts/shop_look.py; do
    "$old" -c 'import sys; compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec")' "$f"; want P0 "$?" "0" "$(basename "$f") reads on $("$old" --version)"
  done
fi

echo "the library of still ads"
python3 - "$WORK/out" <<'PY'
import importlib.util, json, re, sys
spec = importlib.util.spec_from_file_location("p", "shared/skills/image-ad-prompting/scripts/pick-template.py")
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p)
rows = p.load(); bad = {k: [] for k in ("L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8")}
want = "slug title what keep needs ask example change not_for family look fits moment seen card days shows for".split()
for t in rows:
    s = t.get("slug", "?")
    if list(t) != want: bad["L1"].append(s); continue
    if t["family"] not in p.FAMILIES or not (t["fits"] == ["all"] or set(t["fits"]) <= set(p.TRADES)): bad["L2"].append(s)
    if not set(t["needs"]) <= set(p.HAS) | {"nothing"} or (len(t["needs"]) > 1 and "nothing" in t["needs"]): bad["L3"].append(s)
    words = len(t["example"].split())
    if not 70 <= words <= 200 or not t["example"].lstrip("A ").lower().startswith(("4:5", "flat 4:5")) and "4:5" not in t["example"][:90]: bad["L4"].append(s)
    if any(set(d) != {"place", "how", "words", "who", "for"} for d in t["days"].values()): bad["L5"].append(s)
    if not re.fullmatch(r"[^,(]+ \(made up\), .+", t["for"]): bad["L7"].append(s)
if len({t["slug"] for t in rows}) != len(rows) or len({t["title"].lower() for t in rows}) != len(rows): bad["L6"].append("a slug or a title stands twice")
# A page that promises 1,475 when the library holds another number is found here, whichever of them moved.
said = re.compile(r"\b(\d{1,3}[.,]\d{3}) (?:finished|ideas|still ads, each|to choose from|on a page)")
for name in "AGENTS.md shared/CLAUDE.md README.md docs/README.es.md scripts/setup.sh shared/skills/image-ad-prompting/OVERVIEW.md shared/skills/image-ad-prompting/library/README.md".split():
    told = said.findall(open(name, encoding="utf-8").read())
    if not told or any(int(re.sub(r"\D", "", n)) != len(rows) for n in told): bad["L8"].append(f"{name} says {', '.join(told) or 'nothing'}")
with open(sys.argv[1], "w") as f:
    for k, v in bad.items(): f.write(f"{k} {len(v)} {', '.join(v[:6])}\n")
    f.write(f"N {len(rows)}\n")
PY
names=("L1 every line has the same fields" "L2 its family and trades are ones the script knows" "L3 what it needs is on the list" \
       "L4 the finished ad is there, 4:5, 70 to 200 words" "L5 a day of the year has its picture and its words" "L6 no name stands twice" "L7 its shop is said to be made up" "L8 every page that says how many there are says it right")
for i in 1 2 3 4 5 6 7 8; do
  line=$(grep "^L$i " "$WORK/out"); n=$(echo "$line" | cut -d' ' -f2)
  if [ "$n" = "0" ]; then ok "L$i" "${names[$((i-1))]#* }"; else bad "L$i" "${names[$((i-1))]#* }: $line"; fi
done

echo "pick-template"
$P --trade clothes --has price --shop "Test One" > "$WORK/a"; want P1 "$?" "0" "three for a trade"
cat > "$WORK/pick.py" <<'PY'
# one load for all the draws below: the library is a long file
import importlib.util, sys
spec = importlib.util.spec_from_file_location("p", "shared/skills/image-ad-prompting/scripts/pick-template.py")
p = importlib.util.module_from_spec(spec); spec.loader.exec_module(p); rows = p.load(); w = sys.argv[1]
words = lambda text: {x.strip() for x in text.split(",") if x.strip()}
def run(trade, has="", shop="x", count=3, moment=None): return p.choose(rows, words(trade), moment, words(has), count, shop, set())[0]
goods = "health beauty hair clothes jewellery home gadgets kids pets food sport".split(); every = goods + "law clinics repair places apps courses guides other".split()
PY
cat "$WORK/pick.py" - > "$WORK/p1.py" <<'PY'
a = run("clothes", "price", "Test One"); r = {"P4": True, "P5": True}
r["P2"] = a[0]["card"] and not a[1]["card"] and not a[2]["card"]; r["P3"] = len({t["family"] for t in a}) == 3 and len({t["look"] for t in a}) == 3 and a[1]["seen"]["shops"] > 1
for q in (run(t) for t in every):
    if len(q) != 3: r["P4"] = False
    if any(n != "nothing" for x in q for n in x["needs"]): r["P5"] = False
r["P6"] = len({tuple(x["slug"] for x in run("clothes", "price", f"shop {i}")) for i in range(12)}) >= 10
open(w + "/p", "w").write("\n".join(f"{k} {int(bool(v))}" for k, v in r.items()))
PY
python3 "$WORK/p1.py" "$WORK"
want P2 "$(grep '^P2' "$WORK/p")" "P2 1" "a plain card first, then two with an idea"
want P3 "$(grep '^P3' "$WORK/p")" "P3 1" "three kinds, and the second one is seen at shops"
want P4 "$(grep '^P4' "$WORK/p")" "P4 1" "every trade gets three, with nothing given"
want P5 "$(grep '^P5' "$WORK/p")" "P5 1" "nothing is picked that they cannot fill"
want P6 "$(grep '^P6' "$WORK/p")" "P6 1" "twelve shops of one trade get at least ten different sets"
$P --trade shoes >/dev/null 2>"$WORK/err"; want P7 "$?" "2" "a wrong trade stops"
has P7b "clothes" "$WORK/err" "and prints the right ones"
$P --trade clothes --moment black-friday --shop x > "$WORK/bf"; want P8 "$?" "0" "a pack for a day"
has P8b "On that day (black-friday)" "$WORK/bf" "with what it shows on that day"
cat "$WORK/pick.py" - > "$WORK/p2.py" <<'PY'
first = [run(t, "price, deal", f"shop {i}")[0] for t in every for i in range(6)]
deal = all({"price", "deal"} & set(q["needs"]) and q["family"] == "offer" for q in first)
bare = all(len(q) == 3 and not any(x["shows"] for x in q) for q in (run(t, "no photo") for t in every))
two = {t["slug"] for t in run("food, places", count=30)}
ready = lambda t, m: [r for r in rows if p.of_day(r, m) and p.fits(r, words(t), m) and r["needs"] == ["nothing"]]
own = all(sum(p.of_day(q, m) for q in run(t, moment=m)) >= min(3, len(ready(t, m))) for t in every for m in ("mothers-day", "easter", "black-friday", "christmas"))
both = all((p.DEAL | {"price"}) & set(run(t, "price, deal", moment=m)[0]["needs"]) for t in goods for m in ("christmas", "black-friday", "back-to-school"))
s = importlib.util.spec_from_file_location("c", "shared/skills/image-ad-prompting/scripts/ad-moments.py"); c = importlib.util.module_from_spec(s); s.loader.exec_module(c)
keys = {r["moment"] for r in rows if r["moment"]} | {k for r in rows for k in r.get("days", {})}
named = all(p.day_key(m[1], keys) == p.day_key(m[0], keys) and p.day_key(m[0], keys) in keys for m in c.MOMENTS)
open(w + "/q", "w").write(f"P10 {int(deal)}\nP11 {int(bare)}\nP12 {int(len(two) == 30)}\nP14 {int(own)}\nP15 {int(both)}\nP16 {int(named)}\n")
PY
python3 "$WORK/p2.py" "$WORK"
want P10 "$(grep '^P10' "$WORK/q")" "P10 1" "with a deal, every trade gets an ad built around it first"
want P11 "$(grep '^P11' "$WORK/q")" "P11 1" "no photo: three ads that do not show the thing"
want P12 "$(grep '^P12' "$WORK/q")" "P12 1" "two trades at once"
want P14 "$(grep '^P14' "$WORK/q")" "P14 1" "for a day, that day's own ads come before any other"
want P15 "$(grep '^P15' "$WORK/q")" "P15 1" "a day and a deal: the first ad has the deal"
want P16 "$(grep '^P16' "$WORK/q")" "P16 1" "every day by the name the calendar prints"
$P --trade shoes --has "percent" >/dev/null 2>"$WORK/err2"; want P13 "$(grep -c 'none of' "$WORK/err2")" "2" "two wrong words are told in one go"
$P --search "receipt" > "$WORK/s"; has P8c "Ideas in one line" "$WORK/s" "a word finds the ideas in one line too"
$P --gallery "$WORK/g/page.html" >/dev/null; want P9 "$?" "0" "the page with all of them"
want P9b "$(grep -o '<article' "$WORK/g/page.html" | wc -l | tr -d ' ')" "$(grep '^N ' "$WORK/out" | cut -d' ' -f2)" "holds every one"

echo "ad-moments"
python3 $S/ad-moments.py --country GB --today 2027-02-01 --days 60 > "$WORK/gb"; want M1 "$?" "0" "the days ahead"
has M2 "2027-03-07" "$WORK/gb" "the UK's Mother's Day in 2027 is 7 March"
python3 $S/ad-moments.py --country ES --today 2027-04-10 --days 60 > "$WORK/es"; has M3 "2027-05-02" "$WORK/es" "Spain's is 2 May"
python3 $S/ad-moments.py --country US --today 2027-01-04 --days 20 > "$WORK/us"; has M4 "on now" "$WORK/us" "a sale that began last week is still named"
python3 $S/ad-moments.py --country BR --today 2028-06-01 --days 20 > "$WORK/br"; has M5 "2028-06-12" "$WORK/br" "Brazil's day for couples is always 12 June"

echo; echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
