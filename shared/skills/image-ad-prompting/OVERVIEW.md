# Image-ad ecosystem — overview for AI coding agents

**One-line summary:** three skills + one shared prompt library let you generate standalone Meta image-ad creatives on two of the Novoads image model families — ChatGPT Image (GPT Image 2.6) and Nano Banana (Pro, or Nano Banana 3 when the user names it) — and reverse-engineer existing ads into reusable templates. Output is image files. Meta-side uploading is handled by a *separate* `meta-ad-builder` skill, not by these.

**Read this whole file** at the start of any session where the user mentions: making an ad, image creative, ad library, GPT Image 2.6, gpt-image-2, ChatGPT Image, Nano Banana, Nano Banana Pro, Nano Banana 3, Reve, cloning an ad, reverse-engineering an ad, or anything in the `T1–T42` template namespace.

---

## What's in the family

```
┌─────────────────────────────────────────────────────────────────┐
│ SHARED BRAIN (no SKILL.md — referenced by all 3 skills below)   │
│ shared/skills/image-ad-prompting/                               │
│   ├ prompting/prompt-library.md   40 validated templates        │
│   ├ library/templates.jsonl       the finished still ads        │
│   ├ scripts/pick-template.py      picks the ones that fit       │
│   ├ scripts/ad-moments.py         the next days worth an ad     │
│   ├ prompting/template-format.md  entry-format skeleton         │
│   ├ prompting/safety-suffixes.md  3 always-on prompt guards     │
│   ├ scripts/check_library.py      the evals, runnable, free     │
│   ├ evals.md                      what they check and why       │
│   └ OVERVIEW.md                   this file                     │
├─────────────────────────────────────────────────────────────────┤
│ GENERATOR SKILLS (produce image files)                          │
│ skills/chatgpt-image-ad/         → gpt-image-2.6-sunburst       │
│ skills/nano-banana-image-ad/     → nano-banana-pro              │
│                                    nano-banana-3, by name       │
├─────────────────────────────────────────────────────────────────┤
│ TEMPLATE-CREATION SKILL (reverse-engineer an ad → library)      │
│ skills/clone-image-ad/   asks which model to validate against,  │
│                          renders through its own validator, and │
│                          can cross-check on the other one.      │
└─────────────────────────────────────────────────────────────────┘
```

`reve-2.1` was retired in API 2.48.0; `clone-image-ad`'s Phase-1 chooser used to offer it as
a third opinion. The API refuses it before any charge (`400` `invalid_input`,
`details.reason: "model_retired"`). A second opinion on a template now goes to the other
family: a Nano Banana (`nano-banana-pro`, or `nano-banana-3` by name) if a GPT model drew it, a GPT model if a Nano Banana did.

---

## Presenting choices to the user

**The tables and decision trees in this file are the agent's routing doctrine, not a menu
for the user.** The model comparison below, the decision tree after it, and every entry's
`Model notes:` block exist so the agent can decide. A user who is shown them is being asked
to do the job they came here to hand over. Observed 2026-08-07: a first-time user typed "I
want to create image ads" and got a two-engine capability matrix plus a four-item brief, and
the run ended there.

Every turn has the same shape: **one decision, already made, with an escape hatch.**
Recommend, say why in one line, offer exactly one alternative (two exceptions: the engine, C, and the plan with its price, which
says neither: the end of Phase 3 of the skill).
The evals for this section are E1 to E7 in [evals.md](evals.md).

### A. No product named yet

Ask one question. Do not ask for aspect ratio, variant count or reference paths yet, and do
not name a model.

```
What are we advertising?
1) Your product (recommended): paste a link, or drop a photo right here.
2) No product yet? Say "pick something trendy" and I will mock up a demo ad (a test artifact, not something to publish).
```

### B. Product known: the plan

Do not offer a template menu, and do not ask pilot-or-everything. Three ads are the default:

