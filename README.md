# video-autopilot-kit（已退休 · Retired）

> **公告：Video Autopilot（VA）已在 2026-11-19 退休，不再更新。剪片請改用
> [Editkin](https://github.com/Hao0321/Editkin/releases/latest)。電腦裡如果還裝著 `video-autopilot` 這個 skill，
> 請照下面〈移除〉刪掉，免得你的 AI 又去叫它。**
>
> **Notice: Video Autopilot (VA) was retired on 2026-11-19 and is no longer updated. Use
> [Editkin](https://github.com/Hao0321/Editkin/releases/latest) to edit videos. If the `video-autopilot` skill is still
> installed on your computer, remove it (see [README.en.md](README.en.md#remove-the-skill)) so your AI stops calling it.**

Current version: v0.29.0（退休版：只剩說明文件和一個退休公告 skill，沒有可以執行的程式）

## 改用 Editkin

1. **安裝 Editkin**：到 [Editkin 下載頁](https://github.com/Hao0321/Editkin/releases/latest) 裝最新版（Windows 和 Mac 都有）。
2. **讓你的 AI 連上 Editkin**：打開 Editkin，按「讓 AI 幫我剪片」（舊版叫「連接 AI 助手」），選你用的 AI
   （例如 Claude Code、Codex），照畫面做完；然後重新開啟你的 AI，或開一個新對話。
3. **開始剪**：直接跟 AI 說你想剪什麼，它會用 Editkin 剪。

## 舊專案

- VA 透過 Editkin 剪的片（v0.25.0 以後都是），剪輯專案存在 Editkin 裡：打開 Editkin，按「開啟專案」選它，就能繼續改。
- VA 舊路線用 Python 直接輸出的片（v0.25.0 以前），沒有可以再改的專案檔；把原始素材放進 Editkin 重新剪就好。
- 你的素材和成片都還在原本的資料夾，移除 VA 不會動到它們。

## 移除

**當初用 `install_or_upgrade.py` 安裝的人，跑一次更新就好**：在 Kit 資料夾執行

```bash
python install_or_upgrade.py --install-root . --apply --install-skill
```

它會把 VA 的程式全部移除（備份在 `.video-autopilot/backups`），並把 Codex 的 `video-autopilot` skill 換成退休公告；
你的影片、設定（`videos/`、`profiles/`、`config.py` 等）不會動。跑完後再重新開啟你的 AI。
設了排程自動更新（`release_manager.py auto`）的人，下次自動更新時 Kit 資料夾也會自動換成退休版（一樣先備份、影片和設定不動），
但排程更新不會動 skill 資料夾，也會把更新程式一起移除：請照下面把 `video-autopilot` skill 資料夾刪掉。

**其他人，或想完全刪掉**：刪掉 `video-autopilot` 這個 skill 資料夾，再重新開啟你的 AI：

| 你用的 AI | 資料夾位置 |
| --- | --- |
| Codex | Windows：`%USERPROFILE%\.codex\skills\video-autopilot\`；Mac／Linux：`~/.codex/skills/video-autopilot/`（有設 `CODEX_HOME` 的話在 `$CODEX_HOME/skills/video-autopilot/`） |
| Claude Code | Windows：`%USERPROFILE%\.claude\skills\video-autopilot\`；Mac／Linux：`~/.claude/skills/video-autopilot/`；放在專案裡的話是專案的 `.claude/skills/video-autopilot/` |
| 其他 AI | 你當初把 `video-autopilot` 資料夾複製過去的 skills 資料夾 |

- 如果你設過環境變數 `EDITKIN_VIDEO_AUTOPILOT_SKILL`，或在 `editkin` 的 MCP 設定裡加過
  `EDITKIN_MCP_PROFILE` = `va`，把它們刪掉，再到 Editkin 重新連一次 AI。
- VA Kit 本身的資料夾（有 `src/`、`scripts/` 的那個）也可以刪；裡面如果放了你自己的影片或設定
  （例如 `videos/`、`profiles/`、`config.py`），先搬出來再刪。

## 舊版本

舊版（v0.28.1 和更早）的標籤和 Release 都還留著，要的人還拿得到，但不再維護、不再修問題，也不建議再用。
v0.29.0 拿掉了所有程式（Python、MCP 伺服器、工作流程合約、知識庫、範本），只留這份說明、
[CHANGELOG](CHANGELOG.md) 和一個退休公告版的 [skill](codex-skill/video-autopilot/SKILL.md)。

## 授權

MIT，見 [LICENSE](LICENSE)。
