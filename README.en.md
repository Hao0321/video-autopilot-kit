# video-autopilot-kit (Retired)

> **Notice: Video Autopilot (VA) was retired on 2026-11-19 and is no longer updated. Use
> [Editkin](https://github.com/Hao0321/Editkin/releases/latest) to edit videos. If the `video-autopilot` skill is still
> installed on your computer, remove it (see [Remove the skill](#remove-the-skill)) so your AI stops calling it.**
>
> **公告：Video Autopilot（VA）已在 2026-11-19 退休，不再更新。剪片請改用 Editkin。中文說明見 [README.md](README.md)。**

Current version: v0.29.0 (retirement release: documentation and a retirement-notice skill only; nothing runnable)

## Use Editkin instead

1. **Install Editkin** from the [Editkin releases page](https://github.com/Hao0321/Editkin/releases/latest)
   (Windows and Mac).
2. **Connect your AI to Editkin**: open Editkin, press "Let AI edit for me" (called "Connect AI assistant" in older
   versions), pick your AI (for example Claude Code or Codex) and follow the screens. Then restart your AI or open a
   new chat.
3. **Edit**: tell your AI what you want; it edits with Editkin.

## Old projects

- Videos VA edited through Editkin (every one since v0.25.0) are Editkin projects: open Editkin, press "Open project"
  and pick it to keep editing.
- Videos the old Python route exported directly (before v0.25.0) have no editable project; put the source media into
  Editkin and edit again.
- Your media and finished videos stay in their folders; removing VA does not touch them.

## Remove the skill

**If you installed with `install_or_upgrade.py`, run one update** in the kit folder:

```bash
python install_or_upgrade.py --install-root . --apply --install-skill
```

It removes every VA program file (copies stay in `.video-autopilot/backups`) and turns the Codex `video-autopilot` skill
into a retirement notice; your videos and settings (`videos/`, `profiles/`, `config.py` and so on) are not touched.
Restart your AI afterwards. If you scheduled automatic updates (`release_manager.py auto`), the next one also turns the
kit folder into the retirement version (with the same backups; videos and settings untouched), but a scheduled update
does not touch the skill folder and removes the updater too: delete the `video-autopilot` skill folder as shown below.

**Everyone else, or to remove it completely**: delete the `video-autopilot` skill folder, then restart your AI:

| Your AI | Folder |
| --- | --- |
| Codex | Windows: `%USERPROFILE%\.codex\skills\video-autopilot\`; Mac/Linux: `~/.codex/skills/video-autopilot/` (or `$CODEX_HOME/skills/video-autopilot/` if you set `CODEX_HOME`) |
| Claude Code | Windows: `%USERPROFILE%\.claude\skills\video-autopilot\`; Mac/Linux: `~/.claude/skills/video-autopilot/`; inside a project: the project's `.claude/skills/video-autopilot/` |
| Other AIs | The skills folder you copied the `video-autopilot` folder into |

- If you set the `EDITKIN_VIDEO_AUTOPILOT_SKILL` environment variable, or added `EDITKIN_MCP_PROFILE` = `va` to your
  `editkin` MCP settings, remove them and connect your AI again from Editkin.
- You may delete the old kit folder (the one with `src/` and `scripts/`) too. If you kept your own videos or settings
  in it (for example `videos/`, `profiles/`, `config.py`), move them out first.

## Old versions

The tags and releases of v0.28.1 and earlier stay available, but they are unmaintained and not recommended. v0.29.0
removes all code (Python, the MCP server, the workflow contract, the knowledge base and templates) and keeps only this
guide, the [CHANGELOG](CHANGELOG.md) and a retirement-notice [skill](codex-skill/video-autopilot/SKILL.md).

## License

MIT; see [LICENSE](LICENSE).
