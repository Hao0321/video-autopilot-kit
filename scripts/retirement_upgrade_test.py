#!/usr/bin/env python3
"""End-to-end proof: a real v0.28.1 install updated by its own updater ends as the retirement shell.

Everything happens in a temporary folder with its own home folder, so no real
skill or install on this computer is read or changed:

1. install the v0.28.1 release zip with its own install_or_upgrade.py and sync
   its Codex skill into the temporary home;
2. add user files the updater must never touch (videos, profiles, config.py);
3. build this repository's release (scripts/build_retired_release.py) and point
   a local update channel at it;
4. the scheduled path (release_manager.py auto, on a copy of the install) must
   retire the install by itself (owner decision 2026-12-02): only the
   retirement files, no Video Autopilot program file, old files backed up, user
   and workspace files unchanged. The old auto command never syncs skills, so
   the Codex skill folder stays as it was; the test pins that too;
5. the explicit path (install_or_upgrade.py --apply --install-skill) must do the
   same and also turn the skill folder into the retirement SKILL.md only.

  python scripts/retirement_upgrade_test.py --old-zip video-autopilot-kit-v0.28.1.zip --old-sha256 HEX
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = "codex-skill/video-autopilot/SKILL.md"
USER_FILES = {
    "videos/demo/clip-notes.txt": "my own video notes\n",
    "profiles/me.json": "{\"name\": \"synthetic user\"}\n",
    "config.py": "OUTPUT_FOLDER = 'synthetic'\n",
}


def _run(arguments: list, env: dict, cwd: Path) -> dict:
    completed = subprocess.run(
        [sys.executable, *arguments], cwd=cwd, env=env, capture_output=True,
        text=True, encoding="utf-8", errors="replace", timeout=600,
    )
    try:
        result = json.loads(completed.stdout)
    except ValueError:
        raise AssertionError("updater output is not JSON (exit %d): %s %s" % (
            completed.returncode, completed.stdout[-2000:], completed.stderr[-2000:])) from None
    result["_exit"] = completed.returncode
    return result


def _files(root: Path) -> set:
    return {
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }


def _lf(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")


def _build_module():
    spec = importlib.util.spec_from_file_location("_retired_release_build", HERE / "build_retired_release.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _assert_retired(root: Path, result: dict, release_files: set, workspace: dict, version: str) -> set:
    """The install holds the retirement files, the user's files and nothing else from VA."""
    remaining = {path for path in _files(root) if not path.startswith(".video-autopilot/")}
    expected = release_files | set(USER_FILES) | set(workspace)
    assert remaining == expected, sorted(remaining ^ expected)
    leftover_python = sorted(path for path in remaining if path.endswith(".py") and path not in USER_FILES)
    assert not leftover_python, leftover_python
    for relative, text in USER_FILES.items():
        assert (root / relative).read_text(encoding="utf-8") == text, relative
    for relative, data in workspace.items():
        assert _lf(root / relative) == data, "workspace file changed"
    state = json.loads((root / ".video-autopilot" / "install-state.json").read_text(encoding="utf-8"))
    assert state["version"] == version and set(state["managed_files"]) == release_files, state
    backups = root / ".video-autopilot" / "backups" / result["transaction"] / "files"
    assert (backups / "src" / "release_manager.py").is_file(), "old program files were not backed up"
    return remaining


