#!/usr/bin/env python3
"""Reads a Muse Video 2 film request beside its script, before a credit is spent.

  python3 check-film-request.py --script script.txt --request request.txt
          [--pictures 2] [--cuts 4] [--words 64] [--example croissant-hair]

Each fault here spoils a film that is already paid for: a line that was lost or changed, more
words than the seconds hold, seconds that do not run on, an end on a spoken word, a fifth cut, a
word that makes the model whisper, a picture that is named and not sent. It calls nothing and
spends nothing.

  exit 0  nothing found: it gives the seconds to send, and the order of the pictures
  exit 1  one line for each fault: mend only that, then run it again
  exit 2  a file is missing, or the script cannot be read: it names the row
"""

import argparse
import math
import re
import sys
import unicodedata
from pathlib import Path

LETTERS_MAX = 3900
WORDS_MAX = 64
WORDS_A_SECOND = 4  # the fastest moment of our own twelve ads has 3.6
QUIET_END = 0.8  # the shortest end of our own twelve has 0.9
SECONDS = (4, 26)
RESTED = "While talking, the face is rested and at ease: eyes awake, brows level, forehead smooth."
SAME_FACE = "Do not redesign, beautify or change the face."
HUSH = re.compile(
    r"(?<!\w)(quiet(?:er|est|ly)?|soft(?:er|est|ly)?|low|lower(?= (?:voice|volume|tone)\b)|whisper\w*|hushed|husky|gentl(?:e|er|y)"
    r"|raspy|murmur\w*|secret(?:ly|ive)?|under (?:his|her) breath)(?!\w)",
    re.I,
)
BEAT = re.compile(r"(\d+(?:\.\d+)?)\s*(?:to|–|-)\s*(\d+(?:\.\d+)?)\s*(?:s\b|seconds)")
HARD_CUT = re.compile(r"(?<!no )(?<!the )(?<!one )(?<!each )(?<!every )\bhard cut\b(?!s)", re.I)
OTHER_CUT = re.compile(r"(?:^|\n|[.!?:] )[ \t]*cut(?=\.\s|\s+to\b)", re.I)
MARKS = '"“”„«»'
QUOTED = re.compile(r'"[^"\n]*"|“[^“”\n]*”|„[^„“\n]*“|«[^«»\n]*»')
# A script's own labels, in the five languages we write in: what follows them is never said.
NOT_SAID = re.compile(
    r"^(?:title|t[ií]tulo|titre|titel|length|duraci[oó]n|dura[cç][aã]o|dur[ée]e|l[äa]nge|dauer"
    r"|seen|se ve|vemos|visto|v[êe]-se|on voit|vu|man sieht|zu sehen|gesehen)\b",
    re.I,
)
SAID = re.compile(r'^[^":“„«\n]{1,60}:\s*["“„«](.+)["“”»]\s*$')

# What each of our own ads sells, and the cuts it may have. Its name never goes into another ad.
EXAMPLES = {
    "please-dont-tell-him": ("Bingo", 4),
    "croissant-hair": ("Pretzel", 4),
    "those-are-not-socks": ("Muddle", 4),
    "which-cup-is-mine": ("Manners", 7),
    "can-you-hear-me": ("Murmur", 4),
    "thats-my-husband": ("Pancake", 4),
    "you-only-ironed-the-front": ("Armchair", 4),
    "there-is-no-zero": ("Parsnip", 4),
    "are-you-the-chicken": ("Poster", 4),
    "i-drive-he-works": ("Gurgle", 4),
    "the-paint-is-innocent": ("Speckle", 4),
    "the-wrong-direction": ("Harbor", 4),
}


def same_words(text):
    """Small letters with one space for all that is no letter or number."""
    return re.sub(r"\W+", " ", text.lower()).strip()


def odd_marks(row):
    return sum(row.count(mark) for mark in MARKS) % 2 == 1


