#!/usr/bin/env bash
# Unit tests for rank-ads.py. Spends nothing, touches no network.
#
# Every case is a real property the prose version was asked to hold and could
# only hold when the model was paying attention. Two were measured live. R1:
# collationCount came back 1 or null on every row of a real sweep, so the field
# the ordering nominally leads on contributed nothing. R14: on seven real sweeps
# for a shop's name, three opened on another company's ad.
set -uo pipefail
cd "$(dirname "$0")/.."

R=./scripts/rank-ads.py
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

pass=0; fail=0
ok()  { printf '  ok    %-5s %s\n' "$1" "$2"; pass=$((pass+1)); }
bad() { printf '  FAIL  %-5s %s\n' "$1" "$2"; fail=$((fail+1)); }
want(){ if [ "$2" = "$3" ]; then ok "$1" "$4"; else bad "$1" "$4 (want '$3', got '$2')"; fi }
has() { if grep -qi -- "$2" "$3"; then ok "$1" "$4"; else bad "$1" "$4"; fi }
hasnt(){ if grep -qi -- "$2" "$3"; then bad "$1" "$4"; else ok "$1" "$4"; fi }

echo "rank-ads tests"

# The rows of a corpus stand the way the API sends them: most copies first, then
# newest. That is the shape rank-ads.py reads as "Meta's order is gone".

# A corpus where collationCount is 1 or null on every row -- the measured case.
cat > "$WORK/dead.json" <<'JSON'
{"query":"ugc tool","mediaType":"video","ads":[
 {"adArchiveId":"1","pageName":"Arcads AI","pageId":"101","collationCount":1,"startDate":"2026-05-27","adLibraryUrl":"https://x/1","isActive":true},
 {"adArchiveId":"3","pageName":"Creatify","pageId":"102","collationCount":1,"startDate":"2026-04-10","adLibraryUrl":"https://x/3","isActive":true},
 {"adArchiveId":"4","pageName":"Creatify","pageId":"102","collationCount":null,"startDate":"2026-07-01","adLibraryUrl":"https://x/4","isActive":true},
 {"adArchiveId":"2","pageName":"Mr. Paid Social","pageId":"103","collationCount":null,"startDate":"2026-02-18","adLibraryUrl":"https://x/2","isActive":true}]}
JSON

# A corpus where the signal is real, and where another page has the most copies.
cat > "$WORK/live.json" <<'JSON'
{"query":"https://www.brand.co.uk/shop","mediaType":"image","ads":[
 {"adArchiveId":"3","pageName":"Affiliate","pageId":"201","collationCount":12,"startDate":"2026-01-01","adLibraryUrl":"https://x/3"},
 {"adArchiveId":"4","pageName":"Bránd Official","pageId":"203","collationCount":8,"startDate":"2026-05-01","adLibraryUrl":"https://x/4"},
 {"adArchiveId":"2","pageName":"Bránd","pageId":"202","collationCount":7,"startDate":"2026-07-01","adLibraryUrl":"https://x/2"},
 {"adArchiveId":"1","pageName":"Bránd","pageId":"202","collationCount":3,"startDate":"2026-06-01","adLibraryUrl":"https://x/1"}]}
JSON

# A corpus that kept Meta's order, most seen first: neither copies nor dates sort it.
cat > "$WORK/meta.json" <<'JSON'
{"query":"ugc tool","mediaType":"video","ads":[
 {"adArchiveId":"1","pageName":"One","pageId":"1","collationCount":null,"startDate":"2026-06-01","adLibraryUrl":"https://x/1"},
 {"adArchiveId":"2","pageName":"Two","pageId":"2","collationCount":9,"startDate":"2026-01-01","adLibraryUrl":"https://x/2"},
 {"adArchiveId":"3","pageName":"Three","pageId":"javascript:alert(1)","collationCount":2,"startDate":"2026-07-01","adLibraryUrl":"https://x/3"},
 {"adArchiveId":"4","pageName":"Four","collationCount":4,"startDate":"2026-03-01","adLibraryUrl":"https://x/4"}]}
JSON

echo '{"query":"nobody","mediaType":"video","ads":[]}' > "$WORK/empty.json"

# R1 -- a dead signal is DETECTED, not assumed present. The prose version had to
# notice this by reading every row; here it is a computation.
$R "$WORK/dead.json" > "$WORK/dead.out" 2>&1
has R1 "run length only" "$WORK/dead.out" "an all-1/null corpus is called run length only"

# R1b -- and the basis line does not claim the number of copies as a basis.
hasnt R1b "number of copies, then run length" "$WORK/dead.out" "the dead basis is not recited"

# R2 -- with a real signal, the higher count goes first among one brand's ads.
$R "$WORK/live.json" > "$WORK/live.out" 2>&1
has R2 "1\. Bránd .*7 copies" "$WORK/live.out" "the higher number of copies goes first when the signal is alive"

# R3 -- with no other signal the longest-running goes first, and "run length only"
# is then true: a count of 1 used to stand before null, so an ad from April was
# named over one from February. The oldest is the LAST row in the file.
has R3 "1\. Mr. Paid Social" "$WORK/dead.out" "longest-running goes first when there is no other signal"

# R4 -- the SAMPLE claim leads, because it is the strongest honest statement.
has R4 "highest-impression" "$WORK/dead.out" "the impressions-selected sample is stated first"

