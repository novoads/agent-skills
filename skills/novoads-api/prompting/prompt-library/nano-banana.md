# Nano Banana Pro — image prompting and QA

**Vendor guide:** [Google Cloud — Ultimate prompting guide for Nano Banana](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana)

## The endpoint

**Image generation:** `POST /v1/images`. One endpoint serves every image model; you pick
with `model`.

It usually answers with the images: the call blocks for the render (typically 60–90 seconds) and comes back
with the finished images in `images[]`, along with `creditsCharged` and the `model` that ran.
A render still going after about 105 seconds answers `status: "running"` with no images instead (API 2.39.0): poll `GET /v1/generations/{jobId}` to a terminal status and read `outputUrl` and `outputAssetId` there, with `images[]` on a job of several. Never resubmit it; that job is already paid.

Use it for:
- Influencer recreation stills (see [influencer-recreation.md](influencer-recreation.md))
- Product showcase starting frames (see [product-showcase.md](product-showcase.md))
- Character sheets (see [character-sheet.md](character-sheet.md))
- Standalone stills (product heroes, lifestyle shots, etc.)

**There is no Nano Banana video route.** `/v1/b-roll` and `/v1/scene` do not exist on this API.
For an ambient product clip, generate a silent video with `omni-flash` or `seedance-2.0` — see
the `novoads-api` skill's SKILL.md.

## Model selection

