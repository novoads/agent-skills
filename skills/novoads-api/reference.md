# Novoads REST API reference

Companion to `SKILL.md`. Read that first for the call sequence. This file is the field-level detail and the lab notebook.

**The authority is <https://api.novoads.ai/v1/openapi.json>.** Where this file and the spec disagree, the spec wins, except in *Known discrepancies* below, where the spec is wrong and this file says so.

## Contents

**Before your first call**

- [Base URL and auth](#base-url-and-auth)
  - [Use `curl`. A `403` with `error code: 1010` is Cloudflare, not your key](#use-curl-a-403-with-error-code-1010-is-cloudflare-not-your-key) · [Ad analysis is on this API now](#ad-analysis-is-on-this-api-now)
- [Endpoints](#endpoints)

**Endpoint reference**

- [POST /uploads](#post-uploads)
- [POST /estimates](#post-estimates)
- [POST /videos](#post-videos)
  - [`audioEnabled`](#audioenabled) · [`startImageAssetId` and `referenceAssetIds` are two modes, not two fields](#startimageassetid-and-referenceassetids-are-two-modes-not-two-fields) · [`happywan`: a video in](#happywan-a-video-in) · [`omni-flash` inputs (API 2.30.0)](#omni-flash-inputs-api-2300) · [`resolution` is a price field, and `GET /models` sets it per model](#resolution-is-a-price-field-and-get-models-sets-it-per-model) · [`kling-v3-pro` (API 2.38.0)](#kling-v3-pro-api-2380) · [`kling-v4.5`](#kling-v45) · [`productSwap`: an actor holds your product (API 2.42.0)](#productswap-an-actor-holds-your-product-api-2420)
- [POST /images](#post-images)
  - [A slow render answers `running`: poll it (API 2.39.0)](#a-slow-render-answers-running-poll-it-api-2390) · [`preset`: upscale only (API 3.0.0)](#preset-upscale-only-api-300) · [Chain from `images[].assetId`, never from `images[].url`](#chain-from-imagesassetid-never-from-imagesurl) · [`sourceAssetId` — editing an image (spec 2.10.0, the GPT models only)](#sourceassetid--editing-an-image-spec-2100-the-gpt-models-only) · [The response can be the only copy of images 2..N](#the-response-can-be-the-only-copy-of-images-2n)
- [POST /captions, POST /videos/{jobId}/captions](#post-captions-post-videosjobidcaptions)
  - [Presets and pricing](#presets-and-pricing) · [Failure modes](#failure-modes)
- [POST /transcripts](#post-transcripts)
  - [Pricing](#pricing) · [Failure modes](#failure-modes-1) · [What it does not do](#what-it-does-not-do) · [One thing it does that you cannot see](#one-thing-it-does-that-you-cannot-see)
- [POST /music](#post-music)
  - [Failure modes](#failure-modes-2)
- [GET /voices](#get-voices)
  - [Pricing](#pricing-1) · [Failure modes](#failure-modes-3) · [What it does not do](#what-it-does-not-do-1)
- [POST /voiceovers](#post-voiceovers)
  - [Pricing](#pricing-2) · [Failure modes](#failure-modes-4) · [What it does not do](#what-it-does-not-do-2)
- [POST /voice-changes](#post-voice-changes)
  - [Pricing](#pricing-3) · [Failure modes](#failure-modes-5) · [What it does not do](#what-it-does-not-do-3)
- [POST /background-removals](#post-background-removals)
- [POST /videos/animate-actor](#post-videosanimate-actor)
- [GET /hooks, POST /videos/hooks](#get-hooks-post-videoshooks)
- [POST /assemblies](#post-assemblies)
- [GET /generations](#get-generations)
- [GET /generations/{jobId}](#get-generationsjobid)
- [GET /generations/{jobId}/watch](#get-generationsjobidwatch)
- [GET /products, POST /products](#get-products-post-products)
- [GET /models](#get-models)

**Operating and troubleshooting**

- [Status lifecycle](#status-lifecycle)
- [Limits](#limits)
- [Errors](#errors)
  - [The shape of a 400](#the-shape-of-a-400) · [The causes of a 429](#the-causes-of-a-429) · [The causes of a 503](#the-causes-of-a-503) · [The 500 rule](#the-500-rule)
- [Known discrepancies](#known-discrepancies)
- [Prompt rules](#prompt-rules)

*Hand-maintained: update it when you add, rename or reorder a heading, until CI generates this list.*

---

## Base URL and auth

```
https://api.novoads.ai/v1
Authorization: Bearer novo_<64 hex>
```

The key is shown once, at creation, and cannot be retrieved afterward. Create and revoke at <https://novoads.ai/dashboard/settings?tab=api>. Maximum 10 live keys per organization.

API generations draw from the organization's plan credits at the same rate as the dashboard. There is no separate API wallet, no free API tier, and no separate API plan: any live subscription can generate here.

### Use `curl`. A `403` with `error code: 1010` is Cloudflare, not your key

**The API sits behind Cloudflare, and Cloudflare's bot rule refuses `python3-urllib` outright.** A request sent with Python's stdlib `urllib` default `User-Agent` comes back `403` carrying a bare edge page with **`error code: 1010`** — not a Novoads `{"error":{...}}` envelope, no `code`, no `requestId`. The same key, on the same endpoint, over `curl`, succeeds a second later.

It reads exactly like a revoked key or a dead subscription and is **neither**. Two tells:

- **The body is the wrong shape.** Every real Novoads failure is the `{"error":{"code",...,"requestId"}}` envelope in *Errors* below. An HTML-ish page with a numeric Cloudflare code never came from this API's application layer.
- **It hits everything at once.** On 2026-08-02 it took all three estimate calls simultaneously while a `GET /v1/products` issued moments earlier over `curl` had already succeeded. A genuine auth or plan failure would have refused that one too.

**The fix is the client, not the credential.** Use `curl`, as every example in this repo does. If you must call from Python, send a browser-like `User-Agent` — the default is the whole problem. Do not "fix" this by regenerating a key, checking the subscription, or telling the user their plan lapsed.

### Ad analysis is on this API now

Reading an existing ad into a structured hook, beats, casting and layout breakdown is **`POST /v1/analyses`** (spec `2.19.0`, verified live 2026-08-08). It is synchronous, the breakdown comes back in the response body, and there is no `jobId` to poll. The fee is **flat per call** whatever comes back — price it through `POST /v1/estimates` with `{"kind":"analysis"}` like every other spend, and quote the number that comes back rather than one from this file.

That fee is why it is never the default. Frames plus a transcript on the user's own machine cost nothing and read the whole runtime; the hosted call is what you reach for when there is no ffmpeg, when the read has to be structured rather than prose, or when the frame-by-frame pass has already failed. Offer it as the paid alternative, priced first, and let the user choose.

Older copies of this file said analysis was deliberately absent here. That stopped being true when `/analyses` shipped.

## Endpoints

| Method | Path | What it does |
|---|---|---|
| `POST` | `/uploads` | Mint a presigned PUT for a reference image or video. |
| `POST` | `/estimates` | Price a generation. Spends nothing. The only source of a credit number. |
| `POST` | `/videos` | Submit a video. `202`, charged, asynchronous. |
| `GET` | `/hooks` | The faces and the hook clips an opening can use, each with its id. Reads only, spends nothing. Where the deployment offers it. |
| `POST` | `/videos/hooks` | One opening: one of our faces copies one hook clip's moves and says one line. `202`, charged, asynchronous. Where the deployment offers it. |
| `POST` | `/videos/animate-actor` | Motion control: a library actor moved by a clip you upload. `202`, charged, asynchronous (API 2.43.0). Where the deployment offers it. |
| `POST` | `/assemblies` | Put one finished ad together from clips you already have. `202`, charged, asynchronous (API 2.56.0). Where the deployment offers it. |
| `POST` | `/background-removals` | Remove the background of a video up to 30 s, by `jobId` or uploaded `assetId`. `202`, charged, asynchronous (API 2.41.0). |
| `POST` | `/videos/{jobId}/background-removal` | Same operation, the job in the path. |
| `POST` | `/images` | Generate images, or run the `upscale` `preset` on one photo (the only `preset` since API 3.0.0). `200` with the images, or, for a render still going after about 105 s, `200` with `status: "running"` and no images: poll the job (API 2.39.0). |
| `POST` | `/music` | Generate a music bed from a prompt. `202`, charged, asynchronous. Returns **two** tracks. |
| `POST` | `/captions` | Burn subtitles into a generated or uploaded video. `202`, charged, asynchronous. |
| `POST` | `/transcripts` | The words of a video with their timings. **`200`, charged, SYNCHRONOUS — the transcript is in the response.** |
| `POST` | `/analyses` | Read an uploaded ad (video or still) into a structured breakdown. **`200`, charged, SYNCHRONOUS.** Flat per-call fee. |
| `POST` | `/competitor-ads` | Sweep a brand's live ads out of Meta's Ad Library. **`200`, charged, SYNCHRONOUS.** Behind a per-deployment flag. |
| `GET` | `/voices` | The voices you may speak in. Filterable, reads only, spends nothing. |
| `POST` | `/voiceovers` | Render a line of text as speech. **`200`, charged, SYNCHRONOUS — the mp3 is in the response.** Behind a per-deployment flag. |
| `POST` | `/voice-changes` | Re-perform the speech in a source in another voice. **Default `output: "audio"`: `200`, charged, SYNCHRONOUS — the mp3 is in the response.** `output: "video"` (a video source): `202` and a job to poll at `GET /generations/{jobId}`, whose `outputUrl` is the new mp4. Behind a per-deployment flag. |
| `POST` | `/videos/{jobId}/captions` | Same operation, source in the path. Generated videos only. |
| `GET` | `/caption-presets` | The caption styles, with tier and per-minute rate. |
| `GET` | `/generations` | List jobs, filterable and paginated. |
| `GET` | `/generations/{jobId}` | One job, with `outputUrl` once it has succeeded. |
| `GET` | `/generations/{jobId}/watch` | `302` to a freshly signed download URL. |
| `GET` | `/models` | The model catalog, with each model's grid and price. |
| `GET` `POST` | `/actors` | `GET` lists the actors you may cast: the library's and your own. `POST` saves a face that `POST /images` made from a description alone as your actor, with a `voiceId` from `GET /voices` and, if you want, a `name`; saving charges nothing. Where the deployment offers it. |
| `POST` | `/videos/talking-actors` | An actor from `GET /actors` says your script in a voice from `GET /voices`, or the person's own recording in place of the script (`recordingAssetId`, an upload, sent with `recordingConsent: true` once the person has said yes; the recording is then the voice). `202`, charged, asynchronous; price it with `POST /estimates`. Where the deployment offers it. |
| `POST` | `/product-cutouts` | A product photo and its name in, the product alone on plain white out. `202`, charged, asynchronous. |
| `POST` | `/post-productions` | A tighter copy of a finished video, beside the original. `202`, asynchronous; read the live spec. Where the deployment offers it. |
| `GET` `POST` | `/products` | List and create products. |
| `GET` `PATCH` `DELETE` | `/products/{productId}` | One product. |
| `GET` | `/products/{productId}/folders` | Folders under a product. Read-only. |

`GET /v1/openapi.json` is public and needs no key. There are **no** folder-creation, project, or add-to-project endpoints on v1.

---

## POST /uploads

Request:

```json
{ "contentType": "image/jpeg", "sizeBytes": 248193 }
```

`contentType` is one of `image/jpeg`, `image/png`, `image/webp`, `video/mp4`, `video/quicktime`, `video/webm`, `audio/mpeg`, `audio/wav`, and, for a talking actor's own recording only, `audio/mp4`, `audio/x-m4a`, `audio/ogg`, `audio/aac` and `audio/webm`. `sizeBytes` is the exact byte count, maximum 104,857,600 (100 MB).

**Audio uploads go to `POST /voice-changes`, `POST /assemblies` (`voiceOver` and `music`), the Seedance family's `referenceAudioAssetIds` (mp3 only) and a talking actor's `recordingAssetId` (`POST /videos/talking-actors`)**; everywhere else an audio `assetId` is refused by kind — `POST /transcripts` names it and says so. Minting one is free either way, so an audio id sitting unused costs nothing; sending it to the wrong endpoint is a `400`, not a conversion.

Response `201`:

| Field | Meaning |
|---|---|
| `assetId` | Use in `startImageAssetId` and `referenceAssetIds`, and on `omni-flash` in `referenceVideoAssetId`, `firstFrameAssetId` and `lastFrameAssetId`; on `kling-v3-pro` (API 2.44.0) and `wan-3.0` (API 2.53.0) in `lastFrameAssetId`; on `happywan` in `lastFrameAssetId`, and where its video in is open in `referenceVideoAssetIds` and `sourceVideoAssetId`; in `imageAssetId` on an image `preset` (API 2.40.0). Scoped to your organization. |
| `uploadUrl` | Presigned. PUT the raw bytes here. |
| `method` | The verb the URL was signed for. |
| `headers` | Send these on the PUT, byte for byte. |
| `expiresInSeconds` | 900. Request a new URL rather than retrying an expired PUT. |
| `maxBytes` | Ceiling this endpoint accepts. |

**`Content-Type` and `Content-Length` are both signed into the URL.** If either differs from what was returned, storage rejects the PUT with a 403 that looks like an auth failure and is not one. `image/jpeg; charset=utf-8` is the classic way to lose an hour here. Measure the file, do not estimate it.

**The `assetId` is ready the moment the PUT answers `200`.** It has no status and nothing to poll, and it is not a `jobId`: `GET /generations/{jobId}` reads only a `jobId`, the id a call that starts a job returns, and an `assetId` sent there gets an error, never a job, however long you wait.

**The `assetId` can be reused across calls.** It is the storage key itself, resolution is a stateless check plus a fresh presign on every call, and no call consumes it, from `startImageAssetId` or from `referenceAssetIds`. Upload the product photo once and reuse it across iterations and models. The **900 second expiry belongs to the upload URL, not to the asset** — that is the distinction most likely to be conflated. The spec makes no promise of how long an id lasts, so keep your source file: if a call cannot find or read the file behind an old id, or a job built on one fails and its `reasonCode` names no other cause ([Status lifecycle](#status-lifecycle)), upload the file again and send the new id. A second upload of the same bytes is the same picture under a new id.

---

## POST /estimates

Discriminated on `kind`, and strict: it takes the body of the call it prices, with `kind` added, and a name neither of them has is a `400`. The table lists the fields that move the price.

**There are more than two arms.** `kind: "caption"` prices `POST /captions`, `kind: "transcript"` prices `POST /transcripts`, `kind: "voiceover"` prices `POST /voiceovers`, `kind: "voice-change"` prices `POST /voice-changes`, `kind: "background-removal"` prices [`POST /background-removals`](#post-background-removals) (a `jobId` or an `assetId`, at most one; API 2.41.0), `kind: "motion-control"` prices [`POST /videos/animate-actor`](#post-videosanimate-actor) (`drivingVideoAssetId` required, `characterOrientation` and `resolution` as on the render; API 2.43.0) and `kind: "assembly"` prices [`POST /assemblies`](#post-assemblies) — see those sections for their fields and for the reason a sourceless quote is the minimum charge on the three that read the length of an optional source. Which arms a deployment publishes is flag-dependent (`music`, `transcript`, `voiceover` and `voice-change` each have their own, and `motion-control` appears only where `POST /videos/animate-actor` is offered); read the live `openapi.json` `discriminator.mapping` rather than counting them here.

**An arm's `kind` names the OPERATION, and the job it prices names its OUTPUT.** You estimate `voiceover` and `voice-change`; you poll a job whose `kind` is `"audio"`, exactly as with `music`. Neither is a typo to be fixed. `motion-control` works the same way: its job polls as `kind: "video"`.

| Field | `kind: "video"` | `kind: "image"` |
|---|---|---|
| `kind` | required, `"video"` | required, `"image"` |
| `prompt` | optional since API 3.61: the price is the same without it, and only one that is sent is checked for its length and read for `warnings`; a blank one is a `400` | the same; refused beside a `preset`, which takes none (API 2.40.0) |
| `model` | `seedance-2.0` (default), `seedance-2.5`, `seedance-2.6`, `seedance-2.0-mini`, `omni-flash`, `veo-3.1`, `kling-v3-pro` (API 2.38.0), `kling-v4`, `kling-v4.5`, `wan-3.0` (API 2.53.0), `magi-2`, `happywan`, `muse-video-2`. `sora-2` was removed in 2026-09: naming it is a `400` `invalid_input` | `gpt-image-2.6-sunburst` (API 2.57.0; the default since 2.58.0), `gpt-image-2.6-flare` (API 2.57.0), `gpt-image-2.5-sunburst`, `gpt-image-2.5-flare`, `gpt-image-2` (OpenAI switches it off on February 10, 2027), `nano-banana-3`, `nano-banana-pro`, `seedream-5.5`, `seedream-5-lite`, `seedream-5-pro` (API 2.39.0). `reve-2.1` is retired (API 2.48.0): naming it answers `400` `invalid_input`, `details.reason: "model_retired"`, not a price |
| `preset` | n/a | `upscale` in place of `model`, the only value since API 3.0.0: the quote of that render. Send it alone: `numImages`, `prompt`, `model`, `quality`, `resolution`, `outputFormat`, `frameCount`, `frameDurationMs` and `sourceAssetId` beside a `preset` are a `400`. The retired `image-to-ad` and `product-to-ad` are a `400` `invalid_input` here too. See [`preset`](#preset-upscale-only-api-300) |
| `productSwap` | `true` prices the swap and the render together, Seedance family only (not `seedance-2.6`), refused on any other model (API 2.42.0). See [`productSwap`](#productswap-an-actor-holds-your-product-api-2420) | n/a |
| `referenceVideoAssetIds`, `sourceJobId`, `sourceVideoAssetId`, `sourceTask`, `extendDirection` | `happywan`'s video in, where the OpenAPI document lists them: the same fields and rules as on `POST /videos`, sent here because every second of video sent in moves its price. `referenceVideoAssetIds` prices the clips on `seedance-2.6` too ([below](#seedance-video-and-audio-references-api-2350)). The files are measured the same way as on the render, and the quote is the same price. See [`happywan`: a video in](#happywan-a-video-in) | n/a |
| `durationSeconds` | 2 to 45 since `happywan` (3 to 30 before it; 3 since API 2.38.0) | n/a |
| `resolution` | `360p` `480p` `720p` `1080p` `4k`, **range-checked per model** | spelled exactly (`4k` is a `400`): `1K` `2K` `4K` on `nano-banana-pro` (API 2.36.0) and `nano-banana-3`, and `1.5K` `2K` on `seedream-5.5`, default `2K`; **moves the price** (API 2.36.0) |
| `numImages` | n/a | 1 to 4 |
| `quality` | n/a | `high` `medium` `low`, GPT Image models only, default `medium`; **moves the price** (API 2.36.0) |
| `outputFormat` | n/a | `png` `jpeg` `webp` on the GPT Image models, and `gif` on the two 2.6 ids (with `frameCount` and `frameDurationMs`); png, jpeg and webp do not move the price, a GIF is priced by its `frameCount`. Accepted so the quote carries the body you will send (API 2.36.0); `GET /v1/models` lists `outputFormats`, `frameCounts` and `frameDurationsMs` per model |
| `sourceAssetId` | n/a | Set when pricing an edit. The asset is not read here, only the shape of the call, so it need not be a real id. Refused beside a `preset` |
| `language` | `en` `es` `pt` `fr` `de` `it` `zh` `ja` `ko` `ar` `hi` | same |

Every model in both lists prices here, `veo-3.1` included (verified live, 2026-08-02, when `sora-2`, since removed, priced too; `seedance-2.5` added to the enum in deployed spec `2.13.0`, 2026-08-07; `kling-v3-pro` and the two Seedream 5 models in API 2.38.0 and 2.39.0, read off their PRs, not probed; `wan-3.0` in API 2.53.0, read off the deployed spec, not probed).

**The `2 to 45` span is the OUTER bound across the whole set, and one model renders all of it: `happywan`, at `480p` only.** Only `seedance-2.5`, `seedance-2.6`, `kling-v4`, `kling-v4.5`, `magi-2`, `happywan` and `muse-video-2` go past 15 seconds, and only `kling-v4.5` (at `480p` and `1080p`) and `happywan` (at `480p`) past 30; asking `seedance-2.0` for 20 is a `400` here rather than a quote for something it cannot render. The spec says so in the field's own description — read `GET /v1/models` for the per-model grid.

**`resolution` is accepted here because it moves the price** (not on `veo-3.1`, one flat price at every tier, so its `720p` is never a saving) — on `seedance-2.0`, `480p` is ≈two-thirds of the `720p` base, `1080p` is ≈2x it and `4k` ≈5x (read off the deployed spec 2.60.0, 2026-11-07). Like `durationSeconds`, the enum in the table is the schema's union and **not** what any one model accepts: the service range-checks it against the named model, so a tier outside the named model's `resolutions` in `GET /models` comes back `400` rather than a quote (verified live 2026-08-04, when mini's only tier was `720p`). Full per-model table and the mini caveat under *POST /videos → `resolution`*.

There is **no `styleFamily`** on either arm. The field was deleted from the whole API in spec `2.0.0`, and both arms are strict, so a body carrying it comes back `400 (root): Unrecognized key: "styleFamily"` (verified live, 2026-08-02).

**`audioEnabled` does not move the price.** The video arm takes it as `POST /videos` does, so the body you are about to send prices as it is, and a model whose sound is always on answers `400` to `false` here too.

**`durationSeconds` is validated against the *named model's* grid here, not against the 2–45 span in the table.** Same behavior as the prompt ceiling: on 2026-08-02, before it was removed from the API, `{"model":"sora-2","durationSeconds":11}` came back `400 durationSeconds must be one of 4, 8, 12 for sora-2.` while `8` priced cleanly (verified live). So the call that charges nothing catches an out-of-grid duration before the paid one does — one more reason to run it every time. On `happywan` the size counts too: 40 seconds at `720p` is a `400` `invalid_input` whose `details.code` is `invalid_duration` and whose message names `480p`, before any charge.

Response:

| Field | Meaning |
|---|---|
| `credits` | What the generation would cost. |
| `balance` | Organization balance at read time. A snapshot, not a reservation. |
| `sufficient` | `balance >= credits` at that moment. |
| `shortBy` | Present when short. |
| `topUpUrl` | Present when short. |
| `warnings` | Advisory craft advice: `[{ rule, message }]`. Omitted when nothing fires. **This endpoint is the only one that returns it** (verified live 2026-08-04). |

**`warnings` never refuses the call and never changes `credits`** — and it false-positives. See *Prompt rules* below before you act on one.

Pass `model` explicitly. **At four seconds the video schedules already span more than 45x across the set, and more than 340x across every cell the deployment publishes** (API 3.54.24) (the cheapest four-second render against the longest, largest one; both figures are derived by the API itself and printed in the `model` field's description, and they move with the schedules). Image schedules differ by more than 3x. Pricing the wrong model is a quote that disagrees with the invoice.

**The schema's 20,000-character `prompt` ceiling is not the one that binds.** The service applies the *named model's* limit here too, so a 5,000-character prompt priced as `seedance-2.0` is rejected at the estimate, which charges nothing, exactly as the paid call would reject it. Omit `model` and it is judged as `seedance-2.0`. Only `omni-flash`, `wan-3.0` and `happywan` genuinely accept 20,000; `magi-2` stops at 15,000 and `kling-v3-pro` at 2,500.

This endpoint refuses a churned organization with a 403, on purpose. `sufficient` is a claim that the generation would go through, so answering `true` to an account whose generation would then be refused is a quote that disagrees with the invoice.

**Two things the estimate does not check.** It looks up no id: `startImageAssetId`, `referenceAssetIds` and `productId` may stay in the body, and a wrong one shows only at the call. Two do move a price, the video `happywan` is sent and the clips `seedance-2.6` is sent, so on those two models the estimate measures the files (the table above). And it **skips moderation**, deliberately — running it would pay for a moderation call on every estimate for a verdict that almost never differs. So two gaps are left: an id that does not exist, refused at the call, and a prompt that prices clean here and fails moderation: `422` at generation. Nothing is charged in either case, except on `happywan`, `muse-video-2` and `seedance-2.6`, where a refusal by the model's own check comes after the charge and is refunded.

**What this endpoint does with the prompt, exactly.** The price does not depend on it at all — that comes from the model and the duration, resolution or image count, and on `happywan` and `seedance-2.6` the seconds of video sent in. The prompt is checked for two things: the named model's character ceiling, which is a hard `400`; and the craft rules, which are **advisory** and come back in `warnings` without affecting the price or the outcome. See *Prompt rules* below — they false-positive, so they are read and judged, not applied.

---

## POST /videos

Per-model request bodies, all `.strict()`.

**Shared by the five models before `kling-v3-pro` in the table below** (Kling's body: [its own section](#kling-v3-pro-api-2380)): `model`, `prompt`, `durationSeconds`, `aspectRatio`, `language`, `startImageAssetId`, `productId`. Only `model` and `prompt` are required. Beyond that the variants differ, and every difference is a `400` rather than a dropped field:

- **`referenceAssetIds`**: the four Seedance variants, since API 2.30.0 `omni-flash`, since API 2.53.0 `wan-3.0` (up to 9), and `happywan` and `muse-video-2` (up to 9 each, pictures only). `veo-3.1`, `magi-2`, `kling-v3-pro`, `kling-v4` and `kling-v4.5` have no such field.
- **`referenceVideoAssetIds`, `referenceAudioAssetIds`**: the four Seedance variants, since API 2.35.0 (`seedance-2.6` prices the clips). See [Seedance video and audio references](#seedance-video-and-audio-references-api-2350). `happywan` takes `referenceVideoAssetIds` too, up to 3 clips, and refuses `referenceAudioAssetIds` (`reference_mode`): it takes no sound yet. See [`happywan`: a video in](#happywan-a-video-in).
- **`sourceJobId` or `sourceVideoAssetId`, with `sourceTask` and `extendDirection`**: `happywan` only, where the OpenAPI document lists them: a finished video made longer at one end, or changed with words. See [`happywan`: a video in](#happywan-a-video-in).
- **`referenceVideoAssetId`, `firstFrameAssetId`, `lastFrameAssetId`, `seed`**: `omni-flash` only, and the last three only where the server publishes them. See [`omni-flash` inputs](#omni-flash-inputs-api-2300). Six exceptions: `kling-v3-pro` (API 2.44.0, [its section](#kling-v3-pro-api-2380)), `kling-v4`, `kling-v4.5`, `wan-3.0` (API 2.53.0), `happywan` and `seedance-2.6` also take `lastFrameAssetId`, beside the `startImageAssetId` it requires.
- **`resolution`**: only on a model whose `resolutions` in `GET /models` lists more than one value. See [`resolution`](#resolution-is-a-price-field-and-get-models-sets-it-per-model).
- **`audioEnabled`**: the four Seedance variants, `kling-v3-pro` (API 2.38.0), `wan-3.0` (API 2.53.0), `magi-2` and `happywan`. See below.
- **`productSwap`**: the Seedance family but not `seedance-2.6`, since API 2.42.0. See [`productSwap`](#productswap-an-actor-holds-your-product-api-2420).

There is **no `styleFamily`** on any variant. It was deleted from the API in spec `2.0.0` along with the blocking prompt rules it scoped, and the variants are strict, so sending it is a `400`.

| `model` | `durationSeconds` (default) | `aspectRatio` (default, with no start picture) | `refs` | `audio` | Prompt max |
|---|---|---|---|---|---|
| `seedance-2.0` | 4–15, any integer (**5**) | `16:9` (default) `9:16` `1:1` `4:3` `3:4` `21:9` | ≤9 images; video and audio (2.35.0) | yes | 4,000 |
| `seedance-2.5` | **4–30, any integer** (**5**) | same | ≤9 images; video and audio (2.35.0) | yes | 4,000 |
| `seedance-2.6` | **4–30, any integer** (**5**) | same | ≤9 images, up to 3 clips and 3 sounds beside them, or a start frame with an optional end frame (not both); the clips count in the price | yes | 4,000 |
| `seedance-2.0-mini` | 4–15, any integer (**10**) | same | ≤9 images; video and audio (2.35.0) | yes | 4,000 |
| `omni-flash` | 4, 6, 8, 10, 12, 15 (**8**); 12 and 15 from text, 1 to 3 images or a first frame alone | `9:16` (default) `16:9` | images + 1 video (2.30.0), limit in the OpenAPI document | — | 20,000 |
| `veo-3.1` | 4, 6, 8 (**8**) | `9:16` (default) `16:9` | — | — | 4,000 |
| `kling-v3-pro` (2.38.0) | 3–15, any integer | `16:9` `9:16` `1:1` | start frame, and an end frame beside it (2.44.0) | yes | 2,500 |
| `kling-v4` | 3 to 30, any integer (**5**) | `16:9` `9:16` (default) `1:1` | start frame, and an optional end frame beside it; no `referenceAssetIds` | always on (`audioEnabled: false` is a `400`) | 4,000 |
| `kling-v4.5` | **3 to 45, any integer** (**5**), at both sizes | `9:16` (default) `16:9` `1:1` `4:3` `3:4` `21:9` | start frame, and an optional end frame beside it; no `referenceAssetIds`, clips or sounds; a start or end picture under 300 px on a side is a `400` `invalid_input` (`details.code` `start_picture_too_small`), before any charge | always on (`audioEnabled: false` is a `400`) | 4,000 |
| `wan-3.0` (2.53.0) | 4–15, any integer (**5**) | `9:16` (default) `16:9` `1:1` `4:3` `3:4` | ≤9 images, or a start frame with an optional end frame (not both) | yes | 20,000 |
| `magi-2` | 4 to 30, any integer (**5**) | `16:9` (default) `9:16` `1:1` `4:3` `3:4` `21:9`; no `21:9` with a start picture | start frame only; no end frame, no `referenceAssetIds` | yes, same price on or off | 15,000 |
| `happywan` | 2 to 45 at `480p`, 2 to 30 at `720p`, 2 to 15 at `1080p`, any integer (**5**) | `9:16` (default) `16:9` `1:1` `4:3` `3:4` `21:9` | ≤9 images, or a start frame with an optional end frame (not both); beside the images up to 3 video clips, never beside frames, and no audio reference yet; or a finished video to make longer or change ([a video in](#happywan-a-video-in)); a reference picture over 8,000 px on a side is a `400` `invalid_input` (`details.code` `picture_too_large`), and a picture the send cannot prove is this workspace's own (an old or outside one) a `400` `invalid_input` (`details.code` `picture_not_own`; upload it as an asset), both before any charge | yes, same price on or off | 20,000 |
| `muse-video-2` | 4 to 30, any integer (**5**) | `9:16` (default) `16:9` `1:1` `4:3` `3:4` `21:9` | ≤9 images, or a start frame (not both); no end frame (`lastFrameAssetId` is a `400` `invalid_input`, `details.code` `end_frame_not_sold`), no video or audio references; every picture sent together under 11 MB, more a `400` `invalid_input` (`details.code` `picture_too_large`), and a picture the send cannot prove is this workspace's own a `400` `invalid_input` (`details.code` `picture_not_own`; upload it), all before any charge | always on (`audioEnabled: false` is a `400`) | 4,000 |

Defaults that bite: **with no start picture, the four Seedance variants default to `16:9`**, where `omni-flash`, `veo-3.1`, `wan-3.0`, `kling-v4`, `kling-v4.5`, `happywan` and `muse-video-2` default to `9:16`, and `magi-2` and `kling-v3-pro` to `16:9`. **With a start picture (`startImageAssetId`; on `omni-flash`, `firstFrameAssetId`, where the server publishes it) and no `aspectRatio`, the picture's shape decides** (API 2.65.0): `kling-v3-pro` and `kling-v4` keep the picture's own proportions, from 2:5 to 5:2 (past them, the nearest of their three shapes), and every other model takes the one of its shapes nearest the picture. Send `aspectRatio` and it holds on every model. **When a start picture is not the video's shape, AI adds background around the whole picture to fit, the picture itself kept whole** (API 2.68.0), before anything is charged; it changes no price and no estimate. Send `pictureFit: "border"` beside the start picture for a soft border instead, with no AI call; the border also stands in whenever the AI cannot run in time, as on a busy server, past the workspace's daily limit, on a failure, or with no answer within about 25 seconds. A start and an end picture that both need it go the same way: both extended, or both bordered. A picture seen for the first time can add up to about 25 seconds before the answer, on top of any busy-server wait; the same picture and shape again adds none. On a busy server, a request on `kling-v3-pro`, `kling-v4` or `seedance-2.5` with `aspectRatio` sent or with a picture past 2:5 to 5:2, one on `magi-2`, `happywan`, `seedance-2.6` or `kling-v4.5` whose start picture needs a border or an upright copy (a phone photo stored sideways, say), `aspectRatio` sent or not, and on any model with a picture past its largest side or file size, waits up to 30 seconds for its picture, after any wait for the AI's background, and past that answers `503` `start_picture_busy`, nothing charged ([Errors](#errors)); every other request waits up to 15 seconds for its border and past that goes with the picture as it was: `kling-v3-pro`, `kling-v4` and `seedance-2.5` then keep the picture's own shape, and the other models' providers may cut it to the shape. On duration, `seedance-2.0` and `seedance-2.5` default to 5 and mini to 10, `omni-flash` to 8, every other model to 5, and **`veo-3.1` to 8, which is also its maximum** — the only model here that defaults to its ceiling. An out-of-grid `durationSeconds` is rejected, never rounded. Set both fields explicitly on any ad.

**`seedance-2.5` is one of seven models here that render past 15 seconds** (`kling-v4` is one other: 3 to 30, sound always on, no `referenceAssetIds`, `resolution` `720p` or `1080p`, default `1080p`; `magi-2` a third: 4 to 30, `1080p` only, sound on unless `audioEnabled: false`, a start frame at most, no `referenceAssetIds`; `happywan` the fourth: 2 to 45 at `480p`, 2 to 30 at `720p` (its default) and 2 to 15 at `1080p`, up to 9 reference pictures or a start frame with an optional end frame, sound on unless `audioEnabled: false`; `muse-video-2` the fifth: 4 to 30, `720p` only, up to 9 reference pictures or a start frame, no end frame, sound always on; `seedance-2.6` the sixth: 4 to 30, `720p`, `1080p` or `4k`, up to 9 reference pictures, or a start frame with an optional end frame; `kling-v4.5` the seventh and the longest at `1080p`: 3 to 45, `480p` or `1080p`, a start frame with an optional end frame, sound always on), and its grid is the same continuous integer range Seedance has always had — 4, 5, 6 … 29, 30, with no gaps. It is otherwise shaped exactly like `seedance-2.0`: same six aspect ratios, same `16:9` default with no start picture, same 9 reference images, same `audioEnabled` toggle, same 4,000-character prompt ceiling. **The one place it is narrower is `resolution`** — see that section.

### `audioEnabled`

A boolean on **the four Seedance variants** (`seedance-2.0`, `seedance-2.5`, `seedance-2.6` and `seedance-2.0-mini`, default `true`), since API 2.38.0 **`kling-v3-pro`**, since API 2.53.0 **`wan-3.0`**, and **`magi-2`** and **`happywan`**, so omitting it renders exactly what the endpoint rendered before the field existed. It controls the synchronized sound effects, ambient sound and lip-synced speech the model generates from the prompt.

Send `false` for a clip that is meant to be silent: a pipeline laying its own voice-over in post otherwise pays for a voice track it throws away, and a product cutaway built to run muted comes back with sound effects nobody hears.

**It does not change the price**, the length, or anything else about the grid — both Seedance providers charge the same either way. `POST /estimates` takes the field and answers the same number.

Verified live 2026-08-02, each probe pinned with an out-of-grid `durationSeconds` so no body could be valid and none could charge:

| Sent to | Result |
|---|---|
| `seedance-2.0`, `seedance-2.0-mini` (and `seedance-2.5`, from its published variant) | accepted — the only complaint was the pinned duration |
| `omni-flash`, `veo-3.1` | a `400` then; today `true` is taken and `false` is a `400`, because their sound is always on |
| `POST /estimates`, any model | a `400` then; today the same answer as the call it prices |

**Keep the prose silence clause in the prompt as well.** The flag mutes the render; the clause (`a silent product film with no spoken dialogue`) stops the model staging a talking shot in the first place — an actor mouthing nothing, billed in full. They do different jobs and the belt-and-suspenders pair is deliberate.

Response `202`: `jobId`, `status`, `creditsCharged`, `model`. **No `warnings`** — this endpoint does not run the prompt rules. They run on `POST /estimates` only (see *Prompt rules*), so the advice was already on the quote you took before submitting.

`creditsCharged` is in the unit the billing page shows, so echo the number as given.

### `startImageAssetId` and `referenceAssetIds` are two modes, not two fields

Confirmed against the deployed spec `2.0.0` on 2026-08-02 (the `1.2.0`-era note that video took no references is superseded).

| | `startImageAssetId` | `referenceAssetIds` |
|---|---|---|
| What the model does with it | Animates the image as the **first frame**; on `omni-flash`, a reference the model may place anywhere | **Composites** the images as visual references — a character, a product, a wardrobe, a setting |
| How many | 1 | Up to **9** on Seedance, `wan-3.0`, `happywan` and `muse-video-2`; on `omni-flash`, the field's `maxItems` in the OpenAPI document |
| Which models | every video model | the four Seedance variants, since API 2.30.0 `omni-flash`, since API 2.53.0 `wan-3.0`, `happywan`, and `muse-video-2`. The `veo-3.1`, `magi-2` and Kling variants omit the field, and all are strict (`400 Unrecognized key`, verified live on `veo-3.1` 2026-08-02, read off the spec for `kling-v3-pro`) |
| Addressed in the prompt | no | yes: `@Image1`, `@Image2` … in the order you send them |

**Sending both is a 400**, not a merge: they select different modes on the provider.

**Images only in this field** — `image/jpeg`, `image/png`, `image/webp`. `POST /uploads` also accepts video, and a video `assetId` here is an error rather than a reference. A video goes in `omni-flash`'s `referenceVideoAssetId`, or, on the four Seedance variants since API 2.35.0, in `referenceVideoAssetIds` (audio in `referenceAudioAssetIds`); see the next section. On `happywan` it goes in `referenceVideoAssetIds` too, or in `sourceVideoAssetId` as the video it works on; see [`happywan`: a video in](#happywan-a-video-in).

An `@ImageN` token pointing past the end of the array is refused **before the charge** — an unresolvable reference is a content failure at the provider, and a 400 is a better answer than a refunded render. That check runs only when references are sent: in a call with `startImageAssetId`, or with no reference at all, nothing refuses an `@Image1`, the call is charged, and what the model does with the token is unmeasured, so write no token there.

### Seedance video and audio references (API 2.35.0)

**Video and audio references on Seedance (API 2.35.0).** `seedance-2.0`, `seedance-2.5` and `seedance-2.0-mini` take `referenceVideoAssetIds` (mp4 only) and `referenceAudioAssetIds` (mp3 only) beside `referenceAssetIds` (images). Read the per-kind maxima and the total-file cap from the OpenAPI document (`GET /v1/openapi.json`: each field's `maxItems` and description, which also state the summed-seconds and total-file caps; `GET /v1/models` does not publish them) rather than typing them; over a per-kind maximum is a request validation error, and over the total is `reference_count`. The summed video seconds and the summed audio seconds are each capped, and measured server side before any charge (`reference_duration`); the other refusals are `reference_kind`, `reference_mode` and `reference_unreadable`. They cannot be combined with `startImageAssetId`, and an audio reference needs at least one image or video reference beside it (from API 2.37.0 audio alone is `reference_mode`, refused before any charge). References do not change the price: quote it with `POST /v1/estimates` all the same, WITHOUT the reference fields (the estimate lists them for `happywan` and `seedance-2.6`, whose prices count the seconds; see the next section). A measurement that runs past the server's deadline is `reference_unreadable` (try again in a few minutes; a 400 with no retry field and no `Retry-After` header); a field the model does not publish is `reference_field`. A busy organization gets `429 rate_limited` with `Retry-After`. `omni-flash` keeps its own single `referenceVideoAssetId`.

**On `seedance-2.6` the clips do change the price**, so its estimate carries `referenceVideoAssetIds`: each clip's seconds, rounded up to a whole second, join the seconds you ask for, the clips count as at least two thirds of the video's length, and the price is never under the same video's without a clip. A sound is not priced. An estimate whose prompt names a clip it was not sent answers with the warning `clip_seconds_not_priced`: the price left the clips out, so send them and price it again before you quote. It takes MP4 or MOV clips (up to 3, each at least 2 seconds, 15 together) and MP3, WAV or M4A sounds (the same), named in the prompt `@Video1` and `@Audio1` onward, never beside a start frame. The other refusals are in the OpenAPI document (read 2026-12-24, API 3.38.19).

### `happywan`: a video in

Where the OpenAPI document (`GET /v1/openapi.json`) lists the fields below, `happywan` takes a video in: up to 3 reference clips to build a new clip from, or one finished video to make longer at one end or to change with words. The document lists them where HappyWan's video in is open; while it is off it lists none of them, a body that carries one is a `400` like any key its arm does not list, nothing charged, and every other `happywan` request is unchanged. While it is open, its `GET /models` row adds `sourceVideoTasks` (`["extend", "edit"]`) and `inputVideoSecondsBilled: true`, two fields absent on every other model's row.

| Field | What it is |
|---|---|
| `referenceVideoAssetIds` | Up to 3 clips from `POST /uploads`, MP4 or MOV, each 2 to 45 seconds and at most 45 seconds in all, addressed `@Video1` onward in the order you send them. They go beside up to 9 pictures in `referenceAssetIds`, never beside a start or end picture (`reference_mode`) and never beside a source (`source_mode`) |
| `sourceJobId` | The `jobId` of a finished video job of your workspace, made through this API or in the Novoads app (`GET /generations` lists both), 2 to 45 seconds long. Its own file is sent, never a captioned copy |
| `sourceVideoAssetId` | An uploaded video (`POST /uploads`), 2 to 45 seconds long, instead of `sourceJobId`. Send one of the two, never both (`source_mode`) |
| `sourceTask` | What it does with the source. `extend` makes it longer: `durationSeconds` is then the NEW seconds (2 or more), with the whole video at most 45 seconds. `edit` changes it with the words in `prompt` and keeps its length, so `durationSeconds` beside it is refused (`source_mode`). No check of ours has shown a change of style come out as asked, so never promise one |
| `extendDirection` | With `extend` only (`source_mode` otherwise): `after`, the default, puts the new seconds after the source, and `before` before it. One end a job: `both` is not open yet and is refused before any charge (`source_mode`) |

**The new video follows the source's own shape**, so `aspectRatio`, a start or end picture and reference clips are refused beside a source (`source_mode`). Reference pictures may go beside it, `@Image1` onward, and the source is `@Video1` in the prompt. **It takes no sound yet:** `referenceAudioAssetIds` on `happywan` is refused before anything is charged (`reference_mode`). **The seconds it renders stop at the size's longest** (45 at `480p`, 30 at `720p`, 15 at `1080p`; see [`resolution`](#resolution-is-a-price-field-and-get-models-sets-it-per-model)): an extend renders its new seconds and an edit the source's whole length, so a change to a 20-second video is made at `480p` or `720p`.

Every file is measured on our side before anything is charged, within the workspace's limit on media checks: past it the answer is `429` `rate_limited` ([The causes of a 429](#the-causes-of-a-429)). Refusals, each with its `details.code` and every one before anything is charged; each is a `400` `invalid_input` unless its line names another status:

- A clip outside 2 to 45 seconds, or clips past 45 seconds together: `reference_duration`. A source outside 2 to 45 seconds: `source_length`.
- A side under 240 px, or a shape past 8:1: `reference_shape`, `source_shape`.
- A file that cannot be read, or not measured within 30 seconds (try again in a few minutes): `reference_unreadable`, `source_unreadable`.
- An extend whose whole video would pass 45 seconds: `source_too_long_to_extend`.
- A source it cannot use: `source_not_found` (`404`: your workspace has no video job with that `jobId`; another workspace's answers it alike), `source_running` or `source_unfinished` (`409`: still rendering, or it ended without a finished video), `source_not_stored` (`409`: it finished, and its video is not stored yet), `unsupported_source` (a background removal's `jobId`, or an upload that is not a video) or `upload_incomplete` (`404`: an upload whose `PUT` never finished). An `assetId` outside your workspace answers the plain `404`, with no code.
- More seconds rendered than the size's longest: `invalid_duration`.
- A clip that is not an MP4 or MOV upload: `reference_kind`.
- A `@VideoN` or `@AudioN` in `prompt` that names a file not sent (beside a source, `@Video1` is the source and the only one): `reference_token`.
- `sourceTask` or `extendDirection` with no source: `source_missing`. A source with no `sourceTask`: `source_mode`.
- A clip beside a start or end picture, or a sound: `reference_mode`. Beside a source, `aspectRatio`, a start or end picture or a clip; `sourceJobId` and `sourceVideoAssetId` together; `durationSeconds` on an edit; `extendDirection` without an extend; and `both`: `source_mode`.

**The price counts every second of video sent in**, where the references of the other Seedance models add nothing (`seedance-2.6` counts its clips too). Each file's measured seconds, rounded to the nearest whole second (the seconds sent in counted to at most 45 in all), are priced at `happywan`'s own rate for the size you render, beside the seconds it makes, and the sum is rounded up once, to the next whole credit. So an extend pays for the source and the new seconds, an edit for the source's seconds sent in and the same length made, and a clip from reference clips for the clips' seconds on top of its own. Quote it with `POST /estimates` carrying the same video fields: it reads the same files the same way and returns the same price.

**What comes back.** With `after` or `before` the job's video is the whole: the source and the new seconds joined on our side, and `durationSeconds` on `GET /generations/{jobId}` is that whole file's measured length; the seconds made, which the price counts, are the new seconds alone. An edit comes back as the changed video, at the source's length. A source copy that fails after the charge answers `503` `unavailable`, `details.reason` `model_unavailable`, with the credits refunded ([Errors](#errors)).

### `omni-flash` inputs (API 2.30.0)

Read from the API 2.30.0 changelog in the OpenAPI document and verified live on 2026-09-28 (REST renders, and the refusals below). Which of these fields a deployment takes is in the OpenAPI document it serves (`GET /v1/openapi.json`), not in the version number: through 2.29.0, `referenceAssetIds` on `omni-flash` is a strict `400` and the other four fields do not exist.

| Field | What it is | Where |
|---|---|---|
| `startImageAssetId` | Sent as **one reference image**; the model may place it anywhere in the clip. It is **not a first frame** on this model, and never was: only its description changed | every deployment |
| `referenceAssetIds` | Images, in order, addressed `@Image1`…`@ImageN` in the prompt. The limit is the field's `maxItems` in the OpenAPI document (`GET /models` does not publish it), and a `400` names it | 2.30.0 on |
| `referenceVideoAssetId` | One video `assetId` from `POST /uploads`. Where the server also publishes `firstFrameAssetId`, the clip's length bounds `durationSeconds` | 2.30.0 on |
| `firstFrameAssetId` | An image, the true first frame | only where the server publishes it |
| `lastFrameAssetId` | An image, the last frame. Needs `firstFrameAssetId` | only where the server publishes it |
| `seed` | An integer, 0 to 2147483647 | only where the server publishes it |

Refusals, every one `invalid_input` or `not_found` and every one before anything is charged:

- An unknown key (strict schema), including a frame field or `seed` where the server does not publish it.
- `startImageAssetId` beside `referenceAssetIds`, as on every model with references, and `startImageAssetId` beside `firstFrameAssetId`: pick the one you mean.
- An asset that is not yours (`not_found`), a frame that is not an image, or a video reference that is not a video (the error names the `assetId`).
- An `@ImageN` token that names no reference you sent.
- The planner's codes, returned as `code`: `end_frame_needs_start_frame` (a last frame without a first), `start_frame_excludes_references` (a first frame beside references), `invalid_seed`, and `reference_quota` (the images plus the video exceed the model's slots).
- Where the server probes a video reference: a `durationSeconds` longer than the clip is `duration_exceeds_source`, with `sourceSeconds`. After the charge the clip is cut to the render's length.

The API adds nothing to the price for a video reference. Re-quote with `POST /v1/estimates` all the same: it is the only place a credit number comes from.

### `resolution` is a price field, and `GET /models` sets it per model

Verified live 2026-08-04 against deployed spec **2.6.0**; `seedance-2.5`'s row read off deployed spec **2.13.0**, 2026-08-07, and its `1080p` off the API 2.28.0 changelog and deployed spec **2.59.0**, 2026-11-07; `omni-flash`'s row read off the API 2.29.0 changelog and verified live 2026-09-28, and its `4k` read off the API 2.31.0 changelog. The earlier note here — that no variant had the field and `GET /models` published no output size — described an older deployment and is superseded.

| `model` | `resolution` accepted | Default |
|---|---|---|
| `seedance-2.0` | `480p`, `720p`, `1080p`, `4k` | `720p` |
| `seedance-2.5` | `480p`, `720p`, and `1080p` since API 2.28.0 where `GET /models` lists it; never `4k` | `720p` |
| `seedance-2.6` | `720p`, `1080p`, `4k`; never `480p` | `720p` |
| `seedance-2.0-mini` | `480p`, `720p` since API 2.34.0 (before it, **none**: the variant had no such property) | `720p` |
| `omni-flash` | depends on the server: `360p`, `720p`, `1080p` where `GET /models` lists them (API 2.29.0), plus `4k` only where it lists that too (API 2.31.0), else **none** | `720p` |
| `veo-3.1` | `720p`, `1080p` since API 2.34.0 (before it, **none**, 1080p fixed) | read `defaultResolution` |
| `wan-3.0` | `480p`, `720p`, `1080p` (API 2.53.0), each tier its own schedule | `720p` |
| `kling-v3-pro` | **none**: one resolution, and the body has no such field | read `defaultResolution` |
| `kling-v4` | `720p`, `1080p`, each its own schedule | `1080p` |
| `kling-v4.5` | `480p`, `1080p`, each its own schedule; never `720p` | `1080p` |
| `magi-2` | **none**: `1080p` only, and the body has no such field | `1080p` |
| `happywan` | `480p`, `720p`, `1080p`, each its own price and its own longest length: 45 seconds at `480p`, 30 at `720p`, 15 at `1080p` (longer is a `400` `invalid_input` with `details.code` `invalid_duration`, before any charge) | `720p` |
| `muse-video-2` | **none**: `720p` only, and the body has no such field | `720p` |

For mini the tiers are their own schedule: quote the tier with `POST /estimates`, never with the Seedance ratios. On `veo-3.1` the tier does not move the quote at 2.34.0 (one flat price), so never offer `720p` as a cheaper option; quote it all the same.

**`seedance-2.5` has no `4k`, and that is a provider fact rather than a rollout gap.** Its `1080p` arrived in API 2.28.0 and is listed where the deployment renders it (deployed spec 2.59.0 does); `4k` is a `400` on it. Do not carry a resolution across a model switch: a workflow that renders `seedance-2.0` at `4k` and then swaps the model id to `seedance-2.5` is a rejected request, not a downgrade.

**`GET /v1/models` now publishes this**: each entry carries `resolutions[]` and `defaultResolution`. That is the authority — read it rather than trusting this table, which is a snapshot.

**It changes the price**, which makes it unlike every other output-shape field here. Relative to the `720p` base, each tier is its own credit schedule rather than a surcharge on the one below it, and these words hold at every length each model sells (API 2.60.0):

| `resolution` | `seedance-2.0` | `seedance-2.5` |
|---|---|---|
| `480p` | **≈two-thirds** of the base | **under half** the base |
| `720p` | base (default) | base (default) |
| `1080p` | ≈2x | ≈1.7x, where `GET /models` lists it (API 2.28.0): quote it |
| `4k` | ≈5x | **not accepted** |

**`480p` changed on 2026-08-07.** It used to cost the same as `720p`, so there was no reason to ask for it. The family-wide reprice that shipped alongside `seedance-2.5` put it at roughly half then (the table above has today's words) — a price *decrease* on live models, so nothing that rendered yesterday costs more today, but a workflow that skipped `480p` on the old advice should reconsider it. **It is reachable on `seedance-2.0`, `seedance-2.5` and `seedance-2.0-mini` (mini since API 2.34.0) and on `wan-3.0`, `happywan` and `kling-v4.5`**; `omni-flash` lists no `480p`, and `veo-3.1` starts at `720p`.

Those are ratios, not a rate card — they exist so you can warn a user that `4k` is a five-fold decision before they ask for it. **The number they approve still comes from `POST /estimates`**, and this repo holds no rate table (see SKILL.md gate 2).

**`POST /estimates` takes `resolution`** on the video arm and prices it, so the quote can track the tier you actually intend to render.

**The `seedance-2.0-mini` split-brain, verified live 2026-08-04, is history from API 2.34.0**, where mini lists `480p` and `720p` and its variant takes the key. Before it: The estimate arm's `resolution` enum is shared across all six models, but the server range-checks it per model:

| Call | Result |
|---|---|
| `POST /estimates`, mini, `resolution: "720p"` | `200` — priced, identical to omitting the field |
| `POST /estimates`, mini, `480p` / `1080p` / `4k` | `400 invalid_input` — *"resolution must be one of 720p for seedance-2.0-mini"* |
| `POST /videos`, mini, any `resolution` | `400 Unrecognized key: "resolution"` — the variant has no such property (**observed 2026-08-04, not re-verified**: confirming it again means a paid render) |

**So an estimate that accepted `resolution` is not a licence to send it to `POST /videos`.** Against a server older than 2.34.0, never send the key on mini; from 2.34.0 the general rule applies: send it only when `GET /models` lists more than one tier.

Output size actually measured, at `9:16`: `seedance-2.0` at its `720p` default and `sora-2` (since removed from the API) both returned **720x1280** (2026-08-02, ffprobe), and so did 27 of 32 `omni-flash` clips of ours, the other 5 at 1080x1920 (2026-11-09, ffprobe). `veo-3.1` is unmeasured — do not quote a number for it, and do not generalise 720p across the set now that Veo is on it.

**`idempotencyKey`** (API 2.52.0, optional, 1 to 255 characters): the same key within 24 hours returns the first submission (`202`, the same `jobId` and `creditsCharged`), whatever the new body says, instead of rendering and charging again, and answers `409` `conflict` while that first one is still being accepted. Scoped to your organization. So a key belongs to one render, not to a clip: reuse it only to retry the identical call, and send a new key for every new or corrected render, a job that failed after its `202` included. See the 500 note below.

---

### `kling-v3-pro` (API 2.38.0)

Kling 3.0, where `GET /models` lists it: the server publishes the model only where it can finish the job, so read the catalog before offering it. Its grid: `durationSeconds` any integer **3 to 15**, `aspectRatio` `16:9`, `9:16` or `1:1`, **one resolution** (so no `resolution` field), `audioEnabled` on or off, and a text prompt or a `startImageAssetId` that becomes **the first frame**. With that picture and no `aspectRatio`, the video keeps the picture's own proportions (2:5 to 5:2; past them, the nearest of the three); send `aspectRatio` and it holds (API 2.65.0; before it Kling followed the picture whatever was sent). Either way, when the picture is not the video's shape, AI adds background around the whole picture to fit, the picture itself kept whole (API 2.68.0). There is no `referenceAssetIds`. Read the durations, aspect ratios and prompt ceiling from `GET /models` at run time rather than from this paragraph. Duration moves the price; audio and aspect ratio do not. Quote the exact cell with `POST /estimates`, and the charge equals the quote.

**An end frame (API 2.44.0).** `lastFrameAssetId` is an image the clip ends on, sent beside `startImageAssetId`, the image it opens on: the dashboard's start and end mode. An end frame without a start image is a `400 invalid_input` before any charge; a video as the end frame is refused by kind, and another organization's asset is not found. The end frame does not change the price: quote the cell with `POST /estimates` as for any Kling render, and the charge equals the quote.

**The shortest `durationSeconds` any model publishes is now 2, on `happywan`.** Kling's 3-second cell moved the outer bound on `POST /estimates` and in the OpenAPI document from 4 to 3, and `happywan`'s 2-second cell moved it to 2. Only the three Kling models and `happywan` take 3, and only `happywan` takes 2; every other model refuses them with a `400` before anything is charged, because each body is validated against its own model's grid.

### `kling-v4.5`

Kling 4.5, where `GET /models` lists it: the longest video this API makes at `1080p`. Its grid is in the tables above. It films from words alone, from a start picture, or from a start and an end picture (`lastFrameAssetId` needs `startImageAssetId`). It takes no reference pictures, clips or sounds, and its sound is always on.

- **The size moves the price.** It films at `1080p` when you send no `resolution`. `480p` is its draft size and costs less. A `720p` is a `400`.
- **With a start picture and no `aspectRatio`**, the video takes the one of the six shapes nearest the picture.
- **Refusals that charge nothing:** a start or end picture under 300 px on a side (`400`, `start_picture_too_small`), and `503` `model_unavailable` when the model cannot take a job just now ([Errors](#errors)).
- **What our own eight test films showed** (December 2026): every word was said, and in a talk of 30 to 45 seconds one or two words sounded a little off, so listen to a long one whole before you hand it over. The waits are in [Status lifecycle](#status-lifecycle).

### `productSwap`: an actor holds your product (API 2.42.0)

On the Seedance family (the models whose body in the OpenAPI document lists the field), `productSwap: { actorId, productAssetId }` puts your product into the hands of a library actor and renders the clip from that still.

- `actorId` is an actor from `GET /actors`, **never an uploaded face**. Another organization's actor, or an unknown id, is a `404` before anything is charged.
- `productAssetId` is your product photo from `POST /uploads`.
- The swapped still becomes the first reference image, so the field **cannot be combined with `startImageAssetId`**, and it counts two images (the still and the product) against the reference budget.
- One `jobId` comes back at once. It reads `queued` while the still is made, then follows the ordinary lifecycle.
- Every other model answers the field with a `400`, and so does any extra key inside it.
- The swap adds to the price: quote it with `POST /estimates` and `productSwap: true` beside the render's own fields. A deployment that does not offer the swap refuses it (`product_swap_unavailable`) before anything is charged.

## POST /images

| `model` | `aspectRatio` | `referenceAssetIds` | `numImages` | Prompt max |
|---|---|---|---|---|
| `gpt-image-2.6-sunburst` (2.57.0; default since 2.58.0) | `1:1` (default) `4:5` `2:3` `9:16` `16:9` `21:9` | up to **4** | 1 to 4 | **32,000** |
| `gpt-image-2.6-flare` (2.57.0) | same six | up to **4** | 1 to 4 | **32,000** |
| `gpt-image-2.5-sunburst` | same six | up to **4** | 1 to 4 | **32,000** |
| `gpt-image-2.5-flare` | same six | up to **4** | 1 to 4 | **32,000** |
| `gpt-image-2` (until February 10, 2027) | same six | up to **4** | 1 to 4 | **32,000** |
| `nano-banana-3` | the same ten as `nano-banana-pro` | up to **14** | 1 to 4 | **50,000** |
| `nano-banana-pro` | `1:1` `2:3` `3:2` `3:4` `4:3` `4:5` `5:4` `9:16` `16:9` `21:9` | up to **14** | 1 to 4 | **50,000** |
| `reve-2.1` (retired, API 2.48.0) | refused before any charge: `400` `invalid_input`, `details.reason: "model_retired"` | n/a | n/a | n/a |
| `seedream-5.5` | the seven Seedream ratios, read `GET /models` | up to **4** | 1 to 4 | **5,000** |
| `seedream-5-lite` (2.39.0) | read `GET /models` | up to **10** | 1 to 4 | read `GET /models` |
| `seedream-5-pro` (2.39.0) | read `GET /models` | up to **10** | 1 to 4 | read `GET /models` |

**The default moved to `gpt-image-2.6-sunburst` in deployed spec 2.58.0** (2026-11-07), from `gpt-image-2.5-sunburst`, which took it from `gpt-image-2` in 2.25.0 (2026-09-10). A call that omits `model` and sends no `preset` renders on 2.6 Sunburst, and the response's `model` field says so; reading it rather than assuming is the habit that survives the next move. A `preset` call names no model either and runs the preset's own. The 2.5 pair is untouched: still live, still offered, still the same grid. Nothing about an existing call changed except what an unqualified one lands on: the response's `model` names 2.6 Sunburst, that model draws the picture, and the size can change. 2.6 comes back at OpenAI's sizes, 1088 x 1920 at `9:16` at every `quality`, where 2.5 could come back larger, up to 2160 x 3840 at `high` (read `width` and `height` on the response). Name `gpt-image-2.5-sunburst` when a render has to come back larger, and check the size it returns. The 2.6 pair is served only where a deployment offers it: there, `GET /models` and `GET /openapi.json` list the two 2.6 ids first among the image models. Where they are absent, naming one is a `400` `invalid_input` that charges nothing, and a call that omits `model` lands on `gpt-image-2.5-sunburst`.

**OpenAI switches `gpt-image-2` off on February 10, 2027.** Name `gpt-image-2.6-sunburst` in its place; nothing else in the body changes. The picture comes back smaller: 2.6 draws a square at 1024 x 1024 and a `9:16` at 1088 x 1920 at every `quality`, where the older one came back at 2048 x 2048 and often 1440 x 2560 at `medium`, the default, and larger again at `high` (2880 x 2880, 2160 x 3840). `4:5` is 1024 x 1280 on both. At `high` the price is lower too. When it has to be larger, name `gpt-image-2.5-sunburst`, as above.

**The five GPT models are one grid.** `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare`, `gpt-image-2.5-sunburst`, `gpt-image-2.5-flare` and `gpt-image-2` publish the same six aspect ratios, the same cap of 4 reference images, the same 32,000-character prompt ceiling, the same `quality` and `outputFormat` fields (except `gif`, with `frameCount` and `frameDurationMs`, which only the two 2.6 ids take) and the same `sourceAssetId` edit arm. So switching between them changes the `model` value and nothing else in the body, unless the body asks for a GIF. The four 2.5 and 2.6 ids charge the same as each other at each `quality`, so moving among those four does not re-price the call; `gpt-image-2` has its own schedule, which differs at `high`. Quote any of them with `POST /estimates`. Within each pair what differs is speed against fidelity: Flare is fast and is the one to reach for on most images; Sunburst is slower and keeps fine detail and labels exact. On our own ten-prompt comparison the two 2.5 models were judged even on label text, logo geometry and product shape, so treat the difference as a latency-versus-detail preference rather than a quality ranking, and do not promise a customer a better render from either one, or from 2.6 over 2.5.

**The prompt ceiling is per model too, since deployed spec 2.16.0.** It was 4,000 on all three of the models that existed then; now the GPT models take 32,000, `nano-banana-pro` and `nano-banana-3` 50,000, `seedream-5-pro` and `seedream-5.5` 5,000 and `seedream-5-lite` 2,995 (deployed spec 3.38.19); `reve-2.1`, the one that kept 4,000, is retired (API 2.48.0). The 2.5 and 2.6 ids arrived after the split and have never carried 4,000. Read off the live per-model request schemas and verified on 2026-08-08. The consequence worth knowing is the reverse of the reference cap's: a prompt written for one model is not automatically sendable to another, and a run that switches `model` to a Seedream 5 model can be refused on length alone with nothing else changed. The refusal is a `400` and charges nothing.

**`POST /estimates` applies these numbers too.** The estimate's schema allows 50,000 characters, but the service then applies the named image model's own ceiling, as `POST /images` does, so an over-long image prompt is refused at the estimate, at no charge.

**The reference cap is per model and is not uniform.** Each of the five GPT models takes 4, `nano-banana-pro` and `nano-banana-3` 14, each Seedream 5 model 10 (API 2.39.0) and `seedream-5.5` 4 (read `maxItems` in the OpenAPI document). Seedream 5 takes no `quality`, `resolution` or `outputFormat`; Seedream 5.5 takes `resolution` `1.5K` or `2K`. Do not carry one number across the set: the bodies are strict, so a fifth reference to `gpt-image-2` is `400 Too big: expected array to have <=4 items` rather than a silently dropped image, which is the good outcome: a dropped reference is a paid render missing the product. Verified live 2026-08-04 against spec 2.7.0 (which raised `nano-banana-pro` from 4 to 14), each probe pinned with an out-of-range `numImages` so no body could be valid: 15 refs on `nano-banana-pro` → too big, 14 → accepted; 9 on `reve-2.1` (since retired) → too big, 8 → accepted; 5 on `gpt-image-2` → too big. The two 2.5 models arrived at 4 as well, read off their published schemas in deployed spec 2.25.0, and so did the two 2.6 models in 2.57.0 (read off deployed spec 2.59.0 on 2026-11-07). Their vendor accepts more, and 4 is where this API holds them. Standing re-check: `./scripts/verify-image-caps.sh`.

The response carries `images[]` (`url`, `expiresInSeconds` 3600, `assetId`, `width`, `height`), `jobId`, `status`, `creditsCharged`, and `model`. **No `warnings`**, for the same reason as video: the prompt rules run on `POST /estimates` only — where an image prompt *does* get read. `banned_polish` and `blank_label` observed on a `kind: "image"` estimate against deployed spec 2.19.0 (verified live 2026-08-12); the older note here, that images returned no `warnings` key at all, described the 2026-08-04 deployment. A render still going after about 105 seconds answers `running` instead: see [below](#a-slow-render-answers-running-poll-it-api-2390). `numImages` multiplies the price.

Reference order is preserved and can be addressed positionally by the prompt. There is no base64 field: upload first, pass ids.

**`quality`, `outputFormat` and `resolution` (API 2.36.0).** `quality` (`high`, `medium`, `low`; default `medium`) and `outputFormat` (`png`, `jpeg`, `webp`, and `gif` on the two 2.6 ids with `frameCount` and `frameDurationMs`; default `png`) are GPT Image models only; `resolution` is on `nano-banana-pro` and `nano-banana-3` (`1K` `2K` `4K`; default `2K`) and `seedream-5.5` (`1.5K` `2K`; default `2K`). Each is a `400` on a model that does not offer it. `quality` and `resolution` change the price; png, jpeg and webp do not, and a GIF is priced by its `frameCount`; quote the exact cell with `POST /estimates`, sending the same fields. Read the model's lists from `GET /v1/models` rather than this line; image `resolution` is matched exactly, so `4k` is a `400`.

Images accept **no `startImageAssetId`** — there is no first-frame concept on a still — and **no `styleFamily`**, which no longer exists anywhere on this API.

**`idempotencyKey`** (optional, 1 to 255 characters after trimming): the same key within 24 hours returns the first call's answer instead of drawing and charging again, whatever the new body says: the same `jobId` and `creditsCharged` and every image of `numImages`, each `url` signed again, or `running` with `images: []` if that is what the first call answered, which you then poll. After 24 hours the same key draws and charges again, so a key found later is looked up in `GET /generations` first. While that first call is still being made, the key answers `409` `conflict`: send the same call again in a moment with the same key. If it still answers `409` after two minutes, its answer was not recorded and that key keeps answering `409` for its 24 hours: find its job in `GET /generations?kind=image&limit=50&updatedSince=` a minute before its first send (your clock may run a little ahead of the API's) and every further page (`offset` while `hasMore`): a job created since then whose `promptPreview`, the first 120 characters of its prompt, begins as the call's prompt does, and where several do (prompts that start alike), the one whose whole `prompt` in `GET /generations/{jobId}` does; poll it to its end. One still in progress may still be drawing, or may be waiting for the API to fail it and refund it, usually within about 30 minutes of the charge and at the latest about 2 hours after it; no such job since then means nothing was charged, since the API writes a job in the same step as its charge. Once that job has failed or is not there, draw the picture again with a new key; sooner, it may stand charged twice. A call refused before it is accepted, or whose render fails at once and is refunded (a `502` `provider_failed` whose credits all came back, or a `503` `image_capacity`), gives its key back, so the same key then runs; any other failure after the charge keeps the key for its 24 hours, answering `409`, while the API fails that job and refunds it, and a job that fails after its `running` answer keeps its key. One key covers the whole call, on a model body or a `preset`, scoped to your organization and to this endpoint. So a key belongs to one call: reuse it only to retry the identical call, after a timeout or a lost answer above all, and send a new key for every new or corrected picture.

### A slow render answers `running`: poll it (API 2.39.0)

Most image renders still come back finished in the `200`. Since API 2.39.0 the server waits about 105 seconds for a render; one still going at that point answers **`200` with `status: "running"`, the same `jobId` and `images: []`**.

- That is a paid render in progress, not a failure, and **never a reason to resubmit**: a resubmit under a new key, or none, renders and charges again, and one under the same key only answers `running` again. `creditsCharged` is in that first response; log it there.
- Poll `GET /generations/{jobId}` every 15 seconds to a **terminal** status (see [Status lifecycle](#status-lifecycle)). On `succeeded` the job carries `outputUrl` and `outputAssetId`, with `images[]` in order on a job of several (`url`, `expiresInSeconds` and `assetId` on each). On `failed` or `blocked` the credits are refunded.
- A job with several images is one job, one entry in `GET /generations`, and one slot against the image budget.
- **Any script that reads `images[]` from the response must branch on `status` first.** A script that does not reports a paid, still-rendering job as an empty result. The pack's own image scripts poll; a hand-rolled `curl` has to do the same.

### `preset`: upscale only (API 3.0.0)

The dashboard's Upscale tool, on `POST /images`. Send `preset: "upscale"` **instead of** `model` and `prompt`: the server builds the prompt and renders the photo at 4K on `nano-banana-pro`, one image at the ratio closest to the photo's own, and the response's `model` says so. `imageAssetId` is **required**: the one photo it works on, an id from `POST /uploads` (JPEG, PNG or WebP) or a generated image's `images[].assetId`.

- **`upscale` is the only `preset` since API 3.0.0.** `image-to-ad` and `product-to-ad` were retired with the dashboard tools they ran, Image to Product Ad and Image Product to Ad Pro. A body naming either is refused as any unknown preset is, with `400` `invalid_input` on `POST /images` (`preset must be one of: upscale.`) and on `POST /estimates`, before anything is charged. Their fields went with them, so `styleMode`, `style`, `sceneType`, `culturalContext`, `lighting`, `person`, `customInstructions`, `language`, `includeText` or `templateId` in a `POST /images` body is a `400` too.
- **An ad picture from a product photo is now a model body:** a `prompt` you write, with the photo in `referenceAssetIds`, priced as that model's picture. The pictures the two presets made before stay readable on `GET /generations` and `GET /generations/{jobId}`, and each one's `assetId` works wherever a generated image's does.
- **Strict body.** `upscale` takes `imageAssetId`, `productId` and `idempotencyKey` and nothing else: `model`, `prompt`, `quality`, `resolution`, `outputFormat`, `referenceAssetIds`, `sourceAssetId`, `aspectRatio` or `numImages` beside it is a `400`, and nothing is charged. `productId` only files the result under a product; the preset reads nothing from it.
- **Price:** `POST /estimates` with `kind: "image"` and `preset: "upscale"` sent alone (a preset quote refuses `prompt` and `numImages`), and the charge equals the quote.
- **It can answer `running`** like any image render: poll as [above](#a-slow-render-answers-running-poll-it-api-2390), never resubmit.

### Chain from `images[].assetId`, never from `images[].url`

**A generated image URL is not an asset id.** `url` is a one-hour presign for fetching the
bytes and nothing downstream accepts it; the id sits beside it as `images[].assetId`, and that
is what `referenceAssetIds` / `startImageAssetId` on `POST /videos` and `referenceAssetIds` /
`sourceAssetId` on `POST /images` take — no download and no re-upload hop. Read off deployed
spec 2.19.0 on 2026-08-12, after a run that did the download-and-re-upload dance because this
page had never named the field. It is **optional** in the schema, so read it rather than assume
it: if a response ever omits it, the fallback is downloading the bytes and minting an id with
`POST /v1/uploads`.

### `sourceAssetId` — editing an image (spec 2.10.0, the GPT models only)

Pass an `assetId` as `sourceAssetId` and the prompt describes the CHANGE rather than the
whole picture. Same endpoint, same `ImageJob` response, same price as a generation of the
same size — an edit is one image, charged once.

| | |
|---|---|
| Models | The five GPT models only: `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare`, `gpt-image-2.5-sunburst`, `gpt-image-2.5-flare` and `gpt-image-2`. The field is ABSENT from the `nano-banana-3`, `nano-banana-pro`, `seedream-5-lite` and `seedream-5-pro` variants, and `.strict()` refuses it there. |
| `aspectRatio` | **Cannot be combined.** Sending both is `400`, not a silently-ignored field. |
| Output shape | Tracks the source: the service measures it and renders the closest cell of the model's grid. Portrait never becomes landscape, or the reverse — but the grid has nothing between `1:1` and `16:9`, so a 4:3 source renders `1:1`. The size is the model's own for that shape (1024 x 1024 for a square on 2.6), even when the source is larger: say so before the yes. |
| `referenceAssetIds` | Still allowed. The source **counts against the same cap** and is always first. |
| Source type | Images only. A video assetId is refused by extension before anything is fetched. |

**It is flag-gated, and the flag gates the SCHEMA.** Where the deployment has it off,
`sourceAssetId` does not appear in `CreateImageRequestGptImage26Sunburst` at all and the request is
refused like a typo. So `GET /v1/openapi.json` is the honest capability check: if the
property is absent, this deployment cannot edit, and no retry will change that.

### The response can be the only copy of images 2..N

**Except a job that answered `running` (API 2.39.0).** Its images are delivered by `GET /generations/{jobId}` as `images[]`, in order, once it has succeeded, so that read is where they are. Everything below is about a response that came back `succeeded` with its images.

A `numImages > 1` call charges for every image, and you may not get them all back. A job the
service rendered as one row per image carries `images[]` on `GET /generations/{jobId}` and on
the list. A single-row job does not: it has one `outputUrl`, image 1, and images 2..N exist
nowhere but the body of the response that returned them, and in a resend of that call with its
`idempotencyKey`, which answers within 24 hours with that first answer. Which of the two a call
becomes is not yours to set, so lose that response and its key and the credits stay spent on
images you may not reach.

That is not a hypothetical: the render blocks inside the POST for 60–90 seconds, and the API
answers within about 105 seconds (as `running` past that, under the CDN's cut at around 125
seconds), so what drops a response for work the API already did and charged for is the caller's
side: a client or tool timeout shorter than that, a proxy's idle cut, a dropped connection.
Two consequences worth building around:

- **Write each image to disk as you read it**, before doing anything else with the response.
  Do not hold a batch in memory and save at the end.
- **Prefer one image per call in a long batch.** `numImages: 4` is one concurrency slot and
  the same price as four calls, which is the right trade when four variants of one prompt
  are wanted. It is the wrong trade when the four are independent deliverables, because it
  can put three images behind a single response, recoverable only through its key.

  Since spec `2.12.0` this costs you nothing in throughput: images have their **own** budget
  of **12** concurrent jobs, so twelve single-image calls run at once and each response is
  independently recoverable. Fire the batch twelve wide rather than serialising it — 36
  images is three waves, not thirty-six calls in a row.

If a call does time out, send it again with its `idempotencyKey`, never under a new one, which
renders and charges again: within 24 hours that key answers with the first call's answer, every
image of it, charged once, or `409` while the first is still being made (ask again in a moment),
or for the key's 24 hours where that call failed with its charge standing (see `idempotencyKey`
above). A call sent without a key, or whose key is lost, cannot be asked for its answer again:
check `GET /generations?kind=image&limit=50&updatedSince=` a minute before the call first, every
page (`offset` while `hasMore`), and match on `promptPreview`, the prompt's first 120 characters,
and `createdAt`, reading each match with `GET /generations/{jobId}` for its whole `prompt`; a job
that landed is already there, and image 1 is retrievable even though its siblings are not, and no
such job since then means nothing was charged.

---

## POST /captions, POST /videos/{jobId}/captions

Documented from the live spec `2.6.0` on 2026-08-04. This endpoint family was **missing from this pack entirely** until then; the decision tree routed every caption request to the local ffmpeg skill as though no first-party endpoint existed.

Burns styled subtitles into a video and returns a `jobId`. **Asynchronous and charged**, exactly like `POST /videos`: poll `GET /generations/{jobId}` to a terminal status, then `…/watch`.

| Field | `POST /captions` | `POST /videos/{jobId}/captions` |
|---|---|---|
| `preset` | **required**, one of the listed styles | **required**, one of the listed styles |
| `jobId` | in the body — a finished video of your workspace | **in the path** |
| `assetId` | in the body — a video you uploaded | not expressible |

Both bodies are strict (`additionalProperties: false`). **Exactly one of `jobId` and `assetId`** on `POST /captions`; sending both is a `400` rather than a guess, because captioning the wrong one of two sources still bills for it. The path form exists because an `assetId` contains slashes and cannot be a path segment.

**The words are heard from the video's own audio unless you send your own:** `lines`, a list of `{ start, end, text }` in seconds (correct a brand name from `POST /transcripts` and send it back). `position` (`top`, `center`, `bottom`), `language` and `translateTo` are optional on both bodies; `translateTo` moves the price. With `lines`, write them in the language to show: `translateTo` beside `lines` is a `400` `invalid_input` with nothing charged, and `language` changes nothing. **There is nothing to read back FROM THIS ENDPOINT:** no response and no field on a caption job carries the caption text or its timings. `GET /generations/{jobId}` on a caption job returns `outputUrl` and no transcript. **The output is a new MP4 with the subtitles burned in — there is no SRT on the captions endpoint** (verified 2026-08-04, still true).

**A workflow that needs the WORDS uses `POST /transcripts`, not this.** That endpoint returns text, word-level timings and an SRT in one synchronous call, and it runs on the BASE video — which is where you want it anyway, because b-roll placement is read from the transcript before the captions step. Captioning and transcribing are two operations, priced separately.

Response `202`: `jobId`, `status`, `creditsCharged`, `model`. `model` is always **`captions-v1`** — a fixed identifier, identical on every caption job, deliberately not in `GET /models`, because that endpoint answers what this API can *generate* with and a caption is applied to a video that already exists.

### Presets and pricing

`GET /caption-presets` → `{ "presets": [{ "id", "tier", "credits" }] }`. **Three tiers** — `basic`, the costlier `dynamic`, and `look` (TikTok's and Instagram's own type; not taken in `POST /assemblies`). The `credits` field on each entry is that preset's per-billed-minute rate and is the only place to read it; this file deliberately does not restate the numbers, because a rate copied into a skill file goes stale without anything going red. The `dynamic` nine are `glass`, `whisper`, `glide`, `glide2`, `fusion`, `terminal`, `handwritten`, `backdrop`, `backdrop2`.

The meter is `rate x whole minutes, rounded up, minimum one`, **doubled again above the 1080p tier, measured on the SHORT edge** — a portrait `1080x1920` is 1080p held sideways and is *not* doubled; a true 4K source is. Duration and resolution are read from the file at request time, not declared. A clip from `POST /videos` is ≤45s (`happywan` reaches 45 at `480p`, `kling-v4.5` 45 at both its sizes; `seedance-2.5`, `seedance-2.6`, `kling-v4`, `magi-2` and `muse-video-2` reach 30; every other model stops at 15), so it bills exactly one minute; a talking actor runs up to 180 seconds and bills once per started minute. An `omni-flash` render at `4k`, where `GET /models` lists that tier, is a true 4K source, so its captions bill doubled; the caption arm of `POST /estimates` prices it.

**`POST /estimates` has a third arm for this:** `{ "kind": "caption", "preset", jobId | assetId }`. `preset` is required; the source is optional but **name it for anything over a minute**, because a sourceless quote is the one-minute minimum. A sourceless quote therefore returns exactly that preset's tier rate for one minute — verified live 2026-08-04 against `basic` (`casper`) and `dynamic` (`glass`), each matching its own entry in `GET /caption-presets`. No prompt, so no `warnings`.

### Failure modes

| Code | Cause |
|---|---|
| `400` | Both source fields, a still passed as `assetId`, or a file that cannot be measured. **A source we cannot measure charges nothing** — unpriceable is unbillable. |
| `402` | Not enough credits, and nothing was charged; `details` carries `required`, `available`, `shortBy`, `topUpUrl` and `plan`. What to say: *Credits short* in [SKILL.md](SKILL.md). |
| `404` | No such job or asset **for this organization**, or an upload that never completed. A `jobId` of a finished video made in the Novoads app works here too; another workspace's answers 404 as one that does not exist. |
| `409` | The source job has not succeeded yet, **or it was rendered with `audioEnabled: false`**. No speech to transcribe, and an empty result you were charged for is worse than a refusal. |
| `429` | `details.reason: caption_concurrency_limit`: **10** caption jobs run at once and up to 30 more wait in line (`queued`, with `queue`); this answer comes only past that, nothing charged. Counted **separately** from `concurrency_limit`, so a batch of captions can never block the next render. |

**Re-captioning the same video in the same preset is idempotent and free**: the second call returns the *first* job's id and charges nothing, enforced by a database constraint, so two identical requests racing cannot double-charge. **A different preset on the same video is a new job and a new charge** — style iteration is not free.

---

## POST /transcripts

Documented from the live spec `2.8.0` on 2026-08-04. Gated on `TRANSCRIPT_API`; where the flag
is off the path 400s with a message naming what the deployment does render.

The words of a video, with their timings. **Synchronous** — `200`, and the transcript is in the
response body. There is no `jobId` to poll. It is the **second** charged endpoint here that answers with its
result rather than a job to wait on — `POST /images` is the precedent and states the rule — and it
is deliberate: the provider is one round-trip with no job id of its own, so there is nothing to
poll and nothing to strand.

Measured 2026-08-04: a 15-second ad comes back in about a second, a 5-minute source in ~25s, a
10-minute one in ~46s.

| Field | Type | Notes |
|---|---|---|
| `jobId` | string, optional | A finished video of your workspace, made through this API or in the Novoads app. **Exactly one of `jobId` / `assetId`.** |
| `assetId` | string, optional | A video you uploaded with `POST /uploads`. **Video only, and that is now a refusal rather than an impossibility**: since `2.21.0` uploads mint `audio/mpeg` and `audio/wav` ids too, and this endpoint names them and refuses them. Exactly one. |
| `languageCode` | string, optional | `en` `es` `pt` `fr` `de` `it` `zh` `ja` `ko` `ar` `hi`. **Omit it.** Auto-detect is the right default; forcing the wrong language does not fail, it returns a confidently wrong transcript. Note the local `caption-video` path has the OPPOSITE default (it forces English), so do not assume parity. |

Body is strict. There is **no granularity knob** — every response carries all three renderings,
because they are three views of one call and cost nothing extra.

Response `200`:

| Field | Meaning |
|---|---|
| `jobId` | Addressable afterwards at `GET /generations/{jobId}`, whose `outputUrl` presigns the same JSON. |
| `status` | Always `"succeeded"` — the transcript is right here. |
| `creditsCharged` | What this call **was billed**. `0` most often means the transcript was already stored (see below); it also covers a rare race where the job's charge had already been reversed. Treat `0` as "not billed", not as "served from cache". |
| `model` | Always `transcript-v1` — a fixed identifier, identical on every transcript. Do not branch on it. |
| `language` | What the transcriber detected, **verbatim, as ISO-639-3** — `"spa"`, `"eng"`. Not the two-letter code. |
| `durationSeconds` | Length of the source. |
| `text` | The whole transcript as one string. |
| `words[]` | `{ text, start, end }` per word. **Real words only** — the vendor's whitespace tokens are filtered out, so `words.length` is a word count. |
| `segments[]` | `{ start, end, text }` per sentence. |
| `srt` | The same transcript as a SubRip file. |

> **ALL TIMINGS ARE SECONDS**, as decimals — `0.42`, not `420`. The local `caption-video` path
> reports the same concept in **milliseconds**. Mixing them up is a 1000x error that still looks
> plausible, and it is the single most likely way to get this wrong.

### Pricing

Billed **per BILLED MINUTE**, `ceil(seconds / 60)` with a one-minute floor, so a 15-second ad
and a 55-second one cost exactly the same and a 10-minute source costs ten times that. There
is **no resolution term** — unlike captions — because the transcriber is billed on duration
and never sees the picture. The rate itself comes from the estimate arm below, not from here.

**`POST /estimates` has its own arm:** `{ "kind": "transcript", jobId | assetId }`. Source is
optional; name it for anything over a minute, because a sourceless quote is the one-minute
minimum. `languageCode` may stay in the body: it does not move the price.

**Transcribing the same source twice is free.** The second call returns the stored transcript
with `creditsCharged: 0`. So a client that times out and retries is not billed twice, and two
skills that each want the same words pay once between them. Verified live 2026-08-05: second call
`creditsCharged: 0`, same `jobId`, every field byte-identical, and **one** charge in the ledger
across both.

What counts as "the same source" is finer than the id, deliberately: the cache identity is
(organization, R2 key, **byte length**, model, language, vocabulary). So a different
`languageCode` is a different transcript rather than a cache hit; **re-uploading different bytes
under the same `assetId` normally MISSES** rather than serving the old words for new media; and a
vocabulary upgrade on our side misses once so the next call gets the better transcript.

The byte-length half is a cheap content check, not a checksum: it catches every ordinary
re-upload, but **a replacement of exactly the same size is still a HIT** and returns the previous
file's words for free. If you replace media in place and need it re-read, upload it under a new
`assetId`.

### Failure modes

| Code | Cause |
|---|---|
| `400` | Both source fields or neither; an unknown key; a source **over the 10-minute cap** (named in the message); or the flag being off on this deployment. **Nothing is charged** for any of those — they are all decided before the debit. One 400 is the exception and arrives *after* it: a container whose declared duration disagrees with its real contents is caught during audio extraction, so it is charged and then refunded. |
| `402` | Not enough credits, and nothing was charged; `details` carries `required`, `available`, `shortBy`, `topUpUrl` and `plan`. What to say: *Credits short* in [SKILL.md](SKILL.md). |
| `404` | No such job or asset **for this organization**, or an upload that never completed. **Also a CAPTION job's id**: a caption's output is not a transcript source, and the message says so — pass the jobId of the ORIGINAL video. (An `assetId` that names a still rather than a video is a `400`, not a 404 — nothing is missing, it is the wrong kind.) |
| `409` | Several causes, and **whether you are charged depends on which** — the message always says so. *Before the debit, nothing is charged:* the source job has not succeeded, it has no stored file yet, its stored file could not be read just now (retryable), it has **no audio stream at all** (every b-roll clip is this shape), or a transcript of this source is **already in flight** (the message names the job to poll). *After the debit, charged and then refunded:* the track exists but carries **only room tone**, so no speech was detected — the pre-charge check reads streams, and a stream of silence is still a stream — or the audio could not be extracted. |
| `429` | `details.reason: transcript_concurrency_limit` — **10** concurrent transcripts, counted separately from both the video `concurrency_limit` and the caption ceiling. A transcript answers in the call, so it never waits in line. |
| `502` | The transcriber failed. **Read the message for the money**, which is not always the same sentence: `Credits were refunded.` means the reversal already landed, while `The refund did not go through on this attempt and has been queued; your credits will be returned automatically.` means it has **not** come back yet and a backstop will return it. |

### What it does not do

No diarization, no speaker labels, no translation. The transcript is faithful to what was said,
in the language it was said in.

### One thing it does that you cannot see

Every call is sent a **server-side biasing vocabulary** — product and model names, so the words
that recur in these scripts are spelled the way we spell them. It is not a request field and you
cannot set it. It can change the words you get back, and changing it invalidates the cache (that is
the "vocabulary" term in the identity above). It biases toward known words; it **cannot** recover a
word the speaker did not say — a script that spells a brand phonetically will transcribe as the
phonetic spelling.

---

## POST /music

Documented from the live spec `2.7.0` on 2026-08-04, against a deployment with the endpoint enabled.

Renders a music bed from a prompt and returns a `jobId`. **Asynchronous and charged**, exactly like `POST /videos`: poll `GET /generations/{jobId}` to a terminal status. Typical renders finish in about **75 seconds** — much faster than a video.

| Field | Required | Notes |
|---|---|---|
| `prompt` | **yes** | 1–500 chars. What the track should sound like, as prose: instrumentation, mood, tempo, what it sits under. |
| `style` | no | ≤200 chars. Folded **into** the prompt on our side, not sent as a provider field. |
| `instrumental` | no | Defaults to **`true`**. Leave it — lyrics compete with the voice-over. |
| `durationHintSeconds` | no | 5–180. **Advisory only.** |
| `productId` | no | Files the job under a product. Organizational only. |

The body is strict: an unknown key is a `400`, not a shrug.

**The 500-character ceiling applies to the COMPOSED prompt, not to your field alone.** `style`, the instrumental sentence and the duration hint are all concatenated into one string before submission, and *that* is what is measured — before the charge, so an over-long compose is a free `400` rather than a billed `502`. Leave headroom: a 500-character `prompt` plus any `style` at all is over the line.

**`durationHintSeconds` is a preference, not a setting.** The provider takes no duration parameter in the mode this endpoint uses, so the hint is prose in the prompt. Expect roughly **one to two minutes** of audio whatever you ask for, and trim it yourself. It does not move the price.

**One request returns TWO tracks, for one charge.** The model renders two takes of the same prompt. Both arrive in `audio[]` on the polled job and both are yours; they differ in length and arrangement, not in price. That is why the mixing step can offer named variants without a second render — see the `music-mix` skill.

Response `202`: `jobId`, `status`, `creditsCharged`, `model`. `model` is a **fixed internal identifier** for the music renderer, identical on every music job, and deliberately absent from `GET /models`, which answers what this API renders *video* with. Do not branch on its value.

**`POST /estimates` has a fourth arm for this, and the kind alone prices it:**

```json
{ "kind": "music" }
```

The song's `prompt` may go along and changes nothing: the price is **flat per request**. Verified live 2026-08-04: the arm returns a `credits` number and **no `warnings` key**, because there is no visual prompt to advise about. Take the fee from that call.

**Mind the kind asymmetry, it is deliberate:** you *estimate* `kind: "music"` and you *poll* a job whose `kind` is `"audio"`. The estimate names the operation; the job names its output. Neither is a typo to be fixed.

**This endpoint is behind a deployment flag.** Where music is off, `POST /v1/music` answers `400 invalid_input` — not a `404` — and the `music` estimate arm and the `/music` path are absent from `GET /v1/openapi.json`. Check the spec before assuming an outage.

### Failure modes

| Code | Cause |
|---|---|
| `400` | Missing/over-long `prompt`, an over-long **composed** prompt, an unknown key, or music disabled on this deployment. Nothing is charged. |
| `402` | Not enough credits, and nothing was charged; `details` carries `required`, `available`, `shortBy`, `topUpUrl` and `plan`. What to say: *Credits short* in [SKILL.md](SKILL.md). |
| `429` | `details.reason: music_concurrency_limit`: **10** songs are made at once and up to 30 more wait in line (`queued`, with `queue`); this answer comes only past that, nothing charged. Counted apart from the video places. |
| `502` | The provider refused or failed. Terminal, and refunded. |

A prompt the provider's own classifier refuses comes back as terminal status **`blocked`**, not `failed` — rephrase it rather than retrying it, because a retry buys the same refusal.

---

## GET /voices

Documented from the live spec `2.21.0` on 2026-08-12, and **missing from this file entirely
until then** — every skill that cast a voice was reading the one-line summary in
`SKILL.md`'s call list.

The voices `POST /voiceovers` will speak in and `POST /voice-changes` will convert to: the
platform voices plus **your own** organization's cloned and designed ones. Another
organization's clones are never listed, and asking for one by id is a `404`.

Reads only. Spends nothing, and unpaginated — a list to pick from, not a feed.

| Param | Matching | Notes |
|---|---|---|
| `gender` | whole value, case-insensitive | `male`, `female` are what the catalog records |
| `age` | whole value, case-insensitive | `young`, `middle_aged`, `old`. Matched whole, so `old` does not also mean `middle_aged` |
| `accent` | **substring**, case-insensitive | open-ended prose that drifts with the provider. `american` finds `african american` **and** `latin american`, roughly one result in eight |
| `language` | base subtag | `es` finds a voice recorded as `es` or `es-CL`; `et` stays Estonian. The same rule `POST /voiceovers` applies to its own `language` |
| `limit` | applied **after** the filters | **1–200**, and a cap rather than a page — no cursor, no continuation. Outside that range is a `400` |

**Filter, always.** Unfiltered this is thousands of voices and megabytes of JSON, which an
agent pays for in context. Measured live 2026-08-12: `gender=male&language=en` returned
**5,362 voices and 3.8 MB**; adding `age=young` cut it to 1,762 and 1.2 MB; adding
`accent=american` to 875 and 598 KB. Filters AND together.

**`limit` is not a sample.** The list comes back ordered by name, so `limit=12` on a
filtered read hands you twelve voices whose names begin with A — verified live on the same
day. Use it to bound a response you are about to page through in code, not to pick
candidates: for that, read the filtered list and sample it yourself.

**A filter hides an unlabelled voice, except your own.** `gender`, `age` and `accent` read
labels the provider records, and a voice carrying none of them drops out of a filtered list.
Your organization's own cloned and designed voices come back under **every** filter
regardless — a clone is recorded with no labels at all, and a demographic filter would
otherwise erase the voices you made. In a filtered list they sort **after** the matches, so
`limit` trims them before it trims the brief.

Per voice: `id`, `name`, `source` (`platform` | `organization`), and where recorded
`previewUrl`, `languages`, `primaryLanguage`, `category`, `labels`.

**`previewUrl` is a few seconds of the voice speaking, served from the provider's CDN
without an API key.** Audition before you spend. It is absent where there is no sample,
which is the normal case for a voice your organization cloned. `languages` is absent for the
same voices, and a voice with no recorded languages accepts **any** `language` on
`POST /voiceovers` while dropping out of a `language`-filtered list here.

### Pricing

Free. It is a read.

### Failure modes

`401` on a bad key, `403` on an organization that may not use the API. A filter value that
matches nothing is an empty `voices` array and a `200`, not an error.

**There is also a `400`, and it is easy to trip:** a `limit` outside 1–200, a `language`
that is not a language tag — and **voice-over generation being off on this deployment**.
That last one matters to a caller reading a catalog before a conversion: this read is
gated by the same flag the generation is, so on a deployment without it the *audition*
fails first, at the same `400`, and it is not a bad key.

### What it does not do

No free-text search, no pagination, no ordering control, and no acoustic information: the
labels describe a voice in words, and words are not a register. Two voices labelled
identically can sit an octave apart. If the job is to match an existing performance, measure
the candidates — `change-voice` ships a script that does exactly that.

---

## POST /voiceovers

Documented from the live spec `2.21.0` on 2026-08-12. Gated on a per-deployment flag; where
it is off the path answers `400` with a message naming what the deployment does render.

Renders a line of text as speech and returns **the finished mp3** — `200`, not `202`. The
provider answers in seconds and returns bytes rather than a job id, so there is nothing to
poll. The `jobId` in the response exists to reconcile spend and to find the call again in
`GET /generations` when **the response itself** is what times out. If that happens, do not
call again: the audio was probably rendered and charged.

| Field | Required | Notes |
|---|---|---|
| `script` | **yes** | 1–1,000 characters, about 67 seconds of speech at 15 characters a second (a slower voice runs longer). Square brackets are read before the voice: a stage direction like `[Looks at camera]` is removed and not billed, a short voice tag like `[excited]` shapes the delivery, and an unfilled placeholder like `[product name]` is a `400` (`script_has_placeholders`) with nothing charged |
| `voiceId` | **yes** | no default, ever. From `GET /voices` |
| `language` | no | ISO 639-1. Validated against the voice's own recorded languages |
| `productId` | no | files the job under a product. Organizational only |

Body is strict. Response `200`: `jobId`, `assetId`, `url`, `expiresInSeconds`,
`creditsCharged`, `characters`, `voiceId`. **Download `url` immediately** — it is minted per
response and time-limited; `assetId` is the handle to keep.

**`voiceId` is required and has no default.** A default voice is a performance you would be
charged for without hearing it, and it would move under you whenever the catalog is
re-synced.

**A script over the cap is refused before anything is charged**, rather than rendered as one
long take. That is the right shape anyway: one call per line is what a pipeline laying
narration into gaps wants.

**`language` is checked against the chosen voice**, so a mismatch is a named `400` rather
than a charged take in the wrong accent. Voices with no recorded languages — typically your
own clones — accept any value. Omit it and the model infers the language from the script.

### Pricing

**Per 400 characters of the spoken text (the TRIMMED script without its stage directions), rounded up**, with a minimum charge.
The same schedule the dashboard bills for the same render. `POST /estimates` has its own arm:
`{ "kind": "voiceover", "script": … }` — `script` is **required** there, because it is what
the price is made of, and it is checked against the same cap, so a script this endpoint
quotes is a script that endpoint accepts.

### Failure modes

| Code | Cause |
|---|---|
| `400` | Validation, a script over the cap, a language the voice does not speak, or voice-over being off on this deployment. Nothing charged. |
| `402` | Not enough credits, and nothing was charged; `details` carries `required`, `available`, `shortBy`, `topUpUrl` and `plan`. What to say: *Credits short* in [SKILL.md](SKILL.md). |
| `404` | No such voice, **or one this organization may not use** — deliberately indistinguishable, because telling them apart would let a caller enumerate other organizations' clones. |
| `422` | Moderation refused the script. Nothing charged. |
| `429` | `details.reason: voiceover_concurrency_limit`: **10** at once, counted apart. A voice-over answers in the call, so it never waits in line. |
| `502` | The provider failed. Credits refunded automatically. |

Credits are charged before the provider call and refunded automatically if it fails.

### What it does not do

It does not clone a voice, and it does not take audio. It reads text in a voice that already
exists in your catalog. Replacing the voice in something already recorded is
`POST /voice-changes`, below.

---

## POST /voice-changes

Documented from the live spec `2.21.0` on 2026-08-12, **and exercised end to end the same
day** — every number in this section is from that run. Gated on a per-deployment flag; where
it is off the path and the `voice-change` estimate arm are both absent from
`GET /openapi.json` and the path answers `400`, not `404`.

Takes a video made with Novoads, here or in the app, or a video **or audio file** you uploaded, and returns
**the finished audio** with the speech re-performed by a voice you choose. `200`, not `202`:
the provider returns bytes rather than a job id. That is the default; `output: "video"`
returns the finished video as a polled job instead — [Video out](#video-out), below.

| Field | Required | Notes |
|---|---|---|
| `jobId` | one of the two | a finished video or sound of your workspace, made through this API or in the Novoads app |
| `assetId` | one of the two | a file you uploaded. **Video or audio** (`audio/mpeg`, `audio/wav`) — the only endpoint here whose source may be audio alone; audio uploads also go to `POST /assemblies`, Seedance's `referenceAudioAssetIds` and a talking actor's `recordingAssetId` |
| `voiceId` | **yes** | no default, and **no substitution, ever**. From `GET /voices` |
| `productId` | no | organizational only |
| `output` | no | `"audio"` (default, the `200` below) or `"video"` (a `202` job; a video source only). See [Video out](#video-out) |

Body is strict; exactly one source. Response with audio out, `200`: `jobId`, `assetId`, `url`,
`expiresInSeconds`, `creditsCharged`, `billedSeconds`, `billedMinutes` (deprecated), `voiceId`.

**What it preserves: timing, pacing and delivery, frame-accurately.** The take drops back
onto the original picture and stays in sync, which is the whole reason this exists rather
than a text-to-speech call. Measured on a 15s ad: the largest per-word start drift between
the source's transcript and the finished output's, across 33 words, was **0.021s**.

**The level is matched for you.** The provider returns converted audio roughly 15 dB under
the source; the endpoint measures the source and gains the take to within **1.5 dB** of it
before storing. Measured on the same run: source `mean_volume −22.6 dB`, take **−23.2 dB**.
Anything that arrives further off than that is a defect in your own mux, not in the take —
the classic one being ffmpeg's default mono-to-stereo rematrix, which costs exactly 3 dB.

**`voiceId` never substitutes.** Some internal paths swap in a replacement when a voice goes
inactive; this one fails and refunds instead, because you chose a specific performance. A
made-up id came back `404 not_found` naming the id, with nothing charged (verified live).

**Converting the same source in the same voice twice is free.** The second call returns the
**same `jobId` and `assetId`** with `creditsCharged: 0` and a freshly minted `url`. Verified
live: two calls, one charge in the balance. A **different voice is a different conversion**
and a new charge — so auditioning by conversion is the expensive way to cast. The identity
covers the stored object's size, not just its name, so re-uploading different bytes under
the same `assetId` is not a hit either.

**Sources are capped at 5 minutes**, because the audio comes back inline rather than polled.
A longer one answers `400` naming the limit and charges nothing. Split it and convert the
parts. A 15-second source converted in **7.1 seconds**.

### Video out

`output: "video"` returns the finished video instead of the take: the server puts the
converted voice back over the source's picture. It needs a video source. Where a deployment
has not opened it to the workspace, the call is a `400` whose message says to omit `output`,
and nothing is charged.

- **Response `202`:** `{ jobId, status, credits, output: "video" }`, where `status` is the
  job's current status; retrying the same request is safe and returns the same job (the same
  jobId). `queued`: not rendering yet; `running`: already rendering; `succeeded`, with the finished copy
  and a zero `credits`, when the same change was already made. On `queued` or `running`, poll
  `GET /generations/{jobId}` until `succeeded` (`outputUrl` is the new mp4,
  `voiceChange.videoId` names the copy) or `failed` (`voiceChange.reasonCode` names the
  cause). On `succeeded`, download; there is nothing to poll.
- **Price:** the same as audio out for the same source, quoted by the same `voice-change`
  estimate arm. **When it is charged differs:** audio out at the request; video out only once
  the job finds speech in the source, so a source with no speech ends `failed`, or
  is refused at the request (no job is created) when an earlier attempt already found none, neither charged,
  and a job that fails after that is refunded.
- **A video source only.** An audio upload with `output: "video"` is a `400`, nothing
  charged.
- **Only the voice changes.** The words, the timing and the accent are the source's.

### Pricing

**By the second of source audio, above a minimum charge (API 2.32.0)**, with no
resolution term: the converter reads an audio track and never sees the picture.
`billedSeconds` on the response says what was counted; `billedMinutes` is deprecated and no
longer what the price reads. `POST /estimates` has its own arm:
`{ "kind": "voice-change", jobId | assetId }`, at most one source. **Name the source for
anything past a few seconds**: a sourceless quote is the minimum charge, and a source past
that minimum quotes higher.

### Failure modes

| Code | Cause |
|---|---|
| `400` | Validation, a source **past the 5-minute cap** (named), voice changes being off on this deployment, an **audio upload with `output: "video"`**, or `output` sent where video out is not enabled for the workspace (the message says to omit it). Nothing charged. |
| `402` | Not enough credits, and nothing was charged; `details` carries `required`, `available`, `shortBy`, `topUpUrl` and `plan`. What to say: *Credits short* in [SKILL.md](SKILL.md). |
| `404` | No such job or asset for this organization, **or no such voice** — the voice cases are deliberately indistinguishable from "not yours". A voice that went inactive *after* the request started lands here too, with the credits refunded. |
| `409` | The source job has not succeeded yet, it has **no audio to convert**, or **a conversion of this source in this voice is already in flight** — the message names that job id, so poll it or retry in a moment and the stored audio comes back without a second charge. Anything charged before a `409` is refunded. On video out, a retry of a change still rendering is not a `409`: it answers `202` with `status: "running"`. |
| `429` | `details.reason: voice_change_concurrency_limit`: **10** at once, counted apart from renders, captions, transcripts and narration. Past 10 a video voice change waits in line (`queued`, with `queue`) and this answer comes only when 30 already wait; an audio one is not held in line and gets it when no place frees in a short while. Nothing charged. |
| `500` | **Do not blindly retry**: this endpoint charges, and a failure can land after the debit. Call `GET /generations` first. |
| `502` | The provider failed. Credits refunded automatically. |

### What it does not do

Four assumptions callers arrive with, none of them true here:

- **It does not translate.** The words that come back are the words that went in.
- **It does not read a script.** There is no text field; the input is audio.
- **It does not fix pronunciation** — and by extension it does not change an accent. The
  model reproduces the source's phonemes, mistakes included, so a mispronounced brand name
  comes back mispronounced in a nicer voice. The fix is to re-render the source with the
  word spelled phonetically and convert that.
- **It does not detect speech.** The gate is "does this have an audio track", not "is
  anyone talking": a music bed sent here converts into vocal noise, is **charged in full**,
  and answers `200`. That is a charged success, not an error, and there is nothing to refund.
  Check for speech locally before you call — the `change-voice` skill ships a free check that
  does it in about a second. That is audio out, the default. Video out is charged only once
  its job finds speech, so a source with none ends `failed`, or is refused at the request (no job is created) when an earlier attempt already found none, neither charged ([Video out](#video-out));
  the local check still runs first.

And by default it does not return **video** (`output: "video"` is the exception, above). Muxing the take back over the picture, and deciding which
spans to swap so a sound effect or a music bed survives untouched, is yours to do locally,
deliberately: those are creative decisions a server should not make on your behalf.

---

## POST /background-removals

Removes the background of a video (API 2.41.0). **Asynchronous and charged**, like `POST /captions`: `202` + `jobId`, then poll `GET /generations/{jobId}` to a terminal status and download from `outputUrl` or `/watch`. `POST /videos/{jobId}/background-removal` is the same operation with the job in the path.

| Field | |
|---|---|
| `jobId` | A finished video of your workspace, made through this API or in the Novoads app. |
| `assetId` | A video you uploaded with `POST /uploads`. A video, not a still. |

Send **exactly one** of the two.

- **The source is 30 seconds at most.** A longer one is refused as `invalid_input` (code `source_duration`) and charged nothing; a source whose length cannot be measured in time is refused as `source_unreadable`. Trim it first.
- A background-removal job's own id is not a source (code `unsupported_source`), refused before anything is charged.
- A removal already running for the same source is returned rather than charged a second time.
- The result is a `.webm` file.
- The price is flat per call: quote it with `POST /estimates` and `kind: "background-removal"`, and the charge equals the quote.

## POST /videos/animate-actor

Motion control (API 2.43.0): a library actor performs the movement of a driving clip you upload. `202` + `jobId`, **asynchronous and charged**, polled like any video. Offered where the deployment publishes this path in the OpenAPI document; elsewhere it is refused before anything is charged.

| Field | |
|---|---|
| `actorId` | **Required.** An actor from `GET /actors`: the only face this endpoint animates. An uploaded face is not accepted. |
| `drivingVideoAssetId` | **Required.** The driving clip from `POST /uploads`: MP4 or MOV. A WebM clip does not render (the provider refuses the container) and `POST /uploads` does not take M4V; re-encode either to MP4 first. Its measured length is the output's length and the price. |
| `characterOrientation` | `video` (default) takes a driving clip up to 30 seconds, `image` up to 10. Does not move the price. |
| `resolution` | `1080p` (default) or `720p`. Moves the per-second price. |
| `keepOriginalSound` | Default: the driving clip's audio is kept. `false` renders the result without it (API 2.44.0; it was refused before). Does not move the price. |
| `prompt` | Optional scene direction; its ceiling is in the OpenAPI document. Does not move the price. |
| `idempotencyKey` | Optional. Replaying the same key returns the same job with no second charge, so a new or corrected render takes a new key. |
| `productId` | Optional. Files the result under a product. |

- **The server measures the clip; a duration you send is never read.** Quote with `POST /estimates` and `kind: "motion-control"` with the same inputs, and the charge equals the quote.
- Every refusal (an actor you cannot use, a clip that is not MP4 or MOV, size, the length bounds per orientation, aspect ratio, prompt length) happens before the charge. Send MP4 or MOV only: a WebM clip does not render, so convert it to MP4 before uploading it.

## GET /hooks, POST /videos/hooks

The opening of an app ad: one of our faces copies one of our hook clips' moves and says one line, in a short `9:16` video with sound. Both are absent from `GET /v1/openapi.json` where a deployment does not offer them, and answer `404`: read the live spec, never assume. The whole ad's recipe is [hook-app-ad](../hook-app-ad/SKILL.md).

**`GET /hooks` answers** `faces` (`id`, `name`, `pictureUrl`), `hooks` (`id`, `description`, `previewUrl`, `seconds`), `defaults` (`faceId`, `hookId`), `lineLimits` (the most words and characters a line holds, by language), `resolutions` and `urlsExpireInSeconds`. The links are presigned when you read them: keep the ids and read it again for fresh links.

**`POST /videos/hooks` takes** `line` and `language` (required, the languages in `lineLimits`), and optional `faceId`, `hookId`, `resolution` and `idempotencyKey`. It is strict: a prompt, a picture or a clip is an unknown key and answers `400`. It returns `202` with a `jobId`, the price charged and `line`, the words as the face will say them (emoji and double quotes are dropped). Poll `GET /generations/{jobId}`. Price it first with `POST /estimates` and `{ "kind": "hook" }`, with `resolution` when it is not the default, because it moves the price.

| Code | Cause |
|---|---|
| `400` | `details.code`: `face`, `hook`, `language` or `resolution` (the accepted values are in `options`), `line_missing`, `line_too_long`, `line_marks` (words in brackets, parentheses, braces or asterisks) or `idempotency_key_mismatch` (the header and the body keys differ). Nothing was charged |
| `422` | Moderation refused the line. Nothing was charged |
| `503` | `details.reason: not_configured`: takes are not available right now, nothing was charged. `deadline` or `caller_gone`: the call stopped before the charge, send the same call with the same key |

The other codes are the ones every charging call answers.

## POST /assemblies

Puts one finished ad together from parts you already have (API 2.56.0). It joins the clips in order, cuts the pauses in the middle of speech and a talking clip's quiet start and end, lays a voice-over, lays music under it and lowers it while someone talks, burns captions and evens the loudness. Nothing new is rendered. This is the join for clips from different models: every part comes out at one picture and sound format, and a clip with no sound gets silence of its length. `202` + `jobId`, polled at `GET /generations/{jobId}` and downloaded through `/watch`, exactly as for `POST /videos`.

| Field | What it takes |
|---|---|
| `clips` | Required, in the order they play: up to 20, and up to 180 seconds in all. Each is `{ "jobId": ... }` for a video this API made, or `{ "assetId": ... }` for a video you uploaded or a picture (a picture takes `seconds`, required unless that clip has its own `voiceOver`). `inSeconds` and `outSeconds` trim a video, and a number stated stays as given. A clip can carry its own `voiceOver` and `ownSound` |
| `voiceOver` | One for the whole ad, or one on each clip that has its own, never both. The `jobId` of a voice-over job, or the `assetId` of an MP3 or WAV you uploaded |
| `music` | The same two forms, and `take: 2` picks a music job's second take. Played once from the start, lowered while someone talks, faded at the end |
| `captions` | `{ "preset": ... }`, read from the finished ad's own sound. Moves the price |
| `aspectRatio` | The ad's shape: `9:16`, `16:9`, `1:1` or `4:5`. Unset: the first video's own shape, and clips of another shape are fitted inside it. Required when every clip is a picture |
| `cutPauses` | True when unset. A clip with its own speech and no voice-over loses the middle of each pause of about 0.3 s or more, and the quiet before its first heard word and after its last. Quiet there includes whatever the same shot shows, so a product used or held up, or a reaction held, after the last word goes with it: state that clip's `outSeconds` at its length to keep it (`inSeconds: 0` for an action before the first word). A stated `inSeconds` or `outSeconds` stays as given. A clip with no speech stays whole. False keeps the pauses and both ends: send it when the pauses are the ad's rhythm, or the clip is already a finished cut |
| `productId` | Files the job under a product. Organizational only |
| `idempotencyKey` | The same key within 24 hours returns the first job instead of charging again |

Price it first: `POST /estimates` with `{ "kind": "assembly", ... }` and the same fields, `productId` and `idempotencyKey` included: neither moves the price. A part that cannot be read answers `400` and a job you name that has not finished answers `409`, both with nothing charged, and a job that fails gives its credits back. Assemblies have their own ceiling: 3 at once, more wait in line (`queued`, with `queue`), and only when 9 already wait does the call answer `429` `assembly_concurrency_limit`, nothing charged. Where a deployment does not offer the path, it is absent from `GET /v1/openapi.json`: read the live spec for every field above.

## GET /generations

| Param | Values |
|---|---|
| `limit` | 1 to 50, default 10 |
| `offset` | default 0 |
| `kind` | `video`, `image`, `audio`, `text` — `audio` is a music job and `text` is a transcript, both spelled for the row's own kind rather than for their estimate arms' `music` / `transcript` |
| `productId` | filter to one product |
| `updatedSince` | ISO 8601. The incremental-sync path: store the highest `updatedAt` you have seen and pass it back. |
| `sortBy` | `createdAt` (default), `updatedAt` |
| `sortOrder` | `desc` (default), `asc` |

Returns `items`, `total`, `limit`, `offset`, `hasMore`. `total` ignores pagination.

This is also the recovery path when a call times out: the work may have run and been charged, and the lost thing is the response carrying the `jobId`. Each item has its `jobId`, `status` and `creditsCharged`, so the list gives back both. A finished item also has its `outputUrl`, and `images[]` where the job was rendered as one row per image, but no `error` and no `reasonCode`: read the job by its id for those.

## GET /generations/{jobId}

`jobId`, `status`, `kind`, `model`, `prompt`, `createdAt`, `creditsCharged` where the job has one, and once succeeded, `outputUrl` plus `outputUrlExpiresInSeconds` (3600); a succeeded image job can also carry `outputAssetId`, the id to chain instead of downloading the picture and uploading it again. On failure, `error` carries our own wording, never a provider's raw text, the credits are already refunded, and `reasonCode` says why where that is known ([Status lifecycle](#status-lifecycle)). `creditsCharged` is what the job was charged, not a net of refunds.

**The echoed `prompt` can carry raw newlines, and a strict JSON parser will reject the whole response.** Observed live 2026-08-12 on a multi-line video prompt: the control characters arrive unescaped inside the string, so `json.loads()` raises and a poll loop that treats a parse error as "not ready yet" spins until it times out on a job that finished. Parse the poll response tolerantly — `json.loads(body, strict=False)` in Python, or the equivalent lenient mode elsewhere. It is a server-side escaping bug, not a signal about the job; nothing about the render or the charge is affected.

**On a `kind: "image"` job rendered as one row per image, there is `images[]` once it has succeeded (API 2.39.0)**: every image of the job in order, each with `url`, `expiresInSeconds` and `assetId`, and `creditsCharged` for the whole job. A single-row job has no `images[]`: its image is `outputUrl`, and its id `outputAssetId`. A one-image job is a single row, whichever answer it gave.

**On a `kind: "audio"` job that has succeeded, there is also `audio[]`** — the two tracks a music request delivered, each `{ url, expiresInSeconds, durationSeconds, title }`. `audio[0]` is the canonical one and is what `outputUrl` points at; `audio[1]` is a second take of the same prompt, and **`audio[]` is the only place it is published** — it is not a separate library asset and it will not turn up in a listing. Both URLs are presigned and minted **when you read the job**, so re-poll for fresh ones instead of storing them.

## GET /generations/{jobId}/watch

`302` to a URL signed at request time. `curl -L` friendly, and the right thing to hand a video player or an `<img>` tag, because the signature is minted on request rather than read from something that may have expired in your database.

While the job is unfinished this is a `409` naming the current status.

## GET /products, POST /products

`GET` lists the organization's products. `POST` creates one and returns it with its `id` — that id is what goes in `productId` on every generation call.

**`GET /products` returns the array under `items`, not `products`** (verified live 2026-08-04). This is the same paginated envelope `GET /generations` uses, and the pack previously did not say so anywhere — which left `.products` as the obvious wrong guess:

```json
{ "items": [ { "id": "...", "name": "...", "folders": [], "createdAt": "...", "updatedAt": "..." } ],
  "total": 12, "limit": 10, "offset": 0, "hasMore": true }
```

The paginated lists (`GET /generations`, `GET /products`, `GET /products/{productId}/folders`) answer with the same five keys: `items`, `total`, `limit`, `offset`, `hasMore`. The catalogs do not: `GET /voices` is `.voices`, `GET /actors` `.actors`, `GET /caption-presets` `.presets`, `GET /models` `.models`. `total` ignores pagination. Query params: `limit`, `offset`, `updatedSince`, `sortBy`, `sortOrder`.

Each item carries `id`, `name`, `description`, `targetAudience`, `mainFeatures`, `painPoint`, `perceived`, `folders`, `createdAt`, `updatedAt`. Every descriptive field except `name` can be `null`.

Request body for `POST`, `.strict()` — `name` is the only required field:

| Field | Type | Limit |
|---|---|---|
| `name` | string | **required**, 1 to 200 chars |
| `description` | string | ≤ 2,000 chars |
| `targetAudience` | string | ≤ 500 chars |
| `mainFeatures` | string[] | ≤ 20 items, each ≤ 200 chars |
| `painPoint` | string | ≤ 500 chars |
| `perceived` | string | perceived value — what a buyer feels it is worth. ≤ 500 chars |

```bash
curl -sS -X POST https://api.novoads.ai/v1/products \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Aurora Sleep Tea",
    "description": "A caffeine-free herbal tea blended for people who fall asleep late.",
    "targetAudience": "Adults 25-45 who work late and struggle to wind down.",
    "mainFeatures": ["Caffeine free", "Valerian and chamomile", "Brews in 3 minutes"],
    "painPoint": "Lying awake for an hour after getting into bed.",
    "perceived": "A nightly ritual worth more than the price of a coffee."
  }'
```

**Every descriptive field is stored verbatim and none of them influence what is generated.** Not one reaches the prompt. Filling them in buys you a readable history — `GET /v1/generations?productId=…` becomes a useful filter — and nothing else. Do not treat a product record as a brief the model will read, and do not paste brand voice in here expecting it to change a render; that belongs in `MASTER_CONTEXT.md`, which the agent actually reads.

`PATCH /products/{productId}` takes the same fields, all optional. `GET /products/{productId}/folders` is read-only, and there is no folder-creation endpoint.

## GET /models

The catalog: per model `id`, `displayName`, `kind`, `endpoint`, `credits`, `representativeOutput`, `aspectRatios`, `durationsSeconds`, `maxPromptCharacters`, and — on video models — **`resolutions[]` and `defaultResolution`**, plus `longestSecondsByResolution` on a model whose longest length depends on the size, and `sourceVideoTasks` (`["extend", "edit"]`) and `inputVideoSecondsBilled: true` on a model that takes a finished video to work on and prices every second of video sent in (`happywan` today, the only row with any of the three), and on image models that offer them, `qualities`, `outputFormats` and `resolutions`, each with its `default*` (API 2.36.0) (verified live 2026-08-04; the earlier note that this endpoint published no output size is superseded).

**`resolutions[]` is the authority on which tiers a model takes.** Live on 2026-08-04, plus `seedance-2.5` from deployed spec `2.13.0` on 2026-08-07: `seedance-2.0` returns `["480p","720p","1080p","4k"]`; **`seedance-2.5` returned `["480p","720p"]`** (API 2.28.0 adds `1080p` where the deployment renders it, and deployed spec 2.59.0 lists it); `sora-2`, since removed, returned `["720p"]`; `seedance-2.0-mini` returned `["720p"]` and `veo-3.1` `["1080p"]` until API 2.34.0, which lists `480p` and `720p` for mini and `720p` and `1080p` for Veo; **`omni-flash` depends on the server** (API 2.29.0; `4k` since 2.31.0): `["360p","720p","1080p","4k"]` or `["360p","720p","1080p"]` where the server enables them, else `["720p"]`. `4k` is there only when the list carries it, so never assume it. Read it instead of hardcoding a set — a value outside a model's list is a `400`, not a downscale. **Send `resolution` only when the model's list has more than one value.** A model whose list has one value has no `resolution` key, and a body carrying it is a `400`, that one value included: for those, `resolutions[]` reports what they render, not something you may send.

**`durationsSeconds` is the same kind of authority for length**, and since 2.13.0 the entries no longer agree with each other: `happywan` publishes 2 to 45, `kling-v4.5` 3 to 45, `seedance-2.5`, `seedance-2.6`, `kling-v4`, `magi-2` and `muse-video-2` up to 30, and every other model stops at or below 15. Read the model's own array rather than assuming a family shares a grid. `happywan`'s array holds every length one of its sizes takes, so check the size too: its row adds `longestSecondsByResolution`, each size's longest (`{"480p": 45, "720p": 30, "1080p": 15}` today), so 31 to 45 only at `480p` and 16 to 30 at `480p` or `720p`.

**`credits` prices `representativeOutput`, and that unit is not the same across models** — one model's representative output is 5 seconds of video, another's is 10. Comparing the two `credits` numbers directly compares different things. For a real comparison, price both at `POST /v1/estimates` with the same `durationSeconds`.

## Status lifecycle

```
queued -> running -> finalizing -> succeeded
                                -> failed
                                -> blocked
                                -> canceled
```

`succeeded`, `failed`, `blocked`, `canceled` are terminal. Nothing else will change.

**Poll for terminal, not for `succeeded`.** A loop waiting only on `succeeded` never exits on a failed job.

**A job that stopped says why in `reasonCode`, where that is known, and its `error` can be one general line, so read the field before you send anything again.** `moderation` is a content refusal: change the prompt or the picture. The one exception is an `omni-flash` job, where it means Google's safety check stopped the scene: that scene goes to `seedance-2.5` first, as a new paid job priced at `POST /v1/estimates` (the skill's *Download and hand it over* step has the rule), and a refusal there is the one to rewrite. A talking ad that stopped on `muse-video-2` has its own rule in the same step. `line_timeout`: the job waited at least 30 minutes for a place among your running jobs of its kind and never started; nothing stays charged; send it again when fewer run. `prompt_read_as_edit`: Seedance read the prompt as an edit of a video; describe the whole new scene without words like edit, replace or remove. `audio_not_made`: the model could not make the sound of a video edit; change the prompt or the video sent, or send it without reference pictures. `input_image_size`, `input_image_format` and `input_image_shape` mean the model refused a picture for that reason: a new upload of the same bytes has the same size, format and shape, so send a file that fixes it. `input_image_unreadable` means the model could not open a picture the job sent it, and sending the same id fails the same way: upload the picture again or use another. `vendor_error`, `vendor_timeout` or no `reasonCode` at all name no other cause: the render failed or never came back, and another try may work (on a video call, under a new `idempotencyKey`), so on a job built on an old id make that try with a new upload. On `POST /images` a job that fails inside the call answers `502` `provider_failed` with `details.jobId` and, where the reason is known, the same field at `details.reasonCode`.

`queued` means charged and submitted but not yet rendering. It is normal, not a stall. When the job waits in line for a place among your organization's running jobs of its kind, the read also carries `queue`: `position` (1 is the next to start) and `estimatedStartSeconds`. It starts by itself; read it again after those seconds, and never send it a second time. A video-out voice change is different: it is charged once the job finds speech in the source, not at `queued` ([Video out](#video-out)).

Measured on production renders (all providers, succeeded only, p10 to p90):

| model | typical wait | median | observed in this repo |
|---|---|---|---|
| `seedance-2.0` | 3 to 8 minutes | ~5 minutes | **~171s, ~171s, ~154s** (2026-08-02/03, n=3) |
| `seedance-2.5` | not published | — | — |
| `seedance-2.6` | not published | — | — |
| `seedance-2.0-mini` | 2 to 3 minutes | ~2.3 minutes | — |
| `omni-flash` | half in about 2 minutes, 97 of 100 in 5 (our own 16-second ads, December 2026) | ~2 minutes | see below |
| `veo-3.1` | not published | — | — |
| `kling-v3-pro`, `kling-v4` | not published | | |
| `kling-v4.5` | not published | | see below |
| `wan-3.0` | not published | | |
| `magi-2` | not published | | |
| `happywan` | not published | — | see below |
| `muse-video-2` | by day, half in 3 minutes, 85 of 100 in 5, 92 in 10, 97 in 20 (our own 16-second ads, December 2026) | 3 minutes | see below |

The right-hand column is `createdAt` → first observed `succeeded` at 15-second poll granularity, so it is an upper bound on a handful of renders — not a distribution, and not a contradiction of the fleet range next to it. **Quote the fleet range where there is one and say the number is a range.** A user told five minutes who waits nine has been misled, so say the slow case too.

For `seedance-2.5`, `seedance-2.6`, `veo-3.1`, `kling-v3-pro`, `kling-v4`, `wan-3.0` and `magi-2` there is no published range at all. Say the wait is unknown rather than borrowing another model's — and for `seedance-2.5` specifically, do not borrow `seedance-2.0`'s on the strength of the shared family name: a thirty-second render is six times the output of the five-second clips those numbers were measured on.

`happywan` has no published range either, but a longer clip takes longer, and our paid checks timed it: about 3 to 5 minutes for 2 to 8 seconds, about 10 for 15 seconds at `1080p`, 15 for 45 seconds at `480p` and 21 for 30 seconds at `720p`. Each long one was timed on one clip, so quote them as rough, never as a promise, and keep polling a long one.

`muse-video-2`: the row above is for ads sent from 04:00 to 21:00 UTC. From 21:00 to 04:00 UTC it is often slow or fails, and some days it is slow by day too. A failed video's credits come back by themselves, and a job that is `running` past ten minutes has not hung. An earlier check of ours timed other lengths, one clip each: about 4.5 minutes for 5 seconds from 9 reference pictures, 3.5 for 30 seconds and 7 for 24. Quote them as rough, never as a promise.

`kling-v4.5` has no published range, and our own test films took, one each: about 2 minutes for 3 seconds, 2.5 to 3 for 5, about 4 for 13, about 7 for 45 at `480p` and about 8 for 30 at `1080p`.

About 4% of `seedance-2.0` renders run past 10 minutes. Failures are usually reported faster than successes, but their tail is much worse, so a wait that is far past p90 is more likely a slow success than a silent failure.

---

## Limits

| Limit | Value |
|---|---|
| Requests per key | 60 per minute |
| Requests per organization | 180 per minute, across every key it holds |
| Requests per client address, pre-authentication | 1,200 per minute |
| **Video** generations at once per organization | 20; up to 60 more wait in line (`queued`, with `queue`) and start by themselves; past that `429`, `error.code` `rate_limited`, `details.reason` `concurrency_limit`, nothing charged (API 3.54). A `happywan` job that sends a video in never waits: past 20 it is refused |
| **Images** at once | 12, up to 36 more in line (`image_concurrency_limit`) |
| **Captions** at once | 10, up to 30 more in line (`caption_concurrency_limit`) |
| **Songs** at once | 10, up to 30 more in line (`music_concurrency_limit`) |
| **Talking actors** at once | 6, up to 18 more in line (`talking_actor_concurrency_limit`) |
| **Assemblies** at once | 3, up to 9 more in line (`assembly_concurrency_limit`) |
| **Post-productions** at once | 3, up to 9 more in line (`post_production_concurrency_limit`) |
| **Transcripts**, **voice-overs** and **competitor-ad sweeps** at once | 10 each, no line: they answer in the call, and past the limit they are refused (`transcript_concurrency_limit`, `voiceover_concurrency_limit`, `competitor_ads_concurrency_limit`) |
| **Analyses** at once | 4, no line (`analysis_concurrency_limit`) |
| **Voice changes** at once | 10 (`voice_change_concurrency_limit`). Video out: up to 30 more in line. Audio out: no line |
| Source duration, `POST /voice-changes` | 5 minutes (`400`, named, nothing charged) |
| JSON request body | about 309 KB (six bytes per character of the longest prompt, plus 16 KB) |
| Upload size | 100 MB |
| Upload URL lifetime | 900 seconds |
| Output URL lifetime | 3,600 seconds, minted at read time |
| Live API keys per organization | 10 |

Every response carries `X-RateLimit-Limit`, `X-RateLimit-Remaining` and `X-RateLimit-Reset`, and a `429` also carries `Retry-After`. Two caveats an agent that paces itself off those headers needs:

- The headers always describe **your per-key budget**. A `429` from the organization ceiling or from the pre-auth ceiling can arrive while they still show room.
- The pre-auth ceiling reports `Retry-After` and **no** `X-RateLimit-*` headers at all.

Concurrency detail worth knowing: the count covers the organization's **API surface only** (the API and the connector), so dashboard renders do not consume an integration's slots. A row that never finishes stops counting on its own, so a stuck job cannot jam an organization permanently, but the wait depends on the queue: 5 minutes for an analysis, 30 for a caption, transcript, sweep, voice-over or voice change, and up to about two hours from its send for a video, an image or a talking actor the provider still reports as running. Reads, estimates and uploads are not affected by it.

Each kind of job is counted apart, **both ways**: a batch of images never holds up a `POST /videos`, and twenty videos rendering never hold up a `POST /images`. So do not treat a `429` on one as a reason to stop calling the other — branch on `details.reason`, which is exactly what it is for.

The CDN in front of this API can cut a long request at around 125 seconds, which is why video generation is asynchronous, and why since API 2.39.0 an image render that outlasts its bounded wait answers `running` and is collected by polling instead of holding the request open.

---

## Errors

Envelope, on every failure:

```json
{ "error": { "code": "...", "message": "...", "requestId": "...", "details": { } } }
```

**Branch on `code`.** The wording of `message` can change. `requestId` matches the `x-request-id` response header; quoting it makes the whole server-side trace one lookup.

| `code` | Status | Notes |
|---|---|---|
| `invalid_input` | 400 | **Refused before any charge.** `details.issues` names each bad field; a refusal with a name of its own carries `details.code` (`upload_incomplete`, `reference_kind`, the others the spec lists) or `details.reason` (`model_retired`) instead, and its `message` says what to do. See below. |
| `unauthorized` | 401 | Missing, malformed or revoked key. Carries `WWW-Authenticate: Bearer`. |
| `insufficient_credits` | 402 | Nothing was charged, and every `402` says so. `details` has `required`, `available` and `shortBy`, in credits, `topUpUrl` (where to buy credits, or where to update the card when the plan's last payment did not go through) and `plan` (`{ id, name }`, or null). What to say: *Credits short* in [SKILL.md](SKILL.md). |
| `forbidden` | 403 | `details.reason` is `plan_required` or `subscription_inactive`, or the API is not enabled for that organization. |
| `not_found` | 404 | No such object **for this organization**. Deliberately indistinguishable from someone else's object. |
| `method_not_allowed` | 405 | Real path, wrong verb. Carries an `Allow` header. |
| `conflict` | 409 | Includes `/watch` on an unfinished job. On `POST /videos` and `POST /images`, the same `idempotencyKey` while its first call is still running: a video submission while it is being accepted (one with a start picture can first wait up to 30 seconds for it to be prepared, after up to about 25 seconds for the AI's background on a picture seen for the first time), a picture while it is being made (the call waits up to about 105 seconds for it). Nothing charged a second time; send it again in a moment with the same key and the first answer comes back, and if it still answers `409` after two minutes, find its job with `GET /generations` and poll it (a picture's: `?kind=image&limit=50&updatedSince=` a minute before its first send, every page, matched on `promptPreview` and `createdAt`, each match read whole: see `idempotencyKey` under POST /images): a picture job still in progress then may be waiting for the API to fail it and refund it, usually within about 30 minutes of the charge and at the latest about 2 hours after it, and no such job since then means nothing was charged. A picture's key then answers `409` for its 24 hours: draw it again with a new key once that job has failed or is not there; sooner, it may stand charged twice. |
| `content_policy` | 422 | Moderation, and the **only** refusal of a prompt for what it says. Nothing charged, but on `happywan`, `muse-video-2` and `seedance-2.6` a refusal by the model's own check at the send (`details.reason` `content_blocked`) comes after the charge and is refunded, and one during the render ends the job `failed`, refunded. |
| `rate_limited` | 429 | **Twenty-five causes** (API 3.54.24). See below. |
| `internal_error` | 500 | **Do not blindly retry.** See below. |
| `provider_failed` | 502 | Credits refunded automatically. On `POST /images`, `details.jobId` names the job and `details.reasonCode` says why, where that is known ([Status lifecycle](#status-lifecycle)). |
| `unavailable` | 503 | Refused for now, and nothing stays charged; `details.reason` names which of [the causes of a 503](#the-causes-of-a-503) it is. Wait the seconds in `Retry-After` (also `error.details.retryAfterSeconds`), then send the same request again with the same `idempotencyKey`, which was given back. |

### The shape of a 400

A schema rejection names the fields:

```json
{ "error": { "code": "invalid_input", "message": "(root): Unrecognized key: \"styleFamily\"",
  "details": { "issues": [ { "field": "(root)", "message": "Unrecognized key: \"styleFamily\"" } ] } } }
```

An out-of-grid `durationSeconds` and a prompt past the model's ceiling land the same way — the
response names the field and the limit.

**There is no prompt-rule shape.** Until spec `2.0.0` a prompt-rule failure was also a 400, carrying `details.rule` and `details.violations[]`. Those keys no longer appear on any response — the rules that replaced them are **advisory only** and arrive as the `warnings` array on a `200` from `/estimates`, never as an error. Code that branches on `details.rule` is reading for something that will never arrive; code that wants the craft advice reads `warnings` off the estimate. (The earlier claim here that `warnings` was itself removed in spec `3.0.0` was wrong — deployed spec is `2.6.0` and it returns the field; verified live 2026-08-04.)

### The causes of a 429

Every one carries `details.reason` and a `Retry-After` header. Those two are the documented
contract: sleep on the header, branch on the reason. `error.details` is a free-form object, so a
response may carry more than the spec names. `details.inFlight` on a concurrency refusal, and
`details.limit`, `details.remainingSeconds` and `details.retryAfterSeconds` on the reasons the spec lists
them for, are the extras it does name. Do not branch on an undocumented `details` key.

**The spec names twenty-five reasons** (API 3.54.24, 2026-12-28): the twenty-four in the table, and
`credit_balance_busy` under it. Read the live spec's `429` description if you meet one that is not here.

**Most kinds of job have a line.** A job past the number that runs at once is accepted and charged like any other, answers `queued` with
`queue`, and starts by itself. Its `429` comes only when the line is full too, and then nothing was charged.

| `details.reason` | Cause | What to do |
|---|---|---|
| `concurrency_limit` | **20 video** generations run for the organization and 60 already wait; `details.inFlight` says how many run | Wait the `Retry-After`, which is when the soonest should end, then send the same call again. A longer backoff does not help; a finished job does. |
| `image_concurrency_limit` | **12 images** run and 36 already wait | Same. Images never hold up a video, and videos never hold up an image. |
| `caption_concurrency_limit` | **10 captions** run and 30 already wait. A copy of captions already paid for, which charges nothing, has its own limit of 2 and no line | Same. |
| `music_concurrency_limit` | **10 songs** are being made and 30 already wait | Same. |
| `voice_change_concurrency_limit` | **10 voice changes** run, and for video out 30 already wait. An audio change has no line | Same. |
| `talking_actor_concurrency_limit` | **6 talking actors** render and 18 already wait | Same. |
| `assembly_concurrency_limit` | **3 assemblies** run and 9 already wait | Same. |
| `post_production_concurrency_limit` | **3 post-productions** run and 9 already wait | Same. |
| `transcript_concurrency_limit` | **10 transcripts** are open. No line: a transcript answers in the call | Wait for one to end. Often the first ceiling a batch meets. |
| `voiceover_concurrency_limit` | **10 voice-overs** are open. No line | Wait for a voice-over of about two seconds, not for your videos. |
| `competitor_ads_concurrency_limit` | **10 sweeps** are open. No line | Wait about ten seconds. |
| `analysis_concurrency_limit` | **4 analyses** run. No line | Wait; each ends in well under a minute. |
| `reference_check_concurrency_limit` | As many video or audio reference checks run as may (`details.limit`), on a `POST /videos` that sends clips or sounds | Wait the `Retry-After`, a few minutes. |
| `analysis_hourly_limit` | The hour's analyses are used | Wait the `Retry-After`. Nothing is running to wait for. |
| `voice_change_daily_cap` | This source would pass the day's 15 minutes of voice-change sound (UTC); `details.remainingSeconds` says what is left | Send a shorter source that fits, or wait for 00:00 UTC. |
| `silent_files_day_limit` | The organization sent 400 minutes of files with no speech in them today (UTC), every endpoint together | A new file is not listened to until 00:00 UTC. What was read before still answers. |
| `talking_actor_voice_day_limit` | The day's new voices for talking actors are used (`details.limit`); each talking-actor video paid for that day adds 3 | Wait for 00:00 UTC. |
| `talking_actor_recording_day_limit` | The day's 100 recordings sent in place of a script are used; each talking-actor video paid for that day adds 3 | Wait for 00:00 UTC. |
| `post_production_day_limit` | The day's 300 new polished copies are used | Wait for 00:00 UTC. The same request again still answers with its own copy. |
| `product_cutout_day_limit` | Our check stopped this photo and name twice today, or 10 of the organization's cut-outs today, and one more for each that came out | Send another photo of the product, or wait for 00:00 UTC. |
| `talking_actor_preview_limit` | Not answered by any `/v1` endpoint | Nothing. |
| `key_limit` | 60 requests per minute on this key | Honor `Retry-After`. The `X-RateLimit-*` trio tracks this ceiling and only this one. |
| `organization_limit` | 180 requests per minute across every key the organization holds | Honor `Retry-After`. `X-RateLimit-*` will still show room on your key — correct, not a broken limiter. Minting another key does not raise it. |
| `client_limit` | 1,200 requests per minute from one address, **pre-authentication** | Honor `Retry-After`. Carries no `X-RateLimit-*` trio. |

**`credit_balance_busy` is one of the twenty-five, and not a ceiling** (API 2.80.5): none of your jobs
has to finish first. Several calls of the organization that charge
credits reached the balance at the same moment, and this one could not get its turn in time. Nothing
was charged and nothing was made: wait the `Retry-After` (2 seconds, also
`error.details.retryAfterSeconds`) and send the same call again, with its `idempotencyKey` where it
has one. The picture scripts do that by themselves: once, or for as long as they are still asking a
`409` on that key.

An agent that reads only "429 means slow down" backs off on the wrong axis when the real problem is jobs in flight — and, with several separate concurrency queues, it may be backing off the wrong queue entirely. Branch on `details.reason`.

**The count is per organization, not per key or per session**, so two agents that each run ten videos fill the twenty places, and the next one waits in line with neither of them doing anything wrong. **Nothing is charged on a `429`**: there is no job to find and no credit to get back. A second key does not buy a place.

### The causes of a 503

`error.code` is `unavailable`. Nothing stays charged on any of these.

| `details.reason` | Where | What it means and what to do |
|---|---|---|
| `start_picture_busy` | `POST /videos` | The server was too busy to prepare the start or end picture within 30 seconds (`details.field`, `details.assetId`), after up to about 25 seconds for the AI's background on a picture seen for the first time. Nothing is wrong with the request: send it again after the `Retry-After`. |
| `model_unavailable` | `POST /videos` on `seedance-2.6`, `kling-v4.5`, `magi-2`, `muse-video-2` and `happywan` | The model cannot take a job just now; credits already taken are refunded at once. Send it again later, or use another model. With `details.cause` `workspace_full`, your organization already has 10 videos being made at that model's service, on any of its models, and `Retry-After` says how long to wait. A `happywan` source video whose copy fails answers it too ([`happywan`: a video in](#happywan-a-video-in)). |
| `pictures_busy` | `POST /images`, `POST /product-cutouts`, `POST /actors` | Other pictures of this organization are being read at the moment. Try again in a few seconds. |
| `storage_unavailable` | `POST /images`, `POST /product-cutouts` | The photo could not be read from storage just now. Try again. |
| `server_restarting` | `POST /images` | The server restarts for an update. Try again in a few seconds. |
| `image_capacity` | `POST /images` | The picture service was full. The credits were taken and given back at once. Try again in a few seconds. |
| `deadline`, `caller_gone` | the calls that start a paid job | The call took too long on our side, or its caller hung up, and it stopped before its charge (`details.step` says where). Send it again after 2 seconds. |
| any other | one endpoint only, such as `voice_change_capacity` on a voice change or `recording_busy` on a talking actor | That operation's `503` text in the OpenAPI document says it. Wait, then send it again. |

### The 500 rule

The generation endpoints charge credits, and a failure can land **after** the debit committed. A blind retry can pay twice. Video calls (API 2.52.0) and picture calls take an `idempotencyKey`, and a retry with the same key returns the first job instead of a second charge, so a key is only for a retry of the identical call.

On a 500, a call that carried a key is sent again identical, with that key: the first job comes back if one was made, `409` while it is still being made (on a picture call, also for the key's 24 hours when a failure left its charge standing, while the API fails that job and refunds it, usually within about 30 minutes of the charge and at the latest about 2 hours after it), and a failure that gave the key back runs once more. A call without one: call `GET /v1/generations` first. If the job is there, poll it. Only resubmit if it is genuinely absent.

---

## Known discrepancies

Dated. Struck through when fixed, never deleted, because a retraction is more useful than a gap.

- ~~**2026-08-01, the published 422 description is wrong.**~~ **Fixed in the spec; re-read 2026-08-02.** The 422 description was corrected once to name 400 as the prompt-rule status, and corrected again when the rules stopped blocking. It now reads: moderation is the ONLY way a prompt is refused for what it says, and a 400 means malformed, "never that we disliked the writing". The underlying behavior never changed: 422 is moderation only.
- ~~**2026-08-01, the per-operation `429` description names only one of its three causes.**~~ **Fixed in the spec, verified 2026-08-02.** Every operation's `429` now names all four ceilings — `key_limit`, `organization_limit`, `concurrency_limit`, `client_limit` — and says how each is paced, including that waiting is the only fix for concurrency. Live probe: a per-key 429 returns `details: {reason: "key_limit", limit: 60, retryAfterSeconds: 51}`.
- ~~**2026-08-01, `styleFamily` on an image estimate has no counterpart on the paid image call.**~~ **Resolved 2026-08-02 by deleting the field.** `styleFamily` is gone from both estimate arms and from every video variant, so the quote and the invoice now accept exactly the same prompt fields. Both arms are strict: sending it is `400 (root): Unrecognized key: "styleFamily"` (verified live on `kind: "video"` and `kind: "image"`). The rules it used to scope no longer refuse anything, so the divergence it caused — price clean, then 400 — is structurally impossible now.

## Prompt rules

**They exist, on `POST /estimates` only, and they are advisory.** The previous text here said there were none and that the `warnings` field had been deleted in spec `3.0.0` (2026-08-03). **That was wrong on both counts: the deployed spec is `2.6.0`, there is no `3.0.0`, and `/estimates` returns `warnings` today** (verified live 2026-08-04).

| | |
|---|---|
| Where | `POST /estimates` **only**. `POST /videos` and `POST /images` do not run them and return no `warnings` field. |
| Shape | `warnings: [{ "rule": string, "message": string }]`. Omitted entirely when nothing fires. |
| Force | **None.** Advisory. They never refuse a call, never change `credits`, and never reach the provider. |
| Scope | Video **and image** craft. Video rules seen live: `no_spoken_line`, `missing_actor_descriptor`, `label_without_hold`, `chained_motion`, `no_aspect_ratio`. Image rules seen live: `banned_polish`, `blank_label` (deployed spec 2.19.0, verified live 2026-08-12 — an earlier probe on 2026-08-04 returned no `warnings` key for images at all, which described that deployment). A caption estimate has no prompt and returns none. |

**They match substrings, so they false-positive.** Two reproduced live on 2026-08-04:

- `label_without_hold` fired on the word **"screen"** in a prompt for a SaaS dashboard demo. The rule protects *printed* text on physical packaging; there was no label in the shot, and applying the suggested labelHold clause would have asked the model to preserve a package that does not exist.
- `chained_motion` fired on the word **"Then"** — inside a **quoted spoken line**. The rule looks for a second staged action; this was dialogue. Splitting the shot would have split the actor's sentence.

Neither rule can distinguish a physical package from a UI, or narration from stage direction.

**How to use them:** read every one, judge it against what your prompt actually says and where the matched substring sits, and state your reasoning if you override it. Never paste a suggested fix into a prompt it does not fit, and never drop a warning silently — an unexplained override is indistinguishable from not having read it.

**The skill layer is still the real quality gate.** The prompt libraries carry a practitioner's craft notes and cover everything these rules do not — which is nearly all of it. Read the formula file for the route before composing; a clean estimate is not a reviewed prompt. Moderation remains the only thing that can *refuse* a prompt for what it says, and it refuses content, not craft — see the `422` row in the error table.

What that leaves the estimate doing is the one thing it was always for: **the price.** It is still mandatory before every render, and it is still the only legitimate source of a number.