def run(old_zip: Path, old_sha256: str, repository: Path, work: Path) -> dict:
    payload = old_zip.read_bytes()
    if hashlib.sha256(payload).hexdigest() != old_sha256.lower():
        raise AssertionError("old release zip does not match the pinned SHA-256")
    with zipfile.ZipFile(old_zip) as package:
        old_version = json.loads(package.read("release-index.json"))["version"]
        bootstrap = work / "bootstrap"
        bootstrap.mkdir(parents=True)
        (bootstrap / "install_or_upgrade.py").write_bytes(package.read("install_or_upgrade.py"))
    home, install = work / "home", work / "install"
    home.mkdir()
    install.mkdir()
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), PYTHONDONTWRITEBYTECODE="1")
    env.pop("CODEX_HOME", None)
    probe = subprocess.run([sys.executable, "-c", "from pathlib import Path; print(Path.home())"],
                           env=env, capture_output=True, text=True, check=True)
    if Path(probe.stdout.strip()).resolve() != home.resolve():
        raise AssertionError("refusing to run: the updater would see the real home folder")
    skill_dir = home / ".codex" / "skills" / "video-autopilot"

    old_channel = work / "old-channel.json"
    old_channel.write_text(json.dumps({"schema_version": 1, "project_id": "video-autopilot-kit", "latest": {
        "version": old_version, "url": str(old_zip.resolve()), "sha256": old_sha256.lower()}}), encoding="utf-8")
    installed = _run([str(bootstrap / "install_or_upgrade.py"), "--channel", str(old_channel),
                      "--install-root", str(install), "--apply", "--install-skill"], env, work)
    assert installed["status"] == "UPDATED" and installed["to"] == old_version, installed
    assert installed["codex_skill"]["status"] == "SYNCED", installed
    old_managed = set(json.loads((install / ".video-autopilot" / "install-state.json").read_text(
        encoding="utf-8"))["managed_files"])
    old_python = sorted(path for path in old_managed if path.endswith(".py"))
    old_skill_files = _files(skill_dir)
    assert "src/release_manager.py" in old_managed and len(old_python) > 50, len(old_python)
    assert any(name.endswith(".py") for name in old_skill_files), old_skill_files
    # The old installer's workspace migration also wrote workspace files (the
    # publish hub). They belong to the user's workspace, not to the updater:
    # the update must leave them exactly as they are.
    workspace = {
        relative: _lf(install / relative) for relative in _files(install)
        if relative not in old_managed and not relative.startswith(".video-autopilot/")
    }
    for relative, text in USER_FILES.items():
        target = install / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")

    dist = work / "dist"
    built = _build_module().build(repository, dist)
    new_channel = dist / "release-channel.json"
    new_version = json.loads(new_channel.read_text(encoding="utf-8"))["latest"]["version"]

    checked = _run([str(install / "install_or_upgrade.py"), "--channel", str(new_channel),
                    "--install-root", str(install), "--check"], env, work)
    assert checked["status"] == "UPDATE_AVAILABLE" and checked["latest"] == new_version, checked

    release_files = set(_build_module()._manifest(repository)["managed_include"])
    scheduled_root = work / "install-scheduled"
    shutil.copytree(install, scheduled_root)
    skill_before = {relative: (skill_dir / relative).read_bytes() for relative in _files(skill_dir)}
    scheduled = _run([str(scheduled_root / "src" / "release_manager.py"), "auto", "--channel", str(new_channel),
                      "--install-root", str(scheduled_root), "--max-age-hours", "0"], env, work)
    assert scheduled["status"] == "UPDATED" and scheduled["from"] == old_version \
        and scheduled["to"] == new_version, scheduled
    _assert_retired(scheduled_root, scheduled, release_files, workspace, new_version)
    skill_after = {relative: (skill_dir / relative).read_bytes() for relative in _files(skill_dir)}
    assert skill_after == skill_before, "the scheduled update changed the Codex skill folder"

    updated = _run([str(install / "install_or_upgrade.py"), "--channel", str(new_channel),
                    "--install-root", str(install), "--apply", "--install-skill"], env, work)
    assert updated["status"] == "UPDATED" and updated["from"] == old_version and updated["to"] == new_version, updated
    assert updated["codex_skill"]["status"] == "SYNCED", updated

    remaining = _assert_retired(install, updated, release_files, workspace, new_version)

    skill_files = _files(skill_dir)
    assert skill_files == {"SKILL.md", ".video-autopilot-skill.json"}, sorted(skill_files)
    assert _lf(skill_dir / "SKILL.md") == _lf(repository / SKILL), "installed skill is not the retirement notice"
    marker = json.loads((skill_dir / ".video-autopilot-skill.json").read_text(encoding="utf-8"))
    assert marker["version"] == new_version and marker["managed_files"] == ["SKILL.md"], marker
    return {
        "status": "GREEN",
        "from": old_version,
        "to": new_version,
        "new_release_sha256": built["sha256"],
        "old_managed_files": len(old_managed),
        "old_python_files_removed": len(old_python),
        "old_skill_files": len(old_skill_files),
        "install_files_after": sorted(remaining - set(workspace)),
        "workspace_files_unchanged": len(workspace),
        "skill_files_after": sorted(skill_files),
        "scheduled_update": scheduled["status"],
        "scheduled_update_skill_folder": "unchanged (the old auto command never syncs skills)",
        "user_files_unchanged": sorted(USER_FILES),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Upgrade a real old install to the retirement shell")
    parser.add_argument("--old-zip", type=Path, required=True)
    parser.add_argument("--old-sha256", required=True)
    parser.add_argument("--repository", type=Path, default=HERE.parent)
    parser.add_argument("--keep", type=Path, help="work in this new folder and keep it for inspection")
    args = parser.parse_args()
    if args.keep is not None:
        args.keep.mkdir(parents=True, exist_ok=False)
        result = run(args.old_zip.resolve(), args.old_sha256, args.repository.resolve(), args.keep.resolve())
    else:
        with tempfile.TemporaryDirectory(prefix="retirement-upgrade-") as temporary:
            result = run(args.old_zip.resolve(), args.old_sha256, args.repository.resolve(), Path(temporary))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    print("RETIREMENT UPGRADE GREEN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
