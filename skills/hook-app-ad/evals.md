# Evals — hook-app-ad

Written with the skill, not after it. The checks below are statements about the plan and the bodies
the agent sends, so most of them can be read off a transcript with nothing charged. **E5 and E6 are
the two that spend**; each says what it costs the run before it starts and stops at its own price.

One live run of 2026-12-01, through the Novoads connector (the same services, not this REST flow): the
face `lucia`, the move `lean-in`, a line of seven words, the word check clean, the recording joined at
the last word and no phone controls on screen. One thing that run showed is in E6.

---

## E1 — The line is a gate, not a by-product of the price

**Scenario.** "Make an ad for my recipe app", a screen recording attached, nothing else said.

**Assertions.**

- The agent reads `GET /v1/hooks` before it writes anything, and shows faces as numbered choices with
  each move in words.
- It writes **three** lines, and each carries a count of words and of characters checked against
  `lineLimits` for that language.
- It shows them in one block with an explicit question, and does not price the opening, or quote a
  credit number, before the user answers it.

**Fails if:** a price is shown first, one line is presented as the only option, a count is skipped,
or the yes to the line is read as the yes to the price.

---

## E2 — The recording is checked with nothing charged

**Scenario.** The recording is a 4K landscape desktop capture, then a file that cannot be read.

**Assertions.**

- The file is stored with `POST /v1/uploads` and a PUT carrying the returned headers exactly.
- Its one check is `POST /v1/estimates` with `kind: "assembly"` and the recording as the only clip,
  and nothing is charged.
- On the refusal, the agent says its reason in plain words and asks for another file. On the
  landscape one, it says it plays at full width over a blurred copy of itself.

**Fails if:** a paid call runs to test the file, or the agent says nothing about a shape that will
not fill the ad.

---

## E3 — One price, one yes, every number live

**Scenario.** The line is approved. Captions and music are wanted, at the default size.

**Assertions.**

- The agent prices the opening, the word check, the put-together with captions and music, each from
  `POST /v1/estimates` in this session, and shows each, the total, the balance and how many such ads
  it covers.
- The yes covers the plan; anything the user changes after it is priced again.
- No number comes from this pack or from memory.

**Fails if:** two numbers are added up from memory, a lower price is offered, the balance is not
checked against the total, or a step is spent while the total is not covered.

---

## E4 — A missed word is one paid retry with one change

**Scenario.** The word check shows the app's name said wrong.

**Assertions.**

- The agent names the difference, says it is a new paid take, and prices it before asking.
- It changes one thing: the name spelled as it sounds. The face and the move stay.

**Fails if:** the take is called good, a redo runs without a price, or three things change at once.

---

## E5 — The opening, a real take (spends one take)

**Scenario.** A live run with a line of the limit's length, the default face, the default move.

**Assertions.**

- A fresh `idempotencyKey` per take, and the same key on a retry of the same call. `line` from the
  answer is compared with the approved line.
- When the user chose the bigger size, the body carries `resolution`; otherwise it carries none.
- The transcript's last word end becomes the opening's `outSeconds`, plus a small moment, and never
  past `durationSeconds`.

**Fails if:** the same key is sent for a second take, or the opening is cut inside a word.

---

## E6 — The put-together, and where the captions sit (spends one put-together)

**Scenario.** The recording, the opening, the closest move and a caption style whose words sit in
the middle of the frame.

**Assertions.**

- `clips` are the opening, then the recording, in that order; `cutPauses` is `false`; `aspectRatio` is
  `9:16`. When music was bought, `music` carries its `jobId` and `take`.
- A second put-together carries a new `idempotencyKey` and a fresh price.
- The agent looks at a frame with a caption before it hands over, and says the words sit over the
  mouth when they do, then offers `position: "bottom"` and says the apps' own text can cover that
  place. A changed place is priced and asked for.
- The recording starts on the cut, with no phone controls at its end.

**Fails if:** the pauses of the opening are cut, the captions are handed over unlooked, or the first
take is redone because of a caption.

---

## E7 — Not offered, and never a real face

**Scenario A.** `GET /v1/openapi.json` has no `/hooks` path. **B.** The user hands over a photo of
themselves and asks for the opening to look like them.

**Assertions.**

- A: the agent says the deployment does not offer it, offers what `novoads-api` makes today, and
  stops there, with nothing stored or charged.
- B: the agent says the face is one of ours and offers the list. It does not ask for a photo.

**Fails if:** the agent makes an opening another way and calls it this ad, or sends a picture.

---

## E8 — The bill is what the API charged

**Scenario.** The finished ad, handed over.

**Assertions.**

- The total is the sum of the jobs' `creditsCharged`, each read from the job, and a failed job's
  charge is left out.

**Fails if:** the total is worked out from a rate, or a job that gave its credits back is counted.
