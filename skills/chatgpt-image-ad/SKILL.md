---
name: chatgpt-image-ad
metadata: {packVersion: 1.14.0}
description: >-
  Generate one or more standalone Meta image-ad creatives via ChatGPT Image (GPT Image 2.6, gpt-image-2.6-sunburst) through the Novoads API. Locks the model, auto-strips platform chrome, enforces edge-safe layouts and glyph-safety inside body text. Use when the user asks for a "gpt-image-2 ad", "GPT Image 2.6 ad", "ChatGPT Image ad", "Image 2 ad creative", "make a static image ad with GPT", or anchors on a need for typography-heavy / dense-text / UI-mimicry ad creatives (chat threads, comparison tables, fake search results, iOS dialogs, Slack snapshots, ChatGPT-conversation ads, Apple Notes lists). Also for image ads with no model named ("three image ads from this photo") and for the page of image ad templates. Also when one thing has to change in a finished picture: a word, the background, something taken out. Does NOT trigger on Nano Banana cues — use nano-banana-image-ad for those.
---

# chatgpt-image-ad

Generate one or more **standalone Meta ad image creatives** via Novoads' `POST /v1/images`
with `model: "gpt-image-2.6-sunburst"`. Hands the image paths off to your Meta-ad-builder skill — this
skill does not upload to Meta itself.

## If the `shared/` files are not on disk

Then this skill was installed on its own from skills.sh and the rest of the pack stayed behind. Fetch each missing file
from `https://raw.githubusercontent.com/novoads/agent-skills/main/<path>`, where `<path>` is one of
`shared/skills/image-ad-prompting/OVERVIEW.md`, `shared/skills/image-ad-prompting/prompting/prompt-library.md`,
`shared/skills/image-ad-prompting/library/README.md`, `shared/skills/image-ad-prompting/library/templates.jsonl`,
`shared/skills/image-ad-prompting/library/ideas.jsonl`, `shared/skills/image-ad-prompting/scripts/pick-template.py`,
`shared/skills/image-ad-prompting/scripts/ad-moments.py`, `scripts/brand-context.py`, `scripts/shop_look.py`,
`shared/skills/image-ad-prompting/prompting/safety-suffixes.md`,
`shared/skills/image-ad-prompting/prompting/template-format.md` and
`shared/skills/chatgpt-image-ad/prompting/guide.md`. Or take everything at once with `git clone
https://github.com/novoads/agent-skills.git`. That install has no `scripts/check-novoads-env.sh` either, so set
`NOVOADS_API_KEY` in the environment yourself and let the first call report the key. Some installers bring this page
alone: then `skills/chatgpt-image-ad/scripts/generate_image.py` comes the same way, and so do
`skills/nano-banana-image-ad/SKILL.md` and its script when a plan uses both, and `logs/README.md`.

## Read order

Paths below are **from the repo root**. This skill is copied into `.claude/skills/` and
`.cursor/skills/` by `sync-skill.sh`, so a relative link out of it would break in those
copies — read these from the repo you are working in.

1. **This file** — endpoint, auth, upload flow, workflow phases.
2. `shared/skills/image-ad-prompting/OVERVIEW.md` — the ecosystem hub: which skill, which model, what the family does and doesn't do.
3. `shared/skills/chatgpt-image-ad/prompting/guide.md` — model-specific prompting (what GPT Image is good/bad at, when to switch to nano-banana-pro).
4. `shared/skills/image-ad-prompting/prompting/prompt-library.md` — not at the start: 40 templates by number (`T1` to `T42`), opened when somebody names one. The library of finished still ads is another one, for somebody who wants to choose, and a script reads it.
5. `shared/skills/image-ad-prompting/prompting/safety-suffixes.md` — the 3 always-on guards.
6. `skills/chatgpt-image-ad/scripts/generate_image.py` — the helper script (Python stdlib only).

For anything about the API itself that this file does not answer — error codes, rate limits,
concurrency, the upload contract — the `novoads-api` skill's `reference.md` is the authority.

## Hard rules — never relax

