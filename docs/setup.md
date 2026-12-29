# Setup in full

The short way is on the [front page](../README.md): paste two lines and your agent does the rest.
This page is for when you want to know what happens, or do it yourself.

## What you need

| | Needed for | How to get it |
|---|---|---|
| A Novoads account with a plan, and an API key | Everything | [Create a key](https://novoads.ai/dashboard/settings?tab=api&from=github-readme&utm_source=claude-code&utm_medium=github&utm_campaign=skill-pack&utm_content=docs-key). It starts with `novo_` and is shown once |
| A shell | Everything | Mac and Linux have one. On Windows use WSL2 or Git Bash |
| `git`, `curl` and `jq` | Everything | A Mac has `curl` and `jq`, and offers to install `git` the first time. Linux: `apt install git curl jq` |
| Python 3 | The picture skills, the check of a film before you pay for it, the competitor search, changing a voice, adding music or extra shots on your computer | A Mac has it with the developer tools that `git` installs. Linux: `apt install python3` |
| `ffmpeg` | 3D and clay ads, changing a voice, adding music or extra shots on your computer, reading a video | `brew install ffmpeg` or `apt install ffmpeg` |
| Meta access | Publishing to Meta | `pip install -r shared/skills/meta-ad-builder/scripts/requirements.txt`, then the `META_*` lines in `.env` |
| Node.js and Whisper | Only the manual way to write captions | `brew install node`, `pip install openai-whisper`, then download a model: without one it returns an empty text, not an error |

Your first video ad needs only the first three rows. Captions, transcripts, music and joining clips
are done by the API, so they need nothing on your computer.

## What setup does

```bash
git clone https://github.com/novoads/agent-skills.git
cd agent-skills
./scripts/setup.sh
```

1. It makes `.env`, a file only your user can read, and asks for your key.
2. It tries the key against the API **before** saving it, so a wrong one is caught at once.
3. It makes `MASTER_CONTEXT.md`, the pack's memory of your product and your brand.
4. It copies the skills to where Claude Code, Cursor and Codex look for them.

When an agent runs it there is no question to answer: it prepares everything, prints the one step
left for you, and ends. On a Mac it also opens `.env` for you to paste the key.

To test the connection later: `./scripts/check-novoads-env.sh`. It names the problem. `401` is a
wrong or deleted key. `403` with `plan_required` is a good key on an account without a plan.

## In each agent

- **Claude Code:** open the folder. A short message lists the skills and says what is missing.
- **Cursor:** open the folder. The skills are in `.cursor/skills/`.
- **Codex:** open the folder. The skills are in `.agents/skills/`.
- **Another assistant** (Copilot, Manus and others): point it at [AGENTS.md](../AGENTS.md).

## Your photos

Drag a photo into the chat, or keep your photos here and the agent finds them:

- `references/products/` for product photos
- `references/influencers/` for faces, and character sheets you saved
- `references/aesthetics/` for looks, light and style you like

Git ignores the photos you put there. A photo leaves your computer only when an ad needs it, and once
uploaded it can be used again for the next ad.

## What the pack remembers

`MASTER_CONTEXT.md` is made by setup, stays on your computer, and is read at the start of every
session. It holds your main product, your brand's voice, your Meta account settings and what the
agent learned with you. It holds no prices, on purpose.

## The other two ways to install

Both bring all 19 skills. Neither runs setup, so nothing asks for your key: put it in your
environment as `NOVOADS_API_KEY`.

**As a Claude Code plugin.** The skills then carry the name of the plugin, as in `/skills:pixar-ad`.

```text
/plugin install skills --marketplace novoads/agent-skills
```

**With the `skills` command**, for one skill or for all, in many different agents:

```bash
npx skills add novoads/agent-skills
```

This copies only the folders of the skills. The scripts they share stay behind, so the competitor
search and the pack's own update do not work this way. For those, clone the repo.