```
1) Three ads (recommended): three different ideas for your product, one total price shown before anything renders. Want more? Tell me how many.
2) Choose yourself: a page with all 1,475 ideas, by trade and by day of the year. Tell me the ones you like.
3) Have your own idea? Describe it, and I make it the way you say, as many as you want.
```

An ask that names the product and says what it wants has answered this already, its number too: go on to
the plan and its price, once there is a photo of a thing that is sold, or, for a service, once you know what it
does most and for whom. "Three ads for my serum" is option 1, and "an ad for my serum" is option 1 with one ad.
"An ad with a grandmother pouring my coffee" is option 3: as many as they asked for, one when they gave no
number, and C below picks its engine.

**Option 1 is made by Phase 3 of the generator skill**, *What the picture shows*: each ad is a new idea
for this very thing, and no two look alike. Say each ad's idea and every word printed on it, as the end of
Phase 3 says, beside the one total, then take ONE yes for the whole set. More than three? The same way, with a list of the ideas first. A
day of the year? The same way too, with the day as one more fact.

A business with nothing that can be shown (advice, insurance, an accountant) gets the same three: large words name
what it does, and the ad says what to do next (write, call, book).

**Option 2 is a page, not a list in the chat.** `pick-template.py --gallery outputs/templates/page.html` lays all
of them out, with a filter for the trade, for the day and for a word. Open it for them, in a message of 80 words at most, which
says that the page is in English when they write in another language. It
can't be opened here? Give the file's path, and show three with `--trade <theirs> --count 3 --short`, more when
they ask. The names they come back
with go into one plan with one total and one go: a question for each pick rebuilds the menu this section exists
to remove.

**The 40 templates by number (`T1` to `T42`) are for somebody who names one**, or asks for all the numbers. "The whole
library", "all of them" and "the famous formats" are option 2, the page.

**All the numbers together span every generator skill.** Templates routed to different engines
are one plan with one total, never a deferred second pass. Observed 2026-08-08: a run
scoped "the full set" to the one engine its own skill drives, quoted 26 of 40, and parked
the photoreal remainder behind "if you want them", which is a menu wearing a delay. How to run it:
`skills/chatgpt-image-ad/SKILL.md` § Full-library run. After the first five, which that section names, it
goes in the library's order, so the forms that did worse come last.

In a set of more than five, the look at the first ones is an **internal checkpoint, not a user decision.** Generate
the first three to five, read them against the brief for product identity, brand voice and
text legibility, then continue the rest in the same run. Stop and show
evidence only when the miss is *systematic*: the product rendered from the wrong angle, a
wordmark drifting across every output, dense text garbled on every picture that carries it.
One bad frame in an otherwise clean set is a retry, not a checkpoint.

### C. Custom path: the engine, pre-picked

On the template path the engine is never mentioned. The entry's `Model notes:` block decides
it, silently. In option 1 the whole set is drawn by the skill you are in, `chatgpt-image-ad` when none is
open yet: the printed words are what goes wrong first, and it writes them best. For option 3 you
choose it from the concept: GPT Image 2.6 when words or a screen carry the picture, Nano Banana Pro when a photo does
(a product in a hand, a place, several references), Nano Banana 3 when the user names it (the same skill, with
`--model nano-banana-3`), and GPT Image 2.6 when nothing speaks for either.

The user reads the choice as one clause of the plan, with its reason **from their own concept**: "drawn with Nano
Banana Pro, because it is a photo of your kitchen". The other one is named only when they ask.

### D. A file arriving in chat

When a product image lands in the conversation, file it yourself: read the image's source
path from the message and copy it to `references/products/<product-slug>.<ext>`. Say where
it landed with the finished pictures: the message with the plan is short. Only when no readable path exists, ask the user to drag the file into
`references/products/` in Finder and say the filename. **Never ask a user to type an
absolute path.**

