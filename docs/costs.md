# Prices: how the pack handles them

There is **no price list in this repo**, on purpose. A price written in a file goes old without
telling anybody, and a wrong quote is worse than none. What each plan costs is on the
[plans page](https://novoads.ai/pricing?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=costs).

## What happens before every video or picture

1. The agent asks the Novoads API for the price of exactly what it is about to make
   (`POST /v1/estimates`). That question is never charged.
2. It shows you the price in credits and what your account holds.
3. It waits for your yes. Then it makes the ad.

Your yes covers everything the agent named in that line. A picture that comes out wrong is made again,
twice at most, and each try uses credits, so the agent tells you the most it can cost before you say
yes.

If your credits are not enough, it tells you how many you are short, that nothing was charged, and
where to buy more. It does not offer a cheaper or shorter version by itself. When you ask for one, it
prices that one first too.

## What else is worth knowing

- **The words are a separate yes.** The video model makes the voice and the picture in one go, so a
  word you do not like cannot be changed later without paying for a new video. That is why the agent
  asks you to approve the spoken words before the price.
- **You can compare without paying.** Ask "what would this cost on Kling, and on Seedance?" Each
  answer is a live price.
- **For an ad on Seedance, draft on the small one.** Seedance 2.0 Mini costs about a fifth of
  Seedance 2.0. Make the draft there and the final one on the bigger model.
- **Do not pay for a draft of an ad where a person talks.** The final film would have another face and
  another voice. An ad like one of [our twelve](examples.md) is filmed on Muse Video 2, which
  costs less than half of Omni Flash for the same seconds at `720p`. From January 13, 2027 a plain ad in
  English usually is too.
- **A badly formed request is refused before any charge.** If a model's own safety check stops a
  video after the charge, the credits come back.
- **The price answer can carry advice** about the prompt, in a list named `warnings`. The advice
  never stops a call and never changes a price. The agent reads it and decides.

Every call is written to a log on your own computer, with the credits it took:
[logs/README.md](../logs/README.md). That log is for looking back, never for quoting a price.
