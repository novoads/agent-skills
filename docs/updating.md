# Updating

**Ask your agent: "update the Novoads skills".** It offers four answers: update now, always keep me
up to date, not now, or never ask again. Or run it yourself:

```bash
./scripts/update.sh
```

Use this and not `git pull`. A plain pull can delete your `.env` without a word, or leave conflict
marks inside a skill that your agent then reads as instructions. `update.sh` keeps a copy of `.env`
and puts it back, sets your own changes aside and restores them, and stops cleanly when something
collides.

## What it does

- **It installs what has been public for about a day,** not the newest minute. This pack runs scripts
  on your computer, so the newest change waits until more people have seen it.
  `./scripts/update.sh --fresh` takes the newest one.
- **It copies the new skills to your agents** when it is done, and runs any small migration.
- **It ends with one line, `STATUS=…`.** `updated` or `current` means the folder is ready to use.
  `blocked` means nothing was changed and the decision is yours. Every status is explained in
  [AGENTS.md](../AGENTS.md).
- **It can go back.** `./scripts/update.sh --rollback` returns to the version before, `.env`
  included. It refuses while you have changes that are not saved in git.

## When it tells you

When you open the folder in Claude Code, a short check asks GitHub if there is something new. It only
tells you. "Not now" makes it wait a day, then two, then a week.

Updates install by themselves only if you choose "always keep me up to date". No agent may choose
that for you. To stop the check, put `update_check=off` in `.update-state/config`, or set
`NOVOADS_PACK_NO_UPDATE_CHECK=1`.

## What an update leaves alone

Everything of yours: `.env`, `MASTER_CONTEXT.md`, `references/`, `outputs/`, `generated/`, `prompts/`,
`iterations/` and the logs. Git ignores all of them.

**If you changed a skill of ours,** keep your copy in `local-skills/` at the top of the folder and
point your agent at it. A change made inside `skills/` has to be set aside and restored at every
update.

## If you installed with npx

- `npx skills check` says whether something newer is out. `npx skills update` installs it.
- **That update deletes the folder of the skill and copies it again,** with no question. A file you
  added there, or a line you changed, is lost: copy it out first.
- To stay on one version, name its tag: `npx skills add novoads/agent-skills#v1.11.0`.
- Each skill also compares its own version with the one the API answers with, and mentions once that
  a newer one exists. It never stops a call.
