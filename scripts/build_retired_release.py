#!/usr/bin/env python3
"""Build the retirement release in the format the old updater accepts.

Installs of v0.28.1 and earlier update through their own updater
(install_or_upgrade.py / src/release_manager.py). It reads
releases/latest/download/release-channel.json, downloads the zip it names,
checks the zip's SHA-256 and its release-index.json, and then replaces the
files it manages with the files in the zip, removing managed files the new
release no longer has. This script writes exactly that format, so an old
install that runs its updater ends as the retirement shell. It uses the
standard library only and is a repository tool: it is not in the zip.

  python scripts/build_retired_release.py --dist DIR [--base-url URL]
  python scripts/build_retired_release.py --check   # build twice, compare, verify
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

PROJECT_ID = "video-autopilot-kit"
INDEX = "release-index.json"
ZIP_TIME = (2020, 1, 1, 0, 0, 0)
RELEASE_NOTES = "https://github.com/Hao0321/video-autopilot-kit/releases/tag/v%s"


def _payload(path: Path) -> bytes:
    """Release text is UTF-8 with LF endings, whatever the checkout used."""
    text = path.read_bytes().decode("utf-8-sig")
    return text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def _manifest(root: Path) -> dict:
    return json.loads((root / "release-manifest.json").read_text(encoding="utf-8-sig"))


def _members(root: Path, manifest: dict) -> dict:
    members = {}
    for relative in manifest["managed_include"]:
        if relative != PurePosixPath(relative).as_posix() or any(ch in relative for ch in "*?[") \
                or relative.startswith(("/", "../")) or relative == INDEX:
            raise ValueError("managed_include must list exact repository paths")
        path = root / relative
        if path.is_symlink() or not path.is_file():
            raise ValueError("managed file is missing: " + relative)
        members[relative] = _payload(path)
    return members


def _dumps(data: dict) -> bytes:
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def build(root: Path, dist: Path, base_url: str | None = None) -> dict:
    root = root.resolve(strict=True)
    manifest = _manifest(root)
    version = manifest["version"]
    if manifest.get("project_id") != PROJECT_ID or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("release-manifest.json is not this project's")
    members = _members(root, manifest)
    index = {
        "schema_version": 1,
        "project_id": PROJECT_ID,
        "version": version,
        "generated_at": manifest["release_date"],
        "files": [
            {"path": relative, "sha256": hashlib.sha256(data).hexdigest(), "size": len(data)}
            for relative, data in sorted(members.items())
        ],
    }
    members[INDEX] = _dumps(index)
    name = "video-autopilot-kit-v%s.zip" % version
    dist.mkdir(parents=True, exist_ok=True)
    archive = dist / name
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for relative in sorted(members):
            info = zipfile.ZipInfo(relative, date_time=ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            out.writestr(info, members[relative])
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (dist / (name + ".sha256")).write_text(digest + "  " + name + "\n", encoding="ascii")
    channel = {
        "schema_version": 1,
        "project_id": PROJECT_ID,
        "latest": {
            "version": version,
            "url": (base_url.rstrip("/") + "/" + name) if base_url else name,
            "sha256": digest,
            "release_notes": RELEASE_NOTES % version,
        },
    }
    (dist / "release-channel.json").write_bytes(_dumps(channel))
    verify(archive, digest)
    return {"archive": str(archive), "sha256": digest, "files": len(members)}


def verify(archive: Path, digest: str) -> None:
    """The checks the old updater makes before it changes anything."""
    data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise AssertionError("archive hash mismatch")
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        infos = package.infolist()
        names = [info.filename for info in infos]
        if any(info.is_dir() for info in infos) or len(set(n.casefold() for n in names)) != len(names):
            raise AssertionError("directory or duplicate zip member")
        index = json.loads(package.read(INDEX))
        indexed = {row["path"]: row for row in index["files"]}
        if index.get("project_id") != PROJECT_ID or set(names) != set(indexed) | {INDEX}:
            raise AssertionError("zip members do not match the release index")
        for relative, row in indexed.items():
            payload = package.read(relative)
            if len(payload) != row["size"] or hashlib.sha256(payload).hexdigest() != row["sha256"]:
                raise AssertionError("indexed payload mismatch")
        manifest = json.loads(package.read("release-manifest.json"))
        skill = manifest["codex_skill"]["source"].rstrip("/") + "/SKILL.md"
        if (
            manifest["version"] != index["version"]
            or not isinstance(manifest["protected_globs"], list)
            or not {"minimum", "maximum_exclusive"} <= set(manifest["compatibility"])
            or skill not in indexed
            or manifest["codex_skill"].get("materialize_from", {}) != {}
            or any(relative.endswith(".py") for relative in indexed)
        ):
            raise AssertionError("release manifest is not installable as a retirement shell")


def check(root: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="retired-release-") as temporary:
        first = build(root, Path(temporary) / "a")
        second = build(root, Path(temporary) / "b")
        if Path(first["archive"]).read_bytes() != Path(second["archive"]).read_bytes():
            raise AssertionError("release zip is not reproducible")
    print("RETIRED RELEASE BUILD GREEN: %d members, sha256 %s" % (first["files"], first["sha256"]))


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the retirement release zip and update channel")
    parser.add_argument("--repository", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--dist", type=Path)
    parser.add_argument("--base-url")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        check(args.repository)
    if args.dist is not None:
        print(json.dumps(build(args.repository, args.dist, args.base_url), indent=2))
    if not args.check and args.dist is None:
        parser.error("use --check and/or --dist DIR")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
