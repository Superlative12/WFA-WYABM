# Claude setup

Makes Claude Code work your way in every chat, in every folder. Windows only.

## How it works
1. **The page** (`page.md`): rules Claude reads at the start of every new chat. Edit them to suit you.
2. **The diary**: when you correct, reject or choose something, Claude notes your words. It reads them before big recommendations. The diary lives in your user folder, outside this folder, so it is never shared.
3. **Settings**: Claude's own automatic memory is off, so the page and the diary are its only memory. Claude may write the diary without asking. A Yes/No box appears before it can change the page.
4. **You**: Claude only suggests page changes. You decide.

## Set it up
Open PowerShell in this folder and run:

```
powershell -ExecutionPolicy Bypass -File setup.ps1
```

It deletes nothing and keeps your existing settings. If you already have a page (`.claude\CLAUDE.md` in your user folder), it stops and changes nothing. Add `-Force` to replace it. Your old page is kept as `CLAUDE.md.old`.

**Check:** start a new Claude Code chat and ask "What does my CLAUDE.md page say?"

## Move to another computer
Copy `about-me\diary.md` from your user folder to the same place on the new computer. Then run the setup there.

## Save your page back here
After your page changes, run:

```
powershell -ExecutionPolicy Bypass -File setup.ps1 -Save
```

It copies your live page into `page.md` and takes your user folder out of it.

## Undo
In your user folder, delete `.claude\CLAUDE.md` and the `about-me` folder. Then, in `.claude\settings.json`, remove `autoMemoryEnabled` and the two `Edit(...)` rules.
