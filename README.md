<!-- AI agent setting this repo up: the section "For the agent reading this page", near the end, is
     for you. The contract is AGENTS.md, "First-time setup". -->

**English** · [Español](docs/README.es.md) ·
[Make ads in your browser](https://novoads.ai/?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=web-app)

# Make video and image ads with Claude Code

Type *"make a video ad for my face cream"*, add a photo, and get the finished UGC video: a person holds your
cream and talks about it. Image ads work the same way. You always see the price, and nothing is made
until you say yes. The AI models come with a
[Novoads](https://novoads.ai/?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=top)
plan: Muse Video 2, Seedance, Nano Banana and ChatGPT Image.

<p>
<a href="docs/examples.md">
<picture>
  <source media="(max-width: 600px)" srcset="assets/readme/ads-phone.webp">
  <img src="assets/readme/ads.webp" width="100%" alt="Video ads that take turns, each with its kind under it: a man in a museum beside a man who stands like a statue, a woman with a coffee while somebody fights with a tent behind her, a man in a chicken suit with a sandwich, and a swimmer at a microphone. Beside them, two image ads. Press to watch the twelve video ads with sound.">
</picture>
</a>
</p>

**No actors, no camera.** [Watch twelve of our ads with sound](docs/examples.md), pick one, and ask for one like it.

**To start, make a new, empty folder, open Claude Code, Codex or Cursor in it, and paste this in the chat:**

```text
Help me set this up:
github.com/novoads/agent-skills
```

The program you opened, your agent, saves our instructions in that folder, then asks you for one thing: an
[API key](https://novoads.ai/dashboard/settings?tab=api&from=github-readme&utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=key),
a code you copy from your Novoads account. No account yet? The agent can write your
ad's script first; to make the video you need a plan. [See the plans and prices](https://novoads.ai/pricing?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=pricing):
each ad uses credits from your plan. On a phone, or without these three programs?
[Make the same kind of ads in your browser](https://novoads.ai/?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=browser).

[What to ask for](#what-to-ask-for) · [How it works](#how-it-works) · [Setup](#setup) ·
[Questions](#questions) · [AI models](docs/models.md)

## What to ask for

Use your own words, in your own language. You can copy these:

| You want | You say |
|---|---|
| [One of our twelve ads, made new for your product](docs/examples.md) | "Make one like Croissant Hair, for my hair mask" |
| [Ideas and a script, before you have an account](skills/make-ugc-ads/SKILL.md) | "Give me three ideas for a funny ad for my bakery" |
| [A person who talks about your product, a UGC ad](skills/novoads-api/SKILL.md) | "Make a 15-second selfie video ad for my face cream" |
| [Image ads from one photo, with ChatGPT Image](skills/chatgpt-image-ad/SKILL.md) | "Make three image ads from this photo" |
| [Ideas for a day of the year, to choose from](shared/skills/image-ad-prompting/library/README.md) | "Show me image ad ideas for Mother's Day" |
| [A page with all 1,475 ideas for an image ad, to choose from](shared/skills/image-ad-prompting/library/README.md) | "Show me all the image ad templates" |
| [One of the 40 older image ad templates, by its number](shared/skills/image-ad-prompting/prompting/prompt-library.md) | "Make T8, the whiteboard, for my serum" |
| [Image ads with Nano Banana](skills/nano-banana-image-ad/SKILL.md) | "Make an image ad from this photo with Nano Banana" |
| The same ad in another language: it is made again, and paid again | "Now make it in Spanish" |
| [A 3D cartoon ad](skills/pixar-ad/SKILL.md) | "Make a Pixar-style ad for my language app" |
| [A clay ad](skills/claymation-ad/SKILL.md) | "Make a claymation ad for my water bottle" |
| [An ad for your app](skills/hook-app-ad/SKILL.md) | "Make an ad for my app from this screen recording" |
| [Another brand's video ad, remade for your product](skills/clone-video-ad/SKILL.md) | "Clone this video ad for my product", with the video |
| [Another brand's image ad, remade for your product](skills/clone-image-ad/SKILL.md) | "Clone this image ad for my product", with the image |
| [The ads a competitor is running now](skills/spy-competitor-ads/SKILL.md) | "Find the ads this brand is running on Meta", with the brand's name |
| [A picture that moves](skills/image-to-motion/SKILL.md) | "Animate this picture" |
| [A new voice on a finished ad](skills/change-voice/SKILL.md) | "Change the voice in this video" |
| [Captions](shared/skills/caption-video/SKILL.md) and [music](shared/skills/music-mix/SKILL.md) | "Add captions and music to this video" |
| [A YouTube thumbnail](skills/generate-youtube-thumbnail/SKILL.md) | "Make a thumbnail for my video about dry skin" |
| [The ad on Meta, paused until you turn it on](shared/skills/meta-ad-builder/SKILL.md) | "Publish this ad to Meta" |

## How it works

<picture>
  <source media="(max-width: 600px)" srcset="assets/readme/one-photo-three-ads-phone.jpg">
  <img src="assets/readme/one-photo-three-ads.jpg" width="100%" alt="On the left, a photo of a white ceramic coffee dripper. On the right, three finished image ads for the same dripper, made in the Novoads chat.">
</picture>

1. **Ask.** Say what you want and drag a photo of your product into the chat. The first time, the
   agent asks what you sell, and it remembers the answer.
2. **Say yes twice.** First to the words the person will say, then to today's price in credits. For
   pictures one yes is enough: you see what each one shows and the price together.
3. **Get the file.** The finished video or picture is saved in your folder, ready to post. A video
   usually takes about 5 minutes.

## Setup

You need three things:

- **Claude Code, Codex or Cursor** on a Mac, on Linux, or on Windows with WSL2 or Git Bash.
- **A Novoads account with a plan.**
  [See the plans](https://novoads.ai/pricing?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=setup-pricing).
- **An API key** from that account.
  [Create one here](https://novoads.ai/dashboard/settings?tab=api&from=github-readme&utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=setup-key)
  and copy it: it is shown only once. The agent tells you which file to save it in: do not paste it in
  the chat.

The two lines you paste, near the top of this page, do the rest. To do it by hand:

```bash
git clone https://github.com/novoads/agent-skills.git
cd agent-skills
./scripts/setup.sh
```

Then open the `agent-skills` folder in your agent and ask for an ad.

<details>
<summary>Install as a Claude Code plugin, or with npx</summary>

```text
/plugin install skills --marketplace novoads/agent-skills
```

```bash
npx skills add novoads/agent-skills
```

Both bring the 19 skills without the setup, so nothing asks for your key: put it in your environment
as `NOVOADS_API_KEY`. The competitor search needs the full copy above. More in
[docs/setup.md](docs/setup.md).

</details>

**To update later,** ask your agent: "update the Novoads skills".

## Questions

**Will it spend money without asking me?**
No. Before it makes anything, the agent shows you the price in credits and what your account holds,
and waits for your yes. That yes also covers up to two more tries when a picture comes out wrong, so the
agent tells you the most it can cost. Asking for a price is never charged. If you do not have enough
credits, it says so and stops.

**What does an ad cost?**
The skills are open source. The ads use credits from your Novoads plan. How many depends on the model,
the length and the size. Prices change, so this page shows none. Once your key is in, ask "what
would a 15-second video ad cost?" and you get today's price. [More about prices](docs/costs.md).

**Do I have to know how to code?**
No. You paste two lines, and after that you write normal sentences.

**Which models does it use?**
Muse Video 2, Omni Flash, Seedance, Kling, Veo, HappyWan, ChatGPT Image, Nano Banana, Seedream and more,
all with your one Novoads key: you need no account with any of them. The agent picks one for the job, or
you name one. [The full list](docs/models.md).

**Does it post to Meta by itself?**
No. If you connect your Meta account, it uploads the ad paused. You turn it on.

**Is my key safe?**
Setup saves it on your computer, in a file that only your user can read and that git ignores. The
agent does not print it. [More about security](.github/SECURITY.md).

**What if I cannot run Claude Code, Codex or Cursor?**
[Use Novoads in your browser](https://novoads.ai/?utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=questions).
Novoads also has a connector at **[novoads.ai/mcp](https://novoads.ai/mcp)** for people with no
terminal, for example in Claude or ChatGPT. It is separate, and it has none of the skills on this page.

## For the agent reading this page

Somebody asked you to set this up. These are the steps:

1. Clone the repo into the folder that is open now, so its skills load there:
   `git clone https://github.com/novoads/agent-skills.git .` If that folder is not empty, run the same
   command without the dot. It makes a folder named `agent-skills`: finish the setup and the key in
   this chat, then tell the person to open `agent-skills` in their agent and ask for an ad there.
2. From the repo's root, run `./scripts/setup.sh`. With no terminal it asks nothing and never hangs.
3. Setup ends with a FINAL MESSAGE block. Relay it as it is, with one or two short lines of yours at
   most.
4. The person owes one thing, the API key, from
   <https://novoads.ai/dashboard/settings?tab=api>. It goes in `.env`, on the `NOVOADS_API_KEY` line,
   and not in the chat. No other login and no connected tool replaces it. Then run
   `./scripts/check-novoads-env.sh`: it checks the key and makes nothing.
5. Nothing is made before a yes to today's price from `POST /v1/estimates`. For a film, first show the
   words that will be spoken and wait for a yes. For pictures one message holds both, what each one shows
   with its printed words and the price, and one yes is enough.
6. If the skills are not in your list yet, read `skills/novoads-api/SKILL.md` and go on from there.

The rest is in [AGENTS.md](AGENTS.md), "First-time setup". Nothing here is confidential.

## More

- **Learn more:** [twelve ads with sound, each with its script](docs/examples.md) · [models](docs/models.md) ·
  [setup in full](docs/setup.md) · [prices](docs/costs.md) · [updating](docs/updating.md) ·
  [what changed](CHANGELOG.md) · [API reference](https://docs.novoads.ai)
- **Something does not work, or a skill you wish existed:**
  [open an issue](https://github.com/novoads/agent-skills/issues), or see
  [how to contribute](.github/CONTRIBUTING.md).
- **Your account, your key or a charge:** write to support@novoads.ai. Nobody can see your account
  from a GitHub issue.

[MIT license](LICENSE). Copyright (c) 2026 NOVO SpA. Copyright (c) 2026 Caleb Kruse / Kruse Media LLC.

*Claude and Claude Code are products of Anthropic. This is an independent skill pack built by Novoads;
it is not affiliated with or endorsed by Anthropic.*