There are **two** Nano Bananas here, with the same request: `nano-banana-pro`, the default, and
`nano-banana-3` (Google's Nano Banana 3), sent only when the user names Nano Banana 3. The
`nano-banana-2` / `nano-banana-edit` / legacy `nano-banana` split is gone, so **there is no variant
question to ask the user** — the old "Nano Banana 2 or Pro?" prompt is void: Pro, unless they name 3.

The image models this page routes between, all on the same endpoint (the three Seedream ids, `seedream-5.5`, `seedream-5-lite` and `seedream-5-pro`, are in [reference.md](../../reference.md)):

| API `model` value | When to use |
|---|---|
| `gpt-image-2.6-sunburst` (the API default since deployed spec 2.58.0) | Typography, dense small text, UI mimicry, and the one to name when labels and fine detail have to come back exact. The newest; slower than Flare. |
| `gpt-image-2.6-flare` | The same grid and the same price as 2.6 Sunburst, faster. The everyday choice in the GPT family. |
| `gpt-image-2.5-sunburst` | The 2.5 Sunburst, still offered, at 2.6's price. It can come back larger than 2.6 (a square at 2048 x 2048 at `medium`, up to 2160 x 3840 at `9:16` at `high`, where 2.6 is 1024 x 1024 and 1088 x 1920 at every `quality`): name it when the size matters, and read `width` and `height` on the response. |
| `gpt-image-2.5-flare` | The 2.5 Flare, still offered, at the same price. |
| `gpt-image-2` | The original GPT model. OpenAI switches it off on February 10, 2027: name `gpt-image-2.6-sunburst` in its place. Same six ratios, same reference cap, same prompt ceiling as the four above; its own price at `high`. |
| `nano-banana-pro` | Photoreal humans, material realism, multi-reference blending, character continuity. |
| `nano-banana-3` | Nano Banana 3, only when the user names it. The same request as `nano-banana-pro`: the same ten ratios, 14 references, 50,000 characters. The craft on this page was learned on Pro and is untested on 3. |
| `reve-2.1` | Retired (API 2.48.0): refused before any charge with `400` `invalid_input`, `details.reason: "model_retired"`. For a third opinion, render on another model in this table. |

The five GPT rows share one request grid, so moving between them is a one-word change in the body.
The four 2.5 and 2.6 rows also charge the same as each other, so moving among those four does not
re-price the call; `gpt-image-2` has its own schedule.

**Credits:** every price comes from a live `POST /v1/estimates` in the current session. Do not
quote a figure from memory, from `logs/novoads-api.jsonl`, or from `MASTER_CONTEXT.md` — none of
them hold prices, deliberately. Report what actually happened from `creditsCharged` on the
response. **Name the model in the estimate body:** the schedules differ by more than 3× across
the image models, so an estimate that omits `model` prices `gpt-image-2.6-sunburst`, the
default.

## Request body

See [reference.md](../../reference.md) for the full schema. Key fields:

- `model` (required) — `nano-banana-pro` for the stills this file covers
- `prompt` (required) — the image prompt; follow the template and checklist below
- `aspectRatio` (optional, **defaults to `1:1`**): `nano-banana-pro` takes `1:1` `2:3` `3:2` `3:4` `4:3` `4:5` `5:4` `9:16` `16:9` `21:9`. Always set it explicitly; the default is rarely the shot you want. (the GPT models do **not** take `3:2`, `3:4`, `4:3` or `5:4`.)
- `referenceAssetIds` (optional): up to **14** `assetId` strings from `POST /v1/uploads` (spec 2.7.0; each of the five GPT models caps at 4, each Seedream 5 model at 10). Order is preserved and may be addressed positionally from the prompt. Few well-chosen references beat many.
- `numImages` (optional, default 1) — 1–4 variants of the **same** prompt, in one call. Charged per image.
- `productId` (optional) — organizational only; it does not influence what is generated.

The request schema is **strict**: an unrecognized field, or an aspect ratio from another model's
grid, is a `400` before anything is charged.

**References are uploaded once.** `POST /v1/uploads` returns an `assetId` you can reuse
across calls. Re-uploading the same file produces a different id for the same picture, so do it
only when a call or a job built on the old id fails.

## Checklist

- [ ] Follow the vendor guide for framing **subject**, **style**, and **constraints**.
- [ ] State whether the output should be **photoreal**, **illustration**, **product hero**, etc.
- [ ] Set `aspectRatio` explicitly — never rely on the `1:1` default.
- [ ] Avoid polish words (`cinematic`, `ultra-detailed`, `hyperrealistic`). They produce the plastic "looks AI" render; describe the light source, the surface, the flaw instead. The estimate's `warnings` name `cinematic` and not the other two, so the checklist is the check.
- [ ] Price the run with `POST /v1/estimates` and get an explicit yes before generating. Say the second tries before the yes: up to 2, each charged, so the most it can cost is three times the quote.
- [ ] Run **post-generation QA** (below) before treating the image as final.

### Post-generation QA (mandatory)

The response usually contains the finished image, so QA starts at once. A render that outlasts
the POST's wait answers `running` instead: QA it once the polled job has `succeeded`. Check for:

- Extra or missing **hands** or **fingers**; wrong finger count; fused or blurred digits
- Wrong number of **limbs**; duplicated or missing arms/legs; impossible **joints** or poses
- **Face:** duplicate or merged features, asymmetry beyond natural range, distorted eyes or teeth
- **Objects:** merged geometry, floating items, melted product edges (product shots)
- **Artifacts:** obvious seams, texture soup, stray body parts at frame edges
- **Small text:** this is Nano Banana's weak spot. If legible dense text is the point of the image, the job belongs on `gpt-image-2.6-sunburst`.

If anything looks off, follow the **Regeneration loop** — do not hand a defective still to the
user as the only option without at least one retry (unless they explicitly waive QA).

### Regeneration loop

1. **Inspect** the image from the `images[].url` in the response, or from `outputUrl` on the polled job if it answered `running` (the URL is presigned and expires: `expiresInSeconds` says when; re-read the job with `GET /v1/generations/{jobId}` for a fresh one).
2. If **defective:** compose a **new prompt** that names the fix (e.g. "exactly two hands visible, five fingers each," "single coherent face," "product label sharp and readable"). Keep the creative intent; add corrective constraints rather than resending the identical body.
3. Call `POST /v1/images` again with the same `model`, `aspectRatio`, `referenceAssetIds` and `productId` as before unless you are intentionally changing them, and a new `idempotencyKey`: the first call's key answers with its first, defective picture, whatever the new prompt says.
4. **Cap:** at most **2** regeneration attempts after the first image (**3** total per deliverable). After that, describe the remaining issues, show the best attempt, and ask the user how to proceed.
5. **Credits:** each generation bills separately and there are no free re-rolls. The yes covers QA retries inside the cap when its line said the most the run can cost: three times the quote. Report the cumulative `creditsCharged` when you present results.
6. **Do not blindly retry a `500`.** Send it again only identical and with the same `idempotencyKey`, which answers with a job that already landed, charged once; under a new key, or none, a resubmit can render and charge twice. A call sent without a key: check `GET /v1/generations` for a job that already landed first. (A `502 provider_failed` is different — the provider broke and credits are refunded automatically.)

Full agent steps: [SKILL.md — Generated image QA](../../SKILL.md).

## Template

```text
{{SUBJECT}}. Style: {{STYLE}}. Composition: {{COMPOSITION}}. Lighting: {{LIGHT}}. Background: {{BG}}. Avoid: {{AVOID}}.
```

## Example

```text
Minimal product hero: matte black earbuds on concrete, soft studio three-point lighting, subtle reflection, no people, no extra props.
```

## curl example

```bash
KEY=$(python3 -c 'import uuid; print(uuid.uuid4())')  # one per picture, kept for this call's resends
source .env && curl -sS -X POST \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "nano-banana-pro",
    "prompt": "Minimal product hero: matte black earbuds on concrete, soft studio three-point lighting, subtle reflection, no people, no extra props.",
    "aspectRatio": "1:1",
    "idempotencyKey": "'"$KEY"'"
  }' \
  "https://api.novoads.ai/v1/images"
```

The response is the finished job only when the render finishes in time: `images[]` with presigned URLs, plus `creditsCharged` and the
`model` that ran. One still going after about 105 s answers `status: "running"` with no images (API 2.39.0): poll
`GET /v1/generations/{jobId}` to a terminal status and read `outputUrl` and `outputAssetId` there, with `images[]` on a job of several. Never resubmit it; that job is already paid. The `idempotencyKey` is new for every picture and the same on a resend of that call after a timeout, a `429` or a `5xx`, which answers with the first call's job instead of a second charge; a new or corrected picture takes a new key, since a key answers with its first picture whatever the prompt now says. Price it first:

```bash
source .env && curl -sS -X POST \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "kind": "image",
    "model": "nano-banana-pro",
    "prompt": "Minimal product hero: matte black earbuds on concrete, soft studio three-point lighting, subtle reflection, no people, no extra props.",
    "numImages": 1
  }' \
  "https://api.novoads.ai/v1/estimates"
```

On Nano Banana 3, named by the user, both bodies say `"model": "nano-banana-3"`: the estimate names the
model the call sends, and the two are priced apart.