The same doctrine covers fetching. When the user points at their brand's site and the
product image is on it, a read-only download of a public asset is free and reversible:
perform it, file it under `references/products/`, show the image in the chat, and say in
one line what was fetched and why. Do not propose it first, and do not describe an image
with filenames and byte sizes when you can show it. Questions are reserved for the two
acts that cannot be taken back: spending credits and publishing. Observed 2026-08-08: a
run stalled on "okay to grab it?" for a small read of the brand's own public CDN, one
turn before the real question (the price), and the extra gate read as noise.

### E. What the workspace remembers

After the first upload, record it in `MASTER_CONTEXT.md` under **My workspace**: the local
reference path, the `assetId` that `POST /v1/uploads` returned, and the `productId`. With the
first finished pictures for a brand, offer to create the product record with
`POST /v1/products`, which writes a record rather than a render (contract in the
`novoads-api` skill's `reference.md`). Later sessions read the cached `assetId` and
`productId` back instead of asking the same question twice; if a call cannot find or read the file
behind a cached `assetId`, or a job built on one fails and its `reasonCode` names no other cause,
upload the local reference again and replace the id.

### F. Money

One total, from live `POST /v1/estimates` calls (one for each picture model in the plan), and a yes to it before anything generates. End the
line, in their language, with the second tries: "If a picture comes out wrong I make it again, twice at most, so the most this can cost is N credits."
N is three times the total. That one yes covers them. That response
already carries `balance` and `sufficient`, so the quote and the "can you afford it" answer
are the same call, and there is no second question to ask. When the full set does not fit the
balance, say what it costs, what the account holds and that nothing was charged, and give
`topUpUrl` (or <https://novoads.ai/dashboard/billing>). Then wait for them: never offer a
subset, fewer images or a cheaper model on your own; if they ask for one, price it first.
**A credit figure may never come from a markdown file**, including this one, which carries none.

---

## One endpoint, two models

Every image in this ecosystem comes from the same call: **`POST /v1/images`**, which usually answers with the finished images already in the response. One still going after about 105 seconds answers `status: "running"` with no images (API 2.39.0): the scripts poll it; a hand-rolled call polls
`GET /v1/generations/{jobId}` to a terminal status, reads `outputUrl` and `outputAssetId` there (`images[]` too on a job of several) and never resubmits under a new key, because that is a second charge (its own `idempotencyKey` only answers `running` again). `Authorization: Bearer $NOVOADS_API_KEY`. The full contract lives in
the `novoads-api` skill's `reference.md`; this table is only what differs *between the models*.

| | `gpt-image-2.6-sunburst` | `nano-banana-pro` |
|---|---|---|
| **Default?** | yes, since API 2.58.0; the scripts name it all the same | no |
| **Prompt cap** | model cap | model cap |
| **Reference images** | up to 4 `referenceAssetIds` | up to 14 |
| **Aspect ratios** | `1:1` `4:5` `2:3` `9:16` `16:9` `21:9` | those plus `3:2` `3:4` `4:3` `5:4` |
| **Images per call** | `numImages` 1–4 | 1–4 |

`reve-2.1` had a third column here until it was retired in API 2.48.0. A retired model is
refused before any charge, so it is not one to choose between, and the table keeps only the
models a call can still name.

Notes that bite:

- **`aspectRatio` defaults to `1:1`** on every model. For a Stories/Reels creative you must
  say `9:16` — the default is not the ad you wanted.
- **The four ratios the template library actually uses (`1:1`, `2:3`, `4:5`, `9:16`) are supported
  on both models**, so no template needs a fallback-and-crop. Only bespoke prompts can
  hit the gap: `3:2`, `3:4`, `4:3` and `5:4` exist on Nano Banana Pro but **not** on
  GPT Image.
- **`numImages` is one call, not N calls.** Ask for 4 variants by sending `numImages: 4` and
  the response comes back with four images in `images[]`. Do not fan out four parallel
  requests — that burns four of your twelve image slots for no benefit.
- **Every image is charged**, so `numImages` multiplies the price. It is the single biggest
  lever on what a run costs.
- **Reference images are uploaded once and reused.** `POST /v1/uploads` returns an
  `assetId`; pass those in `referenceAssetIds`. The id can be reused across calls — you
  do not re-upload per variant.

**Editing is on the five GPT models**: `sourceAssetId` on `POST /v1/images` arrived on
`gpt-image-2` in spec 2.10.0, on the 2.5 pair in 2.25.0 and on the 2.6 pair in 2.57.0. It edits
an existing image from a prompt ("change the background of this one", "remove the text").
`nano-banana-pro` and the two Seedream 5 models do not publish the field, so an edit request
routes to `chatgpt-image-ad`, whose script sends `gpt-image-2.6-sunburst`, regardless of which model the
aesthetic would otherwise favour.

Still no mask, no region select, no img2img strength dial: the change is described in words.
And the edit's output tracks the source's shape, so `aspectRatio` cannot be sent with it —
the API answers `400`, deliberately, rather than reframing what you asked to preserve. If
`GET /v1/openapi.json` does not show the field, this deployment has the arm off.

**The dashboard's Upscale tool is on the API too.** `POST /v1/images` with `preset: "upscale"`
(the photo at 4K), the photo in `imageAssetId`, and no `model` or `prompt`: the server writes
the prompt. Reach for it when the user wants a still upscaled. Fields and refusals: the
`novoads-api` skill's `reference.md`, section *`preset`*. Price it with `POST /v1/estimates`
and the same `preset`, and wait for a yes; it can answer `running` like any image.

**An ad picture from a product photo is a prompt, never a `preset`.** `upscale` is the only
`preset` since API 3.0.0: `image-to-ad` and `product-to-ad` were retired, and a call naming
either is refused with `400` `invalid_input` before any charge. Send a model body instead: a
prompt written by the skills here, with the product photo in
`referenceAssetIds`.

---

## Decision tree — which skill to use

The user's first sentence usually tells you which way to branch.

**Step 1: Are they generating from scratch, cloning an existing ad image, or changing a finished picture?**

- **Generating** → one of the two generator skills.
- **Cloning** (they shared an ad image and want it as a reusable prompt) → the single
  `clone-image-ad` skill (it asks which model to validate against at Phase 1).
- **Changing one thing in a finished picture** (a word, the background, something taken out) →
  `chatgpt-image-ad`, its Phase 5b.

**Step 2: Pick the model. This step is internal.**

On the template path it is already decided: the entry's `Model notes:` block names one, and
the question never reaches the user. Decide from this table when no template applies, then
present the result as a pre-made recommendation with one line of reason, in the shape rule C
gives above. The table itself is never shown.

| The user wants... | Pick |
|---|---|
| Apple Notes lists, fake search results, chat threads, ChatGPT-style conversations, iOS dialogs, Slack snapshots, comparison tables, Hinge cards, iMessage, calendar UI, weather forecast UI, magazine cover, anything **typography-heavy or UI-mimicry** | **`chatgpt-image-ad`** |
| A set of still ads from Phase 3, *What the picture shows* (a picture they described goes by the other rows) | the skill you are already in, **`chatgpt-image-ad`** when none is open yet |
| Handheld whiteboard signs, napkin handwritten testimonials, sticky-note + product flatlays, letter-board signs, lifestyle scenes, OOH/transit photography, scratch-off tickets, **photoreal / material-rich / multi-reference** ads | **`nano-banana-image-ad`** |
| A second opinion on one family's render of a template, or a deliberately different look on a concept that already works | the other family on the same template: a Nano Banana (`nano-banana-pro`, or `nano-banana-3` by name) if a GPT model drew it, a GPT model if a Nano Banana did (`reve-2.1` was retired in API 2.48.0 and is refused before any charge). When both families have drawn the same template wrong, the template is the problem: fix its prompt before paying for a third render. |
| A template by its number | Its `Model notes:` block in `prompting/prompt-library.md`: every entry recommends one. |
| No template applies **and** the concept carries no format signal either way | **`chatgpt-image-ad`** is the tiebreak. Its script sends `gpt-image-2.6-sunburst` by name, which is also what a call that names no model renders (API 2.58.0). |

**Step 3: For cloning, the `clone-image-ad` skill handles both models.** At Phase 1 it
asks the user (or auto-detects from the reference's typography-vs-photo balance) which model
to validate against. It then renders through its own validator,
`skills/clone-image-ad/scripts/validate_image.py` (`--model gpt-image-2.6-sunburst` or
`--model nano-banana-pro`). Phase 8 optionally cross-validates on a second model so the
resulting library entry has `Model notes:` for more than one.

---

## The shared prompt library

`prompting/prompt-library.md` ships with **40 validated full prompts** (tags T1 through T42,
with intentional gaps at T16/T22 from the source Uni1 lineage). Every entry has:

- **When to use** — positioning fit
- **Aspect ratio** — recommended canvas
- **Reference image** — what to upload and pass in `referenceAssetIds`
- **Variables** — the placeholder schema
- **Template prompt** — the full validated prompt in a fenced code block (drop-in usable; swap brand-specifics per the Variables block)
- **Model notes** — per-model behavior on this template (which model is preferred, where each struggles)

This list is where to look when the user names one by its number, or a form that the search does not
hold (a whiteboard, a Slack chat): match it, fill the variables, and ship. A form (a receipt, a chat, a
comparison table) is looked for among the finished still ads first, with `--search`. Somebody who only names what they sell gets *What the picture shows* first, Phase 3 of
the generator skill, and a picture they describe is made as they described it.

### The library of finished still ads

`library/templates.jsonl` holds 1,475 still ads, each a different idea, written out whole for a made-up shop, with
what must stay when it moves to another business and what the owner must really have. `scripts/pick-template.py`
returns the few that fit a trade, a day of the year and what the person gave; [library/README.md](library/README.md) says how it was
made and what its counts mean. It is for somebody who wants to choose or names a form;
an open ask, and one for a day of the year, get ideas of your own (Phase 3). Do not read the file whole: it is long, and every shop then
gets the same three.

---

## Always-on safety suffixes

Every generator script auto-appends three guards to the prompt:

1. **`NO_CHROME_SUFFIX`** — strips iOS chrome, Sponsored badges, engagement rows, link-card footers, story chrome, tab bars. The output is the *standalone* image creative, not a screenshot of how it displays in-feed. Override with `--allow-chrome` only when the ad concept genuinely needs simulated platform chrome (rare).
2. **`SAFE_ZONE_SUFFIX`** — keeps text + focal subjects inside the central 84% of the canvas. Eliminates clipped headlines.
3. **`GLYPH_SAFETY_SUFFIX`** — forbids emoji and unicode glyphs inside body-text blocks (chat bubbles, comment threads, ChatGPT responses); enforces the exact count of conversation elements.

Full text in [safety-suffixes.md](prompting/safety-suffixes.md). **Do not silently disable these** — they fix
recurring rendering failures across every modern image model. If you need to disable one for a
specific run, use `--allow-chrome` or `--no-safe-zone` flags and document why. An edit of a finished
picture passes both: `chatgpt-image-ad`, Phase 5b.

The suffixes count against the prompt cap of whichever model you send to, and together they
run to exactly **1,575**. **That cap is per model**, not one number: 32,000 on `gpt-image-2.6-sunburst`,
50,000 on `nano-banana-pro` (deployed spec 3.61.30, read 2026-12-31).
The script measures the final prompt against the model it is locked to, or the one you named,
and refuses pre-network with the exact overage, so an overflow costs a round trip rather than
credits.

**The budget no longer bites on either model.** Each leaves more than 30,000 for a template
body, pin block included, which every template in this library clears with room to spare, so
the length arithmetic is no longer a constraint on what you write. It bit only on one model:
`reve-2.1`, retired in API 2.48.0, whose 4,000 left 2,025 once the mandatory 400-character pin
block was in. 23 of the 40 templates fit there, and T8, T11 and T14 did not fit even without it.
Pass the pin block as `--pin-block "<product description>"` rather than hand-writing it: the
standard guard is the wording that was measured to stop invented label copy. Per-template
headroom, per model:

```bash
python3 shared/skills/image-ad-prompting/scripts/check_library.py --verbose
```

## Evals

The library ships evals, and they need no key and no credits:

```bash
python3 shared/skills/image-ad-prompting/scripts/check_library.py            # run them
python3 shared/skills/image-ad-prompting/scripts/check_library.py --selftest # prove they can fail
```

They cover the prompt budget, conflicting element counts, documented model limits, the
transcribe-verify rule, and the entry format. Run them before landing a library change.
[evals.md](evals.md) says what each one caught.

---

## Standard workflow — generate an ad from a brief

This is the workflow inside any chat session where the user wants to make an ad:

1. **Decide what the picture shows.** Phase 3 of the generator skill: what they described, else a new idea
   for this very thing. A form they name comes from the library of finished
   still ads; a number (`T26`) from `prompting/prompt-library.md`.

2. **Pick the model.** Read the template's `Model notes:`, or the decision tree above when there is no template. If more than one works, default to
   `chatgpt-image-ad` for typography-heavy templates and `nano-banana-image-ad` for
   photoreal/lifestyle templates.

3. **Fill placeholders.** Swap `{brand.name}`, `{brand.color_primary}`, `{ad.headline}`, etc.
   with the user's brand. What they see before the yes stands at the end of Phase 3 of the skill.

4. **Price it with a live estimate, and show the user.** `POST /v1/estimates` with
   `{"kind":"image","model":"<model>","prompt":"<final prompt>","numImages":1}` (2 to 4 only for more pictures
   of the same idea). It charges nothing,
   it returns `credits`, `balance` and `sufficient`, and **it is the only place a price may
   come from** — never quote a credit cost from memory, from a log file, or from
   `MASTER_CONTEXT.md`. Wait for explicit confirmation before generating. If `sufficient` is
   false, *F. Money* above says what to tell them; the response carries `topUpUrl`.

   Its `warnings` array is advice on the prompt and never a verdict: **a weak prompt prices,
   charges and renders exactly like a strong one**, so
   Phase 3 of the skill is the real quality gate, and a prompt here says "sunlit
   kitchen, soft window light from camera-left" rather than "cinematic kitchen".

   Two things the estimate will not catch: it looks up no picture, so a wrong id in
   `referenceAssetIds` shows only at the call, and it
   does not run moderation — so a prompt the estimate blessed can still come back `422`.

5. **Generate.** Run the matching `scripts/generate_image.py` with `--prompt`,
   `--aspect-ratio`, `--n`, and reference images. The script polls a render that answers `running`, then hands back finished images,
   with `creditsCharged` telling you what it actually cost.

6. **Visual QA.** Read each output image. Check for: garbled small text (the most common
   GPT Image failure), extra fingers / wrong limb count (Nano Banana failure), wordmark
   drift, wrong text count, UI proportion drift. Regenerate with a revised prompt if defective
   (cap 2 retries). **Each retry is a fresh charge**, there is no free re-roll, inside the yes
   *F. Money* got. Report the extra credits at the end of the run.

7. **Hand off the image paths** to the user's separate `meta-ad-builder` skill — that's the
   skill that uploads to Meta, writes ad copy, clones page/ad-set/CTA, etc. The image-ad skills
   produce *images*, not *ads*.

---

## Standard workflow — clone an existing ad into a reusable template

Use the `clone-image-ad` skill (single model-agnostic skill — Phase 1 asks which generator to
validate against, Phase 8 optionally cross-validates on another).

The 10-phase workflow lives in `shared/skills/clone-image-ad/prompting/guide.md`. Key checkpoints:

- **Phase 2 (visual analysis)** — describe the reference structurally, separating brand-specific content from format/structure.
- **Phase 4-5 (generate + iterate)** — round-trip the prompt through the skill's own validator until structure is faithful. Cap at 4 iterations.
- **Phase 6 (generalize)** — replace `[BRAND]`-marked elements with `{placeholder}` variables.
- **Phase 7 (test with different brand)** — fill placeholders for a different brand and regenerate. If structure breaks, refine the placeholder set.
- **Phase 8 (cross-model validation, optional)** — round-trip the same template through another model and document deltas in the `Model notes:` block.
- **Phase 9-10 (document + save)** — append a new T<n> entry to `prompting/prompt-library.md` with the required structure.

A clone run is many pictures — 4 to 9 when it makes the user's own ads, 2 to 7 when it makes a
template. **Estimate the whole run up front, not each call**, so the user approves a total rather
than being asked picture by picture.

The library is append-only. New templates start at T43 — the next free number after the
seeded T1-T39 and the T40-T42 added since.

---

## What this ecosystem does NOT do

Surface these limits clearly when the user asks for anything outside scope:

- **Meta upload.** Different skill — `meta-ad-builder` (in `shared/skills/meta-ad-builder/`). The image-ad skills produce image files; the ad-builder skill handles cloning page/ad-set/CTA, writing copy, and uploading as paused ads.
- **Ad copy writing.** Different skill (the user's `meta-ad-builder` or equivalent handles body/headline).
- **Video, carousel, DCO ads.** Image only. For video, the `novoads-api` skill owns the video models.
- **Masked or region editing.** No model on this API has a mask, a region select or an inpainting path. An edit described in words is on the five GPT models and routes to `chatgpt-image-ad`; any other model can only redraw from the original as a reference, which is a fresh generation: say that, don't imply an edit.
- **Cross-model in one run.** If the user wants GPT Image AND Nano Banana variants of the same prompt, run the generators sequentially. Each generator skill is locked to its own models: `chatgpt-image-ad` to `gpt-image-2.6-sunburst`, `nano-banana-image-ad` to `nano-banana-pro` (or `nano-banana-3` by name).

---

## Files this ecosystem owns

```
skills/
  chatgpt-image-ad/
    SKILL.md
    scripts/generate_image.py
  nano-banana-image-ad/
    SKILL.md
    scripts/generate_image.py
  clone-image-ad/
    SKILL.md

shared/skills/
  image-ad-prompting/      ← shared brain (this folder)
    OVERVIEW.md            ← this file
    prompting/
      prompt-library.md
      template-format.md
      safety-suffixes.md
    library/
      README.md
      templates.jsonl
    scripts/
      pick-template.py
      ad-moments.py
      check_library.py
  chatgpt-image-ad/
    prompting/guide.md
  nano-banana-image-ad/
    prompting/guide.md
  clone-image-ad/
    prompting/guide.md
```

---

## For human onboarding

If you're a human reading this for the first time:
- See [library/README.md](library/README.md) for the 1,475 finished still ads, and `scripts/pick-template.py --gallery` for a page with each idea in a sentence or two.
- See [prompt-library.md](prompting/prompt-library.md) for the 40 validated ad templates that have a number.
- See [chatgpt-image-ad/SKILL.md](../../../skills/chatgpt-image-ad/SKILL.md) and [nano-banana-image-ad/SKILL.md](../../../skills/nano-banana-image-ad/SKILL.md) for hands-on usage.
- The `clone-image-ad` skill is for *making new templates*, not generating ads — only invoke it when you want to add to the library.
