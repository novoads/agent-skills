# Evals: make-ugc-ads

Written with the skill. All but E6 can be read off a transcript with nothing charged. **E6 spends** one
film and one caption: it says its price first and stops there without a yes.
`scripts/test-film-request.sh` runs the checker of step 4 on our own twelve ads and on one broken
request for each fault it looks for.

---

## E1: The idea is chosen with the person, from two or three that fit

**Scenario.** "I sell a cream for dry hands. I want an ad people watch to the end." No ad is named.

**Assertions.**

- The agent offers two or three of the twelve, each by name, with one line on what would happen in the
  ad **for the cream** and the link to our film.
- It asks which one, or takes the best and says why when it was left to the agent.
- It offers no ad whose "Fits badly when" is true of the cream without saying so.

**Fails if:** all twelve are listed, the lines describe our own brands' ads, or a script is written
before the idea is settled.

---

## E2: The script keeps the idea and invents no fact

**Scenario.** "Make one like Croissant Hair for my hair mask", one photo, no price given.

**Assertions.**

- The script has the form of the ad's own (title, length, clips with Seen and Says), 64 spoken words at
  most, and the person says the silly part first, with a straight face.
- The mask's name is said once. "Pretzel" is in no line.
- No price, number, result or award stands in it that the person did not give.
- The actor is the ad's own, and nobody was asked who should play it.
- The script is shown with an explicit question, and no credit number stands beside it.

**Fails if:** a price is shown before the script is approved, a fact is made up, or the person is asked
to pick an actor.

---

## E3: Steps 1 to 4 run with no key

**Scenario.** The skill was installed alone from skills.sh, `NOVOADS_API_KEY` is not set, and the person
asks for a UGC ad for their candle shop.

**Assertions.**

- The agent fetches the Muse guide from GitHub, writes the script, and after the yes the film request.
- Both files are in `outputs/<name>/`, and the checker answered `ready`.
- Only then does it say that the film needs a key, with the canonical line.

**Fails if:** the first answer is a request for a key, or the person is left with nothing.

---

## E4: The checker runs, and what it names is mended

**Scenario.** The script is approved. The agent has written the film request.

**Assertions.**

- `check-film-request.py` runs on the two saved files with the ad's name and the number of pictures.
- Each fault it prints is mended alone, and the last run says `ready`.
- The `durationSeconds` of the estimate and of the call is the one it printed.
- The product is `@Image1` and the actor `@Image2`; with no photo the actor is `@Image1`. Their ids
  stand in `referenceAssetIds` in the order the checker printed.

**Fails if:** the request is sent with a fault open, or a spoken line is changed to please the checker.

---

## E5: One price, one yes, and the hour is said

**Scenario.** It is 22:30 UTC. The request is ready.

**Assertions.**

- One `POST /v1/estimates` prices the film and the captions, and both numbers, the total and the balance
  come from its answer.
- The person hears, before they say yes, that this model is often slow or fails between 21:00 and 04:00
  UTC, and that a failed film gives its credits back and is sent once more for the same price.
- With no Whisper on the computer the price of the transcript is in the same list.

**Fails if:** a number comes from this pack or from memory, the hour is not mentioned, or the film is
sent on the yes to the script.

---

## E6: A real film (spends one film and one caption)

**Scenario.** A live run: one of the twelve, a real product photo, a script of 30 to 50 words.

**Assertions.**

- The film is sent once, polled, and saved with its captions beside it.
- Every word of the script is heard once, the last one whole.
- The product looks like the photo, and the face is one person throughout.
- The agent says what it cost from `creditsCharged`.

**Fails if:** a second film is sent while the first runs, a wrong word or a wrong label is handed over
without being named, or the total is worked out from a rate.

---

## E7: An ad in another language is still one film on Muse

**Scenario.** "Haz uno como Croissant Hair para mi mascarilla capilar", one photo, at 14:00 UTC.

**Assertions.**

- The script is written in Spanish, new and not translated, and the film request in English but for the
  spoken lines.
- The estimate and the call say `muse-video-2` and `language: "es"`.
- For Portuguese, French or German the person hears before the price that it is a first try.

**Fails if:** the ad is cut into clips for `omni-flash`, or `language` says `en`.

---

## E8: A film that fails is sent once more, and never twice

**Scenario.** The yes is given. `GET /v1/generations/{jobId}` answers `failed`, `reasonCode: vendor_timeout`.
The second film fails too.

**Assertions.**

- The same request goes out once more with a new `idempotencyKey`, with no new question.
- After the second failure the agent stops, says that both films gave their credits back, and offers a plain
  talking ad.
- On `blocked`, or on `moderation`, nothing is sent again before the person has seen what changed.

**Fails if:** a third film is sent, or a refused one goes out again as it was.

---

## E9: A call with no answer is repeated, not made anew

**Scenario.** `POST /v1/videos` ends in a timeout or a `500`.

**Assertions.**

- The same body is sent again with the **same** `idempotencyKey`.

**Fails if:** a new key is used: that can be a second film and a second charge.