# R5 -- and no impression NUMBER is ever printed. Meta does not publish one for
# commercial ads; a script with no such field cannot leak one.
hasnt R5 "impressions:" "$WORK/dead.out" "no impression figure is quoted"

# R6 -- an empty sweep is a charged, correct result. Exit 2 marks it as
# distinct from an error without turning it into one.
$R "$WORK/empty.json" > "$WORK/empty.out" 2>&1
want R6 "$?" "2" "an empty sweep exits 2, not 0 and not 1"
has R6b "do not re-run" "$WORK/empty.out" "an empty sweep says not to retry"

# R7 -- pages are surfaced so third parties can be told from the brand.
has R7 "Creatify" "$WORK/dead.out" "the page breakdown names who is running what"

# R8 -- the craft disclaimer survives. It is the line that keeps a metadata
# ordering from reading as an editorial verdict.
has R8 "not craft" "$WORK/dead.out" "the metadata-not-craft line is present"

# R9 -- a missing file fails with guidance, not a traceback.
$R "$WORK/nope.json" > "$WORK/miss.out" 2>&1
want R9 "$?" "1" "a missing file exits 1"
hasnt R9b "Traceback" "$WORK/miss.out" "a missing file does not print a traceback"

# R10 -- a response that is not a sweep is refused by shape, not by crashing
# halfway through formatting.
echo '{"nope":true}' > "$WORK/wrong.json"
$R "$WORK/wrong.json" > "$WORK/wrong.out" 2>&1
want R10 "$?" "1" "a non-sweep payload is refused"

# R11 -- --json is machine-readable and carries the flag a caller branches on.
$R "$WORK/dead.json" --json > "$WORK/j.out" 2>&1
python3 -c "
import json,sys
d=json.load(open('$WORK/j.out'))
sys.exit(0 if d['signalAlive'] is False and d['total']==4 else 1)" \
  && ok R11 "--json carries signalAlive and the count" \
  || bad R11 "--json shape is wrong"

# R12 -- --top is honoured rather than always printing three.
$R "$WORK/dead.json" --top 2 > "$WORK/two.out" 2>&1
want R12 "$(grep -c '^  [0-9]\.' "$WORK/two.out")" "2" "--top N names exactly N"

# R13 -- a list that kept Meta's order is left alone. Sorting it again is how the
# most seen ads got lost: it is the best sign there is, and copies are a weak one.
$R "$WORK/meta.json" > "$WORK/meta.out" 2>&1
want R13 "$(grep -oE '^  [0-9]\. [A-Z][a-z]+' "$WORK/meta.out" | tr -d ' \n')" "1.One2.Two3.Three4.Four" "Meta's own order is kept"
has  R13b "Meta's own order" "$WORK/meta.out" "and the basis says that it is Meta's"
hasnt R13c "Meta's own order" "$WORK/live.out" "a list sorted by copies is never called Meta's order"
sed -E 's/"collationCount":[0-9]+/"collationCount":null/' "$WORK/meta.json" > "$WORK/meta-null.json"
$R "$WORK/meta-null.json" > "$WORK/mn.out" 2>&1
has  R13d "1\. One" "$WORK/mn.out" "and it is kept when no ad has a count: the dates alone show it"

# R14 -- pages named like the search come first, the exact name before a longer one,
# and the other pages stay in the list.
want R14 "$(sed -nE 's/^  [0-9]\. (.*) — .*/\1/p' "$WORK/live.out" | paste -sd, -)" "Bránd,Bránd,Bránd Official,Affiliate" "pages with the searched name first, nobody taken out"
has   R14c "run length, with the pages named like your search on top" "$WORK/live.out" "and the basis says so"
has   R14d "no page here has the name you searched" "$WORK/dead.out" "and it says when no page has the name"

# R14b -- names as people type them, against pages as they are called. Addresses come
# in every shape; a stranger only stands behind.
python3 - <<'PY' && ok R14b "names, handles and addresses find their page" || bad R14b "a name or an address misses its page"
import importlib.util, sys
spec = importlib.util.spec_from_file_location("rank_ads", "scripts/rank-ads.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
wrong = [(page, typed, m.page_group(page, typed)) for page, typed, group in [
    ("Arcads AI", "arcads.ai", 0), ("Arcads AI", "@arcads_ai", 0), ("Creatify", "Creatify", 0),
    ("Creatify.mx", "Creatify", 1), ("Dr.Jart+ Korea", "Dr.Jart+", 1), ("資生堂", "資生堂", 0),
    ("Mira Glow", "https://www.miraglowup.com/", 1), ("Ñandú Café", "nandu cafe", 0),
    ("NIVEA", "Mira Glow", 2), ("Glow", "shop.miraglow.com.mx", 1), (None, "Creatify", 2),
    ("Lemon Shop", "On", 2), ("Up", "miraglowup.com", 2)]
    if m.page_group(page, typed) != group]
print(*wrong, sep="\n") if wrong else None
sys.exit(1 if wrong else 0)
PY

# R15 -- the link to Meta's own list, for pages with the searched name and no other. A page id is
# scraped, so anything but digits makes no link.
has   R15  "view_all_page_id=202" "$WORK/live.out" "a page with the searched name has its most-seen link"
hasnt R15b "view_all_page_id=201" "$WORK/live.out" "a page with another name has none"
has   R15d "sort_data\[mode\]=total_impressions&view_all" "$WORK/live.out" "and that list is sorted by the most seen"
hasnt R15c "javascript:" "$WORK/meta.out" "a page id that is not a number makes no link"

echo
echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
