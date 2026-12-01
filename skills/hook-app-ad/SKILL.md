---
name: hook-app-ad
metadata: {packVersion: 1.8.0}
description: >-
  Makes a short vertical ad for an app or a site out of the user's own screen recording, on
  the Novoads REST API: one of our faces copies one of our hook moves and says one line, then
  the recording plays, joined on the server with captions and a music bed if wanted. Use for
  "make an ad for my app", "an ad from my screen recording", "turn this app demo into an ad",
  "a hook before my demo", "a face says one line and then my app plays", "UGC ad for my
  SaaS". Needs a screen recording the user owns. The face and the move come from a fixed list
  by id, never from a photo or clip of a real person. Prices every step with a live estimate
  before it spends. Not for a UGC ad about a product with no recording, a longer script said by
  an actor, or a scene written in words (those are novoads-api); not for rebuilding someone
  else's video ad (clone-video-ad); not for moving a still picture (image-to-motion).
---

# Hook and app recording ad

A short ad for an app, in two parts that the server joins:

1. **The opening**, about four seconds, `9:16`, with sound. One of our faces copies the move of one
   of our hook clips and says one line. You pick the face, the move and the line; we write the
   prompt on our side. No file goes in.
2. **The user's own screen recording.** It plays right after the last word, so the ad cuts from the
   line to the app doing what the line promised.

Everything that spends is priced with `POST /v1/estimates` and approved first. The line has its own
approval, separate from the price.

**This skill owns the order and the craft. The HTTP mechanics belong to the pack:** auth, strict
bodies, status codes, polling, rate limits and error envelopes are in
[`../novoads-api/SKILL.md`](../novoads-api/SKILL.md) and
[`reference.md`](../novoads-api/reference.md). This file names the endpoints and the fields this ad
needs, and nothing here repeats what those say.

## Before anything

- **Base URL:** `https://api.novoads.ai/v1` (host overridable with `NOVOADS_BASE_URL`, host only).
- **Auth:** `Authorization: Bearer $NOVOADS_API_KEY`, read from `.env` at the repo root.
- **Check:** `./scripts/check-novoads-env.sh`. If it is missing, run `./scripts/setup.sh`.
- **Never** print API keys, commit `.env`, or paste a key into `MASTER_CONTEXT.md`.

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

**Check that this deployment offers it, before you ask for anything.** `GET /v1/openapi.json` (public,
no key) must list both `/hooks` and `/videos/hooks`. If either is absent, say "this Novoads
deployment does not offer the hook opening yet" and stop: there is no other way to make it, and an
opening improvised with another model is a different ad.

## What the user must bring, and what is refused

| | |
|---|---|
| **Their screen recording** | MP4 or MOV, a recording of their own app or site, or of a product whose owner agreed. Best under 60 seconds, vertical. It plays whole, up to 180 seconds for the whole ad |
| **One promise** | What the app really does, in the user's words. A number only if they gave it |
| **Never a real person** | The face is one of ours, by id from `GET /v1/hooks`. A photo, a clip, a celebrity or a "make it look like" ask is not possible here. Say so in one line and offer the faces |
| **Never a file for the opening** | The opening is made from a line and ids. It takes no picture, style, logo or background |

## The flow

