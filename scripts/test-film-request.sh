#!/usr/bin/env bash
# Tests for make-ugc-ads/scripts/check-film-request.py. Spends nothing, touches no network.
#
# The script is the last thing that reads a film request before a person pays for it. So its
# own ads are its first test: every request here that we filmed as one film must pass, word
# for word as it was sent. Then one break for each fault that spoils a film, and then what a
# good request may hold, because a check that refuses good work makes an agent change it.
set -uo pipefail
cd "$(dirname "$0")/.."

C=./skills/make-ugc-ads/scripts/check-film-request.py
ADS=./skills/make-ugc-ads/references/ads
GUIDE=./shared/skills/muse-video-2/prompting/guide.md
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

pass=0; fail=0
ok()  { printf '  ok    %-4s %s\n' "$1" "$2"; pass=$((pass+1)); }
bad() { printf '  FAIL  %-4s %s\n' "$1" "$2"; fail=$((fail+1)); }

echo "film request tests"

# split <slug>: the first fenced block of the ad's file is its script, the second its request.
split() {
  python3 - "$ADS/$1.md" "$WORK/$1" <<'PY'
import re, sys
text = open(sys.argv[1], encoding="utf-8").read()
script, request = re.findall(r"```text\n(.*?)\n```", text, re.S)
open(sys.argv[2] + ".script", "w", encoding="utf-8").write(script)
open(sys.argv[2] + ".request", "w", encoding="utf-8").write(request)
PY
}