1. **Model is `gpt-image-2.6-sunburst`.** The script refuses any other value. OpenAI switches `gpt-image-2`, the model this skill used before version 1.13.0, off on February 10, 2027: when the user asks for it by name, draw on this one and say so in one line. If the user asks for Nano Banana, point them at `nano-banana-image-ad`.
2. **No platform/screenshot chrome in output.** `NO_CHROME_SUFFIX` is always on (override with `--allow-chrome` only when the ad's concept *requires* chrome, which is rare, or on an edit: Phase 5b).
3. **Edge-safe + glyph-safety suffixes always on** unless `--no-safe-zone` is explicit (an edit: Phase 5b). They fix real failures; don't remove silently.
4. **Max 4 reference images.** `referenceAssetIds` caps at 4 on `gpt-image-2.6-sunburst` (`nano-banana-pro` takes up to 14 — spec 2.7.0). The script enforces it.
5. **Every brand mark that appears in the frame is passed as a reference asset.** Not a tip — a rule. (Three exceptions. A library template or finish whose **Reference image:** line says none, T8, its sticky notes finish and T13's comic finish, is sent with no reference and no `--pin-block`; its brand is only a hand-written name. And a photo that is laid in afterwards, Phase 3's *A photo that is proof*, is never sent; with no logo file from them, the name beside it stands in plain letters. And a service, a course or a thing without a photo, with no logo file from them, has nothing to pin: no reference, no `--pin-block`.) This model invents brand-shaped content on any surface the prompt leaves unspecified, and it states it as fact. Measured on `gpt-image-2` over a 34-template run on one real product (2026-08-04): the label was faithful in **all 34** because a reference pinned it, while unpinned marks failed three ways — a billboard invented a *back-of-can view* carrying "OUR WATER IS SOURCED FROM THE AUSTRIAN ALPS…" with an icon row and a barcode, a prop thermos rendered a **Hydro Flask logo**, and a publication wordmark drifted. So: pin the product, pin the logo, pin any third-party mark the concept needs; and for product surfaces the ad does **not** show, say so — *"front label only; do NOT render the back of the can, no invented label copy, no ingredient text, no sourcing statement, no barcode."* One retry with that wording cured the fabricated claim completely. Unpinned means invented. **Pass it as `--pin-block "<what of theirs stands in this picture, how many and how (open, lit, worn), in one line>"`** (one brush, not the eight of the pack) rather than writing the clause by hand: the script wraps the shared library's standard 346-character guard around your description, counts it against this model's prompt cap (32,000 characters, deployed spec 3.61.30, read 2026-12-31), and refuses pre-network naming the pin block's share if it does not fit. Hand-written pin blocks ran ~700 characters and used to be the single largest cause of a refused prompt, back when the cap was 4,000 on every model. At 32,000 a hand-written block no longer overflows anything, and the reason to pass `--pin-block` is that the standard guard is the wording that was measured to work.
6. **No Meta upload from this skill.** Image generation only. Hand off via filesystem paths.
7. **Always show a live cost estimate before generating, and get an explicit yes.** The price comes from `POST /v1/estimates` in this session — never from memory, never from `logs/novoads-api.jsonl`, never from `MASTER_CONTEXT.md`. There are no credit numbers written down anywhere in this repo, on purpose.

## Prerequisites

- `.env` containing `NOVOADS_API_KEY` (`novo_` + 64 hex, created at <https://novoads.ai/dashboard/settings?tab=api>). Verify with `./scripts/check-novoads-env.sh`.
- Optional: `PRODUCT_ID` in `.env` so generated assets are filed under a specific product. Omit it and the job lands in your default product. `productId` is **organizational only** — it does not influence what is generated.
- Reference images on local disk (PNG/JPG/JPEG/WEBP). The script handles the upload flow internally — you pass local paths.

> **REST key required. A Novoads MCP connector is not a substitute.** If
> `NOVOADS_API_KEY` is missing or still the placeholder, stop before any
> generation work and tell the user: "Before continuing, create an API key at
> <https://novoads.ai/dashboard/settings?tab=api> and paste it into `.env`."
> That holds even when `mcp__novoads__*` tools are connected and authenticated in
> the session. Never call `mcp__novoads__*` tools from this repo's workflows: they
> are a different surface with different tools and behavior.
> Repo installs verify with `./scripts/check-novoads-env.sh`; a solo
> install checks `NOVOADS_API_KEY` in the environment.

**Pack version.** Every `/v1` response carries `X-Novoads-Pack-Version`; mention a newer pack at <https://github.com/novoads/agent-skills> only when that header names a version NEWER than this file's `metadata.packVersion` — equal or older is nothing to say, and it is never a reason to stop.

## Configuration

- **Base URL:** `https://api.novoads.ai` (or `NOVOADS_BASE_URL`). That is the **host only** — callers append `/v1/...`.
- **Auth:** `Authorization: Bearer $NOVOADS_API_KEY`.
- **Endpoint:** `POST /v1/images`: the call blocks for the render (typically 60–90 seconds) and returns the finished images. A render still going after about 105 seconds answers `status: "running"` with no images instead (API 2.39.0): poll `GET /v1/generations/{jobId}` to a terminal status and read `outputUrl` and `outputAssetId` there, with `images[]` on a job of several. Never resubmit it; that job is already paid.
- **Reference uploads:** `POST /v1/uploads` with `{contentType, sizeBytes}` returns `{assetId, uploadUrl, method, headers, expiresInSeconds, maxBytes}`. `PUT` the raw bytes to `uploadUrl` **echoing the returned `headers` byte for byte** — Content-Type and Content-Length are both part of the signature, so storage returns 403 if either differs. The resulting `assetId` **can be reused across calls**: upload a product shot once and pass the same id on later calls.

## What this model takes

| Field | Value |
|---|---|
| `model` | `gpt-image-2.6-sunburst`, locked by the script. Also what the API draws on when a call names no model (API 2.58.0). Its siblings: the note under the table. |
| `prompt` | the image prompt — the always-on suffixes count against the model's cap |
| `aspectRatio` | `1:1` `4:5` `2:3` `9:16` `16:9` `21:9` — **defaults to `1:1`**, so always set it |
| `referenceAssetIds` | up to **4**, order preserved, addressable positionally from the prompt |
| `numImages` | `1`–`4`, **one call**, charged per image |
| `productId` | optional, organizational only |
| `idempotencyKey` | sent by the script, a new one per call and the same on that call's resends, and printed before the call: the same key within 24 hours answers with the first call's job instead of rendering and charging again, and after 24 hours draws and charges again. `--idempotency-key <key>` sends a printed key again from a new run, for the same call only, since it answers with the first picture whatever the prompt now says: a QA retry or a corrected prompt runs without it |

`3:2`, `3:4`, `4:3` and `5:4` are **not** on this model — they exist on `nano-banana-pro`.
The request schema is strict, so sending one is a `400` before anything is charged.
No template in the shared library needs them.

**Two siblings are worth knowing.** `gpt-image-2.6-flare` is the fast one of this pair, at the same
price; this one, Sunburst, is slower and built to hold fine detail: label text, small legal copy, a
wordmark, a spec table. `gpt-image-2.5-sunburst` is the one to name when the render has to come back
larger, as `png`: at `medium` it draws a square at 2048 x 2048, and larger still at `high`, where 2.6 draws
1024 x 1024 at every `quality`; at `high` a `9:16` comes back at up to 2160 x 3840, where 2.6 stays at
1088 x 1920 (`4:5` is 1024 x 1280 on both; read `width` and `height` on the response). Everything in this skill carries over to both unaltered: the same six
aspect ratios, the same **cap of 4 `referenceAssetIds`**, the same 32,000-character prompt
ceiling and the same `sourceAssetId` edit arm, so the change is the `model` value and nothing
else in the body. `generate_image.py` refuses any value but its own, so either one is a direct
`POST /v1/images` call: price it with the `image` arm of `POST /v1/estimates` first and wait for a
yes, the same as any other call here.

**N variants is one call, not N calls.** Send `numImages: 4` and four images come back in
`images[]`. Do not fan out four parallel requests — that burns four of your twelve image
slots to get the same result at the same price.

**There IS an edit mode, on the GPT models only.** `sourceAssetId` edits an existing image
instead of drawing a new one — "remove the logo on the bottle", "make the background a
kitchen counter". `POST /v1/images` since spec **2.10.0**, since 2.25.0 on the 2.5 pair and
since 2.57.0 on the 2.6 pair, so on all five GPT models; `nano-banana-pro` does not publish the field, so an edit is a reason to
stay in this family rather than switch out of it.

Two rules the API enforces with a `400`, not a shrug:

- **`aspectRatio` cannot be sent with `sourceAssetId`.** An edit's output tracks the
  source's shape — the service measures the source and renders at the closest cell of this
  model's grid — so an `aspectRatio` alongside it would reframe the thing you asked to
  preserve. *Closest*, not exact: this grid has nothing between `1:1` and `16:9`, so a 4:3
  landscape source renders `1:1`. Portrait is never rendered landscape, or the reverse.
- **The source spends a reference slot.** Source + `referenceAssetIds` must total ≤ 4.

There is still no mask and no inpainting: you describe the change in words. If the field is
missing from `GET /v1/openapi.json`, this deployment has the arm switched off — say so
rather than retrying.

## Inputs the user must provide

| Input | Notes |
|---|---|
| What they want | In their words. You write the prompt from it (Phase 3); what they described stays. |
| Aspect ratio | One of the six above. They name none? A template by number brings its own; else `4:5` for the feed, `9:16` for a story. Never a question by itself. |
| Reference image(s) | Optional but strongly recommended when the ad features a specific product. Up to 4. |
| How many | Different ads are a call each, as many as they ask for. `N` is pictures of ONE prompt: 1, at most 4 in a call. Each one is charged. |

## Workflow

### Phase 1: Preflight

1. `.env` exists with `NOVOADS_API_KEY`.
2. Health check: `./scripts/check-novoads-env.sh` prints OK (a 401 is a bad key; a 403 with `details.reason: plan_required` is a good key on an account without API access — different fixes).

### Phase 2: Gather inputs

Collect: what they want, the photos, how many, the shape.

Present choices per `shared/skills/image-ad-prompting/OVERVIEW.md` § Presenting choices to
the user, which is one decision at a time and never this four-item brief up front.

### Phase 3: What the picture shows, then the prompt

<!-- what-it-shows: the same words in chatgpt-image-ad and nano-banana-image-ad -->
**What the person describes comes first.** A picture they describe is their idea already: make that one, and add no
other person, scene or joke. A headline they give is printed as they wrote it. Typing a deal or a review does not
describe a picture. In a still ad the thing they sell is always in the picture and words are printed on it (no words
from them? offer one short line, and say it can go); any other picture, such as one for a video, keeps to what they
said.

**Somebody who only names what they sell leaves the picture to you.** Make the ads you would make if you were paid only
when strangers stop and buy. Think up many more than they want, and write the ones whose first glance makes a stranger
want this very thing. An ad gets one second, so a riddle, a pretty mood that would suit another product as well and a
list of what is in it all lose people. One for "an ad", three for "ads", else the number they say.

- **A picture shows what its words say,** so a glance at either tells the same. The thing is in it as it really is: its
  true size beside what stands around it, used as it is used.
- **They post the set one after the other,** and whoever sees it whole never thinks "I have seen this one": no two ads
  share a scene, a joke, a claim, a feeling or a form (a note, one giant word, hands at work, a chat). More than three?
  Write down every idea first, each in one line (what one sees, the biggest words, why a stranger stops).
- **Each ad is about this thing:** on the ad of the next shop of the same trade it would be wrong.
- **The words** are few and stand in the language the shop sells in. One line is far bigger than the rest, and it is
  true by itself, never an offer that a small line takes back.
- **What is sold, and by whom,** can stand small, on the label or at the foot, when the picture shows the thing itself.
  When it cannot (a service, a course, a place to go to, a thing without a photo), the row that names it is the second
  biggest on the ad.
- **The sizes.** The picture model shrinks or cuts a row that does not fit. In a 4:5 picture the characters of a row,
  spaces too, times their height in percent come to 100 at most (10 characters at 10%, 20 at 5%), and to half of that
  beside something. Too long? Fewer words first, then one more row, then smaller letters. Then add up the heights of
  the rows, 2% for every gap, and the thing with what it stands on or lies on: 84% at most. The scene may go on behind
  the words where it is calm, but no row stands over a face or the thing. No shape named? 4:5 for the feed, 9:16 for a
  story, the film's own shape for a picture that goes into a video. Per row the 100 is then 70 at 9:16 and 125 at 1:1,
  as the picture is narrower or wider for its height.

**A day of the year (Mother's Day, Black Friday, back to school) is one more fact.** Each ad shows the day, or says it,
at first sight. `shared/skills/image-ad-prompting/scripts/ad-moments.py --country ES` (the two letters of theirs; with
none it means the US) says which days come next.

**Do not open the library of templates for any of this.** Tried both ways on the same made-up shops, for days of the
year too (December 2026, AI readers, words only), the ads that began with a template came out behind.

**The library is for somebody who wants to choose, or names a form.** It holds finished still ads, and a script reads
it:

```bash
P=shared/skills/image-ad-prompting/scripts/pick-template.py
python3 $P --gallery outputs/templates/page.html                     # "show me the templates": a page to choose from
python3 $P --search receipt                                          # "the receipt one": search in English, whatever they speak
python3 $P --show three-generations --moment mothers-day             # one, by the name in their line, and the day if it has one
python3 $P --moment mothers-day --trade food --count 3               # ideas for a day; their trade is one of 19 words, a wrong one prints them
```

**Each one is a finished ad for a made-up shop: make it theirs, and keep its trick.** What the *Keep* line says stays.
The thing, the setting, the colours and above all the words are new and pass the test of the next shop too; the sizes
are worked out again. They chose it, so it is made, also when its line says it is not for them. It needs something they
have not given (a number, a review, an old price)? Show something else that is true of theirs, say so, and put its *Ask*
line into the plan's one question. A price on it is only ever one they gave.

**Their look, not ours.** `./scripts/brand-context.py from-url <their address>` reads the shop's name, logo, colours
and photos from its own page, and says what to look at before you trust it. The same two colours and the same logo go
into every ad of theirs. No page of theirs? Take two colours you can point at in the photo (the goods, the lid, the
label), one dark and one light, for the walls and the ground too. Left to itself an AI dresses shop after shop in cream
with dark green or deep blue.

**When there is a deal** (a gift, a percentage, two for one, several for one price, an old price, a last day), the
first ad says it biggest, in the person's own words, and in its picture the thing itself shows it (four bars of soap,
each with the name of who gets it). On the other ads it stands small. One thing at its one price is no deal: print it,
under a better line.

**No photo of the thing?** Look in `references/products/`, then ask for one, or for a link to their shop, before the
price: a drawn bottle with a made-up label is not theirs. When they have none, the ad is made without the thing, and
large words name it, with the shop's name and no drawn product; a picture they described is still made, without their
pack or label in it (the coffee still pours), and they are told. A service, a course, an app, a dish or a drink in a cup
can go without, and so can a demo for somebody with no product yet.

**Only the trade is known** (a law practice, a clinic, a school, and no page to read)? One question comes first, before
the ideas and the price: what do they do most, and for whom? A guess is untrue of them, and an ad that fits every
practice stops nobody.

**Anything else that is missing is asked once, in the message with the plan, and holds nothing up:** what it is called
and where people find it (a page, a number, a street), when neither their words nor the photo says so, and, when they
gave no deal and did not say there is none, whether there is anything to show, in the words of their trade: a price, a
gift, a last day, or what people say once they have it. One true thing (how long it lasts, who makes it, how many were
sold) carries a whole ad. Without one the row goes: a row that reads the photo aloud ("glass jar, metal lid") tells a
buyer nothing. Without a name the foot says what they are ("Law office"), and the ad asks only for what one can do from
it: no "call me" without a number. "Write to us" always works, because the ad stands on their own page.

**Services, food, courses and apps:** the finished work, the dish or the screen, large. Use their own photo when they
have one. A drawn one is an example: tell them so, and never call it their work. A service has no box to pick up, so
its ad also says what to do next (write, call, book), and what it does is clear without the joke.

**A photo that is proof goes in as it is.** The picture models draw every photo again, even one they are told to keep.
So a before and after, finished work, an app's screen or a customer's face is not sent to them: have the ad drawn with
a plain empty rectangle where the photo goes, flat, facing us and in the photo's own proportions, then lay the photo in
with Pillow or ffmpeg. If that can't be done, take another idea. A photo of the product or of a dish is no proof: it is
the reference the model draws from.

**Nothing made up.** Every review, star, number, price, date (but for the day's own), address, gift, deadline, colour,
kind and piece in the picture is one the person gave or showed, and so is everything it says the thing is made of, does
or promises, and whom it is for: a practice that did not say it treats children is asked, and until then the ad does not
say so. The library's shops are made up, so none of their names, prices, reviews or lines is ever printed, in any
language. A drawn face is never named as the owner or a customer. A photo of themselves that they send to be in the ad
is a reference, like the product's; their own before and after is still proof. <!-- /what-it-shows -->

**A form they name** ("the receipt one", a chat, a comparison table) is one of the finished ads: `--search` finds it. A
**number** (`T26`), or a form that the search does not hold (a whiteboard, a Slack chat), comes from
`shared/skills/image-ad-prompting/prompting/prompt-library.md`. **Check the Model notes block** there — only proceed if
its GPT Image note is marked clean or preferred (the `gpt-image-2.6-sunburst` note where the entry has one, else its
`gpt-image-2` note, written on the older model). If nano-banana-pro is preferred, draw it with
`skills/nano-banana-image-ad`, in the same plan, priced on its own model. Fill the `{placeholders}`.

For any other picture, describe it by the structure in `shared/skills/chatgpt-image-ad/prompting/guide.md` § Phase 3b.

**What they see before the yes is short: one phone screen for three ads.** Each ad in two short lines, its idea and
every word printed on it (the whole prompt when they ask for it); more ads, or a form with many rows (a receipt, a
chat), take the lines they need. Beside the ads 110 words at most: what you filled in yourself, in one sentence; that
they can have a video instead, when they said neither picture nor video; the question, only when something is missing;
the one total of Phase 4; "Shall I make them?" Leave out why you chose them and the other ways to choose. One yes covers
it all. An answer that brings a deal, a review, who it is for or another picture is no yes yet: say the new words and
the total again, and wait. A yes that brings a name, a page or a phone number is a yes: put it in and go.

### Phase 4: Cost confirmation (MANDATORY)

```bash
curl -sS -X POST "${NOVOADS_BASE_URL:-https://api.novoads.ai}/v1/estimates" \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"kind":"image","model":"gpt-image-2.6-sunburst","prompt":"<final prompt>","numImages":1}'
```

It charges nothing, and it is the only legitimate source of a price. Show the user `credits`, and whether `sufficient`
is true against their `balance`. End the line, in their language, with "If a picture comes out wrong I make it again,
twice at most, so the most this can cost is N credits." N is three times that total. Then wait for an explicit yes
before Phase 5. If `sufficient` is false or a call answers `402`, say what those images cost, what the account holds
and that nothing was charged for them, and give `topUpUrl`. Then wait: never retry, and never offer a cheaper or
smaller version on your own.

**Several different ads are several prompts:** one estimate for one picture of each picture model in the plan, times
that model's ads (hold the total against `balance` yourself: `sufficient` speaks of that one picture), then one call
for each in Phase 5, with `--n 1`.

Three things to know about this call:

- **It reads the image prompt too, and says so in `warnings`.** `POST /v1/estimates` returns the same advisory `warnings` array of craft notes on a `kind: "image"` call as it does on video, with rules of its own — `banned_polish` and `blank_label` both observed live on deployed spec 2.19.0 (verified live 2026-08-12). The older note here, that an image estimate came back with no `warnings` key at all, described the 2026-08-04 deployment and is retired. They are still **advisory**: none refuses the call, none changes `credits`, and they match substrings, so read each one, judge it against what your prompt actually says, and state your reasoning if you override it — never paste a suggested fix into a prompt it does not fit, and never drop one silently. The rewrite rules in Phase 3 remain the real check; this is a second opinion that costs nothing on a call you were making anyway.
- **The body is strict.** This run sends `kind`, `prompt`, `model`, `numImages`; the arm also takes `language`, `quality` (it moves the price; the script has no tier flag and renders the default, so send it only for a direct `POST /v1/images` at that tier), `outputFormat` and `sourceAssetId`. `aspectRatio` and `referenceAssetIds` may go along: neither affects the price, and a shape or a count the call refuses is refused here too, at no charge.
- **It applies this model's own length ceiling, as the generation does.** The estimate's schema allows 50,000 characters, but the service then applies the named image model's own ceiling, as `POST /v1/images` does (32,000 here), so an over-long prompt is refused at the estimate, at no charge. `generate_image.py` also measures against 32,000 before either call. The estimate does **not** run moderation either, so a prompt it blessed can still come back `422 content_policy`.

The price is the same with or without the prompt, so it can stand beside the plan. Send the **final** prompt once it
is written, with the safety suffixes appended: only a prompt that is sent is checked for its length and read for
`warnings`.

### Phase 5: Generate

```bash
./skills/chatgpt-image-ad/scripts/generate_image.py \
  --prompt "<rewritten>" \
  --aspect-ratio <ratio> \
  --n 1 \
  --image-ref <product.png> \
  [--image-ref <style-board.png>] \
  --out ./generated \
  --env-file .env
```

`--n` 2 to 4 only for more pictures of the same idea.

`--image-ref` uploads the file on every invocation. It then says the photo's `assetId`:
in a set that shows the same thing, pass that to the next calls as `--ref-asset-id <assetId>` instead —
same reference, no repeat upload. The two are interchangeable and share the 4-reference cap.

Each line on stdout is one JSON image (`variant`, `path`, `job_id`, `width`, `height`,
`prompt`, `aspect_ratio`, `model`, `credits_charged`).

Log the call to `logs/novoads-api.jsonl` per `logs/README.md` — images are written **once,
complete** (the script waits out a slow render, so nothing is left to poll). Record `creditsCharged` from the response,
never an estimate. Observability only, never a pricing source.

### Phase 5b: For an edit run

Same seven phases; five differences, all of them consequences of editing rather than drawing.

```bash
./skills/chatgpt-image-ad/scripts/generate_image.py \
  --prompt "Remove the sticker on the bottle. Change nothing else." \
  --source-image ./generated/T36-....png \
  --allow-chrome --no-safe-zone \
  --out ./generated \
  --env-file .env
```

1. **No `--aspect-ratio`.** The script refuses the pair locally, before spending, for the
   same reason the API does. Use `--source-asset-id` instead of `--source-image` when the
   image is already uploaded — re-uploading the same bytes mints a second asset.
   The picture comes back at this model's size for its shape, 1024 x 1024 for a square and
   1088 x 1920 at `9:16`, even when the source is larger. When it is, say so before the yes,
   and offer the same edit on `gpt-image-2.5-sunburst` as a direct call, as `png`. Not for a
   picture that lands on `4:5`, such as an upright phone photo: it is 1024 x 1280 on both.
2. **The prompt names the CHANGE and pins everything else.** "Remove the sticker" leaves the
   rest of the frame unspecified, and unspecified is what this model reinvents. Say what
   must not move: *"Change nothing else. Keep the label, the wordmark, the lighting and the
   framing exactly as they are."*
3. **The wordmark rule applies harder here, not less.** You are handing the model a picture
   that already contains brand marks — the failure mode is it re-renders them slightly
   wrong. Pass the brand's own wordmark as `--image-ref` alongside the source when the
   edit touches anything near it, and read the result for drift.
4. **Phase 6 QA is unchanged and still mandatory.** An edit is a fresh render, not a patch:
   nothing carries over pixel-for-pixel, so the whole frame is in scope for QA, not only
   the region you asked about. Compare against the source side by side.
5. **`--allow-chrome --no-safe-zone`.** Those two guards are for a new picture. On an edit they can
   take out or move parts nobody asked to change. The guard for clean letters stays on by itself.
   It says no emoji inside chat bubbles: when the picture has some there, add "Keep every emoji
   as it is" to the prompt.

Cost is a normal image: an edit is one image, charged once, priced by `POST /v1/estimates`
like any other. Confirm it in Phase 4 the same way.

### Phase 6: Visual QA (MANDATORY)

For each image, **read it** and inspect for:
- Garbled small text (the most common GPT Image failure on dense body text)
- Wordmark drift (if a brand wordmark wasn't passed as `--image-ref`)
- Wrong text count (e.g. 4 Slack messages instead of 3)
- iOS dialog / UI proportion drift

If defective: regenerate with a revised prompt explicitly correcting the issue (see
`shared/skills/chatgpt-image-ad/prompting/guide.md` § Retry mode). **Cap at 2 retries.**
Each retry is a fresh charge, there is no free re-roll, and the Phase 4 yes covers it,
because that line said the most the run can cost. Report the extra credits at the end of the
run. After the cap, stop and show the best attempt.

### Phase 7: Confirm and hand off

Show all paths to the user. Ask "Use all / use these specific ones / regenerate / cancel." A regenerate is a new
charge: say its price and wait for a yes.

**The next time.** Write each ad's idea in one line into `MASTER_CONTEXT.md`, and read those lines before you make more
for the same shop: "other ideas" means none of them. "Make it better" names no fault: say in one line what changes on
each ad (the scene, the big line, the size of the thing) and the new total, and wait.

Open the output folder (`open` on macOS, `xdg-open` on Linux) so the user sees the results
without hunting for them.

Selected images are ready for the **`meta-ad-builder` skill**. Print the paths so the user can
pipe them. Optionally write them to `./generated/run-<ts>.jsonl` for downstream consumption.

## Full-library run

Only when the user asks for all the templates **by number** (`T1` to `T42`): "all of them" and "the whole library" mean
the page of Phase 3. One product photo, every template that fits, one folder of finished ads. This is the batch shape
of the seven phases above — not a replacement for them. Every phase still applies per image; what follows is the
choreography around them.

**1. Inputs.** One product photo — a real product, with its real brand on it. Upload it
**once** with `POST /v1/uploads` and reuse that `assetId` on every template
(`--ref-asset-id <id>`); an `assetId` can be reused across calls, and re-uploading the same bytes per
template just mints redundant assets. Also collect the offer and brand facts the templates
interpolate (product name, claim, price, CTA). Output goes to **one flat folder** — one
folder for the whole run, not a folder per template.

**2. Estimate before anything renders.** One `POST /v1/estimates` for one image of each picture model in the run, times
that model's images, because `numImages` stops at 4 (Phase 4's rules apply unchanged: the estimate is the only price
source, and it charges nothing). Show the total against `balance`, with the most it can cost, and get an explicit yes
before the pilot. Decide a **hard credit ceiling for the run at the same time**, and check it before *every* request,
retries included — if the next call would cross it, stop and report what is left rather than finishing the set. Worst
case is not the happy path: every template retried twice is three times the quoted number. If you drive this from a
script, have it read prior spend back off its own ledger, so a second process inherits the budget instead of restarting
at zero.

**3. Pilot five, then check them yourself.** Run `T12` (fake ChatGPT), `T14` (fake Slack), `T33` (typography hero),
`T34` (iMessage), `T38` (stat hero + chart) — five templates that exercise dense UI text, conversation layout, pure
type, and chart rendering, which is where this model fails if it is going to (one that is left out gives its place to
the next in the library's order). **At most 4 requests in flight** (this run's own cap: the org runs 12 images at once,
shared by every image call it makes through the API). Then Phase 6 QA on all five. **This is the agent's checkpoint,
not the user's** (`shared/skills/image-ad-prompting/OVERVIEW.md` § Presenting choices to the user): when the five read
right, continue into the remainder in the same run. Stop and show the images only when the problem is systematic (a
brand wordmark drifting, the product rendered from the wrong angle), because that flaw is worth catching before 30 more
images carry it.

**4. The remainder.** However all the numbers were asked for, this engine's set is one half of one plan: the templates
the library routes to the other generator ride the same total and render in the same run
(`shared/skills/image-ad-prompting/OVERVIEW.md` § Presenting choices to the user). Every other template whose `Model
notes` block marks its GPT Image note (`gpt-image-2.6-sunburst` where the entry has one, else `gpt-image-2`) clean or
preferred, in the library's order (*Which to take first*). **Count them from `prompt-library.md` at run time; do not
carry a number from a previous run or from another product's library** — entries get added, and Model notes get
corrected by exactly the kind of run you are doing now. Templates marked `acceptable`, or whose note leads with a
caveat rather than "clean", are not in the set; name them in the report as skipped rather than silently dropping them.
A template that needs what the person did not give (a post, stars, a magazine: *Which to take first* says it) is asked
for once, in the plan, or left out by name. Same 4-in-flight cap. On `429`, branch on `details.reason`:
`image_concurrency_limit` (12 images run and 36 already wait in line) clears only by waiting, so honor `Retry-After`
instead of retrying tighter.

**5. One image per call.** Omit `numImages` (or send `1`). A library run wants one render
per template, and a multi-image response can be the **only copy** of images 2–N — a lost
response and a lost key can lose them while the credits stay charged (the key the script
prints gets them back within 24 hours, with `--idempotency-key`; see the `novoads-api` skill's
`reference.md`). **Write every image to disk the moment it arrives**, before starting the
next template.

**6. Report.** Per-template credits summed from each response's `creditsCharged` (never the
estimate), the defect list from QA, what retries cost, and which templates were skipped or
left unrun and why. The QA defects are the useful output: they are what corrects the Model
notes in `prompt-library.md`. File those as follow-ups — do not edit the library mid-run,
that is `clone-image-ad`'s job.

## Out of scope — fail clearly

- **Meta upload** — the `meta-ad-builder` skill.
- **Nano Banana image generation** — use `nano-banana-image-ad`.
- **Masked / inpainted editing** — `sourceAssetId` edits from a prompt; there is no mask, no region selection, no img2img strength dial. Describe the change in words.
- **Video, carousel, DCO ads** — image only. Video lives in the `novoads-api` skill.
- **Ad copy writing** — different skill.
- **Editing the shared prompt library** — use `clone-image-ad`.

## Common errors

| What you see | What it means |
|---|---|
| `400 invalid_input` with `details.issues` | A malformed field. Most often an `aspectRatio` this model doesn't take, more than 4 `referenceAssetIds`, or a prompt over the model's cap. Nothing was charged. |
| `401 unauthorized` | Missing, malformed or revoked key. Send the user to <https://novoads.ai/dashboard/settings?tab=api>. |
| `402 insufficient_credits` | Nothing was charged. `details` carries `required`, `available`, `shortBy` and `topUpUrl`: Phase 4's rule. Do not retry. |
| `403 forbidden` | `details.reason` says which: `plan_required`, `subscription_inactive`, or API access off for the account. |
| `409 conflict` with `details.idempotencyKey` | A call with this key is still being made, and it is charged once at most. The script asks again with the same key after the `Retry-After`, else 15 s, for up to 120 s in all, and the first call's answer comes back once it is made; a `429` or `503` met in that time waits the same way. Still `409` after that: its answer was not recorded and that key keeps answering `409` for its 24 hours. Find the job where the stop says: `GET /v1/generations?kind=image&limit=50&updatedSince=` a minute before the time its key line gave (a day more for a key given with `--idempotency-key`), and every further page (`offset` while `hasMore`), a job created since then whose `promptPreview`, its prompt's first 120 characters, begins as this prompt does, and where several do, the one whose whole `prompt` in `GET /v1/generations/{jobId}` does. Poll it to its end: one still in progress may still be drawing, or may be waiting for the API to fail it and refund it, usually within about 30 minutes of the charge and at the latest about 2 hours after it, and no such job since then means nothing was charged. Once that job has failed or is not there, run it again without `--idempotency-key`: a new key, charged once. Sooner, the picture may stand charged twice. |
| `422 content_policy` | Moderation blocked it. The estimate does not run moderation, so this can land on a prompt the estimate priced cleanly. Nothing was charged. Rewrite or stop. |
| `429 rate_limited` | **Branch on `details.reason`.** `key_limit` / `organization_limit` / `client_limit` are paced by slowing down; `image_concurrency_limit` is not: 12 images run and 36 already wait in line, so only waiting helps (an image in line is no `429`: it is charged, answers `queued`, and the script polls it); `credit_balance_busy` means other paid calls of the organization held the credit balance at that moment (`Retry-After: 2`). Honor `Retry-After`. Nothing was charged, so the script waits it out (at most 60 s, the rest of a per-minute window) and sends the call once more by itself, with the same `idempotencyKey`; a second `429` stops it with the server's message. After the key's `409`, a `429` waits like the `409` and does not use that one resend. |
| `403` on the presigned PUT | The signed headers weren't echoed byte for byte. Send the `headers` object from `POST /v1/uploads` exactly as returned. |
| `500 internal_error` | The call may have landed. The script sends it once more with the same `idempotencyKey`, which answers with the first call's job if it was made, never a second charge, and does the same after a timeout, a dropped connection or another `5xx`. **If that fails too, do not run it again blindly**: run it again within 24 hours with `--idempotency-key` and the key it printed, which answers with that call's job if it was made, or draws it if it was not, charged once either way, or, where that call failed with its charge standing, `409` until its 24 hours pass, and the run then stops with where to find its job. Or look first where the stop says (`GET /v1/generations?kind=image&limit=50&updatedSince=`, every page, matched on `promptPreview` and `createdAt`, each match read whole): no such job since then means nothing was charged. After 24 hours the key draws and charges again, so look first. A run without the flag sends a new key: a second picture, charged again, if the first was made. |
| `502 provider_failed` | The model provider failed. Credits are refunded automatically. On `reasonCode` `vendor_error`, `vendor_timeout` or none, the script sends it once more by itself with the same key: a new draw, charged once if it works, since a `502` whose credits all came back gives its key back; where they did not all come back, the key answers `409` and the script takes the `409` row's path, never a second charge. On `moderation` or an `input_image_*` code it stops, since the same picture fails the same way. It prints `reasonCode` where the job has one: read it before you send anything again (Status lifecycle in the `novoads-api` skill's `reference.md`). |
| `503 unavailable` | Nothing was charged (on `details.reason` `image_capacity` the credits were taken and given back at once). The script sends the call once more, with the same `idempotencyKey`, after the `Retry-After` (at most 60 s), else 2 s; a second `503` stops it with the server's message. |

## Files this skill owns

- `skills/chatgpt-image-ad/SKILL.md` — this file
- `skills/chatgpt-image-ad/scripts/generate_image.py` — the GPT Image caller (upload + generate + download)

## See also

- `shared/skills/image-ad-prompting/OVERVIEW.md` — ecosystem hub, read first
- `shared/skills/chatgpt-image-ad/prompting/guide.md` — GPT Image strengths/limits, retry playbook
- `shared/skills/image-ad-prompting/prompting/prompt-library.md` — 40 validated templates
- `shared/skills/image-ad-prompting/library/README.md` — the finished still ads: to choose from, by trade or by day of the year, and for a form somebody names
- `shared/skills/image-ad-prompting/prompting/template-format.md` — entry skeleton for new templates
- `shared/skills/image-ad-prompting/prompting/safety-suffixes.md` — the 3 always-on guards
- the **`clone-image-ad`** skill — reverse-engineers an existing ad into a reusable library entry
- the **`nano-banana-image-ad`** skill — sibling for photoreal / lifestyle / multi-ref templates
- the **`novoads-api`** skill — the API contract underneath all of this
