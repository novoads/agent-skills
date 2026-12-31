# Models

You do not have to choose. Say what ad you want and the agent picks a model, prices it and waits for
your yes. Or name one: "make it on Kling 4.5".

An agent with your key reads the live list from `GET /v1/models`;
anybody can read every limit in the [API reference](https://docs.novoads.ai). This page was checked
against it on 2026-12-28 (API 3.54.24).

## Which one for what

| You want | The agent usually takes | Why |
|---|---|---|
| One of [our twelve ads](examples.md) made new, in any language. From January 13, 2027, also a plain ad where a person talks in English | Muse Video 2 | It films the whole ad in one go, best up to 25 seconds, in one voice. It costs less than half of Omni Flash at `720p`. In our own blind test 13 of 14 pairs of scenes looked the same |
| Any other ad where a person talks, or an ad you want quickly | Omni Flash | Half of our own ads came back in about 2 minutes, and almost all in 5. From January 13, 2027 it also takes over a plain ad in English between 21:00 and 04:00 UTC (afternoon and evening in the Americas), when Muse is often slow, and when its Muse video fails |
| A square ad | Seedance 2.0. From January 13, 2027, Muse Video 2 when a person talks in English | Omni Flash makes only tall and wide videos |
| An animated character, or your product held by an actor from our library | Seedance 2.0 | The API puts a product into an actor's hands only on the Seedance family |
| A cheap first draft of a Seedance ad | Seedance 2.0 Mini | About a fifth of the price of Seedance 2.0, back in 2 to 3 minutes |
| One take longer than 15 seconds | From January 13, 2027, Muse Video 2 when a person talks in English (to 25 seconds). If not, Seedance 2.5 or 2.6, Kling 4.0 or Magi-2 (to 30 seconds), Kling 4.5 (to 45 seconds, at `1080p` too) or HappyWan (to 45 seconds at `480p`) | The others stop at 15 |
| A picture ad with a lot of text | ChatGPT Image (GPT Image 2.6) | Exact letters, and screens and chats that look real |
| A picture ad with people or a real scene | Nano Banana Pro | Keeps a face and a product the same over several pictures |
| A finished video made longer, or changed with words | HappyWan | The only one here that does it |

## Video

Every model makes its own sound and voice. "Pictures in" is how many reference pictures you can hand
over; "first" and "last" mean it can start or end on a picture of yours.

| Model | Seconds | Shapes | Sizes | Pictures in | First / last |
|---|---|---|---|---|---|
| `seedance-2.6` | 4 to 30 | `9:16` `16:9` `1:1` `4:3` `3:4` `21:9` | `720p` `1080p` `4k` | 9, plus 3 clips and 3 sounds | first, last |
| `seedance-2.5` | 4 to 30 | same six | `480p` `720p` `1080p` | 9, plus 3 clips and 3 sounds | first |
| `seedance-2.0` | 4 to 15 | same six | `480p` `720p` `1080p` `4k` | 9, plus 3 clips and 3 sounds | first |
| `seedance-2.0-mini` | 4 to 15 | same six | `480p` `720p` | 9, plus 3 clips and 3 sounds | first |
| `omni-flash` | 4, 6, 8, 10, 12 or 15 | `9:16` `16:9` | `360p` `720p` `1080p` `4k` | 7, or fewer beside 1 clip (3 and no clip at 12 and 15 seconds) | first, last (to 10 seconds) |
| `muse-video-2` | 4 to 30 | same six | `720p` | 9 | first |
| `kling-v4.5` | 3 to 45 | same six | `480p` `1080p` | none | first, last |
| `kling-v4` | 3 to 30 | `9:16` `16:9` `1:1` | `720p` `1080p` | none | first, last |
| `kling-v3-pro` | 3 to 15 | `9:16` `16:9` `1:1` | one | none | first, last |
| `happywan` | 2 to 45 at `480p`, 30 at `720p`, 15 at `1080p` | same six | `480p` `720p` `1080p` | 9, plus 3 clips | first, last |
| `wan-3.0` | 4 to 15 | `9:16` `16:9` `1:1` `4:3` `3:4` | `480p` `720p` `1080p` | 9 | first, last |
| `magi-2` | 4 to 30 | same six (no `21:9` from a picture) | `1080p` | none | first |
| `veo-3.1` | 4, 6 or 8 | `9:16` `16:9` | `720p` `1080p` | none | first |

A first picture and reference pictures do not go together in one call: choose one way.

## How long it takes

| Model | Our own videos, December 2026 |
|---|---|
| Muse Video 2 | A 16-second ad: half are back in 3 minutes, 85 of 100 in 5, 97 in 20, and some days longer. Between 21:00 and 04:00 UTC it is often slow or fails |
| Omni Flash | The same ads: half in about 2 minutes, 97 of 100 in 5 |
| Kling 4.5 | One film each: about 2 minutes for 3 seconds, about 4 for 13, about 8 for 30 at `1080p` |

A video that fails gives its credits back by itself. Up to 20 videos are made at once; the next ones
wait in line and start by themselves.

## Pictures

Up to 4 pictures a call on every model.

| Model | Good for | Pictures in | Sizes |
|---|---|---|---|
| `gpt-image-2.6-sunburst` | Heavy text, small detail and labels, and the one to ask for a screen or a chat. What the skills ask for, and what the API uses when you name none | 4 | set by shape |
| `gpt-image-2.6-flare` | The fast one, for most pictures | 4 | set by shape |
| `gpt-image-2.5-sunburst`, `gpt-image-2.5-flare` | The pair before those two | 4 | set by shape |
| `gpt-image-2` | The first one. OpenAI switches it off on February 10, 2027: use `gpt-image-2.6-sunburst` | 4 | set by shape |
| `nano-banana-pro` | People and products in a real scene | 14 | `1K` `2K` `4K` |
| `nano-banana-3` | The same request on Google's newer model; the skills use it when you name it | 14 | `1K` `2K` `4K` |
| `seedream-5.5` | A second opinion | 4 | `1.5K` `2K` |
| `seedream-5-pro`, `seedream-5-lite` | A second opinion with many pictures in | 10 | set by shape |

## Everything else on the same key

- **Actors.** A library actor says your script, holds your product, or copies the moves of a clip
  you upload. You can also make an actor of your own from a picture.
- **Finishing.** Captions in many styles, music, a voice-over, a new voice on a finished ad, cutting
  the pauses, joining clips, a product cut out of its photo, and a video without its background.
- **Reading.** A transcript with times, an analysis of a video, and the ads a brand runs on Meta.
- **Moving pictures.** A short looping GIF ad.

## The prompt guides behind the skills

| Model | Guide |
|---|---|
| Seedance | ByteDance's prompting guide, in short: [seedance-2.md](../skills/novoads-api/prompting/prompt-library/seedance-2.md) |
| Muse Video 2 | [Meta's guide](https://dev.meta.ai/docs/skills/muse-video-2-guide.md), fitted to this API: [muse-video-2](../shared/skills/muse-video-2/prompting/guide.md) |
| Omni Flash | [Google DeepMind's guide](https://deepmind.google/models/gemini-omni/prompt-guide/), fitted to this API: [gemini-omni-flash](../shared/skills/gemini-omni-flash/prompting/guide.md) |
| Nano Banana | [Google Cloud's guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana) |
| GPT Image 2.6 | OpenAI's image guidance with the limits of the model: [chatgpt-image-ad](../shared/skills/chatgpt-image-ad/prompting/guide.md) |

The five Seedance recipes, each with a worked example:
[selfie review](../skills/novoads-api/prompting/prompt-library/seedance-2-ugc.md) ·
[premium reveal](../skills/novoads-api/prompting/prompt-library/seedance-2-premium-reveal.md) ·
[product hero](../skills/novoads-api/prompting/prompt-library/seedance-2-product-hero.md) ·
[studio lookbook](../skills/novoads-api/prompting/prompt-library/seedance-2-studio-lookbook.md) ·
[feature walkthrough](../skills/novoads-api/prompting/prompt-library/seedance-2-feature-walkthrough.md)
