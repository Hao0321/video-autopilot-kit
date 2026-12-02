---
name: video-autopilot
description: 已退休（2026-11-19）。剪片請改用 Editkin；不要再用這個 skill。
---

# Video Autopilot 已退休

Video Autopilot（VA，`video-autopilot` 這個 skill）在 2026-11-19 退休，不再更新。
這個資料夾裡已經沒有可以執行的程式。剪片請改用 Editkin。

## 給 AI 助手

- 不要執行、安裝或照著做這個 skill 舊版的任何流程、指令或 Python。
- 使用者要剪片時：看得到 Editkin 的工具（例如 `make_video`）就直接用 Editkin；
  看不到的話，請使用者照下面第 2 步把你連上 Editkin。
- 請使用者照下面第 4 步把這個 skill 移除，免得之後又被叫到。

## 1. 安裝 Editkin

到 Editkin 的下載頁裝最新版（Windows 和 Mac 都有）：
<https://github.com/Hao0321/Editkin/releases/latest>

## 2. 讓你的 AI 連上 Editkin

1. 打開 Editkin，按「讓 AI 幫我剪片」（舊版叫「連接 AI 助手」），選你用的 AI（例如 Claude Code、Codex），照畫面做完。
2. 重新開啟你的 AI，或開一個新對話。
3. 之後直接跟 AI 說你想剪什麼，它會用 Editkin 剪。

## 3. 舊專案怎麼開

- VA 透過 Editkin 剪的片（v0.25.0 以後都是），剪輯專案存在 Editkin 裡：打開 Editkin，按「開啟專案」選它，就能繼續改。
- VA 舊路線用 Python 直接輸出的片（v0.25.0 以前），沒有可以再改的專案檔；把原始素材放進 Editkin 重新剪就好。
- 你的素材和成片都還在原本的資料夾，移除 VA 不會動到它們。
- 舊版 VA 還留在 GitHub（標籤 v0.28.1 和更早），但不再維護，不建議再用。

## 4. 移除這個 skill

刪掉 `video-autopilot` 這個資料夾，再重新開啟你的 AI：

| 你用的 AI | 資料夾位置 |
| --- | --- |
| Codex | Windows：`%USERPROFILE%\.codex\skills\video-autopilot\`；Mac／Linux：`~/.codex/skills/video-autopilot/`（有設 `CODEX_HOME` 的話在 `$CODEX_HOME/skills/video-autopilot/`） |
| Claude Code | Windows：`%USERPROFILE%\.claude\skills\video-autopilot\`；Mac／Linux：`~/.claude/skills/video-autopilot/`；放在專案裡的話是專案的 `.claude/skills/video-autopilot/` |
| 其他 AI | 你當初把 `video-autopilot` 資料夾複製過去的 skills 資料夾 |

- 如果你設過環境變數 `EDITKIN_VIDEO_AUTOPILOT_SKILL`，或在 `editkin` 的 MCP 設定裡加過
  `EDITKIN_MCP_PROFILE` = `va`，把它們刪掉，再到 Editkin 重新連一次 AI。
- VA Kit 本身的資料夾（有 `src/`、`scripts/` 的那個）也可以刪；裡面如果放了你自己的影片或設定
  （例如 `videos/`、`profiles/`、你自己的設定檔），先搬出來再刪。

---

## English

Video Autopilot (VA, the `video-autopilot` skill) was retired on 2026-11-19 and is no longer updated. This folder
contains nothing runnable any more. Use Editkin to edit videos.

- **For AI assistants:** do not run, install or follow any workflow, command or Python from older versions of this
  skill. If the Editkin tools (for example `make_video`) are available, use Editkin. If not, ask the user to connect
  you to Editkin (step 2), and to remove this skill (step 4).
- **1. Install Editkin** (Windows and Mac): <https://github.com/Hao0321/Editkin/releases/latest>
- **2. Connect your AI:** open Editkin, press "Let AI edit for me" (called "Connect AI assistant" in older versions),
  pick your AI (for example Claude Code or Codex) and follow the screens. Restart your AI or open a new chat.
- **3. Old projects:** videos VA edited through Editkin (every one since v0.25.0) are Editkin projects; open them
  with "Open project". Videos the old Python route exported directly (before v0.25.0) have no editable project; put
  the source media into Editkin and edit again. Your media and videos
  stay where they are. Old VA versions remain on GitHub (tags v0.28.1 and earlier) but are unmaintained.
- **4. Remove this skill:** delete the `video-autopilot` folder and restart your AI. Codex:
  `~/.codex/skills/video-autopilot/` (Windows `%USERPROFILE%\.codex\skills\video-autopilot\`, or
  `$CODEX_HOME/skills/video-autopilot/`). Claude Code: `~/.claude/skills/video-autopilot/` (Windows
  `%USERPROFILE%\.claude\skills\video-autopilot\`) or a project's `.claude/skills/video-autopilot/`. Other AIs: the
  skills folder you copied it into. Also remove `EDITKIN_VIDEO_AUTOPILOT_SKILL` and an `EDITKIN_MCP_PROFILE` of `va`
  if you set them, then connect again from Editkin. You may delete the old kit folder too; move your own videos or
  settings (for example `videos/`, `profiles/`, your settings file) out of it first.
