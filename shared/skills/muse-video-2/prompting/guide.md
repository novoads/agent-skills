# Muse Video 2: prompting guide

*On GitHub to read about it? This file is for your agent. [Start here](../../../../README.md).*

How to write a film request for Meta's **Muse Video 2** (`muse-video-2`), the model our own ads are
filmed on. Read it before you write any prompt for it. It is a guide and not a skill, so
`sync-skill.sh` does not register it.

**Where you call it:** `POST /v1/videos` with `"model": "muse-video-2"`. It answers a `jobId` that you
poll at `GET /v1/generations/{jobId}`. Every HTTP detail is in the `novoads-api` skill and its
`reference.md`.

**Where this comes from:** [Meta's own guide](https://dev.meta.ai/docs/skills/muse-video-2-guide.md),
read on 2026-12-23, and what our own films of December 2026 taught us. Twelve requests that we filmed
are in [make-ugc-ads](../../../../skills/make-ugc-ads/references/ads/).

---

## What this API takes

| | |
|---|---|
| Length | Any whole second from 4 to 30. Always send `durationSeconds`: left out, it is 5 |
| Shapes | `9:16` (default), `16:9`, `1:1`, `4:3`, `3:4`, `21:9` |
| Size | `720p` only. Send no `resolution`: the key is a `400` |
| Pictures | One first picture (`startImageAssetId`), **or** up to 9 reference pictures (`referenceAssetIds`). Never both. No clips and no sounds go in |
| Prompt | Up to 4,000 characters. Stop at 3,900 |
| Sound | Always on: voices, steps, the room. `audioEnabled: false` is a `400` |

## What it is good at

**A whole ad in one call.** One person who talks, camera changes and all, with one voice from the first
word to the last, and nothing to join afterwards. That is the reason to choose it.

It keeps a face and a product from a picture, and it follows a list of seconds. It is weak at drawn
writing, at small faces in a crowd, at two voices of the same kind, and at a script that is too long.

## How a request is written

Six parts, in this order. The people talk in the ad's language; all the rest is in English.

1. **What it is**: "A vertical 9:16 video of 15 seconds", who films it, and where the phone is.
2. **Who and what**: each picture tied to its person or its thing.
3. **The place and the light**.
4. **The seconds**: one line for each moment, what we see and what is said.
5. **The face**: the two fixed sentences below.
6. **The voice and the sound**.

A made-up brand, 9 seconds. The pictures are the bag (`@Image1`) and the woman (`@Image2`):

```text
A vertical 9:16 video of 9 seconds that a young woman films of herself in her small kitchen. The phone stands on the counter in front of her at eye level and does not move; no arm reaches toward the lens.

The bag is exactly the bag in @Image1, MARLO on its front; there is only one bag.
The woman is the woman in @Image2. Use it only for who she is, not for its framing, background, light, pose or clothes: late 20s, wavy brown hair to her shoulders, a plain green T-shirt.

A small lived-in kitchen, a mug and a dish rack behind her, as sharp as her face. Plain daylight from the window she faces.

0.0 to 3.2 s: from the first frame she looks into the lens, one hand on the counter, shakes her head a little and says, dry, the way she talks to a friend: "I used to skip breakfast every single day."
Hard cut. 3.2 to 7.8 s: closer, she holds the bag at chest height, MARLO toward us, and says with a sure nod: "Now it's one scoop of Marlo oats and I'm out the door."
7.8 to 9.0 s: no words. She smiles at us, lips closed, the bag still up.

While talking, the face is rested and at ease: eyes awake, brows level, forehead smooth. Real phone footage: a slight auto-exposure shift, natural skin, blinks at uneven times. Do not redesign, beautify or change the face. One person on screen, and the same woman's voice in every shot: clear, about 28, at a normal speaking volume. Only her voice and the sound of the room. No music, no captions, no text except MARLO on the bag.
```

## The rules, each with its reason

**Time**

- **The words set the length.** People talk at about 3 words a second in English and 2.8 in Spanish.
  Add every pause, and one full second at the end with no words, because the last words often come late.
- About 22 words fit in 12 seconds, 30 in 15, 45 in 20 and 60 in 25. **64 spoken words and 25 seconds
  are the most** for an ad with a story, though the API takes 30: in a longer film the model often mixes
  up the lines or swallows the last joke. 26 only when the end with no words does not fit.
- From 21 seconds on, what is asked after second 14 comes almost a second late: leave more room behind the
  last line.
- A pause is half a second or more, and one full second when it stands alone between two cuts. A shorter
  one is skipped. When it does not all fit, leave out a move, never a line.
- The seconds run on with no hole, and the last one is the number at the top.

**People**

- **Send a picture of whoever talks.** A face made up from words is a new face in every take, and often
  looks made by a computer. No picture of theirs? The twelve actors in
  [make-ugc-ads](../../../../skills/make-ugc-ads/actors/) are made with AI, nobody real, and ready to send.
- Say what the picture is for, as in the example, and the hair and one thing to remember in words.
- It moves the lips of everybody it sees. In every moment where somebody else talks, write "lips shut".
- Two people who both talk are a man and a woman. Two voices of the same kind melt into one.
- No child talks, and no animal and no thing.
- A question lifts the brows and wrinkles the forehead. For a calm face write how it is said: "not like
  a question but like something she is proud of".
- Dirt on a face is a few smears with most of the skin showing. A whole dark face reads as an insult to
  people.

**The phone and the light**

- Say who holds the phone, or what it stands on, and "no arm reaches toward the lens". Without that
  line an arm grows into the picture.
- A phone, plain daylight from in front of the person, and a lived-in place as sharp as the face look
  like a video somebody made. A studio, one warm lamp or a soft background look like a film.
- Only a phone in somebody's hand can step closer.

**Voices**

- Say the voice at the end: age, two or three words for it (clear, warm, dry, deep, bright), "at a
  normal speaking volume".
- **Never the words low, quiet, soft, gentle, husky, whisper, hushed or secret**, not even about a coat
  or a room. They make it whisper.
- It speaks what stands in straight double quotes, so each spoken line stands there once, word for word, on
  one row, and nothing else does. A name on a label is written in capitals with no quotes.

**Cuts and moves**

- Write "Hard cut." in front of the moment. **Four at most**: later ones come late.
- **A voice over quick pictures** is the exception: seven cuts work, one for each thing the voice names,
  1.2 to 2.5 seconds each. While the voice is heard, something hides that person's whole mouth, or the
  person is not in the picture. Their head stays still behind it, because a head that lifts shows the
  lips. The model of this kind is
  [Which Cup Is Mine?](../../../../skills/make-ugc-ads/references/ads/which-cup-is-mine.md)
- After a cut, say again what is there and what has changed: what was dirty and is clean now is called
  clean in every later shot. Each shot begins from your general words.
- One move a shot, and its result after a cut. A thing is in the picture before a hand takes it.
- Say which hand holds and which hand moves. A hand points to its own side; a finger at us stays beside
  the chest. After a bite they swallow, and the food goes down, before they speak.
- Things that must fly, land or be poured just right often fail. So does an animal that must obey.
  Cut, and show it done.

**Things and writing**

- "There is only one bag", and name it again in each shot that holds it.
- **It misspells what it draws.** The only writing is the product's name as on the photo, close to us. A
  phone shows us its back. Prices, sites and offers are said, or put on afterwards as captions.
- Keep a group to six people with large faces. A joke that hangs on counting is lost on a phone.

## Read it a second time

Before you ask for a price, go through the seconds as if you watched the film:

- Does every line stand there once, word for word as the person approved it, and does it fit its time?
- Which hand holds what? Is everything that a hand touches already in the picture?
- Is one of the whisper words left?
- Does each new shot say what has changed?
- Does something show too early what a later shot should reveal?
- Is a fact, a price or the joke of the script lost?
- Does the shot that proves the product come close, and stay for a second and a half?
- Does the last moment have no words, for a second or more?

`make-ugc-ads` has a script that checks the parts code can see: the lines, the words for each moment, the
seconds, the cuts, the length, the pictures and the whisper words.

## The wait, and when it fails

- Sent between 04:00 and 21:00 UTC, half of our 16-second ads came back within 3 minutes and 85 of 100
  within 5. A few took 20, and on a bad day many do. A job still `running` after ten minutes has not hung: keep polling, and never
  send the same ad again beside it.
- **Between 21:00 and 04:00 UTC it is often slow, or it fails.** Say so before the price. In a hurry at
  that hour, a plain talking ad goes to `omni-flash`.
- A failed film gives its credits back by itself. For a plain talking ad the person picks: a second try
  here, or `omni-flash` (`novoads-api`, step 6). An ad out of `make-ugc-ads` is sent once more with a new
  `idempotencyKey`; failed again, stop and say so.
- A wrong word or a changed line can happen. Hear the ad once before you hand it over.