def spoken_lines(script):
    """The lines somebody says, and the first row with a quote that cannot be read as one."""
    out = []
    for number, row in enumerate(script.replace("**", "").splitlines(), 1):
        row = row.strip()
        if NOT_SAID.match(row) or not any(mark in row for mark in MARKS):
            continue
        said = SAID.match(row)
        if not said or odd_marks(row):
            return out, f'row {number} of the script has a quote and is no whole spoken line: {row[:60]}'
        out.append(re.sub(f"[{MARKS}]", "'", said.group(1)).strip())
    return out, None


def quotes(text):
    return [said[1:-1] for said in QUOTED.findall(text) if same_words(said)]


def moments(request, bare):
    """Each moment as (from, to, what is said in it), and the text before the first one."""
    found = []
    for beat in BEAT.finditer(bare):
        row = bare[bare.rfind("\n", 0, beat.start()) + 1:beat.start()]
        if len(row) <= 24 or re.match(r"[)\]*\s]*:", bare[beat.end():]):
            found.append(beat)
    ends = [beat.start() for beat in found[1:]] + [len(request)]
    beats = [(float(b.group(1)), float(b.group(2)), quotes(request[b.end():end])) for b, end in zip(found, ends)]
    return beats, bare[:found[0].start()] if found else bare


def faults(request, lines, pictures, cuts_most, words_most):
    out, notes = [], []
    bare = QUOTED.sub(lambda m: " " * len(m.group(0)), request)
    flat = " ".join(request.split())

    open_row = next((row.strip() for row in request.splitlines() if odd_marks(row)), None)
    had, has = [same_words(x) for x in lines], [same_words(x) for x in quotes(request)]
    if open_row:
        out.append(f"a quote is opened and not closed on its row: {open_row[:60]} ... Keep each spoken line on one row")
    elif " ".join(had) != " ".join(has):
        whole, said = " ".join(has), " ".join(had)
        what = [f'not there as it was approved: "{x}"' for x, y in zip(lines, had) if y not in whole]
        what += [f'nobody approved: "{x}"' for x in has if x not in said]
        out.append("the spoken lines are not the script's, word for word and in its order: "
                   + ("; ".join(what) or "their order changed, or one stands there twice (a name on a label has no quotes)"))
    if re.search("[“”„«»]", request):
        out.append('it has curly quotes: the model speaks what stands in straight ones ("...")')
    words = sum(len(x.split()) for x in lines)
    if words > words_most:
        out.append(f"it has {words} spoken words and {words_most} are the most, because past that this model mixes "
                   "up the lines: ask them which line can go (--words, when they want every one)")
    if len(request) > LETTERS_MAX:
        out.append(f"it has {len(request):,} characters: stop at 3,900, because the model takes 4,000")

    cuts = len(HARD_CUT.findall(bare))
    if OTHER_CUT.search(bare):
        out.append('it says "Cut": write "Hard cut.", the words that were tested')
    if cuts > cuts_most:
        out.append(f"it has {cuts} hard cuts and {cuts_most} are the most, because later ones come late: "
                   "a phone that steps closer inside a shot does the rest")

    beats, opening = moments(request, bare)
    end = beats[-1][1] if beats else 0.0
    if not beats:
        out.append('it has no seconds: write each moment as "0.0 to 2.4 s: ..."')
    else:
        holes = [f"{a[1]:g} and {b[0]:g}" for a, b in zip(beats, beats[1:]) if abs(a[1] - b[0]) > 0.01]
        holes += [f"{a:g} and {b:g}" for a, b, _ in beats if b <= a]
        if holes:
            out.append("the seconds do not run on: " + ", ".join(holes))
        if beats[0][0] > 0.01:
            out.append(f"its first moment starts at {beats[0][0]:g} s: start at 0.0")
        for a, b, said in beats:
            count = sum(len(x.split()) for x in said)
            if b > a and count > WORDS_A_SECOND * (b - a) + 0.01:
                out.append(f"{a:g} to {b:g} s holds {count} words, and {WORDS_A_SECOND} a second is the most that fits: "
                           f"it needs about {math.ceil(count / 3 * 10) / 10:g} s, or fewer words")
        top = re.search(r"\b(\d+)(?:[ -]?seconds?| s)\b", opening)
        if abs(end - round(end)) > 0.01 or not SECONDS[0] <= end <= SECONDS[1]:
            out.append(f"it ends at {end:g} seconds: it must be a whole number, {SECONDS[0]} at least and "
                       f"{SECONDS[1]} at most, because in a longer one the model mixes up the lines")
        elif top and int(top.group(1)) != round(end):
            out.append(f"it says {top.group(1)} seconds at the top and its last moment ends at {round(end)}")
        if beats[-1][2]:
            out.append("it ends on a spoken line: add a last moment with no words, a second or more, "
                       "because a film that ends on its last word loses it")
        elif 0 < end - beats[-1][0] < QUIET_END:
            out.append(f"its last moment, the one with no words, has {end - beats[-1][0]:.1f} s: give it a full second, "
                       "because the last words often come late")

    for sentence in (RESTED, SAME_FACE):
        if sentence not in flat:
            out.append(f'this sentence is missing, word for word: "{sentence}"')
    if "Real phone footage" not in flat:
        out.append('the sentence that begins "Real phone footage" is missing')

    for m in HUSH.finditer(bare):
        if m.group(0).isupper():
            notes.append(f'"{m.group(0)}" stands on a label. When the film comes back whispered, look there first.')
            continue
        near = " ".join(request[max(0, m.start() - 40):m.end() + 25].split())
        out.append(f'the word "{m.group(0)}" ("... {near} ...") makes this model whisper: say it with another word '
                   "(a name on a label is written in capitals)")

    named = sorted(set(re.findall(r"@Image\d+", request)))
    sent = [f"@Image{i + 1}" for i in range(pictures)]
    if named != sorted(sent):
        out.append(f"it names {', '.join(named) or 'no picture'}, and {', '.join(sent) or 'no picture'} "
                   "will be sent: name each picture you send, and no other (--pictures)")
    return out, notes, f"{round(end)} seconds, {words} spoken words, {len(request):,} characters, {cuts} hard cuts"


