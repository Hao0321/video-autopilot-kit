# 參與 video-autopilot-kit

這個專案已在 2026-11-19 退休（見 [README](../README.md)），不再接受新功能或修正。剪片請改用
[Editkin](https://github.com/Hao0321/Editkin/releases/latest)。

- 安全問題仍請依 [安全政策](SECURITY.md) 私密回報。
- 這裡只剩退休說明，以及讓舊安裝用自己的更新程式換成退休版的發版工具。改動只限讓退休說明更清楚、更正確，而且必須通過：

```bash
python scripts/public_privacy_gate.py --self-test --repository .
python scripts/retired_kit_gate.py --self-test --repository .
python scripts/build_retired_release.py --check
python scripts/retirement_upgrade_test.py --old-zip <v0.28.1 release zip> --old-sha256 <its SHA-256>
```

本儲存庫使用 [MIT 授權](../LICENSE)。

---

This project was retired on 2026-11-19 and no longer accepts features or fixes; use Editkin instead. Report security
issues privately as described in [SECURITY.md](SECURITY.md). Changes are limited to keeping the retirement notice clear
and correct, and must pass the checks above.