1. [The recording, stored and checked](#1-the-recording), which spends nothing.
2. [The face, the move and the line](#2-the-face-the-move-and-the-line), which spends nothing.
3. [Gate 1: the line](#3-gate-1-the-line), approved on its own.
4. [Gate 2: the price](#4-gate-2-the-price): every paid call, one total, one yes.
5. [The opening](#5-the-opening), paid.
6. [The word check](#6-the-word-check), paid, very small.
7. [The ad put together](#7-the-ad-put-together), paid.
8. [Hand over](#8-hand-over).

### 1. The recording

Ask for the file, what the app does in one sentence, who it is for, and the ad's language. Then
store it once and check it, both before any price:

```bash
# the exact size in bytes, and the type
F=path/to/recording.mp4
BYTES=$(stat -f %z "$F" 2>/dev/null || stat -c %s "$F")
TYPE=video/mp4   # video/quicktime for a .mov

curl -sS -X POST https://api.novoads.ai/v1/uploads \
  -H "Authorization: Bearer $NOVOADS_API_KEY" -H "Content-Type: application/json" \
  -d "{\"contentType\":\"$TYPE\",\"sizeBytes\":$BYTES}"
# it answers assetId, uploadUrl and headers. PUT the bytes with those headers copied exactly:
curl -sS -X PUT -H "Content-Type: $TYPE" -H "Content-Length: $BYTES" --data-binary @"$F" "$UPLOAD_URL"
```

The `assetId` lasts across calls and across ads, so the same recording is stored once. Then the free
check, with the recording alone:

```bash
curl -sS -X POST https://api.novoads.ai/v1/estimates \
  -H "Authorization: Bearer $NOVOADS_API_KEY" -H "Content-Type: application/json" \
  -d '{"kind":"assembly","clips":[{"assetId":"ASSET_ID"}],"aspectRatio":"9:16"}'
```

A refusal names the file's problem: say it plainly, ask for another file, and nothing was charged. A
price back means the recording can be put together. Two things to settle while it is free:

- **Its shape.** A phone's own recording (taller than `9:16`) fills the ad, with a little of its top
  and bottom trimmed: ask the user to keep what matters away from the very top and bottom. A wider
  recording, a computer's or a tablet's, plays at full width over a blurred copy of itself.
- **Its end.** A phone's own recording loses its last moment by itself, where the phone shows what
  stopped it. Any other recording keeps its end. Ask whether the app's part runs to the end; if not,
  ask for the second it ends and send it as `outSeconds`. Trim the start with `inSeconds` only when
  they ask.

### 2. The face, the move and the line

```bash
curl -sS https://api.novoads.ai/v1/hooks -H "Authorization: Bearer $NOVOADS_API_KEY"
```

The answer has `faces` (each with its name and a picture link), `hooks` (each with what the person in
it does, and a preview link), `defaults` (the face and the move already picked), `lineLimits` (the
most words and characters a line holds, **per language**), and the sizes. The links last as long as
`urlsExpireInSeconds` says. The list can change, so never keep one from memory.

Show the faces as numbered choices with their names, and each move in words, then ask once. Call a
face by its name and a move by what the person does, never by the person in the preview: that is
another face, and the ad shows the face the user picks.

**Match the move to the line.** A close move fits a confession, a shocked look fits a result, a palm
to the lens fits a warning, a hand to the glasses in a car fits a casual find. The descriptions from
`GET /v1/hooks` are the truth; these are how we use them.

**Write the line.** One thought, said to "you", in the ad's language as a native speaker says it. It
is written for that language, never translated word for word. The pain it ends or the result it
gives; never the brand first, because the viewer does not know the name yet and the recording shows
it. No list, no second sentence, no invented number. Plain words only: the API drops emoji and double
quotes, and refuses words in brackets, parentheses, braces or asterisks before any charge, because
they read as stage directions. A coined name is left out, or spelled as it sounds, in letters.

Examples, in three patterns: a confession ("Nobody told me about this app."), a result ("My fridge
planned dinner all week."), a warning ("Stop wasting the food you bought.").

### 3. Gate 1: the line

Write three lines within `lineLimits` for the ad's language, and **count both the words and the
characters of each** before you show it. A line the user typed is one of the three, held to the same
limits. Show them in one block and ask for an explicit approval:

```
The line (please confirm before I price anything)
  1. "…"   (N words, N characters)
  2. "…"
  3. "…"
Face: [name] | Move: [what they do] | Language: [language] | within the limits: yes
Which line? (1, 2 or 3, or tell me what to change)
```

The face says exactly what is approved. Changing the line later means paying for the opening again.
An approval of a price is never an approval of the line, and the other way round.

### 4. Gate 2: the price

Ask once whether they want captions (a style from `GET /v1/caption-presets`, or none) and music under
the ad. Then price everything the plan needs, in one go:

| Estimate | Body |
|---|---|
| The opening | `{"kind":"hook"}`, or with `"resolution":"1080p"` if they asked for the bigger size (then price both) |
| The word check | `{"kind":"transcript"}` |
| The put-together | `{"kind":"assembly","clips":[{"assetId":…}],"aspectRatio":"9:16","captions":{"preset":…}}` with the recording alone, since the opening does not exist yet. The real call is priced again before it is spent |
| Music, if wanted | `{"kind":"music"}` |

Show each amount, the total, the balance and how many such ads it covers. One yes covers the whole
plan, except a step the user changes. If the balance is short, show by how much and the `topUpUrl`
from the estimate. Never offer a price below the estimate's, and never quote a number from this file
or from memory.

### 5. The opening

```bash
curl -sS -X POST https://api.novoads.ai/v1/videos/hooks \
  -H "Authorization: Bearer $NOVOADS_API_KEY" -H "Content-Type: application/json" \
  -d '{"line":"…","language":"en","faceId":"…","hookId":"…","idempotencyKey":"a-new-key-for-this-take"}'
```

`202` with a `jobId`, charged now. Poll `GET /v1/generations/{jobId}` to the end: it takes minutes.
Use a new key for every new take, so a retry never charges twice; the same key returns the first take
for 24 hours. After a timed-out call, look in `GET /v1/generations` before sending anything again.

Read `line` in the answer: it is what the face will say, with emoji and double quotes taken out. If
it differs from the approved line, show both.

### 6. The word check

```bash
curl -sS -X POST https://api.novoads.ai/v1/transcripts \
  -H "Authorization: Bearer $NOVOADS_API_KEY" -H "Content-Type: application/json" \
  -d '{"jobId":"JOB_ID"}'
```

Show where the words differ from the approved line, the app's name and any number first. Keep the end
of the last word and the take's `durationSeconds`, in seconds: the opening is cut a moment after that
word. Have the user watch the take: the face, the mouth, the move.

**A take that missed is a new paid take.** Price it, ask, and change one thing only: the line, the
face or the move. Spelling a name as it sounds is one change. Never three.

### 7. The ad put together

Pick a music job if they wanted it (`POST /v1/music`, instrumental; one charge makes two takes), and
a caption style. Then price the real assembly once more with the opening in it, and wait for a yes if
the number moved:

```json
{"kind":"assembly","clips":[
  {"jobId":"TAKE_JOB","outSeconds":LAST_WORD_END_PLUS_A_MOMENT},
  {"assetId":"RECORDING"}],
 "aspectRatio":"9:16","cutPauses":false,
 "captions":{"preset":"…"}}
```

Send the same fields to `POST /v1/assemblies`, with an `idempotencyKey` and no `kind`. It answers
`202` and a `jobId` to poll. What matters:

- **`outSeconds` on the opening** is the end of its last word plus a small moment, never past the
  take's `durationSeconds`, so the word is whole and the recording starts at once.
- **`cutPauses: false`**: the move plays as one take from its first frame, and the recording keeps its
  own pauses.
- **`aspectRatio` is `9:16`**, the opening's shape.
- Send `outSeconds` on the recording when the user said the app's part ends sooner. A phone's own
  recording loses its last moment by itself.
- **Look at a frame that shows the captions.** Styles place their words in different places, and on a
  close face some sit in the middle, over the mouth. `captions.position: "bottom"` moves them off the
  face, where TikTok and Instagram put their own text over the picture: say that to the user. A
  different style or place is a new put-together, priced and asked for.

### 8. Hand over

Give the user the file (`GET /v1/generations/{jobId}/watch`, or `outputUrl`) and:

- **The total, read from the API.** Add each job's `creditsCharged`, never worked out from a rate. A
  failed or blocked job gave its charge back: leave it out.
- **Watch it as a stranger.** Does the opening make them want the app? Does the recording start on the
  cut, with no menu and no phone controls? Do the captions read right?
- **The next ad:** three new lines on the same face and move, or another face or move, with the same
  recording, which is already stored.

**If only the opening can be made** (the recording cannot be read, or the put-together fails twice):
give the take's link and the second its last word ends, and the user cuts and places the recording in
their own editor.

## When something is refused

| Answer | What to do |
|---|---|
| `404` on `/hooks` or `/videos/hooks` | Not offered here, or not for this account. Say so and stop. Nothing was charged |
| `400`, `details.code` `line_missing` or `line_too_long` | Nothing was charged. Count the line against `lineLimits`, shorten it and show it again |
| `400`, `line_marks` | Words in brackets, parentheses, braces or asterisks. Take them out |
| `400`, `face`, `hook`, `language` or `resolution` | A wrong id. The accepted ones are in `options` |
| `400` from the recording at step 1 | The file's problem is named. Ask for another file |
| `402` | Not enough credits. Show the gap and the top-up link. Do not retry |
| `422` | The line was refused for its content. Rewrite it, or stop. Never send the same words again |
| `429` | Wait `retryAfterSeconds`. Never loop |
| `500` or a timeout | It may have run and charged. `GET /v1/generations` first; with the same `idempotencyKey` a retry never charges twice |
| `503`, `details.reason: not_configured` | Hook takes are not available right now. Nothing was charged. Say so and stop |
| A job that `failed` | Its `error` says why and its credits are refunded. A `reasonCode` starting `vendor`, or none: send once more with a new key. A content reason: a new line. Failed again: stop |
| The put-together failed | Refunded. Try once more with a fresh price. Failed again: hand over the opening alone |

## Boundaries

| The user wants | Skill |
|---|---|
| A talking UGC ad about a product, a longer script, a scene written in words | `novoads-api` |
| Somebody else's video ad, rebuilt for their product | `clone-video-ad` |
| A still that should move | `image-to-motion` |
| A new voice on a finished video | `change-voice` |
| Only the opening, for an ad they cut themselves | this skill, stopping at step 6 |
