# Security

## Your key

- Setup saves it in `.env`, in a file only your user can read. Git ignores that file. Never commit it.
- The agent does not print your key and does not write it into `MASTER_CONTEXT.md`. If you paste a
  key into a chat, make a new one: chats get shared.
- A key is shown once, when you create it, and belongs to one Novoads account. You can delete it at
  any time in Settings.
- Something that belongs to another account answers `404`, the same as something that does not
  exist. That is on purpose.

## Your files and your brand

- `MASTER_CONTEXT.md` and everything in `references/` stay on your computer. A photo is uploaded only
  when an ad needs it.
- The log in `logs/` never holds your key, a private link or the text of a prompt.

## Meta

- Every ad the pack puts on Meta is created **paused**. Nothing runs until you turn it on.

## Tell us about a hole

Write to support@novoads.ai with "security" in the subject. Please do not open a public issue for it.
