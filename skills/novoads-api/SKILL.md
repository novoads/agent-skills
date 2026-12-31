---
name: novoads-api
metadata: {packVersion: 1.14.0}
description: >-
  Generate AI video ads and image ads through the Novoads REST API (api.novoads.ai). Use
  when the user wants a UGC video, a product video, a talking-head ad, an AI actor holding
  a product, a TikTok or Reels or Shorts ad, a static image ad, or asks to "make me an ad",
  "generate a video", or names a model (Muse Video 2, Kling 4.5, Seedance, Seedance Mini,
  Omni Flash, Veo 3.1, GPT Image 2.6, Nano Banana Pro). Handles upload, dialogue approval,
  cost confirmation, generation, QA, and download. A product photo lands here when it SEEDS
  a new scene; when the picture itself should move, unchanged, that is image-to-motion. An ad
  like one of our example ads is make-ugc-ads. Not for editing an existing video file, except on
  HappyWan: making it longer at one end, or changing it with words. Not for publishing to an ad platform.
---

# Novoads REST API

Spend your effort on the prompt and on confirming the spoken line. The HTTP is mechanical and is written out below; the prompt is where the render is won or lost.

## Configuration

- **Base URL:** `https://api.novoads.ai/v1` (host overridable with `NOVOADS_BASE_URL` — host only, you append `/v1`).
- **Auth:** `Authorization: Bearer $NOVOADS_API_KEY`, read from `.env` at the repo root. The key is `novo_` plus 64 hex.
- **Check:** `./scripts/check-novoads-env.sh`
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

### If the key is missing or the API returns 401 or 403

Run `./scripts/setup.sh`, or tell the user to create a key at <https://novoads.ai/dashboard/settings?tab=api>. Prefer the editor: ask them to paste the key **inside `.env`** rather than into chat. If they do paste it in chat, write `.env` for them, confirm "saved to `.env`" **without repeating the key**, and tell them chat history may retain secrets, so the key is worth rotating if that transcript could be shared. Until they have a key, offer what needs none: `make-ugc-ads` writes ideas, a script and its film request.

A 401 means the key is wrong, revoked, or from another account. A 403 with `error.details.reason` of `plan_required` or `subscription_inactive` means the key is fine but the account has no live subscription. Those are different problems and you should say which one it is.

### Signup link

If the user does not have a Novoads account, give them this link at any point in a session, in any context where it is useful:

**<https://novoads.ai/?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack>**

Every plan is paid. What a new account starts with, and what each plan costs today, is at novoads.ai/pricing: read it there, never from memory. Never call it free.

### After the connectivity check passes

When `./scripts/check-novoads-env.sh` returns 200 and the user has not yet said what they want, offer starting points in chat and stop. Nothing is printed by a script for you: a banner cannot see their product, their `references/` folder, or their language, so it suggests nothing.

1. **A UGC video built from their own product photo.** Ask them to drop it into `references/`. Route: when someone talks, `muse-video-2` or `omni-flash`, by the first row of the decision tree below, the photo first in `referenceAssetIds`.
2. **A product clip where nobody talks, drafted on `seedance-2.0-mini` first**, to get the prompt right before the final render. Price both at `POST /v1/estimates` and show the difference rather than quoting one from memory.
3. **A static image ad**, when what they need is a still and not a clip. Route: the "Meta image-ad creatives" row below.

Offer, do not choose. A first render fired on a guess is a charge the user did not ask for.

## Read order

1. Repo root **`MASTER_CONTEXT.md`** when present: brand voice, default product, accumulated decisions. It carries **no prices** — that is deliberate, see gate 2.
2. This file. It is the router and it covers the full call sequence.
3. **List `references/` at the repo root before you ask the user for a photo.** It is where they keep product shots, actor stills, and style boards, and it is gitignored, so the files are theirs and are not in this skill's folder. A product photo found there becomes `startImageAssetId` (video) or an entry in `referenceAssetIds` (images). **An empty `references/` is the normal state of a fresh clone, not a blocker** — see below before you ask for anything.
4. **MANDATORY before composing any prompt:** the `prompting/prompt-library/` file for the route you picked in the decision tree. The libraries carry the craft; every HTTP detail comes from this file and `reference.md`, which win whenever the two disagree.
5. `reference.md` when you need a field you do not see here, or when you hit a status code you want to branch on.

## Decision tree

