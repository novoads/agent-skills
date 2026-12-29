# Reference images

Drop reference images here for the agent to use when generating stills, video start frames, and other generations via this repo's API. The agent checks this folder automatically.

## How a file here reaches the API

Local paths are never sent. Every image goes through one upload first:

1. `POST /v1/uploads` with `{"contentType": "image/jpeg", "sizeBytes": <exact byte count>}` returns an `assetId` plus a presigned `uploadUrl` and the `headers` to send back byte for byte.
2. `PUT` the raw bytes to that URL. `Content-Type` and `Content-Length` are both signed into it — a mismatch is a 403 from storage that reads like an auth failure and is not one.
3. Pass the `assetId` in the request body as soon as the PUT answers `200`; there is nothing to poll.

**Upload each file once.** The `assetId` can be reused across calls and across models: no call consumes it. Re-uploading the same bytes only mints a *second* id for the same picture: a wasted step, worth taking only when a call or a job built on the old id fails. Uploads are free; only generations are charged. The 900-second expiry on the response belongs to the upload URL, not to the asset.

Which field the `assetId` goes into depends on what you are generating:

| | Field | How many | Notes |
|---|---|---|---|
| **Video** — animate this exact image | `startImageAssetId` | 1 | The image becomes the clip's literal first frame. Not addressed in the prompt. |
| **Video** — composite these references | `referenceAssetIds` | up to **9** | Addressed positionally: `@Image1`, `@Image2`… The Seedance variants, since API 2.30.0 `omni-flash` (up to its own limit), since API 2.53.0 `wan-3.0`, and `happywan` and `muse-video-2`; `veo-3.1`, `kling-v3-pro`, `kling-v4`, `kling-v4.5` and `magi-2` reject it. |
| **Image** | `referenceAssetIds` | per model: **4** on each of the five GPT models / **14** `nano-banana-pro` and `nano-banana-3` / **10** on each Seedream 5 model / **4** `seedream-5.5` | Addressed positionally. No `startImageAssetId` — a still has no first frame. |

The two video modes are **mutually exclusive**: sending `startImageAssetId` and `referenceAssetIds` in the same request is a 400, not a merge. `referenceAssetIds` takes **images only**: a video `assetId` there is an error. Video references go in Omni Flash's `referenceVideoAssetId` or, on the Seedance models, `referenceVideoAssetIds` (mp4), and on `happywan`, where the OpenAPI document lists it, `referenceVideoAssetIds` too (up to 3 clips, MP4 or MOV); audio references go in the Seedance models' `referenceAudioAssetIds` (mp3), from API 2.35.0, and `happywan` takes none yet.

There is no `referenceImages` field on this API, and no base64 field anywhere: upload first, pass ids. `skills/novoads-api/reference.md` is the authority for every HTTP detail.

## Folder structure

### `influencers/`
AI-generated character sheets — each influencer gets their own subfolder with 10 reference angles.

#### Folder naming convention

```
{name}-{descriptor1}-{descriptor2}-{descriptor3}-{descriptor4}-{descriptor5}
```

- **name:** A human first name (lowercase) — for easy reference in conversation
- **5 descriptors:** Visual architecture tags (lowercase, hyphenated) that identify the influencer at a glance

Descriptors should cover these categories in order:
1. **Hair color** — `redhead`, `blonde`, `brunette`, `black-hair`, `silver`
2. **Hair style** — `wavy`, `straight`, `curly`, `pixie`, `braided`
3. **Distinguishing feature** — `freckles`, `dimples`, `sharp-jaw`, `high-cheeks`, `beauty-mark`
4. **Eye color** — `green-eyes`, `blue-eyes`, `brown-eyes`, `hazel-eyes`
5. **Skin tone** — `fair`, `olive`, `tan`, `deep`, `medium`

**Examples:**
- `emma-redhead-wavy-freckles-green-eyes-fair/`
- `sofia-brunette-straight-dimples-brown-eyes-olive/`
- `kai-blonde-curly-sharp-jaw-blue-eyes-tan/`

#### File naming convention (inside each influencer folder)

```
01-hero-front.jpg      ← the approved anchor image (full body front)
02-3q-left.jpg
03-3q-right.jpg
04-profile-left.jpg
05-profile-right.jpg
06-face-closeup.jpg
07-back-shoulder.jpg
08-medium-portrait.jpg
09-full-body-3q.jpg
10-above-angle.jpg
```

Upload all 10 once and keep the `assetId`s — but **a call cites only what its model takes** (the table above), and more references dilute the hero, so the skill is choosing which. The default allocation for a likeness generation is `01-hero-front.jpg` as the anchor plus one 3/4 angle, one close-up, and the single most important brand asset. Beyond that the text prompt carries the identity: restate the person's features verbatim rather than reaching for a fifth photo. For a series, keep a rolling window anchored on the hero — `[hero, N-1, N-2, N-3]` — and never feed a drifted output forward.

### `products/`
Product photos for showcase videos and product hero images.
- Different angles, packaging, in-use shots, flat lays
- The agent uploads these and passes the `assetId`s in `referenceAssetIds` in the product showcase workflow, addressing them in the prompt as `@Image1`, `@Image2`…
- Tip: clean backgrounds (white/neutral) produce the best results

### `aesthetics/`
Style references organized into subfolders by vibe. The agent uploads 3 images from the chosen style folder and passes their `assetId`s in `referenceAssetIds` to influence generation style — 3 of a GPT model's 4 slots, so leave room for the subject or product reference that has to share the call.

#### `aesthetics/ugc-selfie/`
iPhone selfie-style UGC — raw, unpolished, authentic-looking frame grabs. Drop 3-5 reference images showing the target aesthetic: front-camera selfies, slightly grainy, imperfect lighting, casual environments.

#### Adding new styles
Create a new subfolder (e.g., `aesthetics/cinematic/`, `aesthetics/studio/`) and populate with 3-5 reference images. The agent will ask which style to use when generating.

### `examples/ugc-stills/`
5 example UGC product selfie outputs showing the target quality — character + product + scene with skin realism and camera imperfections baked in. Use these as a visual reference for what the UGC pipeline produces.

## Supported formats

JPEG, PNG and WebP — `POST /v1/uploads` takes `image/jpeg`, `image/png` and `image/webp` for images (plus `video/mp4`, `video/quicktime` and `video/webm`, which are never image references: a video reference goes only in the video fields above). Anything else has to be converted before it can be uploaded at all. Maximum 100 MB per file, and `sizeBytes` must be the exact byte count — measure it, do not estimate it.

Shipped images are JPEG 85% for smaller repo size. Nothing here converts or upscales an input on your behalf; the 1024px floor the image scripts check is on generated *output*, and they warn rather than upscale.

## Privacy

This folder is gitignored — your images stay local and are never committed to the repo.
