#!/usr/bin/env python3
"""Retirement-shell gate for video-autopilot-kit (v0.29.0 and later).

Video Autopilot was retired on 2026-11-19. This gate keeps the public tree a
retirement shell, so that no AI assistant is led back to the old workflow:

* only the listed retirement files exist (no runnable code, no knowledge base,
  no templates); the skill folder holds SKILL.md and nothing else;
* the skill's front matter is exactly the retired name and description, with no
  editing trigger words, and the skill gives no runnable instruction;
* both READMEs open with the retirement notice, and the version in
  release-manifest.json, CHANGELOG.md and the READMEs agree;
* every file outside the two privacy implementations passes the private-shape
  checks the retired sync sanitizer applied to synced files, and every
  user-facing file passes its maintainer-identity check (public repository URLs
  are allowed). Before v0.29.0 those checks covered synced files only.

Findings print rule labels and counts only, never file contents, and only
paths from the allowlist itself, so private-shaped names never reach CI logs.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


RETIRED_DESCRIPTION = (
    "\u5df2\u9000\u4f11\uff082026-11-19\uff09\u3002\u526a\u7247\u8acb\u6539\u7528 Editkin"
    "\uff1b\u4e0d\u8981\u518d\u7528\u9019\u500b skill\u3002"
)
SKILL = "codex-skill/video-autopilot/SKILL.md"
MANIFEST = "release-manifest.json"
RELEASE_FILES = ("LICENSE", "README.md", "README.en.md", "CHANGELOG.md", MANIFEST, SKILL)
# Repository tools that build and prove the retirement release; not in the zip.
RELEASE_TOOLS = frozenset({
    "scripts/build_retired_release.py",
    "scripts/retirement_upgrade_test.py",
})
# User data the old updater must never replace or remove.
USER_DATA_GLOBS = frozenset({
    "config.py", "profiles/**", "projects/**", "data/**", "videos/**", "assets/**",
    "channel_state.json", "outcomes/**", ".video-autopilot/**",
})
PRIVACY_IMPLEMENTATIONS = frozenset({
    "scripts/public_privacy_gate.py",
    "scripts/retired_kit_gate.py",
})
# Repository governance names the owner's public GitHub handle on purpose
# (code owner, licence holder, security contact); it was never in scope of the
# identity check and stays out of it.
GOVERNANCE = frozenset({
    "LICENSE",
    ".github/CODEOWNERS",
    ".github/COLLABORATION.md",
    ".github/SECURITY.md",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/task.yml",
})
ALLOWED_FILES = frozenset({
    ".gitignore",
    "LICENSE",
    "README.md",
    "README.en.md",
    "CHANGELOG.md",
    MANIFEST,
    "audit.config.json",
    SKILL,
    ".github/CODEOWNERS",
    ".github/COLLABORATION.md",
    ".github/CONTRIBUTING.md",
    ".github/ISSUE_TEMPLATE/config.yml",
    ".github/ISSUE_TEMPLATE/task.yml",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/SECURITY.md",
    ".github/workflows/ci.yml",
    ".github/workflows/release.yml",
}) | PRIVACY_IMPLEMENTATIONS | RELEASE_TOOLS
SKIPPED_DIRECTORIES = frozenset({".git", "__pycache__"})
NOTICE_LINES = 12
NOTICE_ZH = "\u5df2\u5728 2026-11-19 \u9000\u4f11"
NOTICE_EN = "was retired on 2026-11-19"

# SHA-256 of the maintainer identity tokens, as stored by the retired sync
# sanitizer: the values themselves are not kept in this file.
_IDENTITY_DIGESTS = frozenset({
    "11c37e60e9124b0c55788eab3faf8955165c4d348fbff040200176e3beaa1778",
    "627f99a6fdfb53953c9edee95c030c33bef3ab488c62a0355e244021c0af10f4",
})
# A script file or an interpreter command line; naming the language is fine.
_RUNNABLE_REFERENCE = re.compile(
    r"(?i)\.(?:py|pyw|sh|ps1|bat|cmd)\b|\bpython[0-9.]*(?:\.exe)?\s+(?:-[A-Za-z]|[\w./\\-]+\.py\b)")
_PUBLIC_REPOSITORY_URL = re.compile(r"https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+")

# The structural private-shape blockers of the retired sync sanitizer
# (scripts/public_privacy_sanitizer.py up to v0.28.1), unchanged, now applied to
# every file instead of synced files only.
_STRUCTURAL_BLOCKERS = (
    re.compile("\u9577\u7247" r"0[1-9]|(?i:\blongform0[1-9]\b|\breference_impl_longform0[1-9]\b)"),
    re.compile(r"\b\d+\s*" "\u5f35(?:\u79c1\u4eba|\u4f7f\u7528\u8005)?(?:\u8996\u89ba)?\u53c3\u8003(?:\u5716)?"),
    re.compile(r"(?i)\bcreator.{0,80}(?:AVP|CTR).{0,40}\d+(?:\.\d+)?%"),
    re.compile(r"`[A-Za-z]:\\[^`\r\n]+`"),
    re.compile(
        r"20\d{2}[-/.]\d{2}[-/.]\d{2}[^\r\n]{0,80}"
        r"[\u300c\u300e\"'][^\r\n]{1,120}[\u300d\u300f\"']"
        r"[^\r\n]{0,80}(?:\u56de\u994b|feedback)",
        re.I,
    ),
    re.compile(
        r"(?m)^(?=[^\r\n]*(?:\u5be6\u6e2c|measured|outcome|result))"
        r"(?=[^\r\n]*GPS)(?=[^\r\n]*\d+(?:\.\d+)?\s*%\s*coverage\b)[^\r\n]*$",
        re.I,
    ),
    re.compile(
        r"(?m)^[ \t]*#(?!#)(?=[^\r\n]*(?:creator|user|\u7528\u6236))"
        r"(?=[^\r\n]*(?:\u56de\u994b|\u6279\u8a55|challenge|\u9435\u5247|\u5acc))"
        r"(?=[^\r\n]*[\u300c\u300e\"'][^\r\n]+[\u300d\u300f\"'])[^\r\n]*$",
        re.I,
    ),
    re.compile(
        r"(?m)^#[^\r\n]*20\d{2}[-/.]\d{2}[-/.]\d{2}[^\r\n]*"
        r"(?:creator|user|\u7528\u6236)[^\r\n]*(?:\u5acc|\u6279\u8a55|feedback)[^\r\n]*$",
        re.I,
    ),
    re.compile(
        r"(?m)^#[^\r\n]*(?:\u5be6\u6e2c|measured)[^\r\n]*\d+\s*"
        r"(?:\u652f|clips?)[^\r\n]*(?:\u4e2d\u62db|affected|failed)[^\r\n]*$",
        re.I,
    ),
    re.compile(r"(?m)^>\s*(?:\u8d77\u56e0|\u6839\u56e0\u8a3a\u65b7|\u5e02\u9762\u5be6\u6e2c\u6a23\u672c)\s*[\uff1a:].*$"),
    re.compile(
        r"20\d{2}[-/.]\d{2}[-/.]\d{2}[^\r\n]{0,60}"
        r"(?:creator|user|\u4f7f\u7528\u8005|\u7528\u6236)\s*[\u300c\u300e]",
        re.I,
    ),
    re.compile(
        r"[\u4e00-\u9fff]{1,4}[\u5e02\u7e23][\u4e00-\u9fff]{1,4}[\u5340\u9109\u93ae\u5e02]"
        r"[\u4e00-\u9fff]{1,8}[\u8def\u8857\u9053](?:[\u4e00-\u9fff0-9]+\u6bb5)?"
        r"(?:\d+\u5df7)?(?:\d+\u5f04)?\d+\u865f"
    ),
)


def _lf(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _front_matter(text: str):
    match = re.match(r"\A---\n(.*?)\n---\n", _lf(text), re.S)
    if not match:
        return None
    fields = {}
    for line in match.group(1).split("\n"):
        key, separator, value = line.partition(":")
        if not separator or not key.strip() or key != key.strip():
            return None
        fields[key] = value.strip()
    return fields


def _identity_token_present(text: str) -> bool:
    scrubbed = _PUBLIC_REPOSITORY_URL.sub("https://github.com/PUBLIC/REPOSITORY", text)
    return any(
        hashlib.sha256(match.group(0).encode("utf-8")).hexdigest() in _IDENTITY_DIGESTS
        for match in re.finditer(r"\b[A-Za-z][A-Za-z0-9]*\b", scrubbed)
    )


def _head(text: str) -> str:
    return "\n".join(_lf(text).split("\n")[:NOTICE_LINES])


def _version(value: object):
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", str(value or ""))
    return tuple(int(part) for part in match.groups()) if match else None


def _old_updater_contract(manifest: dict) -> bool:
    """What an old install's updater reads from this manifest when it updates.

    The skill source holds SKILL.md only (no materialized Python), user data is
    protected, the version is inside the compatibility window, and there is no
    auto-update policy that would make a retired install check again by itself.
    Migrations (owner decision 2026-12-02): an install the updater already
    manages (a recorded version) retires on a scheduled update too, so its
    migration is automatic and the versioned window covers every release since
    0.3.0; an unversioned folder still needs one explicit run, so a scheduled
    update stops there and shows the retirement notes.
    """
    skill = manifest.get("codex_skill")
    policy = manifest.get("compatibility")
    migrations = manifest.get("migrations")
    version = _version(manifest.get("version"))
    if not (isinstance(skill, dict) and isinstance(policy, dict) and isinstance(migrations, list)):
        return False
    minimum, maximum = _version(policy.get("minimum")), _version(policy.get("maximum_exclusive"))
    return (
        skill.get("source") == SKILL.rsplit("/", 1)[0]
        and not skill.get("materialize_from")
        and "auto_update" not in manifest
        and USER_DATA_GLOBS <= set(manifest.get("protected_globs") or ())
        and minimum is not None and maximum is not None and minimum <= version < maximum
        and bool(migrations)
        and any(
            isinstance(row, dict) and row.get("automatic") is True
            and _version(row.get("from_minimum")) == _version(policy.get("minimum"))
            and _version(row.get("from_maximum_exclusive")) == version
            for row in migrations
        )
        and all(
            isinstance(row, dict)
            and row.get("automatic") is (row.get("from") != "unversioned")
            and row.get("idempotent") is True
            and NOTICE_EN in str(row.get("notes", ""))
            and _version(row.get("target_minimum")) is not None
            and _version(row.get("target_minimum")) <= version < (_version(row.get("target_maximum_exclusive")) or (0,))
            for row in migrations
        )
    )


def tree_findings(files: dict) -> list:
    """Return finding labels for a {relative path: text or None} tree.

    ``None`` marks a file that is not UTF-8 text.
    """
    findings: list = []
    unexpected = [path for path in files if path not in ALLOWED_FILES]
    if unexpected:
        findings.append(f"unexpected-file x{len(unexpected)}")
    for path in sorted(ALLOWED_FILES - set(files)):
        findings.append(f"missing-file {path}")
    for path, text in sorted(files.items()):
        if path not in ALLOWED_FILES:
            continue
        if text is None:
            findings.append(f"not-utf8-text {path}")
            continue
        text = _lf(text)
        if path not in PRIVACY_IMPLEMENTATIONS:
            if any(pattern.search(text) for pattern in _STRUCTURAL_BLOCKERS):
                findings.append(f"structural-private-shape {path}")
            if path not in GOVERNANCE and _identity_token_present(text):
                findings.append(f"maintainer-identity-token {path}")
    skill = files.get(SKILL)
    if isinstance(skill, str):
        fields = _front_matter(skill)
        if fields != {"name": "video-autopilot", "description": RETIRED_DESCRIPTION}:
            findings.append("skill-front-matter-not-retired")
        if "```" in skill or _RUNNABLE_REFERENCE.search(skill):
            findings.append("skill-runnable-instruction")
    manifest_text = files.get(MANIFEST)
    version = None
    if isinstance(manifest_text, str):
        try:
            manifest = json.loads(manifest_text)
        except ValueError:
            manifest = None
        if (
            not isinstance(manifest, dict)
            or manifest.get("status") != "retired"
            or not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", "")))
            or tuple(manifest.get("managed_include") or ()) != RELEASE_FILES
        ):
            findings.append("release-manifest-not-retired")
        else:
            version = manifest["version"]
            if not _old_updater_contract(manifest):
                findings.append("release-manifest-not-installable-by-old-updater")
    if version is not None:
        changelog = files.get("CHANGELOG.md")
        if not isinstance(changelog, str) or not _lf(changelog).startswith(f"## v{version} \u2014 "):
            findings.append("version-drift CHANGELOG.md")
        for readme in ("README.md", "README.en.md"):
            text = files.get(readme)
            if not isinstance(text, str) or f"Current version: v{version}" not in text:
                findings.append(f"version-drift {readme}")
    readme_zh, readme_en = files.get("README.md"), files.get("README.en.md")
    if not (isinstance(readme_zh, str) and NOTICE_ZH in _head(readme_zh) and NOTICE_EN in _head(readme_zh)):
        findings.append("retirement-notice README.md")
    if not (isinstance(readme_en, str) and NOTICE_EN in _head(readme_en)):
        findings.append("retirement-notice README.en.md")
    return findings


def read_tree(root: Path) -> dict:
    files: dict = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        if any(part in SKIPPED_DIRECTORIES for part in relative.parts):
            continue
        if path.is_symlink():
            files[relative.as_posix()] = None
            continue
        if not path.is_file():
            continue
        try:
            files[relative.as_posix()] = path.read_text(encoding="utf-8-sig")
        except UnicodeDecodeError:
            files[relative.as_posix()] = None
    return files


def _valid_manifest() -> dict:
    return {
        "version": "9.9.9", "status": "retired", "managed_include": list(RELEASE_FILES),
        "protected_globs": sorted(USER_DATA_GLOBS),
        "compatibility": {"minimum": "0.3.0", "maximum_exclusive": "9.10.0"},
        "migrations": [{
            "from": "unversioned",
            "target_minimum": "9.9.9", "target_maximum_exclusive": "9.10.0",
            "idempotent": True, "automatic": False, "notes": "Video Autopilot " + NOTICE_EN,
        }, {
            "from_minimum": "0.3.0", "from_maximum_exclusive": "9.9.9",
            "target_minimum": "9.9.9", "target_maximum_exclusive": "9.10.0",
            "idempotent": True, "automatic": True, "notes": "Video Autopilot " + NOTICE_EN,
        }],
        "codex_skill": {"source": "codex-skill/video-autopilot"},
    }


def _valid_fixture() -> dict:
    files = {path: "placeholder\n" for path in ALLOWED_FILES}
    files[SKILL] = (
        "---\nname: video-autopilot\ndescription: " + RETIRED_DESCRIPTION + "\n---\n\n"
        "# Retired\n\nUse Editkin: https://github.com/example/Editkin/releases/latest\n"
    )
    files[MANIFEST] = json.dumps(_valid_manifest())
    files["CHANGELOG.md"] = "## v9.9.9 \u2014 2099-01-01\n\nRetired.\n"
    files["README.md"] = (
        "# kit\n\n> " + NOTICE_ZH + "\n> Video Autopilot " + NOTICE_EN + "\n\nCurrent version: v9.9.9\n"
    )
    files["README.en.md"] = "# kit\n\n> Video Autopilot " + NOTICE_EN + "\n\nCurrent version: v9.9.9\n"
    return files


def _expect(files: dict, label: str) -> None:
    findings = tree_findings(files)
    assert any(item.startswith(label) for item in findings), (label, findings)


def self_test() -> None:
    joined = "".join
    valid = _valid_fixture()
    assert tree_findings(valid) == [], tree_findings(valid)

    extra = dict(valid, **{"src/runner.py": "print(1)\n"})
    _expect(extra, "unexpected-file")
    nested = dict(valid, **{"codex-skill/video-autopilot/references/flow.md": "x\n"})
    _expect(nested, "unexpected-file")
    missing = dict(valid)
    del missing[".github/workflows/ci.yml"]
    _expect(missing, "missing-file")
    binary = dict(valid, **{"README.md": None})
    _expect(binary, "not-utf8-text")

    trigger = dict(valid)
    trigger[SKILL] = valid[SKILL].replace(
        RETIRED_DESCRIPTION, "Plan, build and review long-form videos, Shorts and Reels.")
    _expect(trigger, "skill-front-matter-not-retired")
    appended = dict(valid)
    appended[SKILL] = valid[SKILL].replace(RETIRED_DESCRIPTION, RETIRED_DESCRIPTION + " Shorts")
    _expect(appended, "skill-front-matter-not-retired")
    extra_key = dict(valid)
    extra_key[SKILL] = valid[SKILL].replace("---\n\n", "triggers: shorts\n---\n\n", 1)
    _expect(extra_key, "skill-front-matter-not-retired")
    for runnable in ("Run `pyth" "on src/workflow.py`.\n", "```\nrun\n```\n",
                     "Then pyth" "on3 -m autopilot plan.\n", "Open workflow_contract.p" "y first.\n"):
        command = dict(valid)
        command[SKILL] = valid[SKILL] + runnable
        _expect(command, "skill-runnable-instruction")
    mention = dict(valid)
    mention[SKILL] = valid[SKILL] + "Do not run its Pyth" "on any more.\n"
    assert tree_findings(mention) == [], tree_findings(mention)

    not_retired = dict(valid)
    not_retired[MANIFEST] = json.dumps({"version": "9.9.9", "managed_include": list(RELEASE_FILES)})
    _expect(not_retired, "release-manifest-not-retired")
    wider = dict(valid)
    wider[MANIFEST] = json.dumps(dict(_valid_manifest(), managed_include=list(RELEASE_FILES) + ["src/**"]))
    _expect(wider, "release-manifest-not-retired")
    breaks_updater = (
        {"codex_skill": {"source": "codex-skill/video-autopilot",
                         "materialize_from": {"workflow_contract.py": "src/workflow_contract.py"}}},
        {"auto_update": {"channel": "https://example.invalid/release-channel.json"}},
        {"protected_globs": ["config.py"]},
        {"compatibility": {"minimum": "0.3.0", "maximum_exclusive": "9.9.9"}},
        {"migrations": []},
        # A scheduled update of a managed install must retire it (owner decision 2026-12-02).
        {"migrations": [_valid_manifest()["migrations"][0],
                        dict(_valid_manifest()["migrations"][1], automatic=False)]},
        {"migrations": [_valid_manifest()["migrations"][0]]},
        {"migrations": [_valid_manifest()["migrations"][0],
                        dict(_valid_manifest()["migrations"][1], from_minimum="0.25.0")]},
        # An unversioned folder still needs one explicit run.
        {"migrations": [dict(_valid_manifest()["migrations"][0], automatic=True),
                        _valid_manifest()["migrations"][1]]},
        {"migrations": [_valid_manifest()["migrations"][0],
                        dict(_valid_manifest()["migrations"][1], notes="Update available.")]},
    )
    for change in breaks_updater:
        broken = dict(valid)
        broken[MANIFEST] = json.dumps(dict(_valid_manifest(), **change))
        _expect(broken, "release-manifest-not-installable-by-old-updater")
    without_tools = dict(valid)
    del without_tools["scripts/retirement_upgrade_test.py"]
    _expect(without_tools, "missing-file")
    drift = dict(valid)
    drift["CHANGELOG.md"] = "## v9.9.8 \u2014 2099-01-01\n"
    _expect(drift, "version-drift CHANGELOG.md")
    readme_drift = dict(valid)
    readme_drift["README.en.md"] = valid["README.en.md"].replace("v9.9.9", "v9.9.8")
    _expect(readme_drift, "version-drift README.en.md")
    buried = dict(valid)
    buried["README.md"] = "# kit\n" + "\n" * NOTICE_LINES + valid["README.md"]
    _expect(buried, "retirement-notice README.md")

    shapes = (
        joined(("\u5408\u6210\u5e02\u5408\u6210\u5340", "\u5408\u6210\u8def", "12\u865f")),
        joined(("Local long", "form03 notes")),
        joined(("The creator report: A", "VP 41.2%")),
        joined(("2099-03-04 note: user ", "\u300c", "synthetic", "\u300d")),
        joined(("`", "Q:", "\\", "private\\file.txt`")),
    )
    for shape in shapes:
        leaked = dict(valid)
        leaked["CHANGELOG.md"] = valid["CHANGELOG.md"] + shape + "\n"
        _expect(leaked, "structural-private-shape")
    governance_shape = dict(valid, **{".github/SECURITY.md": shapes[0] + "\n"})
    _expect(governance_shape, "structural-private-shape")

    handle = joined(("Hao", "0321"))
    identity = dict(valid)
    identity["README.en.md"] = valid["README.en.md"] + "Made by " + handle + ".\n"
    _expect(identity, "maintainer-identity-token")
    public_url = dict(valid)
    public_url["README.en.md"] = (
        valid["README.en.md"] + "See https://github.com/" + handle + "/Editkin/releases/latest\n")
    assert tree_findings(public_url) == [], tree_findings(public_url)
    owner = dict(valid, **{".github/CODEOWNERS": "* @" + handle + "\n"})
    assert tree_findings(owner) == [], tree_findings(owner)
    print("RETIRED KIT GATE SELFTEST GREEN: 38 fixtures")


def main() -> int:
    parser = argparse.ArgumentParser(description="Keep the retired kit a retirement shell")
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--repository", type=Path)
    args = parser.parse_args()
    if not args.self_test and args.repository is None:
        parser.error("use --self-test and/or --repository ROOT")
    if args.self_test:
        self_test()
    if args.repository is not None:
        findings = tree_findings(read_tree(args.repository.resolve()))
        for item in findings:
            print(f"[BLOCK] {item}")
        if findings:
            print(f"RETIRED KIT GATE RED: {len(findings)}")
            return 1
        print("RETIRED KIT GATE GREEN")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
