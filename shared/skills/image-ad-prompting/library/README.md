# The library of still ads

`templates.jsonl` holds 1,475 finished still ads, one JSON object on each line. Each is a different idea, written
out as a whole ad for a made-up shop. It is for somebody who wants to choose, by trade or by day of the year, or
who names a form ("the receipt one"). **An open ask does not start here, and neither does one for a day:** they
get ideas of their own (Phase 3 of the image-ad skills), because the ads that began with a template came out behind
when we had both ways tried (AI readers, words only). **Do not read the file whole** either. It is long, and an AI that reads all of it gives every shop the same three. A script picks the
few that fit:

```bash
P=shared/skills/image-ad-prompting/scripts/pick-template.py
python3 $P --trade clothes --has "price, review" --shop "Their Shop"   # three whole ads
python3 $P --trade food --moment black-friday --shop "Their Shop"      # from the pack for a day
python3 $P --search receipt                                            # by a word, in English
python3 $P --show the-price-tag                                        # one, by name
python3 $P --gallery outputs/templates/page.html                       # all of them, to choose from
python3 shared/skills/image-ad-prompting/scripts/ad-moments.py --country ES   # which days come next
```

## Where they come from

In December 2026 we read 21,300 still ads and templates that anybody can look at: the public ad lists of shops, and
the open pages of 240 other template collections. Each was reduced to its idea in one line, and every idea
was counted once. About a third of all of it was a plain card (a photo, a line, a price); those are here too, as
27 cards. The idea is all that was taken: every shop, product, name, price and line in the library was written
for it, and no picture of anybody else is in it.

**Seen among the most shown ads of N shops** means: near the top of that shop's own public list, which
puts the ads that most people saw first. It says that a shop keeps paying to show such a picture. It does not say
that it sells more, and it is not a promise. *Offered by N other collections* means that no shop we looked at
was seen with it, but others offer it too. *Rare* means that nobody has shown yet how it does.

**`ideas.jsonl` is the rest:** 540 more ideas, one line each, with no finished ad yet. `--search` shows them under
the finished ones. Ask for one by its line, and it is written the way the finished ones are.

## One line

| Field | What it is |
|---|---|
| `slug`, `title`, `what` | its name, and what the picture is, for the owner of a shop |
| `keep` | what must stay when you make it for another shop, and what kills it |
| `needs`, `ask` | what the shop must really have, and the question that gets it |
| `example`, `for` | the finished ad: a whole request for a picture model, 4:5, with every place, size, colour and printed word |
| `change` | the same trick for two other businesses |
| `not_for` | who should leave it |
| `family`, `look` | what kind of picture it is; the script never gives two alike |
| `fits`, `moment` | the trades it suits, and the only time of the year it is right, when there is one |
| `seen` | the count above: shops by trade, other collections, and pairs of one shop's ads, one seen by many and one by few (`ahead`, `behind`) |
| `card` | a plain card, no trick |
| `days` | what it shows on a day of the year, and the words, when it is in that day's pack |

## Add one

Write the line in the same form, for a made-up shop, with nothing from a real ad but its idea. Search the shop's
name together with what it sells before you write it: a name that a real shop of that trade has is not made up. What
is read first is true by itself, and what the ad cannot do without stands in `needs` or `ask`. Then run
`./scripts/test-pick-template.sh`: it reads every line.