| The user wants | Route |
|---|---|
| A UGC video: a person talking to camera about a product | Three cases; the first that fits decides. **1. `seedance-2.0`** when the scene needs `productSwap` or has an animated character; and whatever model the user names, that one. For Seedance: [seedance-2-ugc-v2.md](prompting/prompt-library/seedance-2-ugc-v2.md) for the **shape** (how many beats, how many API calls, which reference mode), then [seedance-2-ugc.md](prompting/prompt-library/seedance-2-ugc.md) for the **craft** of writing each layer. **2. `muse-video-2`** when the ad is in English, `date -u +%F` prints 2027-01-13 or later, and `date -u +%H` prints 04 to 20: the whole ad in ONE call, camera changes and all ("Hard cut.", four at most), so one voice from start to end and no join, in any of its six shapes, square too, up to 25 seconds and 64 words (*Script length → duration*). Read the [Muse guide](../../shared/skills/muse-video-2/prompting/guide.md) before the prompt. **3. `omni-flash`** when the ad is in another language, or it is before 2027-01-13, or the hour is 21, 22, 23, 00, 01, 02 or 03 UTC, or the person wants it quicker, or a Muse job of this ad failed or was refused. One call per talking part, at `9:16` or `16:9`, in the lengths `GET /v1/models` lists (today 4, 6, 8, 10, 12 and 15; 12 and 15 only from text, 1 to 3 pictures or a first frame alone), split where the line splits and stitched (*Splitting a long script*). Read *A scene where someone talks* in the [Omni guide](../../shared/skills/gemini-omni-flash/prompting/guide.md). Fewer words come out wrong on it than on Seedance (2026-11-08, videos with a word wrong: in Spanish 12% against about half, in English 12% against about 20%). Where Omni cannot make the shape or the length, `seedance-2.0` (to 15 seconds) or `seedance-2.5` (to 30). On Muse and Omni take the person, setting and flaw layers from [seedance-2-ugc.md](prompting/prompt-library/seedance-2-ugc.md). **Tell the person in one line which model it is and its honest wait (§5), and never offer a model as better or cheaper unasked**: in our own blind test of December 2026, 13 of 14 pairs of scenes looked the same on Muse and on Omni. The API document still names `omni-flash` for every talking scene; this row is the newer rule and wins. When the person asks for an idea, or for an ad like one of our examples ("like the croissant one"), use the [make-ugc-ads](../make-ugc-ads/SKILL.md) skill, which films on Muse in every language and on every date |
| The user says "a start frame for each scene", or asks for several scenes | On a scene that stays on Seedance, that phrasing commits you to one call per scene (`startImageAssetId`), which forecloses multi-beat cuts inside a single render — the two modes are mutually exclusive. Say so, and offer the one-shot alternative from [seedance-2-ugc-v2.md](prompting/prompt-library/seedance-2-ugc-v2.md) before generating anything. A talking ad on `muse-video-2` already holds its scenes in one call, and on `omni-flash` it is one call a clip, so there is nothing to offer |
| B-roll cutaways, burned captions, background music, or variations of a finished ad | Not part of making the ad. Deliver the base video first, then **offer** these as a separate pass, each owned by its own skill: `broll-overlay` (needs the base **and** its transcript from `POST /v1/transcripts` — no local install; it **overlays** — the base audio keeps running and the final duration is unchanged — it does not extend), `POST /v1/captions`, then `music-mix` last |
| A Seedance scene, but cheap, to test a prompt before committing | `seedance-2.0-mini`, same grid, same formulas, about a fifth of the price and back in 2–3 minutes. The draft-then-finalize loop is *Mini-draft tier* in [seedance-2.md](prompting/prompt-library/seedance-2.md). A talking scene on `muse-video-2` or `omni-flash` has no such draft: mini would show neither its look nor its voice |
| A clip **longer than 15 seconds** where nobody talks or that stays on Seedance, or `seedance-2.5` by name | Where someone talks, the first row decides. `seedance-2.5`, one of seven models here that render past 15s (any integer **4 to 30**); `kling-v4` is one other (3 to 30, sound always on, no `referenceAssetIds`), `magi-2` a third (4 to 30, `1080p` only, sound on unless `audioEnabled: false`, no `referenceAssetIds`), `happywan` the fourth (2 to 30 at `720p`, 2 to 45 at `480p`, up to 9 reference pictures; past 30 seconds, the HappyWan row below), `muse-video-2` the fifth (4 to 30, `720p` only, sound always on, up to 9 reference pictures), `seedance-2.6` the sixth (the next row) and `kling-v4.5` the seventh and the longest at `1080p` (3 to 45 at `480p` or `1080p`, no `720p`, sound always on, no `referenceAssetIds`). When the clip needs no references, price all seven with `POST /v1/estimates`; with reference pictures, `seedance-2.5`, `seedance-2.6`, `happywan` and `muse-video-2`. `seedance-2.5` has the six aspect ratios, 9 `referenceAssetIds`, `audioEnabled` and 4,000-character ceiling of `seedance-2.0`, so the Seedance formulas apply unchanged; write for the longer runtime rather than padding a 15s script. **Two things differ:** it never renders `4k` (`1080p` arrived in API 2.28.0, where `GET /v1/models` lists it), and nobody has timed one, so quote its wait as unknown. Price it explicitly: at the same length it is dearer than `seedance-2.0` from `720p` up (the same at `480p`), and thirty seconds of it at `1080p` is among the dearest cells the video schedules publish |
| **Seedance 2.6** by name, or a Seedance clip past 15 seconds that needs `4k` or has to end on a set picture | `seedance-2.6`, the newest Seedance: 4 to 30 seconds (default 5), `720p` (its default), `1080p` or `4k`, never `480p`. A first picture with an optional last one, or up to 9 reference pictures with up to 3 clips and 3 sounds beside them, never both. Same six shapes, same `audioEnabled`, same 4,000 characters, no `productSwap`. **The clips sent in count in its price**, so leave `referenceVideoAssetIds` in the estimate; when the estimate warns `clip_seconds_not_priced`, the price left them out, and that warning is not advice: fix it before you quote. No wait is published: say unknown |
| A premium product reveal: dark void, no person, text narrative | `seedance-2.0` + [seedance-2-premium-reveal.md](prompting/prompt-library/seedance-2-premium-reveal.md) |
| A product hero: elemental effects, splash or mist, no person | `seedance-2.0` + [seedance-2-product-hero.md](prompting/prompt-library/seedance-2-product-hero.md) |
| A studio lookbook: polished, voiceover, multi-look | `seedance-2.0` + [seedance-2-studio-lookbook.md](prompting/prompt-library/seedance-2-studio-lookbook.md) |
| A fast-paced feature walkthrough | `seedance-2.0` + [seedance-2-feature-walkthrough.md](prompting/prompt-library/seedance-2-feature-walkthrough.md); where the person talks, the model of the first row with that file's beats |
| A fast vertical clip with no dialogue requirement | `omni-flash`, and read `shared/skills/gemini-omni-flash/prompting/guide.md` first — its 20,000-character prompt ceiling is the roomiest here, shared only with `wan-3.0` and `happywan` (the Seedance variants, `veo-3.1`, `kling-v4`, `kling-v4.5` and `muse-video-2` take 4,000, `magi-2` 15,000, `kling-v3-pro` 2,500), and its grids are narrower than Seedance's (`durationSeconds` read from `GET /v1/models`, today 4, 6, 8, 10, 12 or 15, `aspectRatio` `9:16` or `16:9` only, `resolution` read from `GET /v1/models`). Since API 2.30.0 it also takes reference images, one reference video and, where the server publishes them, a first frame, a last frame and a seed: see *Start frame or references* below |
| A talking clip whose first word must land immediately | The model of the first row, like any talking clip, with its opening checked in §7 and trimmed if it opens quiet. On 32 of our own `omni-flash` clips the first speech came at a median of 0.15s, 25 of them under half a second and 4 past a second (2026-11-09); nobody has timed the first word on `muse-video-2`. Where it stays on `seedance-2.0`: a reference or a start frame (measured at about 0.5s of leading silence), the eye-contact-break beat dropped from the prompt, and the same check |
| Veo 3.1 by name, or a shot that has to evolve over its own runtime | `veo-3.1`, and read [veo-3-1.md](prompting/prompt-library/veo-3-1.md) first. Grid is `durationSeconds` 4/6/8 only, `aspectRatio` `9:16` (the default with no start picture) or `16:9`, `startImageAssetId` yes, **`referenceAssetIds` no**. Nothing in this repo has measured a Veo render — quote its wait as unknown rather than borrowing Seedance's |
| A video that starts from a specific photo | any video model but `omni-flash` plus `startImageAssetId`, which animates that image as the first frame. On `omni-flash` that field is a reference image the model may place anywhere in the clip; for a true first frame use `firstFrameAssetId` where the server publishes it. The shape: send `aspectRatio` and it holds; leave it out and the photo's shape decides (`kling-v3-pro` and `kling-v4` keep the photo's own proportions, 2:5 to 5:2; the other models take the nearest of their shapes). When the photo is not the video's shape, AI adds background around the whole photo to fit, the photo itself kept whole |
| The picture the user handed over is itself the shot: a UI screenshot, a hero layout, a flat-lay, key art, and they want it to MOVE ("animate this", "make the cards pop in") | **[image-to-motion](../image-to-motion/SKILL.md)**, which is `seedance-2.5` plus `startImageAssetId` and carries the motion vocabulary, the beat template and the text-fidelity clauses. The split is whether the image is preserved and set in motion (there) or seeds a scene that did not exist (here) |
| A video built from several photos: the actor **and** the product, a wardrobe, a setting | The model of the first row where someone talks, otherwise `seedance-2.0` or mini, plus `referenceAssetIds` — up to **9** images, composited rather than animated, addressed in the prompt text as `@Image1`…`@ImageN` in the order you send them. **Seedance, or `omni-flash` since API 2.30.0** (its limit is the field's `maxItems` in the OpenAPI document; `wan-3.0` also takes up to 9 since API 2.53.0, and `happywan` and `muse-video-2` up to 9, while `veo-3.1`, `magi-2` and the three Kling models have no such field), and **never alongside `startImageAssetId`**: they are separate modes and a body carrying both is a `400` |
| The same person to hold across several clips of a series | pass that person's photo in every clip's `referenceAssetIds` and repeat the actor tag verbatim. Seedance re-casts on every cut, so a repeated description alone does not hold a face. On `omni-flash` the same, and between two films on `muse-video-2`; see [seedance-2-feature-walkthrough.md](prompting/prompt-library/seedance-2-feature-walkthrough.md) |
| A reference video turned into a reusable template: "make videos like this", "deconstruct this" | read [prompting/analyze-video/SKILL.md](../analyze-video/SKILL.md). Frames and transcript are extracted locally with ffmpeg and Whisper, and the output is a new formula file in `prompting/prompt-library/`. Nothing is charged until the optional test render at the end |
| One specific ad cloned for their own product: "make this ad but for my product" | read [prompting/clone-video-ad/SKILL.md](../clone-video-ad/SKILL.md). The same local analysis, but the output is a rendered clip and both gates apply. A source longer than the chosen model's ceiling becomes a series, held together by passing the same `referenceAssetIds` to every clip — there is no in-place restyle of footage on this API (a reference video only guides a new render), though `happywan`'s `sourceTask: "edit"` changes a video of 2 to 45 seconds with words (the "Kling, Wan, Magi, HappyWan, or Muse" row); no paid check of ours has shown a whole new look (hand drawn, anime) come out of it, so promise none. Where nobody talks, `seedance-2.5` reaches 30s in one call, so a source that used to need two clips may now need one; price both shapes before you pick. A talking source takes the model of the first row: one film on `muse-video-2` holds up to 25 seconds and 64 words, and on `omni-flash` it splits |
| A still with heavy text or a mimicked UI (an ad for what they sell: the "Meta image-ad creatives" row below) | `gpt-image-2.6-sunburst` (`gpt-image-2`, which this row named before, is switched off by OpenAI on February 10, 2027) |
| A photoreal still: a person, a product in a scene (an ad for what they sell: the "Meta image-ad creatives" row below) | `nano-banana-pro`; `nano-banana-3` (Google's Nano Banana 3, the same request) when the user names it |
| A different look on a still, or a second opinion on one | the other family: a Nano Banana (`nano-banana-pro`, or `nano-banana-3` by name) for a GPT still, a GPT model for a Nano Banana one (`reve-2.1` was retired in API 2.48.0 and is refused before any charge) |
| An ad picture from a product photo (the retired Image to Product Ad or Image Product to Ad Pro tool by name included), or a still upscaled to 4K | **The ad picture is a model body, not a `preset`:** `POST /v1/images` with a `prompt` you write and the photo in `referenceAssetIds`, on the model the rows above pick, quoted like any image. For an ad creative, start from the image-ad skills of the "Meta image-ad creatives" row below (`shared/skills/image-ad-prompting/OVERVIEW.md`, then `chatgpt-image-ad` or `nano-banana-image-ad`): they write the prompt, and their scripts send the photo with `--image-ref`, poll and resend safely. **The upscale is `preset: "upscale"`** on one photo in `imageAssetId`, with no `model` or `prompt`: the server writes the prompt. Quote it with the same `preset` on `POST /v1/estimates`; it can answer `running` like any image. `upscale` is the only `preset` since API 3.0.0: `image-to-ad` and `product-to-ad` were retired and answer `400` `invalid_input` before any charge. Fields: [reference.md](reference.md#preset-upscale-only-api-300) |
| A Pixar-style 3D animated ad, at ANY length | read `skills/pixar-ad/SKILL.md`: storyboard on `gpt-image-2.6-sunburst`, animate each beat on `seedance-2.0` + `startImageAssetId`, narration into the gaps from `POST /v1/voiceovers`, stitch with ffmpeg. Every animated ask routes there, including "a quick 15 second one" — there is no single-call tier. Nothing on the API rejects a stylized prompt, and the estimate's `warnings` read it as UGC, so that skill is the only thing that will tell you whether the beat works |
| A claymation / stop-motion clay ad | read `skills/claymation-ad/SKILL.md`, same shape over 8 beats |
| Captions burned onto a finished MP4 | **Two real paths — offer both.** `POST /v1/captions`: one call, a list of preset styles, no local dependencies, **costs credits** and returns only a new MP4 (never an SRT or the caption text). Or the `caption-video` skill (`shared/skills/caption-video/SKILL.md`): **free**, any style you can write, and it gives you a Whisper transcript you can hand-correct — but needs Whisper, HyperFrames and an ffmpeg alpha composite locally. See *Burned-in captions* below. A clip rendered with `audioEnabled: false` can only go the local route |
| Meta image-ad creatives: any still ad for what they sell, one or several, from a photo, a brief or a template | read `shared/skills/image-ad-prompting/OVERVIEW.md` first, then `chatgpt-image-ad` or `nano-banana-image-ad` |
| One thing changed in a finished picture (a word, the background, something taken out): the `chatgpt-image-ad` skill, its *Phase 5b* (not installed: `sourceAssetId` on `POST /v1/images`, [reference.md](reference.md#sourceassetid--editing-an-image-spec-2100-the-gpt-models-only)). An image ad turned into a reusable template: the `clone-image-ad` skill. A YouTube thumbnail: the `generate-youtube-thumbnail` skill | the skill named on the left |
| B-roll, an ambient product clip, a scene | There is no b-roll endpoint. Generate a silent clip: `omni-flash`, or `seedance-2.0` with the word `silent` or `b-roll` in the prompt |
| Kling, Wan, Magi, HappyWan, or Muse by name, a clip **longer than 30 seconds** in one take, a video **made longer** at one end or **changed with words**, or a clip built from **reference clips** | Kling by name: `kling-v4.5` (Kling 4.5: 3 to 45 seconds, 5 when you send none, sound always on, `resolution` `480p` or `1080p`, its default, and no `720p`; the longest video this API makes at `1080p`), `kling-v4` (Kling 4.0: 3 to 30 seconds, sound always on, `720p` or `1080p`) or `kling-v3-pro` (Kling 3.0: 3 to 15 seconds, sound on or off, one resolution). When they name no version, offer the three and price them with `POST /v1/estimates`. None takes `referenceAssetIds`, a clip or a sound; `audioEnabled: false` on `kling-v4.5` and `kling-v4`, and `resolution` on `kling-v3-pro`, are a `400`. All three where `GET /v1/models` lists them: `16:9`, `9:16` or `1:1` (`kling-v4.5` also `4:3`, `3:4` and `21:9`), a text prompt or `startImageAssetId` as the first frame, and `lastFrameAssetId` as the last frame beside it, never alone. On `kling-v4.5` a picture under 300 px on a side is a `400` (`start_picture_too_small`), and in our own eight test films every word was said, with one or two that sounded a little off in a talk of 30 to 45 seconds ([reference.md](reference.md#kling-v45)). Read the grid from `GET /v1/models`. [kling-3.md](prompting/prompt-library/kling-3.md) is vendor prompt craft whose field names belong to another API, so take the body from [reference.md](reference.md#kling-v3-pro-api-2380). The waits of `kling-v4.5` are in §5; nothing here has measured the other two, so quote theirs as unknown. `wan-3.0` where `GET /v1/models` lists it (API 2.53.0): any integer 4 to 15 seconds, `9:16` (the default with no start picture) `16:9` `1:1` `4:3` `3:4`, `480p` `720p` `1080p`, a 20,000-character prompt, text alone, a start frame with an optional end frame, or up to 9 `referenceAssetIds` (never with a start frame); nothing measured, so quote its wait as unknown. Magi by name: `magi-2` (Magi-2) where `GET /v1/models` lists it: any integer 4 to 30 seconds, `1080p` only (the body has no `resolution` field), `16:9` (the default) `9:16` `1:1` `4:3` `3:4` `21:9` (no `21:9` with a start picture), a 15,000-character prompt, text alone or `startImageAssetId` as the first frame, no end frame and no `referenceAssetIds`, sound on unless `audioEnabled: false` (the same price either way); nothing measured, so quote its wait as unknown. HappyWan by name, or a clip longer than 30 seconds in one take: `happywan` (Alibaba's HappyWan) where `GET /v1/models` lists it, which makes 31 to 45 seconds only at `480p` (`kling-v4.5` makes them at `480p` and `1080p`, so price both): any integer 2 to 45 at `480p`, 2 to 30 at `720p` (its default size) and 2 to 15 at `1080p`, a longer length at a bigger size a `400` (`details.code` `invalid_duration`) before any charge, so send `resolution: "480p"` for 31 to 45 and price it at that size; `9:16` (the default with no start picture) `16:9` `1:1` `4:3` `3:4` `21:9`, a 20,000-character prompt, text alone, `startImageAssetId` with an optional `lastFrameAssetId`, or 1 to 9 `referenceAssetIds` addressed `@Image1` onward (pictures only in that field, never beside a start or end frame; clips and a video to work on are at the end of this row), sound on unless `audioEnabled: false` (the same price either way). Where someone talks past 30 seconds, one take on `happywan` or `kling-v4.5` is one way and the first row's split is the other, each priced: in our paid checks of `happywan` each person said the lines given, and a script shorter than the clip was padded with made-up words, so fit the script to the length. Before a long one, say that our paid checks took about 3 to 5 minutes for 2 to 8 seconds and 10 to 21 for the long clips. A video sent in, where the OpenAPI document (`GET /v1/openapi.json`) lists its fields: `happywan` makes a finished video longer at one end or changes it with words, from `sourceJobId` (a finished video job of the same workspace, made through this API or in the Novoads app; its own file is sent, never a captioned copy) or `sourceVideoAssetId` (an uploaded video), 2 to 45 seconds, with `sourceTask` `"extend"` (`durationSeconds` is then the NEW seconds, the whole video at most 45, and `extendDirection` `"after"`, the default, or `"before"`: one end a job) or `"edit"` (it changes the video with the words in `prompt` and keeps the source's length, so send no `durationSeconds`; no check of ours has shown a change of style come out as asked, so never promise one). The new video follows the source's shape, so send no `aspectRatio`, start or end picture or reference clip beside a source; reference pictures may go beside it, and the source is `@Video1` in the prompt. Or it builds a clip from up to 3 reference clips in `referenceVideoAssetIds` (MP4 or MOV from `POST /v1/uploads`, each 2 to 45 seconds and at most 45 in all, `@Video1` onward in the order sent), beside up to 9 pictures and never beside a start or end picture. A sound sent in (`referenceAudioAssetIds`) is refused. The seconds it renders stop at the size's longest, so a change to a 20-second video is made at `480p` or `720p`. **Its price counts every second of video sent in** as well as every second made, so quote it on `POST /v1/estimates` with the same video fields, which measures the files as the render does. After an extend the job's video is the whole, the source and the new seconds joined, and the job read's `durationSeconds` is that whole file's measured length (the seconds made, which the price counts, are the new seconds). The fields and every refusal: [reference.md](reference.md#happywan-a-video-in). Muse or Muse Video 2 by name: `muse-video-2` (Meta's Muse Video 2) where `GET /v1/models` lists it: any integer 4 to 30 seconds, `720p` only (the body has no `resolution` field), `9:16` (the default with no start picture) `16:9` `1:1` `4:3` `3:4` `21:9`, a 4,000-character prompt, text alone, `startImageAssetId` as the first frame, or 1 to 9 `referenceAssetIds` addressed `@Image1` onward (pictures only, never beside a start picture), sound always on (`audioEnabled: false` is a `400`). Every picture sent together must stay under 11 MB; more is a `400` `invalid_input` (`details.code` `picture_too_large`) before any charge, as are an end frame (`end_frame_not_sold`), a reference clip or sound, and a video to make longer or change. How it is asked for an ad that talks: the first row and the [Muse guide](../../shared/skills/muse-video-2/prompting/guide.md). Its waits are in §5 |
| A library actor holding their product, or moving like a clip they have (a dance, a gesture) | Both cast an actor from `GET /v1/actors`, never an uploaded face. **Holding the product:** `productSwap: { actorId, productAssetId }` on a Seedance-family `POST /v1/videos` (API 2.42.0), the product photo from `POST /v1/uploads`, not combinable with `startImageAssetId`, priced with `productSwap: true` on the estimate ([reference.md](reference.md#productswap-an-actor-holds-your-product-api-2420)); a talking scene then stays on Seedance, with more words wrong and more credits. **Moving like a clip:** `POST /v1/videos/animate-actor` (API 2.43.0) with the driving clip from `POST /v1/uploads`, whose measured length is the output's length and the price ([reference.md](reference.md#post-videosanimate-actor)) |
| An ad for an app or a site, from the user's own screen recording: a face says one line, then the recording plays | **[hook-app-ad](../hook-app-ad/SKILL.md)**: one take from `POST /v1/videos/hooks`, joined to the recording with `POST /v1/assemblies`. Only where `GET /v1/openapi.json` lists `/hooks` and `/videos/hooks`. With no recording, or where the paths are absent, it is a UGC video, the first row of this table |
| A video's background removed, one rendered here or their own | `POST /v1/background-removals` (API 2.41.0) with a `jobId` or an uploaded `assetId`, up to 30 seconds, a longer source refused and charged nothing ([reference.md](reference.md#post-background-removals)) |
| To edit an existing MP4 they already have | Not this skill, except captions (row above), a join, and on `happywan` a video of 2 to 43 seconds made longer at one end (to at most 45 in all) or one of 2 to 45 changed with words (the "Kling, Wan, Magi, HappyWan, or Muse" row above) — `POST /v1/captions` accepts an uploaded `assetId`, so burning subtitles into *their own* file is a supported first-party call, not just a local one, and `POST /v1/assemblies` joins and trims uploaded clips and lays a voice-over and music, where the deployment offers it (a finished cut takes `cutPauses: false`, or it loses its pauses and quiet ends). Everything else (overlays, other cuts) is out of scope. Say so |
| To publish the result as an ad on Meta or TikTok | Not this skill. The output is a file. The `meta-ad-builder` skill takes it from there |

Prefer the **shortest** path. If one model answers the request, do not build a pipeline around it.

## Step 0: classify before you call anything

Refusing is a successful result. If the request is to edit a file the user already has that is not a picture (a picture has its row above), beyond captions, what `POST /v1/assemblies` does (a join, a trim, a voice-over or music under it) and what `happywan` does with a video (make one of 2 to 43 seconds longer at one end, to at most 45 in all, or change one of 2 to 45 with words), or to publish to an ad platform, say the skill does not do that and stop. Do not improvise a pipeline out of the generation endpoints.

## The two gates

Two separate approvals stand between a request and a charge, and **neither implies the other**. Approving a concept is not approving a sentence, and approving a sentence is not approving a spend.

### Gate 1 — the spoken line (MANDATORY for any video with dialogue)

The video model renders the audio and the lip-sync in the same call, so the line inside the double quotes is what the actor says, out loud, in the finished video. It cannot be changed afterward without paying for the render again.

1. **Extract the dialogue from the drafted prompt** and show it on its own, separate from the visual description.
2. **Spell any invented brand name phonetically inside the quoted line** — see the rule below. Do this before you present the line, and show the phonetic form in the block, because it is what the model will be sent.
3. **Present it as a numbered list** with beat labels (hook / show / demo / verdict, or similar). Mark silent beats `(silent beat — no dialogue)`.
4. **Count the spoken words**, state the target duration, and say whether it fits at a natural pace. On `muse-video-2`, the whole script against its one film; on `omni-flash`, clip by clip, with the split shown.
5. **State the `language`** you are going to send. The field only records it; the spoken language comes from the quoted line, so the two must match.
6. **Ask for approval explicitly.** Never infer it from an earlier yes about tone, template, or cost.

Use this structure:

```
📝 Dialogue script (please confirm before I generate)

  1. [HOOK]    "Bro. BRO. Look what just showed up."
  2. [SHOW]    "That colorway? Insane. Like, who greenlit this?"
  3. [DEMO]    (silent beat — thumb brushing the suede, small nod)
  4. [VERDICT] "I'm wearing these to the gym tomorrow. You have to see them in person."

Total spoken words: ~28  |  Target duration: 15s (one 15s film)  |  language: en  |  Fits at natural pace: ✅

Approve this dialogue? (yes / edit / rewrite)
```

If they say edit, revise and re-present the block until they approve. The gate applies to every flow where the model speaks. Skip it for silent flows: product hero, premium reveal without voiceover, and images.

**Re-run the gate whenever the words change**, including when you change them yourself for the rule below. An approval covers the sentence that was approved, not its successor.

#### Invented brand names get a phonetic spelling in the quoted line

**The gate approves *text*; the model renders *speech*.** A brand name that is a real word survives the trip. A coined or portmanteau name may not: on 2026-08-02 `seedance-2.0` rendered `Novoads` as **"Nuvenov's"** — unrecognisable as the brand — while speaking the other 16 words of the line verbatim. Approving the sentence did not approve how it would be said.

**The rule: write the name as hyphenated syllables inside the double quotes.**

```text
… and says: "I kept saying AI ads look fake until I made one on NO-vo-ads and nobody could tell."
```

Use it for names that are invented, run two words together, or that a reader would have to guess at. Leave ordinary words alone — `Nike` and `CeraVe` do not need it.

**This form is validated in `en` only. See the `es` limit below before you reach for it in another language** — the same brand fails there for a different phonetic reason, and the English spelling does not fix it.

**What the A/B actually showed (job `6329f29a…` vs `ff69d118…`, single variable, every other byte identical, pass criterion fixed in writing before the render):** `NO-vo-ads` came back transcribed as **"Novo ads"** — recognisable — and the feared failure did not happen: the model did not read the hyphens aloud or spell the name out.

**Its limits, which are as much a part of the rule as the rule:**

- **n = 1.** One brand, one model, one language. The *fix* is validated on **`seedance-2.0` in `en` only** — untested on every other model, and untested in `es`/`pt`, where hyphenated English syllables may read very differently. Do not present it as a general fix.
- **`es` needs a DIFFERENT spelling, not the English one.** A Spanish render shipping the brand plain came back as **"NoBots"** — unrecognisable. Spanish has no /v/–/b/ contrast — ⟨v⟩ and ⟨b⟩ are one phoneme — so **no spelling buys back the /v/**, and what actually broke was the tail: the `o`+`a` hiatus collapsed and a syllable vanished, `vo-ads` → `bots`. Hyphenating syllable boundaries is all `NO-vo-ads` does, and it addresses none of that.
  - **The `es` form is `Novo Ads` — two words, with a space.** Validated by A/B (`6ee797e0` vs `d8aaee21`, single token changed, pass criterion fixed in writing beforehand): transcribed **"Novo Ads"**, recognisable. The orthographic word break restores the syllable the hiatus ate; it does not try to restore the /v/, because nothing can.
  - **Provisional, and the failure mode is nasty.** The *identical* payload was **1-for-2**. On the bad take Seedance stuttered — one clause spoken twice, verified as real speech and not a decoder artifact — and `Novo` collapsed into the preposition, leaving the ordinary Spanish phrase **"no ads"**. That is *worse* than "NoBots": a listener hears no brand at all rather than a mangled one. **Transcribe every `es` render.** A clean take is not evidence the next one is clean.
  - `pt` is untested in both directions.
- **It lands as two words** — "Novo ads", not "Novoads". A listener will recognise it, but it is not a perfect single-token rendering.
- **It fixes pronunciation and nothing else.** Leading silence went 3.71s → 3.16s, i.e. unchanged. The dead-air problem is a duration problem; see *Script length → duration*.
- **Seedance re-cast the actor between the two renders**, so the A/B held the prompt constant, not the performer. Some part of the delta could be voice-casting luck. Enough to act on, not enough to call proven.

**Verify it in the render.** The rule is a prompt fix with a measured result, not a guarantee — the video QA step in §7 is what tells you the name actually came out right this time.

### Gate 2 — the cost estimate (MANDATORY)

**A yes before anything that uses credits.** Price it with `POST /v1/estimates`, say in one line what it makes and what it costs beside what the account holds, then wait for a yes. One yes covers everything that line named, so name it all: every picture, clip, voice and sound, the reading of a video's words, and the second tries. Ask again only when the total would pass what you said. Second tries on a faulty picture run on their own, at most two for each picture asked for, so the line says so before the yes: "If a picture comes out wrong I make it again, twice at most, so the most this can cost is N credits." N comes from the live estimate: each picture's price three times, plus the rest. **Never state a cost from memory**: there are no rate tables in this repo, in `MASTER_CONTEXT.md`, or in the logs.

`POST /v1/estimates` spends nothing and returns:

```json
{ "credits": 123, "balance": 456, "sufficient": true }
```

**Credits short.** A short estimate also returns `shortBy` and `topUpUrl`. When an estimate says `sufficient: false`, the batch total is larger than `balance`, or a call answers `402` `insufficient_credits`: say what it costs, what the account holds and that nothing was charged for it, and give `topUpUrl` (from the short estimate or the `402`'s `details`; when none carried one, <https://novoads.ai/dashboard/billing>). Then wait for them: never retry the same call, and never offer a cheaper or shorter version on your own. If they ask for one, price it first.

### `/estimates` also returns `warnings`, and they are advice, not verdicts

**`POST /v1/estimates` runs craft rules against your prompt and returns them in a `warnings` array** (verified live 2026-08-04 against spec 2.6.0). An earlier version of this file said the field did not exist and that nothing on the API reads a prompt for quality. **Both were wrong.** Each entry is `{ "rule": "...", "message": "..." }`, and the message usually quotes the exact substring that tripped it:

```json
{ "credits": 123, "balance": 456, "sufficient": true,
  "warnings": [
    { "rule": "label_without_hold",
      "message": "Mentions a label, package or screen with no labelHold clause. … (found in your prompt: \"bottle\")" }
  ] }
```

Rules seen live: `no_spoken_line`, `missing_actor_descriptor`, `label_without_hold`, `chained_motion`, `no_aspect_ratio`, and on `omni-flash` since API 2.60.2 `omni_line_too_long`. Those are **video** craft rules. **Image prompts are read too, by rules of their own** — `banned_polish` and `blank_label` observed on a `kind: "image"` estimate against deployed spec 2.19.0 (verified live 2026-08-12); an earlier probe on 2026-08-04 returned no `warnings` key for images, which described that deployment, and the advice here to treat image prompts as unlinted is retired. A `kind: "caption"` estimate has no prompt to read and returns none either.

**They are purely advisory.** None of them refuses a generation, none changes the price, and a prompt that trips every one of them renders exactly like one that trips none. One of them is about the price itself: `clip_seconds_not_priced` on `seedance-2.6` says that the price left your clips out: send them and price it again before you quote. `/estimates` is the *only* endpoint that runs them — `POST /v1/videos` and `POST /v1/images` do not, and their responses carry no `warnings` field.

**They produce false positives, and you are the one who has to catch them.** Both of these were reproduced live on 2026-08-04:

| Prompt | Rule that fired | Why it was wrong |
|---|---|---|
| *"She turns her laptop **screen** toward the camera to show the dashboard…"* | `label_without_hold` — *(found in your prompt: "screen")* | The rule protects **printed** text on physical packaging. A software product has no label to preserve, and pasting in the labelHold clause would tell the model to hold a package that is not in the shot. |
| *"He says: 'I tried everything for the rust. **Then** a friend told me about this.'"* | `chained_motion` — *(found in your prompt: "Then")* | The match is inside a **quoted spoken line**. "Then" is dialogue, not a second motion instruction — there is exactly one action in the shot. Splitting it would split the sentence the actor says. |

Both rules are substring matches. They cannot tell a physical package from a UI, or narration from stage direction.

**So handle them like this:**

1. **Read every warning.** They catch real mistakes — a missing spoken line on a Seedance render is money thrown away, and `label_without_hold` on an actual product package is the single most expensive prompt error in this repo.
2. **Judge each one against what your prompt actually says**, including *where* the matched substring sits. Quote the rule and your reasoning when you decide.
3. **Never apply a suggested fix blindly.** The fix text is a generic clause; pasting it into a prompt it does not fit makes the render worse, not better.
4. **Never silently drop one either.** If you are overriding a warning, say so to the user in one line — "the `label_without_hold` warning matched the word 'screen', but this is a SaaS dashboard with no printed label, so I am not adding the clause" — so the call is visible and reversible.

**The prompt libraries under `prompting/` are still the real quality gate.** These warnings are a cheap second opinion collected on a call you were making anyway; they are not a substitute for composing against the formula file, and they say nothing at all about whether the *idea* works.

**Price the body you are about to send.** The estimate takes the body of the call it prices, with `kind` added. These are the fields that move the price; the call's other fields may stay in and change nothing. A name neither body has is still a 400.

| What moves the price | Video | Image |
|---|---|---|
| required | `kind: "video"` | `kind: "image"` |
| optional | `model`, `durationSeconds`, `language`, `resolution`, `productSwap` (API 2.42.0), on `seedance-2.6` the clips it is sent (`referenceVideoAssetIds`), and on `happywan` the video it is sent (`referenceVideoAssetIds`, `sourceJobId` or `sourceVideoAssetId`, `sourceTask`, `extendDirection`) where the OpenAPI document lists them, because those seconds move its price | `model`, `numImages`, `language`, `sourceAssetId` to price an edit, and from API 2.36.0 `quality`, `outputFormat`, `resolution` (as on `POST /v1/images`); or `preset: "upscale"` sent alone, with no `prompt` and no `numImages` (the only `preset` since API 3.0.0) |

**`resolution` belongs here because it moves the price** — on `seedance-2.0` it is the difference between the base and roughly five times it. Send the resolution you actually intend to render, or the quote prices a cheaper video than the one you generate. See the `resolution` section below for the ladder. (Verified live 2026-08-04.)

`aspectRatio`, `startImageAssetId`, `referenceAssetIds`, `productId` and `idempotencyKey` may stay in the body: they do not change what you pay, and a shape or a count the call refuses is refused here too, at no charge. **There is no `styleFamily` field** — not here and not on a generation call; it was removed from the API and sending it is a `400 Unrecognized key`.

```bash
curl -sS -X POST https://api.novoads.ai/v1/estimates \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"kind":"video","model":"seedance-2.0","durationSeconds":12,"language":"en","prompt":"..."}'
```

**Pass `model` explicitly.** It defaults to `seedance-2.0`. **At four seconds the video schedules already span more than 45x across the set, and more than 340x across every cell the API publishes** (API 3.54.24) (the cheapest four-second render against the longest, largest one); both figures are derived by the API and printed in the `model` field's own description, and both move with the schedules. Image schedules span more than 3x. The per-model prompt ceiling is enforced against whichever model you name. Pricing the wrong model is a quote that disagrees with the invoice.

It runs the same access checks and the same structural validation the paid call runs, which is why it is worth calling every time and not only when you are unsure:

- **It is the one endpoint with an opinion about the prompt** — the `warnings` array above. `POST /v1/videos` and `POST /v1/images` have none and return no such field. Compose against the formula file *before* you price: the warnings are a substring-matching second opinion, not a review, and a prompt that trips nothing can still be a bad prompt.
- **What it does still refuse, at no charge:** a malformed body — it is strict, and a name that neither the price nor its call has is a `400` — and a prompt longer than the *named model's* character ceiling (4,000 for the four Seedance variants, `veo-3.1`, `kling-v4`, `kling-v4.5` and `muse-video-2`, 20,000 for `omni-flash`, `wan-3.0` and `happywan`, 15,000 for `magi-2`, 2,500 for `kling-v3-pro`; name no model and it is judged as `seedance-2.0`).
- **On the image arm it applies the named model's own ceiling, as the generation does.** The estimate's schema allows 50,000 characters, but the service then applies the named image model's own ceiling, as `POST /v1/images` does (each GPT model 32,000, `seedream-5-pro` and `seedream-5.5` 5,000, `seedream-5-lite` 2,995, and `nano-banana-pro` and `nano-banana-3` 50,000), so an over-long image prompt is refused at the estimate, at no charge.
- A quote it returns cannot disagree with the invoice, with two exceptions worth knowing: it looks up no id (but for the video `happywan` is sent and the clips `seedance-2.6` is sent, which it measures as the render does), so a wrong `assetId` or `productId` shows only at the call, and it **skips moderation**, which the paid call runs. A clean estimate can still come back `422` at generation — moderation is the only thing left that refuses a prompt for what it says.

**Multiply before you show.** N variations is N charges. Show the per-call number, the count, and the total.

**Warn when the total exceeds the balance.** `balance` comes back on the same response: if the batch total is larger, say so as *Credits short* in Gate 2 says, and ask for a yes only once a new estimate shows the balance covers it. `sufficient` is a snapshot, not a reservation — another session or a renewal can move the balance between the quote and the call.

Show `credits`, the count, the total, and `balance` (a split ad's stitch is one more charge, priced once its clips exist). Get a yes. Then generate.

## Choices you make out loud, and choices you infer

**Ask, every time:**

- **Seedance tier, once per workflow.** This question belongs to Seedance only: a talking ad on `muse-video-2` or `omni-flash` asks nothing. Before the first Seedance video call: *"Use default `seedance-2.0`, `seedance-2.0-mini` (about a fifth of the price), or `seedance-2.5` (up to 30 seconds, and the dearest of the three at `720p`)?"* No preference means `seedance-2.0`. Whichever they pick goes into the estimate, so the quoted number is the one they pay. **Ask before you assume the script needs 2.5** — a 30-second ad is a format decision, not a longer version of a 15-second one.
- **How many variations**, for every prompt. Default 1. N variations means N calls, identical but for a new `idempotencyKey` on each — there is no batch parameter — and the results come back as a numbered list so they can compare and pick.

**Infer, and state what you inferred rather than asking.** Picture or video, when they said neither ("ads for my serum"): show the plan for one, and say in one short line that they can have the other. The fields:

- **`aspectRatio`: default `9:16`** for anything headed to Reels, TikTok, Stories, or a vertical feed. With no start picture, Seedance, `kling-v3-pro` and `magi-2` default to `16:9`, and a landscape ad is a wasted render; `omni-flash`, `veo-3.1`, `wan-3.0`, `kling-v4`, `kling-v4.5`, `happywan` and `muse-video-2` already default to `9:16`, and images default to `1:1`. With a start picture and no `aspectRatio`, the picture's shape decides; sent, it holds. Beside a source video on `happywan`, send none: the new video follows the source's shape, and a sent one is a `400` (`source_mode`). Either way, when the picture is not the video's shape, AI adds background around the whole picture to fit, the picture itself kept whole. Go landscape only when the user asks. Seedance, `muse-video-2`, `kling-v4.5` and `happywan` also accept `1:1`, `4:3`, `3:4`, and `21:9`; `omni-flash` and `veo-3.1` accept only the two.
- **`resolution` (only on a model whose `resolutions` in `GET /v1/models` lists more than one value: `seedance-2.0`, `seedance-2.5`, `seedance-2.6`, from API 2.34.0 `seedance-2.0-mini` and `veo-3.1`, from API 2.53.0 `wan-3.0`, `kling-v4`, `kling-v4.5`, `happywan`, and `omni-flash` where the server lists more than `720p`): leave it at the model's `defaultResolution`, and never raise it silently.** On `happywan` the size also caps the length: read each size's longest from `longestSecondsByResolution` on its `GET /v1/models` row (today 45 seconds at `480p`, 30 at `720p`, 15 at `1080p`), not from `durationsSeconds`, which lists every length some size makes, so a clip of 31 to 45 seconds goes to `480p`; say so. On the Seedance models it is the one output-shape field that multiplies the bill (not on `veo-3.1`, one flat price at every tier) — on `seedance-2.0`, `1080p` is ≈2x the base and `4k` ≈5x — so going above `720p` is a *spend* decision, not a quality preference, and it belongs in front of the user with a fresh estimate attached. **`480p` now costs less than the base rather than the same** (since the family reprice of 2026-08-07; today ≈two-thirds on `seedance-2.0`, under half on `seedance-2.5`), so it is a real draft tier and worth offering when a render is a rehearsal. `seedance-2.5` takes `480p`, `720p` and, where `GET /v1/models` lists it (API 2.28.0), `1080p`, never `4k`. `omni-flash`'s set depends on the server (it may list `360p`, `720p`, `1080p` and `4k`, those three without `4k`, or `720p` alone; offer `4k` only where `GET /v1/models` lists it); off `720p`, re-quote with `POST /v1/estimates`. Do not send the key on a model whose list has one value: that body is a `400`, even when the value is the one it renders.
- **`language`**: the language the script is written in. Set it, and show it in the dialogue gate. Write the prompt in that language too (on `omni-flash` the frame may stay in English: the [Omni guide](../../shared/skills/gemini-omni-flash/prompting/guide.md); on `muse-video-2` all but the spoken lines is in English) — nothing on the API refuses or rewrites a Spanish or Portuguese prompt, and the estimate's `warnings` read both.
- **`durationSeconds`**: from the word count, below. Only `veo-3.1` defaults to its maximum — `seedance-2.0`, `seedance-2.5` and `seedance-2.6` default to 5, mini to 10, `omni-flash` to 8, and `muse-video-2`, the three Kling models, `wan-3.0`, `magi-2` and `happywan` to 5 — so always send it. **`seedance-2.5` defaults to 5 of the 30 it can render**, which is the easiest way to pay for the long model and ship a short clip. On `happywan` with a source video it is an extend's NEW seconds (the whole video at most 45), and an edit takes none: it keeps the source's length.
- **`audioEnabled`**: leave it alone on anything with a spoken line. It exists on the four Seedance variants (`seedance-2.0`, `seedance-2.5`, `seedance-2.6`, `seedance-2.0-mini`), `kling-v3-pro` (API 2.38.0), `wan-3.0` (API 2.53.0), `magi-2` and `happywan`, defaults `true`, and the one time to send it is `false`, on a clip that is meant to be silent: see below.

## Script length → duration

Count the words in the spoken line and round **up**. On Seedance, delivery was measured at **2.0 spoken words per second** — about **13 characters per second, spaces included**, if you would rather count those — with **~0.5s of leading silence** before the first word on reference and start-frame renders (2026-08-11, n=5). Plan on 2.0 and give the line air; the older 2.5-to-3 figure was an estimate nobody had timed, and it over-filled every clip it touched.

**These tables already pay for that ~0.5s.** Whether it is the right budget depends on the render mode — read the scoping note under the first one before you trust it on another.

### `seedance-2.0` and `seedance-2.0-mini` — any integer 4 to 15

| Script length | Duration |
|---|---|
| 1–8 words | 4–5s |
| 9–15 words | 6–8s |
| 16–23 words | 9–12s |
| 24–29 words | 13–15s |
| **30+ words** | **Too long** — offer to split |

**Leading silence is mode-dependent, and the two things measured here disagree by seconds. Scope the budget to the mode you are actually rendering — do not add both.**

| What was measured | Leading silence observed | Plan on |
|---|---|---|
| **Reference or start-frame renders** — `referenceAssetIds` or `startImageAssetId` | 0.0s and 0.44s (n=2), then 0.515s, 0.529s and 0.482s (2026-08-11, n=5 total) | **~0.5s.** The tables above already pay it |
| **Six `seedance-2.0` renders whose mode nobody wrote down** (2026-08-02/03) | **3.2–3.7s in `en`**; in `es`, **5.24s, 0.97s and 4.80s on three byte-identical prompts** — same body, same duration, three answers | **+4s `en`, +5s `es`** and any unmeasured language, on top of speech |

**The working rule: budget ~0.5s when you have a reference or a start frame, and check the render.** In that mode the table and the arithmetic already agree — **`2.0 × (D − 0.5)`** is exactly the word cap on every rung from 9 words up, and the 1–8 row is deliberately one word tighter than the formula's 9 at 5s — so there is nothing to add. If the result runs past 15s on these two models, the fix is a shorter line, a split, or `seedance-2.5` — not a longer clip on a model that does not render one.

**When a render does come back with multi-second silence, trim is the remedy, not a bigger budget.** Leading silence is trimmable in post; a line clipped by an over-long draw is not. The reserve in the second row is the *planning* allowance for that mode — reach for it when you have neither a reference nor a start frame, or when you are committing to a duration you cannot re-cut. It costs words: **`words ÷ 2.0` plus the reservation, rounded into the grid, leaves 22 words at 15s in `en` and 20 in `es`, against the table's 29.** That gap is the mode, not a rounding error.

**How close the reserved case gets is not theoretical.** The first `es` render fit only because rounding up took 12.4s to 13s, and the line finished at **12.88s of 13.07s** — a fifth of a second of margin, on a budget that drew near its worst. The silence is drawn fresh every time, in either mode, so **the only thing that tells you what you got is the QA step in §7.** Check the opening (§7) on every render. If the hook has to land in the first second, drop the eye-contact-break beat from the prompt, send a reference or a start frame, and trim.

For no-dialogue styles (product hero, premium reveal), default to **15s**. The silence budget does not apply: there is no speech to delay.

### `seedance-2.5` — any integer 4 to 30

Same family, same craft, twice the room. The table above still holds for anything up to 15s; past
it, keep planning at **2.0 words per second** — the rows below are the same `2.0 × (D − 0.5)`
arithmetic. Nobody has measured 2.5's leading silence separately, so the mode scoping above is the working rule here too: budget ~0.5s with a reference or start frame, the reserve without one.

| Script length | Duration |
|---|---|
| 30–39 words | 16–20s |
| 40–49 words | 21–25s |
| 50–59 words | 26–30s |
| **60+ words** | **Too long even here** — split, or cut the script |

**A longer clip is not a longer script poured into the same ad.** Thirty seconds wants more beats, not slower delivery: a second location, a demo the actor actually performs, a reaction. If the script only fills 15s, render 15s — on `seedance-2.0`, which is cheaper at that length from `720p` up.

### `muse-video-2`: any integer 4 to 30, one film for the whole ad

| Script length | Duration |
|---|---|
| up to 22 words | 12s, or less by the count below |
| 23 to 30 words | 15s |
| 31 to 45 words | 20s |
| 46 to 60 words | 25s |
| 61 to 64 words | 25s, or 26 when the last second with no words does not fit |
| **65+ words** | **Too long for one film**: it mixes up the lines. Cut the script, or split it where the line splits |

About **3 spoken words a second in English** (2.8 in Spanish), plus every pause, plus a full second at the end with no words, because the last words often come late. Every word was right in 15 of our 15 films under 20 seconds, in 19 of 22 from 20 to 26 and in 1 of 6 from 28, so stay under 20 when the script allows it. The words low, quiet, soft, gentle, husky, whisper or secret anywhere in the prompt make it whisper, it misspells writing it draws, and it moves the lips of everybody it sees: the [Muse guide](../../shared/skills/muse-video-2/prompting/guide.md) says how to write around each.

### `omni-flash`: the lengths `GET /v1/models` lists

| Script length | Duration |
|---|---|
| 1–8 words | 4s |
| 9–14 words | 6s |
| 15–19 words | 8s |
| 20–25 words | 10s |
| 26 to 30 words | 12s (from text, 1 to 3 pictures or a first frame alone; else split at 25) |
| 31 to 39 words | 15s (the same inputs as 12s; else split at 25) |
| **40+ words** | **Too long for one clip**: split where the line splits |

A clip holds about **2.8 spoken words a second after its first second**, `2.8 × (D − 1)`, with a number counted as the words it takes to say. A line past that can be cut mid-word, which is where Omni dropped words in the 2026-11-08 count, and since API 2.60.2 the estimate's `warnings` say so as `omni_line_too_long`. A short line reads slow, so take the shortest clip that holds it. Check the opening in §7 all the same: a few clips start late.

### `veo-3.1` — enum 4, 6, 8

| Script length | Duration |
|---|---|
| 1–8 words | 4s |
| 9–12 words | 6s |
| 13–16 words | 8s |
| **17+ words** | **Too long** — 8s is this model's ceiling. Split, or move to Seedance |

Unmeasured here, so these are the 2.0-words-per-second arithmetic and nothing more — and with no leading silence to pay for, the budget is a flat `2.0 × duration` rather than the Seedance form. Budget no silence and promise no wait until someone has timed one. The three Kling models, `wan-3.0` and `magi-2` have no speech rate on record here either: size the script with the user and check the opening in §7.

### `resolution`: only where `GET /v1/models` lists more than one tier, and it moves the price

**`seedance-2.0` takes `480p`, `720p`, `1080p`, `4k`; `seedance-2.5` takes `480p`, `720p` and, where `GET /v1/models` lists it (API 2.28.0), `1080p`, never `4k`; `seedance-2.6` takes `720p`, `1080p` and `4k`, never `480p`.** All three default to `720p` (2.0 verified live 2026-08-04 against spec 2.6.0; 2.5 read off deployed spec 2.13.0 on 2026-08-07). It is the one output-shape field that is **not** free — unlike `aspectRatio`, the tiers are separate credit schedules:

| `resolution` | `seedance-2.0` | `seedance-2.5` |
|---|---|---|
| `480p` | **≈two-thirds** of the base | **under half** the base |
| `720p` (default) | base | base |
| `1080p` | **≈2x** base | **≈1.7x** base, where `GET /v1/models` lists it (API 2.28.0): quote it with `POST /v1/estimates` |
| `4k` | **≈5x** base | **`400` — does not exist on this model** |

**These are ratios, not a rate card. Never quote a credit number from this table** — it exists so you can warn a user that 4k is a five-fold decision before they ask for it. The number they approve comes from `POST /v1/estimates` on the exact cell, in this session, like every other price here (gate 2).

Ask for what will actually ship. `720p` is right for Reels, TikTok and Stories, where the platform re-encodes anyway; `1080p` and `4k` are for a client deliverable, a placement with a quality floor, or a render you intend to crop into.

**`omni-flash` depends on the server:** `GET /v1/models` lists `360p`, `720p` and `1080p` for it where the server enables them, and `4k` as well where the server publishes that tier (API 2.31.0; never assume it, read the list). Then send `resolution`, default `720p`, and re-quote with `POST /v1/estimates` off it; Omni's tiers are its own schedule, so never carry the Seedance ratios above over to it. Or it lists `720p` alone, and then a body carrying the key is a `400`, `720p` included. From API 2.34.0 `seedance-2.0-mini` and `veo-3.1` list more than one tier too (mini adds `480p`, Veo adds `720p`): send `resolution` there and quote the tier with `POST /v1/estimates`, never with the Seedance ratios. On `veo-3.1` the tier does not move the quote (one flat price), so never offer `720p` as a cheaper option; quote it all the same. `wan-3.0` (API 2.53.0) takes `480p`, `720p` (its default) and `1080p`, each tier on its own schedule, so quote the tier with `POST /v1/estimates`. `kling-v4.5` takes `480p` and `1080p` (its default) and has no `720p`, and `kling-v4` takes `720p` and `1080p` (its default), each tier its own schedule. Never carry a `resolution` across a model switch: a tier the new model does not list is a `400`. **`kling-v3-pro`, `magi-2` and `muse-video-2` have no `resolution` field**, and sending them the key is a `400`. Read the live set from **`GET /v1/models`** (`resolutions` and `defaultResolution` per model) rather than hardcoding this paragraph.

Output size, measured at `9:16`: `seedance-2.0` at its `720p` default came back **720x1280** (2026-08-02), and so did 27 of 32 `omni-flash` clips of ours, the other 5 at 1080x1920 (2026-11-09). `veo-3.1` is unmeasured — do not quote a number for it.

### Splitting a long script

1. **Tell the user** the script is too long for one clip and show the word-and-duration math.
2. **Offer two options** (a talking ad on `muse-video-2` or `omni-flash` just splits, and their counts are above): split at natural sentence boundaries into chunks that each fit, or move to the model with more room (**`seedance-2.5` tops out at 30s; the longest single clip here is 45s, on `kling-v4.5` at `480p` or `1080p` and on `happywan` at `480p` only**; `seedance-2.0` and mini stop at 15). Price both shapes — one 30s call is not automatically cheaper than two 15s ones, and it is a different ad.
3. If they split, each chunk is its own generation call — and the variation count applies to *each* chunk.
4. **Offer to stitch** through [`POST /v1/assemblies`](reference.md#post-assemblies): each clip's `jobId` in order, priced with `POST /v1/estimates` (`"kind":"assembly"`, the same `clips`) and shown for a yes. It cuts each talking clip's quiet start and end and the pauses in its speech, evens the loudness, and takes clips from different models. A product moment or a held reaction after a clip's last word goes with the quiet unless that clip states its `outSeconds` at its length. Locally, `ffmpeg -f concat -safe 0 -i list.txt -c copy output.mp4` only when every clip came from one model and has sound: it keeps the quiet at each join, and across models it exits `0` with the sound broken, because their sample rates differ while their codecs match. A local mix goes through ffmpeg's concat filter with each clip's sound resampled to one rate, and a clip with no sound gets a silent track first. Run §7 on the stitched file, hand back both it and the segments, and have them listen at each join of the stitched file. Each talking clip is its own render, so keep the same voice words in every prompt.

## The full sequence

### 0. Resolve the product (once per session)

`GET /v1/products`. **The products come back under `items`, not `products`** (verified live 2026-08-04) — it is the same paginated envelope as `GET /v1/generations`, so read `.items` and expect `total`, `limit`, `offset` and `hasMore` alongside it:

```bash
curl -sS https://api.novoads.ai/v1/products \
  -H "Authorization: Bearer $NOVOADS_API_KEY" | jq -r '.items[] | "\(.id)  \(.name)"'
```

Default to the product named in `MASTER_CONTEXT.md` under "My workspace". If no default is set: with exactly one product, auto-populate `MASTER_CONTEXT.md` with its id and name; with several, ask the user once and save the choice. With none, omit `productId` — it is optional.

Pass `productId` on every generation call. It is what makes `GET /v1/generations?productId=…` a useful history later. There is no dated-folder ritual to run here: folders are read-only on this API and there are no projects on it at all.

### 1. Upload the reference or start frame (skip if there is none)

```bash
curl -sS -X POST https://api.novoads.ai/v1/uploads \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"contentType":"image/jpeg","sizeBytes":248193}'
```

Returns `assetId`, `uploadUrl`, `method`, and `headers`.

Then PUT the raw bytes to `uploadUrl`, sending **exactly** the headers it returned:

```bash
curl -sS -w '%{http_code}\n' -X PUT "$UPLOAD_URL" \
  -H "Content-Type: image/jpeg" \
  -H "Content-Length: 248193" \
  --data-binary @product.jpg
```

Both headers are signed into the URL. `image/jpeg; charset=utf-8` is a 403, and so is a `Content-Length` that does not match the bytes you send. `sizeBytes` must be the real file size, so measure it, do not estimate it. The `-w` prints the PUT's status: `200` means the upload is done, and a `403` comes after storage's XML error.

**Upload once, reuse the id; it is ready when the PUT answers `200`.** The `assetId` has no status and nothing to poll, and it is not a job id: `GET /v1/generations/{jobId}` reads only a `jobId`, the id a call that starts a job returns (step 4's, here), and an `assetId` sent there gets an error, never a job, however long you wait. The `assetId` can be reused across calls and across models, which is what makes prototyping on `seedance-2.0-mini` and finalizing on `seedance-2.0` cheap. The 900-second expiry belongs to the presigned *upload URL*, not to the `assetId`. Keep your source file: if a call cannot find or read the file behind an old id, or a job built on one fails and its `reasonCode` names no other cause (`reference.md`, Status lifecycle), upload it again and send the new id.

**Start frame or references, not both.** `startImageAssetId` animates one image as the first frame (on `omni-flash` it is a reference instead, below). `referenceAssetIds` (up to **9** on Seedance, `wan-3.0`, `happywan` and `muse-video-2`, up to its own limit on `omni-flash`, images only; Seedance's video and audio references and `happywan`'s reference clips have their own fields, below) composites the images as visual references, addressed positionally in the prompt text as `@Image1`…`@ImageN` in the order you send them. They select different modes on the model, so a body carrying both is a `400`.

**Eight models take `referenceAssetIds`**: the four Seedance variants (`seedance-2.0`, `seedance-2.5`, `seedance-2.6`, `seedance-2.0-mini`), since API 2.30.0 `omni-flash`, since API 2.53.0 `wan-3.0` (up to 9), and `happywan` and `muse-video-2` (up to 9 each, pictures only). `veo-3.1`, `magi-2`, `kling-v3-pro`, `kling-v4` and `kling-v4.5` have no such field and their bodies are strict, so sending it is a `400`. Every video model takes `startImageAssetId`, but **on `omni-flash` it is a reference image the model may place anywhere in the clip, not a first frame**. `omni-flash` also takes one `referenceVideoAssetId` (where the server also publishes `firstFrameAssetId`, the clip's length bounds `durationSeconds`) and, only where the server publishes them, `firstFrameAssetId` (the true first frame), `lastFrameAssetId` (needs a first frame) and `seed`; `startImageAssetId` beside `firstFrameAssetId` is a `400`. Since API 2.35.0 the Seedance models also take `referenceVideoAssetIds` (mp4) and `referenceAudioAssetIds` (mp3), not combinable with `startImageAssetId`, capped per kind and in total as the OpenAPI document (`GET /v1/openapi.json`) publishes, and priced the same as without them; see *Seedance video and audio references* in the reference. `seedance-2.6` takes both too, and there the clips' seconds count in the price. `happywan` takes up to 3 clips in `referenceVideoAssetIds` (MP4 or MOV, each 2 to 45 seconds and at most 45 in all, `@Video1` onward) beside its pictures, never beside a start or end picture, and no sound yet. Its price counts every second of them; see *`happywan`: a video in* in the reference. Read which fields a deployment takes from the OpenAPI document it serves, not the version number, and the full rules under *`omni-flash` inputs* in [reference.md](reference.md).

### 2. Price it (gate 2)

`POST /v1/estimates` with `kind`, `model`, and the duration or image count, and the `prompt` once it is written: the price is the same without it, but only a prompt that is sent is checked for its length and read for `warnings`. See gate 2 above for the field list.

### 3. Confirm the spoken line (gate 1)

See gate 1 above. Both gates must be satisfied, in either order, before anything is submitted.

### 4. Generate

```bash
curl -sS -X POST https://api.novoads.ai/v1/videos \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "seedance-2.0", "idempotencyKey": "<a new one per render>",
    "prompt": "...",
    "durationSeconds": 12,
    "aspectRatio": "9:16",
    "language": "en",
    "startImageAssetId": "...",
    "productId": "..."
  }'
```

Returns `202` with `jobId`, `status`, `creditsCharged`, and `model`. **No `warnings`** — this endpoint does not run the prompt rules at all. If you want them, they came back on the estimate you already made (gate 2); there is no second chance to collect them here.

**Set `aspectRatio` explicitly.** With no start picture Seedance defaults to `16:9`, and an ad that ships landscape is a wasted render; with `startImageAssetId` and no `aspectRatio` the picture's shape decides, and sent, it holds. Either way, when the picture is not the video's shape, AI adds background around the whole picture to fit, the picture itself kept whole, which changes no price and no estimate; a picture seen for the first time can add up to about 25 seconds before the answer, and the same picture and shape again adds none. For a plain soft border instead, add `pictureFit: "border"` to this body; the border also stands in when the AI cannot run in time. **Set `durationSeconds` explicitly** too: `seedance-2.0` and `seedance-2.5` default to 5, mini to 10, `omni-flash` and `veo-3.1` to 8, and every other model to 5. On `seedance-2.5` that default is 5 of a possible 30 — the long model rendering a short clip at the long model's price. On `happywan` with a source video, send no `aspectRatio` (the new video follows the source's shape) and, on an edit, no `durationSeconds` (it keeps the source's length): either is a `400` (`source_mode`); on an extend, `durationSeconds` is the NEW seconds.

### `audioEnabled` — the one field that only belongs on a silent clip

`audioEnabled` is a boolean on `kling-v3-pro` (API 2.38.0), `wan-3.0` (API 2.53.0), `magi-2`, `happywan` and **the four Seedance variants** — `seedance-2.0`, `seedance-2.5`, `seedance-2.6`, `seedance-2.0-mini`. It defaults to `true`, so omitting it renders exactly what this endpoint rendered before the field existed. `omni-flash`, `veo-3.1`, `kling-v4`, `kling-v4.5` and `muse-video-2` always make sound: they take `true` and answer `400` to `false`, before anything is charged.

**Send `audioEnabled: false` when the clip is meant to be silent** — a pixar or claymation beat that gets its voice-over laid in post, a product cutaway built to run muted. Otherwise the model generates a voice track and sound effects that get thrown away, or worse, an invented narrator over a film that was supposed to be wordless.

**It does not change the price.** `POST /v1/estimates` takes the field and answers the same number either way.

**Keep the silence sentence in the prompt as well.** The prose clause (`a silent product film with no spoken dialogue`) and the flag are belt and suspenders and do different jobs: the flag mutes the render, the clause stops the model from *staging* a talking shot in the first place — an actor mouthing nothing, billed in full. Dropping the clause because you set the flag trades a composition fix for a mute button.

For N variations, fire the identical payload N times, a new `idempotencyKey` on each: a repeated key returns the first job instead of a new take. **Twenty video generations of an organization run at once** (API 3.54). One past that is accepted and charged like any other, answers `queued` with `queue` (its `position` in line and `estimatedStartSeconds`) and starts by itself: tell the person its place, keep polling, and never send it again. Only when 60 already wait does a call answer `429` with `error.details.reason` `concurrency_limit`, nothing charged: wait the `Retry-After`, then send the same call again. A `happywan` job that sends a video in never waits in line: past twenty it gets that `429` at once.

**Log each submission immediately**: one line appended to `logs/novoads-api.jsonl` with the timestamp, endpoint, model, `jobId`, `productId`, **`creditsCharged` from this `202`**, and the request config (duration, aspectRatio, language, reference counts, prompt **word count**). The charge goes on the line *now*, while you hold it, so a crashed session still leaves it written down. Never log the prompt text, the key, or the Authorization header. The log is observability — latency and spend after the fact. **It is never a pricing source.** Prices come from `/v1/estimates`, always. The file is gitignored: it is the user's session history, not repo content.

### 5. Poll

```bash
curl -sS https://api.novoads.ai/v1/generations/$JOB_ID \
  -H "Authorization: Bearer $NOVOADS_API_KEY"
```

`status` is one of `queued`, `running`, `finalizing`, `succeeded`, `failed`, `blocked`, `canceled`. The last four are terminal. `queued` means charged and submitted but not yet rendering, which is normal and not a stall; with `queue` on it, the job waits for a place among your own running jobs, so read it again after `queue.estimatedStartSeconds`.

**Poll until TERMINAL, not until `succeeded`.** A loop that waits only for `succeeded` never returns on a job that failed, and the user watches a spinner forever on a render that is already dead.

**Poll every 15 seconds.** Not 5: five concurrent jobs at a 5-second interval is 60 calls a minute, exactly the per-key rate limit, with no headroom left for the calls that do real work. With more than ten jobs running, read `GET /v1/generations` once a round instead of each job.

Tell the user the wait up front, per model, so they do not think it hung — and quote it as a range, never as a promise:

- `muse-video-2`, our own 16-second ads sent from 04:00 to 21:00 UTC: half are back in **3 minutes**, 85 of 100 in 5, 92 in 10, 97 in 20. From 21:00 to 04:00 UTC it is often slow or fails, and some days it is slow by day too. A failed video's credits come back by themselves.
- `omni-flash`, the same ads: half are back in about **2 minutes**, 97 of 100 in 5.
- `kling-v4.5`, our own test films, one of each length: about 2 minutes for 3 seconds, 2.5 to 3 for 5, about 4 for 13, about 7 for 45 at `480p`, about 8 for 30 at `1080p`.
- `seedance-2.0`: fleet range **3 to 8 minutes**, median around 5.
- `seedance-2.0-mini`: fleet range **2 to 3 minutes**.
- `seedance-2.5`, `seedance-2.6`, `veo-3.1`, `kling-v3-pro`, `kling-v4`, `wan-3.0` and `magi-2`: nothing published and nothing measured. Say the wait is unknown, and lend them no other model's range.

**Never promise a minute.** Name the model, give the usual wait and the slow case in the same line ("on Muse, about 3 to 5 minutes, now and then 10 or more"), and say the numbers are ranges. **A job that is `running` past ten minutes has not hung**: keep polling. On `happywan` a longer clip takes longer, and there is no fleet range: our paid checks took about 3 to 5 minutes for 2 to 8 seconds, about 10 for 15 seconds at `1080p`, 15 for 45 seconds at `480p` and 21 for 30 seconds at `720p` (one clip each), so say so before a long one.

When `status` is `succeeded`, `outputUrl` is a presigned download URL valid for `outputUrlExpiresInSeconds` (3600). After a `happywan` extend it is the whole video, the source and the new seconds joined on our side, and the job read's `durationSeconds` is that whole file's measured length. Read the job again for a fresh one rather than storing it. Update that job's log line with the terminal status and the elapsed time.

**Log `creditsCharged` from the `202`; the job read carries it too.** The poll also has `reasonCode` on a job that stopped and `images[]` on an image job rendered as one row per image, and `reference.md` has the fields. A line written without the charge is completed from `GET /v1/generations/{jobId}`. If the `202` never arrived, find the job on the list, `GET /v1/generations`, whose rows carry `jobId` and `creditsCharged`. You never reconstruct it from a rate. The figure is what the job was charged, not a net of refunds: a `failed` or `blocked` job's credits come back on their own. The keyed, portable line-update recipe is in `logs/README.md` at the repo root — update by `jobId`, not by position, because many video jobs can be in flight and the line you want is often not the last one.

### 6. Download and hand it over

```bash
OUT_DIR="outputs/seedance-ugc-cerave"      # descriptive, not the job id
mkdir -p "$OUT_DIR"                        # outputs/ is gitignored and absent on a fresh clone
curl -sSL -o "$OUT_DIR/ad.mp4" https://api.novoads.ai/v1/generations/$JOB_ID/watch \
  -H "Authorization: Bearer $NOVOADS_API_KEY"
```

**The `mkdir -p` is not boilerplate.** `outputs/` is gitignored, so it does not exist in a fresh clone, and curl's failure when the directory is missing is `curl: (56) Failure writing output to destination, passed 559 returned 4294967295` — which reads like a broken download of a render that actually succeeded and was already billed. Create the directory first and that whole detour disappears.

`/watch` 302s to a URL signed at request time, so it never hands you an expired link. While the job is unfinished it is a `409` naming the current status.

Save under **`outputs/<descriptive-subfolder>/`** — `outputs/seedance-ugc-cerave/`, not the job id — and name the file for what it is. Then **always open the folder** so the user can review immediately: `open "<dir>"` on macOS, `xdg-open` on Linux, `explorer` on Windows. Try `open` first and fall back silently.

Present multiple variations as a numbered list. If a job came back `failed` or `blocked`, say which, quote the `error` the job carries, and give its `reasonCode` where it has one. **An `omni-flash` job that ends `blocked`, or `failed` with `reasonCode` `moderation`, was stopped by Google's safety check, and its credits came back.** That scene goes to `seedance-2.5`: same prompt and pictures, same length and shape (`firstFrameAssetId` as `startImageAssetId`, no `lastFrameAssetId` or `seed`, and a prompt over its 4,000-character ceiling cut down first), a new `idempotencyKey`, priced with `POST /v1/estimates` and shown for a yes first. Say its voice can differ. Refused there too: rewrite or stop. No other failure goes there. **A `muse-video-2` job that ends `failed` or `blocked`** (a film of `make-ugc-ads` follows that skill): its credits came back, so say it and let the person pick: a second try on Muse, or the same ad on `omni-flash`, which is quicker. A job the model refused (`moderation`), a second failure, or an hour from 21 to 03 UTC goes to `omni-flash` with no second try. The move is a new job: the script split for Omni's lengths, priced with `POST /v1/estimates` and shown for a yes, and a shape or length Omni cannot make goes to Seedance (the first row of the decision tree). **`line_timeout`:** the job waited 30 minutes for a place and never started; nothing stays charged; send it again when fewer run. **`vendor_error`, `vendor_timeout` or no `reasonCode`, on any other model:** send it once more under a new `idempotencyKey`, since its credits came back and the yes it had covers it; failed again, stop and say so.

### 7. Video QA (mandatory)

**Run this on every video before you hand it over.** It costs no credits and takes seconds. A video can be technically `succeeded` and still be undeliverable in ways that no frame and no waveform will show you: the brand name spoken as a different word, a third of the clip spent in silence before the hook, captions burned in, a silent track on an ad that was supposed to talk. Watching it back is not enough either — you will hear what you expect to hear, because you wrote the line.

**The failure this catches is real and it is the expensive one.** On 2026-08-02 a `seedance-2.0` render spoke the approved 17-word line verbatim and pronounced "Novoads" as **"Nuvenov's"**. Every frame looked perfect. Only the transcript caught it.

#### 1. Container, stream and duration

```bash
ffprobe -v error -show_entries format=duration -show_entries stream=codec_type,width,height \
  -of default=noprint_wrappers=1 ad.mp4
```

Check: the duration is the one you paid for (a stitched ad runs shorter: its pauses were cut; a `happywan` extend runs the source plus the new seconds, and an edit the source's length), `width`/`height` match the `aspectRatio` you sent (`9:16` at `720p` comes back 720x1280; from a `happywan` source, the source's shape), and there is an `codec_type=audio` stream at all. **No audio stream on a clip with dialogue means the render is dead** — that is not a QA note, that is a re-render.

#### 2. Levels and silence

```bash
ffmpeg -i ad.mp4 -map 0:a -af volumedetect -f null -
ffmpeg -i ad.mp4 -map 0:a -af silencedetect=noise=-35dB:d=0.3 -f null -
```

> **Do NOT add `-v error` to these two.** Both filters print their findings at ffmpeg's `info` level, so `-v error` suppresses the entire result and the command exits `0` having told you nothing. It looks exactly like a clean pass. This is the single easiest way to run video QA and learn nothing from it — verified 2026-08-02: with `-v error` the silencedetect call printed no output at all on a clip carrying 3.7s of leading silence.
>
> `ffprobe` in step 1 is the opposite case: `-v error` there is correct, because `-show_entries` writes to stdout.

Check `mean_volume` is not near-silent (the renders measured here came back −19 to −32 dB), then read the first silence. If its `silence_start` is at 0, its **`silence_end`** is when the first word lands. If it starts later, it is a pause in the line and the clip opened on speech: there is nothing to trim (on 32 `omni-flash` clips of ours, 22 opened that way, with the first `silence_end` reading 1.7 to 7s; on the other 10 it was within 0.1s of voice detection, 2026-11-09). Compare a late first word against the silence budget in *Script length → duration*: on Seedance expect **3–4s in `en`**, and anywhere from 1s to 5s in `es`, drawn fresh each render. Much more than that on a short ad means the hook is gone.

#### 3. Transcribe — the only check that hears the brand name

> Doctrine: [shared/references/craft.md](../../shared/references/craft.md) § 1. The commands
> below are this surface's; the rule is not this skill's.

```bash
ffmpeg -y -v error -i ad.mp4 -ar 16000 -ac 1 -c:a pcm_s16le /tmp/ad-qa.wav
```

Then transcribe `/tmp/ad-qa.wav` with whichever Whisper the machine has — the same one `analyze-video` and `clone-video-ad` use:

```bash
whisper /tmp/ad-qa.wav --model base --output_format txt --output_dir /tmp   # openai-whisper
whisper-cli -m <path/to/ggml-medium.bin> -f /tmp/ad-qa.wav -l en --no-prints  # whisper-cpp
```

Read the transcript against the line the user approved at gate 1, and check three things:

- **The brand name came out as the brand name.** This is the whole reason the step exists. If it did not, the fix is the phonetic spelling in gate 1 — not a re-roll of the same prompt.
- **The words are the approved words**, the last ones too: on `muse-video-2` they often come late, and a film with no spare second cuts them. A dropped or invented clause means the render does not match what was signed off.
- **`language` matches** what was rendered.

#### What to do when QA fails

Say which check failed and show the evidence — the transcript line, the silence figure, the missing stream. Then:

- **A mispronounced invented brand name** → re-render with the phonetic spelling for that language (gate 1): `NO-vo-ads` in `en`, `Novo Ads` in `es`. A prompt fix with a validated result on `seedance-2.0`, not a gamble.
- **A stutter — a clause spoken twice.** Seen once in three `es` renders of the same payload. Re-render the **identical** body under a new `idempotencyKey`: the defect is nondeterministic delivery, not a prompt fault, so re-sampling the same cell is the right move. This is the one exception to "never resend an identical payload", which is about prompt-caused image defects. It still costs credits, so it still goes through gate 2.
- **Leading silence eating the hook** → trim it, re-render shorter, drop the eye-contact-break beat, or re-render with a reference or a start frame (measured at about 0.5s).
- **No audio stream, or a silent track on a talking ad** → re-render. Nothing in the prompt fixes a dead track.
- **Burned-in captions** → the clean-plate clause is missing from the prompt. Add it and re-render.

**Every re-render is a new charge under a new `idempotencyKey`** (the same key returns the first clip, whatever the new prompt says), and unlike image QA there is no automatic-retry allowance here: a video re-render goes back through gate 2 (a failed job's one more try is the exception: §6). Show the QA finding, show a fresh estimate, and get a yes.

## Burned-in captions: `POST /v1/captions`

**This API has a first-party captioning endpoint** (verified live 2026-08-04 against spec 2.6.0). It was undocumented in this pack, and the decision tree used to send every caption request to the local ffmpeg skill as though no endpoint existed. Both paths are real — see *Which caption path* below.

**What it does:** takes a video, transcribes its own audio, burns styled subtitles into it, and gives you back **a new MP4**. Asynchronous, exactly like `POST /v1/videos`.

**What it does not do: THIS endpoint never returns caption text, timings, or an SRT.** There is no transcript field anywhere on a caption job — `GET /v1/generations/{jobId}` carries `outputUrl` and nothing else about the words. That is still true and is not a bug to file.

**But the API as a whole does return the words now.** `POST /v1/transcripts` gives you text, word-level timings and an SRT in one synchronous call, on the base video, with no local install — see *POST /v1/transcripts* in [reference.md](reference.md). So "the user wants an SRT" is no longer a reason to leave the API, and nor is wanting to **edit the wording before rendering** (below); wanting a style outside the listed presets still is.

The words are heard from the audio unless you send your own: `lines`, a list of `{ start, end, text }` in seconds (correct a brand name from `POST /v1/transcripts` and send it back). `position` (`top`, `center`, `bottom`), `language` and `translateTo` are optional; `translateTo` moves the price. With `lines`, write them in the language to show: `translateTo` beside `lines` is a `400` `invalid_input` with nothing charged, and `language` changes nothing.

### The call

```bash
curl -sS -X POST https://api.novoads.ai/v1/captions \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"jobId":"<a succeeded video job>","preset":"casper"}'
```

| Field | Notes |
|---|---|
| `jobId` | A finished video **of the same workspace**, made through this API or in the Novoads app. |
| `assetId` | A video **you uploaded**, via `POST /v1/uploads`. Must be a video, not a still. |
| `preset` | **Required, no default.** One of the styles `GET /v1/caption-presets` lists — the tiers are priced differently, so nothing could be a safe default. |

**Exactly one of `jobId` and `assetId`.** Sending both is a `400`, not a guess — captioning the wrong one of two sources still bills you.

`POST /v1/videos/{jobId}/captions` is the same operation with the source in the path. It is the natural call when the source is a job, and it cannot express the upload case at all (an `assetId` contains slashes and is not a path segment). Either one is fine; prefer `POST /v1/captions` if you want one code path for both sources.

Response is `202` with `jobId`, `status`, `creditsCharged`, and `model` (always `captions-v1` — this endpoint has one renderer and it is not in `GET /v1/models`, because a caption is applied to a video rather than generating one). **Poll the returned `jobId` at `GET /v1/generations/{jobId}` to a terminal status, then `…/watch` for the file** — the same sequence as a render, and the caption job is a separate row with its own status and its own refund.

### Presets and price

`GET /v1/caption-presets` lists every style, each carrying its own `tier` and its own rate. There are three tiers: `basic`, the costlier `dynamic` (context-aware and animated), and `look` (TikTok's and Instagram's own type; not taken in `POST /v1/assemblies`). **Read the rate off that endpoint and confirm it with the caption arm of `POST /v1/estimates`** — a rate written into this file is a rate that rots, and the one you quote the user must be the one the API just gave you. Its own endpoint rather than a `kind` on `GET /v1/models`, because a caption style generates nothing.

**Billing is per minute of source, rounded up, one-minute minimum** — so a clip from `POST /v1/videos` (≤45s on `happywan` and `kling-v4.5`, ≤30s on `seedance-2.5`, `seedance-2.6`, `kling-v4`, `magi-2` and `muse-video-2`, ≤15s everywhere else) bills exactly one minute at the tier rate, and a longer source, such as a talking actor (up to 180 seconds), bills once per started minute. Above the 1080p tier it doubles again (a `look` never does), **measured on the short edge**: an ordinary portrait `1080x1920` is 1080p held sideways and is **not** doubled; a true 4K source is, and an `omni-flash` render at `4k` (where `GET /v1/models` lists it) is one, so captioning it bills doubled. Quote it from the caption arm of the estimate, never from this line.

Duration and resolution are read from the file itself at request time, not from anything you declare. **Gate 2 still applies** — price it with the caption arm of the estimate, which charges nothing:

```bash
curl -sS -X POST https://api.novoads.ai/v1/estimates \
  -H "Authorization: Bearer $NOVOADS_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"kind":"caption","preset":"casper","jobId":"<source job>"}'
```

**Name the source in the estimate for anything longer than a minute.** A quote without `jobId`/`assetId` is the one-minute minimum, and a 10-minute upload costs ten times it. (Verified live 2026-08-04: a sourceless `glass` quoted above a sourceless `casper`, each at its own tier's rate for one minute. As always, the number you show the user is the one that came back, not one from this page.) A caption estimate has no prompt, so it returns no `warnings`.

### What bites

- **`409`** — the source job has not succeeded yet, **or it was rendered with `audioEnabled: false`**. No speech, nothing to transcribe, and the API refuses rather than charging you for an empty result. Silent b-roll cannot be captioned.
- **`404`** — no such job or asset in this workspace, or an upload that never completed.
- **`400`** — a still passed as `assetId`, both source fields at once, or a file that cannot be measured. **A source we cannot measure charges nothing**, because a file we cannot price is one we cannot bill.
- **Re-captioning the same video in the same style is safe and free.** The second call returns the *first* job's id and charges nothing. A **different** preset on the same video is a new job and a new charge — so iterating on style costs money each time; pick with the user before you call.
- **`429` with `details.reason: caption_concurrency_limit`**: 10 caption jobs run at once and up to 30 more wait in line (`queued`, with `queue`); this answer comes only past that, nothing charged. Counted **separately** from the twenty video places, so a batch of captions can never block your next render.

### Which caption path — the API or the local skill

Both exist. Present both and let the user pick; do not silently default.

| | `POST /v1/captions` | the `caption-video` skill |
|---|---|---|
| Cost | **Costs credits** (gate 2 applies) | **Free** |
| Setup | None — one API call | **Heavy**: Whisper, HyperFrames, a working Node/npm project, and an ffmpeg alpha composite. Homebrew ffmpeg ships without `libass`, which is the trap the local guide exists to route around |
| Styles | **A fixed list of presets** | Anything you can write in HTML/CSS/GSAP |
| Output | A new MP4, subtitles burned in | A new MP4, subtitles burned in |
| Transcript / SRT | **Not from this endpoint** — but `POST /v1/transcripts` returns text, word timings and an SRT, billed per minute of source and priced through `POST /v1/estimates`, no install | **Yes** — Whisper gives word-level timings you keep and can re-use |
| Control over wording | Full: send `lines` | Full — edit the transcript before rendering |
| Source | An API `jobId`, or any video you upload | Any local file |

**Rules of thumb.** One finished clip, a standard look, no local toolchain → the API. Hand-corrected wording (invented brand names are the usual reason): the API takes corrected words in `lines`. A caption style outside the list, or a batch big enough that per-minute credits add up → the local skill. An SRT comes from `POST /v1/transcripts`. If the video was rendered with `audioEnabled: false`, the API cannot caption it at all.

## Images come back in the response, or answer `running`

`POST /v1/images` usually returns the finished images in the response body (`status: "succeeded"`). **Since API 2.39.0 a render still going after about 105 seconds answers `200` with `status: "running"`, the same `jobId` and `images: []`.** That is a paid render in progress, not a failure: never resubmit it. Poll `GET /v1/generations/{jobId}` every 15 seconds to a terminal status; on `succeeded` the job carries `outputUrl` and `outputAssetId`, with `images[]` in order on a job of several, and on `failed` or `blocked` the credits are refunded. Log `creditsCharged` from the first response. There is no `/watch` step for images. The response carries `images[]` with `url`, `expiresInSeconds`, `assetId`, `width`, and `height`, plus `jobId`, `status`, `model`, and `creditsCharged`. **Chain downstream calls from `assetId`, not from `url`** — the URL is a one-hour presign and nothing downstream accepts it. No `warnings` here either. The prompt rules run on `POST /v1/estimates` only — and an image estimate does return them, from rules written for images: `banned_polish` and `blank_label` observed live on deployed spec 2.19.0 (verified 2026-08-12). The older claim here, that an image estimate came back with no `warnings` key at all, described the 2026-08-04 deployment. Read and judge them like the video ones; they are advisory and cannot refuse or reprice anything, so the image prompt libraries are still the real check.

- `referenceAssetIds`: images only, order preserved and addressable positionally by the prompt. Upload each one first — there is no base64 field. **The cap is per model, not one number:** `nano-banana-pro` and `nano-banana-3` take up to **14**, the GPT Image models up to **4**, `seedream-5-lite` and `seedream-5-pro` (API 2.39.0) up to **10**, and `seedream-5.5` up to **4**; Seedream 5 takes no `quality`, `resolution` or `outputFormat`, Seedream 5.5 takes `resolution` `1.5K` or `2K` (default), and their aspect ratios come from `GET /v1/models`. The bodies are strict, so a fifth reference to `gpt-image-2.6-sunburst` is a `400`, not a silently dropped image — which is the good outcome, because a dropped reference is a paid render missing the product.
- `numImages`: 1 to 4, and it multiplies the price. `quality` (`high`, `medium`, `low`; default `medium`) and `outputFormat` (`png`, `jpeg`, `webp`; default `png`) on the GPT Image models, and `gif` on the two 2.6 ids (with `frameCount` and `frameDurationMs`); `resolution` is on `nano-banana-pro` (`1K` `2K` `4K`; default `2K`, API 2.36.0), `nano-banana-3` (the same three, default `2K`) and `seedream-5.5` (`1.5K` `2K`). `quality` and `resolution` move the price, and so does a GIF, priced by its `frameCount`; png, jpeg and webp do not: quote the exact cell with `POST /v1/estimates` using the same fields. Read the model's lists from `GET /v1/models`; image `resolution` is matched exactly, so `4k` is a `400`.
- Images take **no `startImageAssetId`**: there is no first-frame concept on a still. The `upscale` preset takes its one photo as `imageAssetId` instead, and a product photo an ad picture is drawn from goes in `referenceAssetIds` (decision tree above).

### Image QA (mandatory)

Images are money already spent, and a defective still is not a deliverable. After each image comes back, **look at it**.

Look for: extra or missing hands or fingers, wrong limb count, distorted or duplicated or merged facial features, melted or fused objects, impossible anatomy, stray limbs, texture and boundary artifacts, and garbled text where text was requested.

If something is wrong, **regenerate with a corrected prompt** that names the defect ("exactly two hands, five fingers each", "a single face, no duplicated features"). Never resend the identical payload expecting a different result.

- **Cap: 2 regenerations per originally requested image**, 3 attempts total. After the cap, stop, show the best attempt, say what still looks wrong, and ask how they want to proceed.
- **The yes already covers these second tries**, because the price line named them and the most the run can cost (gate 2). Past that number, ask again.
- **Every retry is billed.** Sum the extra credits and report them when the loop ends.

## The `references/` folder

Check it before asking the user for anything. `references/influencers/` for people, `references/products/` for products, `references/aesthetics/` for style and mood. If a relevant file is already there, offer to use it instead of asking.

### It ships empty. Do not stall on it.

`references/` is gitignored, so on a fresh clone it holds nothing but empty folders. That is the expected state, and **"go find me a photo" is the wrong first move for most requests.** Ask what they are advertising first, then decide whether a photo is needed at all:

| What they are advertising | Does it need a reference? |
|---|---|
| **Software, an app, a SaaS product, a service, a course, an agency** | **No.** There is no physical object to hold. The actor talks to camera and the product never appears — this is the single most common ad shape and it needs nothing in `references/`. Route it and go. An ad split over several clips is the exception: the clips need one person's picture to hold the face (one film on `muse-video-2` needs none, and looks more real with one: `skills/make-ugc-ads/actors/` has twelve), so make one with `POST /v1/images`, priced and shown for a yes, before the first clip. |
| A physical product the user sells | **Yes, and it is worth waiting for.** Ask for one photo, put it in `references/products/`, pass it as `startImageAssetId` or in `referenceAssetIds`. Do not invent packaging: the model will render a plausible fake label and charge you for it. |
| A specific person's likeness | **Yes.** `references/influencers/`. Without it Seedance re-casts on every render. |
| A look, a palette, a lighting mood | Optional. A style board sharpens it; prose can carry it. |

**Never substitute a blank or generic product for one the user has not given you.** If they are advertising something physical and have no photo to hand, say what you cannot do rather than rendering a nameless bottle. An image estimate's `blank_label` warning is the only notice you get, and the charge lands either way.

Before uploading a reference, if its longest side is under 1024 px, upscale with Lanczos to 1080 px on the long side and re-encode as RGB JPEG at quality 90–95, which strips alpha and keeps the payload sane. (No minimum input size is documented for this API — the practice carries over from a sibling API that answered small images with a 422, and is unverified here.)

## Errors: branch on `error.code`, never on the message

Every error is `{"error":{"code":..., "message":..., "requestId":..., "details":...}}`. Quote `requestId` when reporting a problem; it matches the `x-request-id` response header.

| Status | `code` | What it means | What to do |
|---|---|---|---|
| 400 | `invalid_input` | **The request is malformed** — an unknown key, an out-of-grid `durationSeconds`, a prompt over the model's ceiling. `details.issues` names each bad field. Never a judgement on the writing. | Fix the field. Nothing was charged. |
| 401 | `unauthorized` | Missing, malformed, or revoked key. | Send the user to <https://novoads.ai/dashboard/settings?tab=api> to create a new one. |
| 402 | `insufficient_credits` | Not enough credits, and nothing was charged, on every call that answers it. `details` carries `required`, `available` and `shortBy`, in credits, plus `topUpUrl` and `plan`. | Gate 2's *Credits short*. Do not retry. |
| 403 | `forbidden` | `details.reason` is `plan_required`, `subscription_inactive`, or the API is off for that account. | Say which. These are different fixes. |
| 404 | `not_found` | No such object **for this organization**. | Do not assume it exists elsewhere. |
| 409 | `conflict` | Includes `/watch` on an unfinished job, and the same `idempotencyKey` while its first call is still running: on `POST /v1/videos` while that submission is being accepted (one with a start picture can wait up to 30 seconds for it to be prepared, after up to about 25 seconds for the AI's background on a picture seen for the first time), on `POST /v1/images` while that picture is still being made (the call waits up to about 105 seconds for it). | `/watch`: keep polling. A key's `409`: nothing was charged a second time; send the same request again in a moment with the same key and the first answer comes back. Still `409` after two minutes: find its job with `GET /v1/generations` (a picture's: `?kind=image&limit=50&updatedSince=` a minute before its first send, every page by `offset` while `hasMore`, matched on `promptPreview`, the prompt's first 120 characters, and `createdAt`, each match read whole with `GET /v1/generations/{jobId}`) and poll it; a picture job still in progress then may be waiting for the API to fail it and refund it, usually within about 30 minutes of the charge and at the latest about 2 hours after it, and no such job since then means nothing was charged. A picture's key then answers `409` for its 24 hours: draw it again with a new key once that job has failed or is not there; sooner, it may stand charged twice. |
| 422 | `content_policy` | Moderation blocked it, and this is the **only** way a prompt is refused for what it says. The estimate skips moderation, so it can land on a prompt the estimate priced clean. | Nothing was charged, but on `happywan`, `muse-video-2` and `seedance-2.6` a refusal by the model's own check (`details.reason` `content_blocked`) comes after the charge and is refunded. Rewrite or stop; a talking ad that Muse refused may go to `omni-flash`, priced and shown for a yes. |
| 429 | `rate_limited` | **Several causes.** Branch on `details.reason`. | See below. |
| 500 | `internal_error` | | **Do not blindly retry.** See below. |
| 502 | `provider_failed` | A model provider failed. On `POST /v1/images`, `details.reasonCode` says why, where that is known. | Credits are refunded automatically. Read the reason before you send anything again. |
| 503 | `unavailable` | `details.reason` says why. On `POST /v1/videos`: `start_picture_busy`, the server was too busy to prepare the start or end picture within 30 seconds, after up to about 25 seconds for the AI's background on a picture seen for the first time; or `model_unavailable`, on `seedance-2.6`, `kling-v4.5`, `magi-2`, `muse-video-2` and `happywan`, the model cannot take a job just now. With `details.cause` `workspace_full`, your organization already has 10 videos being made at that model's service. On `POST /v1/images`: `pictures_busy`, `server_restarting`, `storage_unavailable` or `image_capacity`. On most calls: `deadline` or `caller_gone`, stopped before its charge. | Nothing stays charged on any of them. Wait the `Retry-After` (also `error.details.retryAfterSeconds`; when there is none, a few seconds, or some minutes on `model_unavailable`), then send the same request again with the same `idempotencyKey`. On `model_unavailable`, that or another model, priced first; a talking ad on Muse goes to `omni-flash`. |

**The 400 vs 422 line is simple now, and worth stating because it used to be blurred.** A `400` is a request refused before any charge, never a judgement on the writing. A `422` is moderation and nothing else. Prompt craft — a missing actor descriptor, no spoken line, a forbidden word — produces no status at all: the API never refuses it, and the only mention is a `warnings` entry on the estimate. Do not write a retry loop that expects a rule to stop a bad prompt; the only thing that stops it is you, before you send it.

**A 429 is not always a rate limit.** `details.reason` names which ceiling refused you, and they are paced differently. The spec names twenty-five (API 3.54.24), [reference.md](reference.md#the-causes-of-a-429) lists them, and these are four of them:

- `concurrency_limit`: twenty video generations run and 60 already wait in line. **Waiting is the only fix**: a longer backoff does nothing, a finished job does. Each kind of job is counted apart, so a full line on one never stops another: images (12 at once, refused when 36 wait), captions, music and video voice changes (10, 30), talking actors (6, 18), assemblies and post-productions (3, 9). Transcripts, voice-overs, audio voice changes and competitor-ad sweeps (10 each) and analyses (4) have no line: past the limit they are refused.
- `key_limit` — 60 requests a minute on this key. The `X-RateLimit-*` headers track this one. Honor `Retry-After`.
- `organization_limit` — 180 a minute across every key the organization holds. `X-RateLimit-*` will still show room on your key; that is correct, not a broken limiter. Minting another key does not raise it.
- `client_limit` — 1,200 a minute pre-authentication. Carries no `X-RateLimit-*` trio.

Every 429 carries `details.reason` and a `Retry-After` header — sleep on the header, branch on the reason. `details.inFlight` (concurrency refusals), `details.limit`, `details.remainingSeconds` and `details.retryAfterSeconds` are the other keys the spec names, each on the reasons it lists them for; do not expect one it does not. One of the twenty-five is not a ceiling: `credit_balance_busy` (API 2.80.5), the organization's credit balance held by other paid calls sent at the same moment. Nothing was charged and nothing was made: wait the `Retry-After` (2 s) and send the same call again, with its `idempotencyKey`.

**On a 500, do not retry until you have checked, or with anything but the call's own key.** The generation endpoints charge credits, and a failure can land after the debit committed, so a blind retry can pay twice. On `POST /v1/videos` (API 2.52.0) and `POST /v1/images`, send an `idempotencyKey` (1 to 255 characters): the same key within 24 hours returns the first job and its charge instead of a second render, whatever the new body says (after 24 hours it renders and charges again), so reuse a key only to retry the identical call and send a new key for every new or corrected render. A call that carried a key is sent again identical, with that key: the first job comes back, or `409` while it is still being made, and a picture call's replay is its whole first answer, every image of `numImages`, each `url` signed again. A call without one: call `GET /v1/generations` first, and if the job is there, poll it instead of resubmitting.

## Guardrails

Append one line per new failure. Forward only. Every bullet is a real thing that went wrong.

- Never write a credit number into a file, a summary, or `MASTER_CONTEXT.md`. Prices come from `/v1/estimates` at call time.
- Never generate without both gates: the spoken line, and a yes to the cost.
- Always set `aspectRatio`. With no start picture the Seedance default is `16:9`; with one, the picture's shape decides unless you send it. Beside a `happywan` source video, never: it follows the source's shape, and a sent one is a `400` (`source_mode`).
- Always set `durationSeconds`. `seedance-2.0`, `seedance-2.5` and `seedance-2.6` default to 5, mini to 10, `omni-flash` to 8, the others to 5 (`veo-3.1` to 8). On a `happywan` source it is an extend's NEW seconds, and an edit takes none.
- Only `seedance-2.5`, `seedance-2.6`, `magi-2` and `muse-video-2` (4 to 30 each), `kling-v4` (3 to 30), `kling-v4.5` (3 to 45) and `happywan` (up to 30 at `720p` and 45 at `480p`) render past 15s. Asking any other model for 20, or `happywan` for 20 at `1080p`, is a `400`, never a rounded-down render. `seedance-2.5` has no `4k` (and `1080p` only where `GET /v1/models` lists it), `seedance-2.6` no `480p`, `kling-v4.5` no `720p`: do not carry a resolution across a model switch.
- `Content-Type` on the presigned PUT must match byte for byte. Adding `; charset=utf-8` is a 403.
- Never resubmit after a 500 without checking `GET /v1/generations` first, unless it is the identical call sent again with its own `idempotencyKey`.
- A 400 is a request refused before any charge. Read `details.issues`, or the `message` of a refusal with a name of its own, fix what it names, and do not go looking for a prompt rule — none of them can 400 anymore. Never send `styleFamily`: the field no longer exists on this API and any body carrying it is a 400.
- Prompt rules exist **only** on `POST /v1/estimates`, as the advisory `warnings` array, and they cannot refuse or reprice anything. **Nothing on the API will stop a weak prompt from being rendered and billed**, so the prompt libraries are still the quality gate. Read every warning, judge it against your prompt (they false-positive — see gate 2), and never apply a suggested fix without checking it fits.
- Twenty video generations run at once and the rest wait in line by themselves: a `queued` job with a `queue` is paid for, so never send it again. Poll at 15 seconds, not 5. A QA retry still costs credits: cap at 2, and report the extras.
- **Never hand over a video you have not QA'd.** §7 is free and it is the only thing that hears the brand name. A render that looks perfect frame by frame can still say the wrong word.
- **Never put `-v error` on the `volumedetect` or `silencedetect` calls.** It suppresses the results and the check reports nothing while looking like it passed.
- On `muse-video-2`, read the whole prompt for low, quiet, soft, gentle, husky, whisper and secret before you send it, the room and the light included: any of them makes the actor whisper.
- Spell invented brand names phonetically inside the quoted line, and re-run gate 1 when you do — the words changed.
- `audioEnabled` exists on the four Seedance variants, `kling-v3-pro`, `wan-3.0`, `magi-2` and `happywan`. `omni-flash`, `veo-3.1`, `kling-v4`, `kling-v4.5` and `muse-video-2` always make sound: they take `true`, and `false` is a 400. `/v1/estimates` holds the same rule for each model, and the price does not move.
- Image `referenceAssetIds` caps are per model: 14 on `nano-banana-pro` and on `nano-banana-3`, 4 on each of the five GPT models, 10 on each Seedream 5 model. There is no single number.
- Real brands only in prompts. Do not substitute a blank bottle for a product the user has not given you — the API will happily render it and charge for it, and the most you get is a `blank_label` warning on an image estimate. Ask for the photo.

## References

- [reference.md](reference.md) — every endpoint, field, limit, and error, plus the dated discrepancy list.
- [prompting/prompt-library/seedance-2-ugc.md](prompting/prompt-library/seedance-2-ugc.md): the UGC prompt formula, with two worked examples no rule refuses. Each draws two estimate warnings until you add the label-hold clause and the ratio line.
- [prompting/guide.md](prompting/guide.md) — marketing brief → API.
- [prompting/brand-voice-starter.md](prompting/brand-voice-starter.md) — template to copy into `MASTER_CONTEXT.md`.
- The other Seedance formulas: [seedance-2.md](prompting/prompt-library/seedance-2.md) (platform guide), [premium reveal](prompting/prompt-library/seedance-2-premium-reveal.md), [product hero](prompting/prompt-library/seedance-2-product-hero.md), [studio lookbook](prompting/prompt-library/seedance-2-studio-lookbook.md), [feature walkthrough](prompting/prompt-library/seedance-2-feature-walkthrough.md).
- The other video models: `muse-video-2`, the [Muse guide](../../shared/skills/muse-video-2/prompting/guide.md). `omni-flash`, the [Omni guide](../../shared/skills/gemini-omni-flash/prompting/guide.md). [veo-3-1.md](prompting/prompt-library/veo-3-1.md). [kling-3.md](prompting/prompt-library/kling-3.md) is vendor prompt craft for `kling-v3-pro`; the request body comes from [reference.md](reference.md#kling-v3-pro-api-2380). [sora-2.md](prompting/prompt-library/sora-2.md) is kept as history: `sora-2` left the API in 2026-09, and a call naming it is a `400`.
- Image and character craft: [ugc-selfie-style.md](prompting/prompt-library/ugc-selfie-style.md), [ugc-product-selfie.md](prompting/prompt-library/ugc-product-selfie.md), [product-showcase.md](prompting/prompt-library/product-showcase.md), [influencer-recreation.md](prompting/prompt-library/influencer-recreation.md), [character-sheet.md](prompting/prompt-library/character-sheet.md), [character-sheet-gpt-image-2.md](prompting/prompt-library/character-sheet-gpt-image-2.md), [nano-banana.md](prompting/prompt-library/nano-banana.md).
- <https://api.novoads.ai/v1/openapi.json> — the spec itself, which is the authority on every field and limit when this file and it disagree. Which model films a talking ad is the first row of the decision tree.