# F1 -- our own requests, as they were sent. The three that were filmed in parts are not one film.
# Three others say what is their own: a chicken with six cuts and 66 words (a new ad gets four and
# 64), an ad that sells no thing and so sends one picture, and 3,911 characters, sent before we
# kept a margin.
whole=0
for f in "$ADS"/*.md; do
  slug=$(basename "$f" .md); split "$slug"
  grep -q '^\[TAKE 1 of' "$WORK/$slug.request" && continue
  whole=$((whole+1)); own=(); faults=0
  case "$slug" in
    are-you-the-chicken) own=(--cuts 6 --words 66) ;;
    can-you-hear-me)     own=(--pictures 1) ;;
    there-is-no-zero)    faults=1 ;;
  esac
  "$C" --script "$WORK/$slug.script" --request "$WORK/$slug.request" --example "$slug" ${own[@]+"${own[@]}"} > "$WORK/$slug.out" 2>&1
  got=$(grep -c '^- ' "$WORK/$slug.out")
  if [ "$got" = "$faults" ] && { [ "$faults" = 0 ] || grep -q '3,911 characters' "$WORK/$slug.out"; }
  then ok F1 "$slug reads as it was filmed"
  else bad F1 "$slug: $(head -2 "$WORK/$slug.out")"; fi
done
[ "$whole" = 9 ] && ok F1 "nine whole requests were read" || bad F1 "read $whole whole requests, want 9"

# change <from> <to> <python that changes `t`>
change() {
  python3 - "$1" "$2" "$3" <<'PY'
import sys, unicodedata
t = open(sys.argv[1], encoding="utf-8").read(); before = t
scope = {"t": t, "unicodedata": unicodedata}; exec(sys.argv[3], scope)
assert scope["t"] != before, "the change changed nothing"
open(sys.argv[2], "w", encoding="utf-8").write(scope["t"])
PY
}

# breaks <id> <what> <python that changes `t`> <words the answer must hold> [more arguments]
S="$WORK/thats-my-husband.script"; R="$WORK/thats-my-husband.request"
breaks() {
  change "$R" "$WORK/broken" "$3" || { bad "$1" "$2"; return; }
  "$C" --script "$S" --request "$WORK/broken" "${@:5}" > "$WORK/broken.out" 2>&1
  if [ $? = 1 ] && grep -q -- "$4" "$WORK/broken.out"; then ok "$1" "$2"; else bad "$1" "$2: $(head -2 "$WORK/broken.out")"; fi
}
breaks F2 "a changed word in a spoken line"      't = t.replace("We have no neighbors.", "We have no neighbours here.")' 'not there as it was approved'
breaks F2 "a line that was lost"                 't = t.replace("\"We have no neighbors.\"", "nothing")' 'not there as it was approved: "We have no neighbors."'
breaks F2 "a line that is said twice"            't = t.replace("20.0 to 22.0 s: no words.", "20.0 to 22.0 s: \"We have no neighbors.\"")' 'in its order'
breaks F2 "a line that runs over two rows"       't = t.replace("We have no neighbors", "We have\nno neighbors")' 'not closed on its row'
breaks F2 "curly quotes"                         't = t.replace("\"We have no neighbors.\"", "“We have no neighbors.”")' 'curly quotes'
breaks F3 "a hole in the seconds"                't = t.replace("9.9 to 13.5 s", "10.4 to 13.5 s")' 'do not run on'
breaks F3 "a start at two seconds"               't = t.replace("0.0 to 3.6 s", "2.0 to 3.6 s")' 'start at 0.0'
breaks F3 "another number at the top"            't = t.replace("video of 22 seconds", "video of 18 seconds")' '18 seconds at the top'
breaks F4 "an end on a spoken word"              't = t.replace("18.4 to 20.0 s", "18.4 to 22.0 s"); t = "\n".join(x for x in t.splitlines() if not x.startswith("20.0 to 22.0 s"))' 'ends on a spoken line'
breaks F4 "the same, with the line one row down" 't = t.replace("18.4 to 20.0 s:", "18.4 to 22.0 s:\n"); t = "\n".join(x for x in t.splitlines() if not x.startswith("20.0 to 22.0 s"))' 'ends on a spoken line'
breaks F4 "an end with no rest"                  't = t.replace("18.4 to 20.0 s", "18.4 to 21.8 s").replace("20.0 to 22.0 s", "21.8 to 22.0 s")' 'give it a full second'
breaks F5 "a fifth hard cut"                     't = t.replace("\n17.4 to 18.4 s", "\nHard cut. 17.4 to 18.4 s")' '5 hard cuts and 4 are the most'
breaks F5 "a cut in other words"                 't = t.replace("\n17.4 to 18.4 s", "\nCut to: 17.4 to 18.4 s")' 'write "Hard cut."'
breaks F6 "a word that makes it whisper"         't = t.replace("a warm, clear, dry", "a warm, softer, dry")' 'makes this model whisper'
breaks F7 "a picture named and not sent"         't = t + "\n"' 'will be sent' --pictures 1
breaks F8 "more words than a moment holds"       't = t.replace("15.3 to 17.4 s", "15.3 to 16.3 s").replace("17.4 to 18.4 s", "16.3 to 18.4 s")' '4 a second is the most that fits'
breaks F8 "more words than the film holds"       't = t + "\n"' '52 spoken words and 40 are the most' --words 40
breaks F9 "more than the model reads"            't = t + " The sound of the lake." * 3' 'stop at 3,900'

# The guide's own example is what an agent copies first, so it passes, and so does what a good
# request may hold. passes <id> <what> <python that changes the request> <the same for its script>
python3 - "$GUIDE" "$WORK/guide" <<'PY'
import re, sys
request = re.search(r"```text\n(.*?)\n```", open(sys.argv[1], encoding="utf-8").read(), re.S).group(1)
open(sys.argv[2] + ".request", "w", encoding="utf-8").write(request)
said = re.findall(r'"([^"\n]+)"', request)
open(sys.argv[2] + ".script", "w", encoding="utf-8").write("TITLE: Marlo\n" + "".join(f'Seen: the kitchen.\nSays: "{x}"\n' for x in said))
PY
passes() {
  change "$WORK/guide.request" "$WORK/good" "$3" && change "$WORK/guide.script" "$WORK/good.script" "$4" || { bad "$1" "$2"; return; }
  if "$C" --script "$WORK/good.script" --request "$WORK/good" > "$WORK/good.out" 2>&1
  then ok "$1" "$2"; else bad "$1" "$2: $(head -2 "$WORK/good.out")"; fi
}
same='t = t + "\n"'
passes P1 "the guide's own example"              "$same" "$same"
grep -q '^picture 1: .*the bag in @Image1' "$WORK/good.out" && grep -q '^picture 2: .*the woman in @Image2' "$WORK/good.out" \
  && ok P1 "it says which picture goes first" || bad P1 "the pictures: $(tail -2 "$WORK/good.out")"
passes P2 "a whisper word on their label"        't = t.replace("MARLO on its front", "GENTLE MARLO on its front")' "$same"
passes P3 "seconds inside a spoken line"         't = t.replace("Now it", "In 3 to 5 seconds it")' 't = t.replace("Now it", "In 3 to 5 seconds it")'
passes P4 "a fixed sentence over two rows"       't = t.replace("eyes awake, brows", "eyes awake,\nbrows")' "$same"
passes P5 "an accent stored in two ways"         't = t.replace("breakfast", "café")' 't = unicodedata.normalize("NFD", t.replace("breakfast", "café"))'

# U -- a script line it cannot read must stop it: read past, a line lost in both would say ready.
change "$WORK/guide.script" "$WORK/cut.script" 't = t.replace("skip breakfast", "skip\nbreakfast")'
"$C" --script "$WORK/cut.script" --request "$WORK/guide.request" > "$WORK/cut.out" 2>&1
[ $? = 2 ] && grep -q 'row 3 of the script' "$WORK/cut.out" && ok U1 "a script line over two rows is named" || bad U1 "$(head -2 "$WORK/cut.out")"

echo; echo "  $pass passed, $fail failed"
[ "$fail" = 0 ]