def what_it_shows(request, number):
    """The words around a picture's first mention: whose picture has to be sent in that place."""
    for piece in re.split(r"(?<=[.;])\s+", " ".join(request.split())):
        at = re.search(rf"@Image{number}(?!\d)", piece)
        if at:
            return piece[max(0, at.start() - 50):at.end() + 40].strip()
    return ""


def main():
    p = argparse.ArgumentParser(description="Check a film request beside its script. Spends nothing.")
    p.add_argument("--script", required=True)
    p.add_argument("--request", required=True)
    p.add_argument("--pictures", type=int, default=2, help="how many pictures you send (default 2)")
    p.add_argument("--cuts", type=int, help="the most hard cuts (default 4, or the example's own)")
    p.add_argument("--words", type=int, default=WORDS_MAX, help=f"the most spoken words (default {WORDS_MAX})")
    p.add_argument("--example", choices=sorted(EXAMPLES), help="the ad it was made from")
    a = p.parse_args()
    try:
        script, request = (unicodedata.normalize("NFC", Path(f).read_text(encoding="utf-8")) for f in (a.script, a.request))
    except OSError as err:
        print(f"cannot read {err.filename}: {err.strerror}", file=sys.stderr)
        return 2
    lines, unread = spoken_lines(script)
    if unread or not lines:
        print(f'{unread or "the script has no spoken line"}\nEach one stands alone on one row:  Says: "..."', file=sys.stderr)
        return 2
    request = request.strip()
    brand, own_cuts = EXAMPLES.get(a.example, (None, 4))
    found, notes, sizes = faults(request, lines, a.pictures, a.cuts if a.cuts is not None else own_cuts, a.words)
    if brand and re.search(rf"(?<!\w)(?:{brand}|{brand.upper()})(?!\w)", script + "\n" + request):
        notes.append(f'"{brand}" is what our own ad sells. Take it out, unless it is their name too.')
    for fault in found:
        print(f"- {fault}")
    for note in notes:
        print(f"note: {note}")
    if found:
        return 1
    print(f"ready: {sizes}. Send durationSeconds {sizes.split()[0]}.")
    for i in range(a.pictures):
        print(f'picture {i + 1}: "{what_it_shows(request, i + 1)}"')
    return 0


if __name__ == "__main__":
    sys.exit(main())
