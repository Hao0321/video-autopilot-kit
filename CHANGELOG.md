## v0.29.0 — 2026-12-02

Retirement release. Video Autopilot (VA) was retired on 2026-11-19; use
[Editkin](https://github.com/Hao0321/Editkin/releases/latest) to edit videos.
（VA 已在 2026-11-19 退休，剪片請改用 Editkin。）

- `codex-skill/video-autopilot/SKILL.md` is now a retirement notice. Its description says only that the skill is
  retired and that Editkin replaces it, so AI skill pickers no longer choose it for editing requests. It explains how
  to install Editkin, connect an AI to it, open old projects and remove this skill.
- Removed every runnable part and everything that taught the old workflow: all Python (`src/`, the skill's workflow
  modules, `install_or_upgrade.py`, the sync and release tools, examples), the MCP server, the workflow contracts,
  `knowledge/`, `templates/`, `docs/`, the setup and troubleshooting guides, and the manifests and receipts that
  described them.
- README.md and README.en.md now open with a bilingual retirement notice and the removal steps.
- The global privacy gate now scans every file in the repository, and a new `scripts/retired_kit_gate.py` keeps the
  tree a retirement shell (no runnable files, no editing trigger words in the skill, the same private-shape and
  identity checks the old sync sanitizer applied, run on every file).
- **Old installs retire through their own updater.** The release keeps the update format of earlier releases (zip
  with `release-index.json`, `.sha256`, `release-channel.json`), and `release-manifest.json` keeps the fields the old
  updater reads. An install of v0.28.1 or earlier that runs
  `python install_or_upgrade.py --install-root . --apply --install-skill` replaces its managed files with the
  retirement files: every Video Autopilot program file it installed is removed (copies stay in
  `.video-autopilot/backups/<transaction>/files`), the Codex skill it manages becomes the retirement `SKILL.md`, and
  protected user data (`videos/`, `profiles/`, `config.py`, ...) and workspace files are not touched. A scheduled
  update (`release_manager.py auto`) of an install the updater manages retires it the same way by itself (the
  migration into 0.29.x is automatic), but the old auto command never syncs the Codex skill, so that skill folder
  must be deleted by hand; a folder the updater does not manage yet still needs one explicit run. There is no
  `auto_update` policy any more, and the updater itself is removed by the update. The
  release no longer attaches `install_or_upgrade.py`, so new installs are not possible.
- New repository tools (not in the zip): `scripts/build_retired_release.py` builds the release in that format
  (standard library only, reproducible), and `scripts/retirement_upgrade_test.py` installs the real v0.28.1 release
  zip with its own installer in a temporary home folder, updates it to this release with its own updater, and
  checks the result. CI runs it on every platform.
- Older tags and releases (v0.28.1 and earlier) are kept for anyone who needs them; they are unmaintained.

## v0.28.1 — 2026-11-12

Public-tree cleanup. No new workflow feature. What a run binds is unchanged (`SKILL.md`, revision 6
`workflow_contract.json`, `workflow_longform_contract.json` and every workflow executable source), so runs in
progress continue.

### Neutral module names

- Two modules have neutral names now: the high-information editing planner is `src/high_information_editing.py` and
  the effect evidence source map is `src/effect_source_map.py`. Imports, health checks, the generated manifests and
  the sync catalog use the new names; code that imported the old module names must import the new ones, including
  the helpers `asset_workshop.py` re-exports (now `effect_asset_backlog`, `load_effect_source_map` and
  `validate_effect_source_map`).
- The asset workshop plan's source-map section is now keyed `effect_source_map`.
- `src/effect_source_map.py` finds the project root with `project_paths.discover_project_root()` and falls back to
  the kit root (it used to always use two levels above the repository).

### Neutral folder defaults (migration)

- The publish hub's default folders are `videos/_INBOX/vertical` (Shorts), `videos/_INBOX/landscape-longform`
  (long-form) and `videos/_ready-shorts` (the older ready-to-publish folder), and the hub only looks there. The
  separate legacy root `videos/_READY_TO_PUBLISH` is not affected. If you kept the previous defaults (`SHORTS_ROOT`,
  `LONGFORM_ROOT` and `LEGACY_READY` in `publish_hub_context.py`), move those folders to the new names, and:
  - publish or finish what is in review first if you can: review evidence is bound to the file's path, so certified
    items that are not yet published go back to review after the move and need a new review, and review bundles
    made before the move must be recreated;
  - packages published before the move keep their recorded source path, so `publish_hub.py audit` and the workspace
    migration keep reporting them as pointing at a non-canonical source; that is expected for those packages.
- An automatic update stops before v0.28.1 (the hop is outside the automatic-migration window); read this section
  before upgrading by hand. From v0.28.1 on, a confirmation result also carries the migration notes, and later patch
  releases update automatically again. The quality-95 and storage-lifecycle references and the release self-test
  fixture use the new names.

### Public sync and release hygiene

- `sync-receipt.json` schema v4 records public output hashes only; `release_manager.py build` validates v4.
- `scripts/public_sync_catalog.json` carries only public names. Reviewed pins (including the long-form ports),
  maintainer-only text patterns and maintainer-only terms are read from the maintainer's private control file (schema
  v3) at sync time. An output that matches a private pattern or term is removed and the sync stops; if a sync stops
  for any other reason, outputs it already wrote are checked and removed the same way. The kit's own files (docs,
  scripts, manifests) are checked against the same patterns, and a match stops the sync.
- Privacy patterns are structural: drive-rooted paths use the repository gate's own rule, the b-roll renderer checks
  for a creator keyword map by shape and rewrites exactly its three report labels (a canonical change to them stops
  the sync).
- Shipped references leave out pointers to things the public kit does not have (new
  `scripts/public_reference_filter.py`). A pointer is a same-folder link to an unshipped sibling reference, a relative
  link or link definition to a private file, a TypeScript source path or an unshipped module, or an inline-code span
  naming an unshipped `references/` file, a private document, a private module (as `module.attribute`, through its
  package, or in an import or `-m` run), a Python module the kit does not ship or a TypeScript source path;
  plain-text mentions are not pointers. A text block holding a pointer outside its list items or table rows goes
  whole; otherwise only the offending item (or nested item, with its continuation paragraphs), row or definition
  goes, and ordered lists are renumbered. A heading whose own line holds a pointer goes with its section, an intro (a
  sentence or last list item ending in a colon) goes when what it introduced went, a heading whose section emptied
  goes too, and so do table-of-contents links to the sections that went. In fenced code, only the commands that run
  such a module go (with their own comment); a block left with only comments or directory changes, a continued
  command, a here-document, a Python block that calls a private module, or a block that imports a private module
  (also through `python -c` or a here-document) goes whole. A recognised pointer the filter leaves in place stops
  the sync. Several references are shorter for this, and some sentences are reworded so a public rule stays while
  its pointer goes; those rewordings must match the canonical text, or the sync stops.
- A synced module that imports a module the private control file lists as not shipped (import statements, package
  imports and `import_module` calls) now stops the sync; one existing optional code path is listed as known.
- Tests: `scripts/test_public_sync_rules.py` covers the pointer filter, the reworded references and their required
  matches, the folder defaults, the structural privacy patterns, the b-roll labels, the private-term replacement and
  output cleanup, the kit-file check and the import guard; the receipt schema and the private control file are
  covered by `scripts/public_sync_selftest.py` and the inventory self-test.

### Maintainer self-test

- The `project_kernel` sync self-test is split in two functions (copy behaviour, canonical-Skill guard).

### Release metadata

- `release-manifest.json`: version 0.28.1 (suite components too), the new filter script as a required path, an
  upgrade window that asks for an explicit upgrade into v0.28.1 and keeps later patches automatic, and only
  structural deny patterns (maintainer-specific patterns are checked at sync time). `src/release_install.py` adds the
  migration notes to a confirmation result.

## v0.28.0 — 2026-11-12

Maintenance and cleanup release. No new feature. v0.27.0 was merged without a separate tag or release; v0.28.0
supersedes it and includes everything listed under v0.27.0 below.

Revision 6 `workflow_contract.json`, `workflow_longform_contract.json` and every workflow executable source are
byte-identical to v0.27.0. The bundled Skill changed in two files (`SKILL.md` and the shot-selection reference, see
below). A run binds the hash of the installed `SKILL.md`, so finish runs started on v0.26.x or v0.27.x before
re-syncing the installed Skill (`install_or_upgrade.py --apply --install-skill` or
`python src/release_manager.py install-skill`), or start new runs afterwards.

### Shot-selection reference trimmed to general rules

- `codex-skill/video-autopilot/references/shot-selection-language.md` is now a short, fixed set of general
  shot-selection rules, and `SKILL.md` points to them ("the evidence-gated rules").
- The public sync always publishes that fixed text for this reference and stops if anything else would be
  published. Covered by `scripts/test_public_sync_rules.py`.

### A copy can no longer overwrite the canonical Skill

- `project_kernel.py`: for a Skill whose manifest entry declares `source_authority` (`codex-canonical`),
  `sync apply` refuses before comparing or writing anything when the resolved canonical folder is not the
  destination (`status: REFUSED`, also with `--accept-source-conflicts`); a canonical Skill found inside the
  workspace is rejected (`Canonical Skill must live outside the workspace`); syncing a canonical Skill onto itself
  only records hashes. New `sync record` action re-records the managed hashes of canonical Skills from the
  canonical tree and refuses workspace-authored Skills. A refused apply or record reports `status: REFUSED` and
  exits 1; a configuration error (for example a canonical Skill inside the workspace) prints
  `SYNC REFUSED <reason>` and exits 2.
- `skill_sync.py`: `sync()` takes `protected=` (default `~/.codex/skills/video-autopilot`) and returns `REFUSED`
  with zero copies when that folder is the destination and the source is another tree.
- Both behaviours have self-test coverage (`project_kernel.py selftest`, `skill_sync.py selftest`). The stock public
  `AUTOPILOT_MANIFEST.json` declares no canonical Skill, so with it `sync apply` behaves as before and
  `sync record` refuses its workspace-authored Skill (REFUSED, exit 1).

### Manifest Skill-relative paths

- `project_paths.py`: new `manifest_skill_root()` and `resolve_manifest_path()`. A manifest value
  `@<skill-id>/<relative path>` resolves inside that Skill's folder: for a Skill with `source_authority`, its
  canonical folder (from the `source_authority` environment variable, else `~/.codex/skills/<destination>`); for a
  workspace-authored Skill, its workspace `source` folder. Any other value stays workspace-relative; an undeclared
  Skill id raises `ValueError`.
- `project_kernel.py` uses it for `required_paths` (doctor), the knowledge line budgets and the source audit;
  `project_source_metrics.source_audit()` takes an optional `resolve` callable and labels findings with the
  manifest spelling. The public `AUTOPILOT_MANIFEST.json` has no `@` paths, so public behaviour is unchanged.

### Project-root discovery

- `asset_license_governance.py` finds the project root with `project_paths.discover_project_root()`, falling
  back to the kit root.
- `audit.config.json`: the `src/project_paths.py` fan-in exception limit is raised from 30 to 40 (expires
  2026-12-31); the public tree stays well under both.

### Documentation

- `knowledge/ops-automation.md` now describes running `src/channel_tracker.py` on demand instead of a daily
  scheduled AI task. The safety rules for acting on due items are unchanged. `knowledge/README.md` updated to
  match.
- Fixed stale paths: the tracker state is `data/channel_state.json` (what `channel_tracker.py` reads; `data/` is
  git-ignored), not the repository root (`knowledge/ops-automation.md`, `examples/README.md` and the hint
  `src/interview_autopilot.py` prints when the state file is missing); delivery QA is `final_delivery_qa()` in
  `src/media_delivery_qa.py`, not `delivery_qa.py`; the plan and script gates are under `src/longform_maker/`.
- Number-splitting examples in a `src/longform_maker/caption_grouping.py` comment use neutral figures.
- `src/publish_hub_context.py` reads the same `data/channel_state.json` as the tracker (it read
  `src/channel_state.json`, a file nothing writes).

### Public sync

- Reference pages: during sync, a paragraph that links a sibling reference the public Skill does not ship is
  left out (`drop_unshipped_reference_paragraphs`), so no public reference carries a Markdown link to a
  sibling it does not ship (same-folder links); such a link was previously caught only by the link check.
- Cleanup config: a dated change note in an architecture exception reason describes the maintained source, not
  this tree, and is left out of the public `audit.config.json`; any other date left in such a reason stops the
  sync.
- `scripts/public_sync_transforms.py`: the public kit-root fallback above, the caption example figures, the
  `publish_hub_context.py` state path, neutral environment variable names in two self-tests, the
  `project_kernel.py` CLI description (the rule now targets `project_kernel_commands.py`, where the text lives),
  maintainer change dates left out of the comments of `project_kernel.py`, `project_kernel_commands.py`,
  `project_paths.py` and `skill_sync.py` (the sync stops if one survives there), and a `skill_sync.py selftest`
  floor with margin for the public Skill (the previous floor only fit the maintained Skill, so the self-test
  failed before reaching any guard check).
- New regression test `scripts/test_public_sync_rules.py`: the reference filter (and every shipped reference),
  the sync call site, the date guards and each public rewrite rule added in this release.
- `scripts/public_sync_catalog.json` (inventory counts and one reviewed pin) and `sync-receipt.json` updated; the
  public `src/system_health.py` is unchanged.

### Not in this release

- The work on VA's first-draft editing quality is still in progress and is not part of this release.

### Release metadata

- `release-manifest.json`: version 0.28.0; compatible window, migration ids and suite component versions move to
  v0.28. v0.27.0 has no separate tag or release; v0.28.0 supersedes it.

## v0.27.0 — 2026-11-05

Documentation and install guidance only. No code, workflow contract or Skill file changed.

### Editkin 0.16.0 is the Editkin to install

- README, SETUP, TROUBLESHOOTING, `docs/ARCHITECTURE.md` and `docs/OPEN_SOURCE_SUITE.md` now point to
  [Editkin 0.16.0](https://github.com/Hao0321/Editkin/releases/tag/v0.16.0) instead of the 0.15.0 public preview:
  Windows x64, `Editkin_0.16.0_windows_x64-setup.exe` (about 1.5 GB), not code-signed, no automatic updates. It is
  the release marked "Latest". SETUP lists its SHA-256, which is also on the release page and in `SHA256SUMS.txt`.
- The licence is stated plainly: Editkin 0.16.0 is free, closed-source freeware. Its EULA (`EULA.txt`, attached to
  the release and in the install folder) allows personal and commercial use, perpetually. The GPL-3.0 source in
  the Editkin repository is frozen at 0.15.0-preview.20261029 and does not contain the 0.16.0 changes, so the
  "build Editkin from source with `npm run mcp`" route is no longer described as current. This kit stays MIT and
  still never bundles, vendors or updates Editkin.
- After upgrading from 0.15.0, connect the AI once more from Editkin's **Connect AI assistant** (連接 AI 助手) so
  the new MCP settings are written.

### Token-lean MCP profile

- Documented `EDITKIN_MCP_PROFILE` (SETUP 0-3, TROUBLESHOOTING, ARCHITECTURE). Editkin's one-click **Connect AI
  assistant** writes `EDITKIN_MCP_PROFILE=va`. A hand-written Codex (`[mcp_servers.editkin.env]`) or Claude Code
  (`"env"`) `editkin` entry should add `EDITKIN_MCP_PROFILE = "va"`.
- Without it Editkin uses `compat`: about 54k tokens of tool definitions per turn, against about 4k with `va`
  (approximate, from Editkin's own profile byte budgets). `va` lists the auto-edit tools with argument names only;
  `describe_tool_input_schema` returns any tool's full schema, and a tool that is not listed still answers a call
  by its exact name. An unknown profile name is a configuration error, not a silent fallback.

### Editkin 0.16.0 tools worth knowing

- `make_video` / `revise_video` (experimental, opt-in, listed in the `full` profile): one `make_video` call turns
  workspace media and one sentence into a draft built only from certified items and returns one contact sheet and
  a short summary (about 2 KB or less). `revise_video` applies up to three structured changes to the draft; `seal`
  commits it and `render_project` renders it. This lane does not produce the v4 receipts `workflow_contract.py`
  verifies: VA's default lane is still the Editkin v4 workflow (contract revision 6).
- The aesthetic floor: render, draft `seal` and delivery approval can return `BLOCK_AESTHETIC` after mechanical
  frame checks on the rendered file (for example text cut off or inside the 9:16 UI bands, contrast measured on
  real pixels, text size). The VA render step does not accept `BLOCK_AESTHETIC`, so such a run does not move on to
  visual review or outcome. Passing the floor is not READY: READY also needs a visual-review rubric receipt bound
  to the file's SHA-256, which is a declared review, not proof of taste. TROUBLESHOOTING has a new
  `BLOCK_AESTHETIC` section.

### Release metadata

- `release-manifest.json`: version 0.27.0; the compatible window, migration ids and suite component versions move
  to v0.27. Revision 6 `workflow_contract.json`, `workflow_longform_contract.json`, `sync-receipt.json` and the
  synced Skill are unchanged, so v0.26.0 runs in progress are not affected.

## v0.26.0 — 2026-11-05

### Long-form flow: one video, one Editkin project, one render

- Added `python src/workflow_contract.py create-longform --session <session.json>`. It takes the same
  flags as `create` plus `--session`, and builds the long-form session DAG from
  `workflow_longform_contract.json` (revision 1, built on revision 6): contract → session → per-material
  evidence → route and plugin discovery → one `edit-plan/v4` per chapter (`plan:<chapterId>`) → a local,
  deterministic plan-set seal (`plan`) → `audit_longform_plan_set` → `apply_longform_plan_set`
  (atomic, `reconcile_only`) → the single `render_project` → visual review → outcome. There is no
  per-chapter render.
- The session JSON (`hao.video-autopilot.longform-session/v1`) is exactly `{schema, chapters}`: 1–16
  chapters, each `{chapterId, range: {startFrame, endFrame}, clipIds}` with a slug ID, ordered and
  non-overlapping integer `[startFrame, endFrame)` ranges and bound clip IDs (a clip may appear in several
  chapters). A session binds at most 96 materials and 32 per chapter. Invalid sessions fail with
  `LONGFORM_SESSION_*` before a run directory is created.
- The first contract must advertise `contract.longformPlanSet` exactly as the session contract declares it,
  or the run stops with `LONGFORM_CAPABILITY_MISSING` / `LONGFORM_CAPABILITY_MISMATCH` before any material
  is prepared. The session request is `{projectPath, clipLimit: 100}` and the returned workflow must list
  the set audit and apply tools.
- Each chapter plan is checked like a single plan (v4 schema, Skill hash, plugin candidates, router hash,
  canonical plan hash) and additionally: `route.format` is `longform`, `materialEvidence.receipts` is
  exactly that chapter's semantic receipts, and every beat, graphic, transition, audio accent and colour
  exception frame stays inside the chapter range (`LONGFORM_CHAPTER_*`). Original Motion evidence, owner
  revisions and `relink_asset_source` are refused (`LONGFORM_V1_*`).
- The plan set `{schema, baseProject{id, revision, contentSha256}, chapters[{chapterId, range, planPath,
  planSha256}]}` is recomputed from the chapter receipts and the unchanged base project, hashed with the
  same canonical algorithm as plans, and rejected when a chapter file or the base project changed.
- The set audit receipt (`hao.video-autopilot.longform-audit-receipt/v1`) must bind the sealed set, the
  base project identity, the live invocation and every chapter's plan hash, material evidence hash and
  range; a committed set apply must start at the sealed base revision, advance exactly one revision, bind
  the accepted audit and carry a consistent `longformSet` block. An interrupted apply needs reconcile.
- Revision 6 (`workflow_contract.json`) is byte-identical, so the hash Editkin seals into each plan does
  not move; `create` runs and the Shorts flow are unchanged.
- `python src/workflow_contract.py selftest` now also runs a synthetic two-chapter session end to end.
  New regression tests: `scripts/test_workflow_longform_session.py`.
- `codex-skill/video-autopilot/references/editkin-workflow-execution.md` now names where the session
  contract lives, the `create-longform` command and the offline selftest; `docs/ARCHITECTURE.md`
  describes the long-form run.

### Packaging

- New public adapters `src/workflow_longform.py`, `src/workflow_longform_runtime.py`,
  `src/workflow_chapter_contract.py` and `src/workflow_longform_contract.json`, with repository Skill
  forwarders, standalone Skill materialization, the Kit source-bridge allow-list, the bound
  `WORKFLOW_EXECUTABLE_SOURCES` closure and the `AUTOPILOT_MANIFEST.json` Skill include list.
- The public sync records the canonical long-form analogues the ports were reviewed against; a changed
  analogue blocks the next sync until the port is reviewed again.
- The plan-artifact and plugin-reference helpers moved to `workflow_primitives.py`, and the sealed
  contract facts are computed by `workflow_state.contract_facts`, so the workflow import graph stays
  acyclic.

### Migration notes

- **Editkin:** long-form runs need an Editkin build whose `get_autopilot_contract` advertises
  `contract.longformPlanSet` with `audit_longform_plan_set` and `apply_longform_plan_set`.
- **Skill:** re-sync the installed Skill after upgrading (`install_or_upgrade.py --apply --install-skill`
  or `python src/release_manager.py install-skill`). A Skill without `workflow_longform_contract.json`
  makes `create-longform` stop with `LONGFORM_CONTRACT_MISSING`.
- **Runs in progress:** runs created before the upgrade stay bound to the previous workflow sources and
  stop with "Workflow executable source changed" afterwards. Finish them before upgrading or start a new
  run.
- Offline tests and CI still use synthetic, unsigned fixtures; they are not real Editkin audits, applies,
  renders or art reviews.

## v0.25.0 — 2026-10-22

### One architecture: VA plans and checks, Editkin renders

- The public kit now has one division of labour. VA (this kit) owns material
  evidence, the `hao.video-autopilot.edit-plan/v4` document, audit, atomic-apply
  and render receipts, review and outcome learning, plus the script, Shorts
  structure/caption, pacing, voice-over coverage and delivery QA gates.
  [Editkin](https://github.com/Hao0321/Editkin) (a separate GPL-3.0 desktop
  editor, not bundled) performs all rendering — motion graphics, templates,
  looks/filters, tracking, roto and subject matte — and saves a project the
  creator can keep editing. Editkin ships as a Windows
  public preview (https://github.com/Hao0321/Editkin/releases/tag/v0.15.0-preview.20261022).
- `src/workflow_contract.py` with `workflow_contract.json` (Editkin v4) remains
  the only execution contract.
- Added `docs/ARCHITECTURE.md`, a one-page VA ↔ Editkin overview. README, SETUP,
  TROUBLESHOOTING, the knowledge index and the suite map now describe only the
  current architecture; announcements and module tables for retired machinery
  were removed.
- Setup now starts with installing Editkin: README, SETUP, TROUBLESHOOTING and the architecture page guide new users to install the Editkin public preview (Windows, https://github.com/Hao0321/Editkin/releases/tag/v0.15.0-preview.20261022), connect their AI, then install this kit.

### Rhythm scenes and editorial motion

- Added `src/rhythm_templates.py`, a frame-exact rhythm-scene planner and
  checker (standard library only). `plan` turns a story JSON plus Editkin's
  current Motion Library catalog into a scene plan; `check` re-verifies a plan
  against the catalog. It selects only implemented, certified items, covers
  every frame without gaps or overlaps, enforces reading time and a 2–5 s scene
  budget (8–12 scenes for a 30 s video unless an explicit `sceneCountOverride`
  is given; documented proof/presenter holds are the only longer exception),
  and binds the catalog digest so a changed catalog or engine requires
  re-planning. It never renders or mutates an Editkin project. Reference:
  `codex-skill/video-autopilot/references/rhythm-scene-templates.md`.
- Added `codex-skill/video-autopilot/references/editorial-hybrid-motion.md`:
  planning guidance for editorial 2D/3D poster-style motion — per-scene jobs,
  palette/typography hierarchy, tracking and occlusion tiers, and the actual
  Editkin operating path. It is planning data only, not a registered module or
  an art certification.
- The public native graphic direction accepts the `kinetic` cadence (Editkin's
  authoring default), so vertical Shorts sent from Editkin are no longer rejected.
- The context router now routes 2D/3D hybrid and motion-poster requests to that
  reference.
- Documented the Editkin Motion Library boundary: 160 original effects (80 text
  animations, 40 transitions, 40 backgrounds) reached only through the Editkin
  modules `graphic.text_motion`, `transition.motion_pair` and
  `background.motion_loop`. They need an Editkin build that includes the Motion
  Library; the Editkin public preview includes it
  (https://github.com/Hao0321/Editkin/releases/tag/v0.15.0-preview.20261022). A missing module records
  `NEW_MOTION_RUNTIME_REQUIRED` instead of silently falling back.

### Security

- Privacy: replaced the remaining real-world example fixtures and references in
  shipped code with synthetic ones that keep every gate test's meaning. Two new
  global privacy rules block dated creator quotes and street addresses.

- Review server: an authorised review save is re-checked at commit time. A
  session that expires or is revoked while the request body is being read can
  no longer write `review.json`.

### Retired

Editkin replaces all of the following. They no longer ship with the public kit:

- The pure-FFmpeg vlog/Shorts renderer `src/silent_vlog_maker/`.
- The render half of `src/longform_maker/`: `fx_lib`, `screen_clean`,
  `brand_templates`, `grade_*`, `video_handlers`, `transitions`, `asset_forge`,
  `proof_stage`, `thumb_template` and similar modules.
- The retired Shorts direct pipeline: `shorts_autopilot.py`, `shorts_delivery*`,
  `shorts_planning`, `shorts_scan`.
- The Python composition, filter, 3D, template-compiler, tracked-graphics, roto
  and keyer runtimes, and the legacy visual director.
- The bundled Cleanup tool (`tools/code-cleanup-helper`) and its provenance
  document; Cleanup lives in its own repository,
  https://github.com/Hao0321/claude-skill-code-cleanup.
- The v6 architecture document.
- Examples `01_vertical_short.py` and `03_premium_fx.py`.
- Some legacy Skill references tied to the retired runtimes.

Kept: the `longform_maker` QA gates (`gate_core`, `plan_gate`, `pace_gate`,
`script_gate*`, `shorts_gate*`, `editkin_voiceover_gate`, `music_engine`),
`word_captions` with caption grouping and timeline for caption-quality
scanning, delivery QA, the publish hub, the review server, outcome learning,
interview planning, teardown, and examples 02, 04 and 05.

### Migration notes

- **Publish hub:** the demo remix sync output key is now `demo_remix`.
- **Need the old FFmpeg pipelines?** Stay on tag `v0.24.1`. This release does
  not provide a compatibility shim for the retired modules.
- **Upgrading** with `python install_or_upgrade.py --install-root <folder>
  --check` and then `--apply --install-skill` replaces the managed core. Managed
  files that v0.25.0 no longer ships are backed up under
  `.video-autopilot/backups/<transaction>/` and then removed;
  `python src/release_manager.py rollback` restores the previous state. Your
  profiles, config, media, outcomes and unknown custom files are untouched; a
  locally edited managed file is backed up and replaced only on an explicit
  `--apply` (automatic mode stops at `CONFIRM_REQUIRED`).
- **Updates are now manual.** The 24-hour automatic update check ran from the
  retired Shorts entry point. Run `install_or_upgrade.py --check`, or
  `python src/release_manager.py auto` (checks at most once per 24 hours and
  applies compatible releases only).
- **Shorts and vlogs:** instead of `shorts_autopilot.py scan/build`, create an
  Editkin v4 run (`python src/workflow_contract.py create --project ...
  --material CLIP_ID=SOURCE_FILE`) and keep checking the Shorts spec with
  `shorts_gate.gate_shorts(spec)`.
- **Effects, grading, transitions, templates, screen-recording cleanup,
  tracking and roto:** do them in Editkin through its modules, templates and
  looks. Full-frame privacy checks still run in `final_delivery_qa` and still
  require a human to look at every sheet.
- **Code cleanup checks:** install
  https://github.com/Hao0321/claude-skill-code-cleanup separately if you used
  the bundled helper.
- **Example 06 removed:** `examples/06_teardown.py` was already broken in v0.24.1 (it imported
  statistics helpers that `src/teardown.py` never had), so it is deleted. To measure a
  competitor's video, run `python src/teardown.py <video-or-folder>` directly.
- Offline tests and CI still use synthetic fixtures; they are not real Editkin
  renders, human approval or third-party account permissions. Signed updates
  and independent security assurance are not claimed.

## v0.24.0 (2026-10-16)

- Split planning, rendering, matte collection, publishing state, source privacy
  transforms and release installation into responsibility-based modules while
  preserving the existing command and import entrypoints.
- Validate and stage an update from the same bounded archive snapshot. A valid
  same-version archive replacement between preflight and staging is rejected
  before the installation changes.
- Preserve the original three-member bootstrap: it may load only the fixed
  installation component from the fully verified archive when that component
  is absent from its temporary runtime. Current bootstrap extraction includes
  the component explicitly.
- Keep canonical-to-public synchronization closed-world, register the complete
  executable dependency set, and verify standalone Skill materialization.
- Bundle the complete official Cleanup v0.22.1 export plus the documented,
  hash-bound Windows file-identity compatibility patch from upstream PR #3.
- Public delivery remains media-only. Synthetic controller, DOM and media tests
  do not grant live Editkin evidence, human approval, or third-party account
  permissions. Update authenticity and independent security assurance are not
  claimed by these source and integrity checks.

## v0.24.1 — 2026-10-16

- Fix UTF-8 byte-position handling in the public privacy gate's fixed-policy span normalization. Multibyte prefixes can no longer shift a reviewed literal's exemption onto adjacent source content.
- Add positive and negative Unicode-prefix controls while preserving all existing privacy rules and the explicit package policy boundary.
- The installer, media runtime, capability scope, and bundled Cleanup provenance are unchanged from v0.24.0.

## v0.23.0 (2026-08-27)

### Architecture cleanup and public release closure

- Removed every severe Cleanup finding from the canonical Skill without
  raising thresholds: publishing CLI, Shorts validation and tracked-graphics
  presentation/rendering now have named modules behind compatibility facades.
- Preserved byte-for-byte rendered video and alpha output while reducing the
  tracked-graphics facade from 1,426 to 540 lines and its draw method from 228
  lines to a two-line delegation boundary.
- Reduced the Shorts gate from 1,005 to 803 lines and its main gate function
  from 268 to 27 lines, with equivalent reports across the regression corpus.
- Removed duplicated craft-reference prologues, repaired local navigation and
  kept private production lessons outside the redistributable package.
- Hardened private-to-public transformation so both workspace and release
  manifests are resolved without an undefined compatibility symbol.
- Added closed-world direct-file inventories for the canonical root, long-form,
  silent-vlog, drama, knowledge, agent and reference trees. Every source is
  explicitly derived, public-owned or private; additions, removals, overlaps
  and changed public-owned analogue pins block sync. Private filenames and
  exclusion reasons remain in one canonical-only control file, while the public
  receipt retains aggregate private counts only.
- Added a release-wide semantic privacy gate plus 68 deterministic high-risk
  sanitizers. Dated raw feedback, location/GPS outcomes, local project IDs,
  creator metrics, credentials, email and nonportable paths now fail closed.
- Removed the personal runtime review-actor allowlist. Public installations now
  use `VIDEO_AUTOPILOT_REVIEW_ACTORS`, default to no authorized actor, and keep
  subjective review explicitly configured and human-owned.
- Split the canonical synchronizer into inventory, renderer, transform and
  support modules. The 265-file closed-world sync now includes deterministic
  creator-neutral renderers for b-roll QA and the optional editorial bridge,
  seeds eleven public-kit-owned files into fresh staging, and commits a receipt
  binding 264 canonical UTF-8/LF output hashes plus canonical
  inventory/public-owned evidence. Receipt verification strips a UTF-8 BOM
  and normalizes CRLF/CR to LF, matching release payload bytes across Windows,
  macOS and Linux checkouts.
  A dedicated `release_integrity.py` boundary now re-hashes every receipt-owned
  file from the exact staged ZIP payload and rejects unsupported receipt
  semantics, count/path/hash drift,
  symlinks, Windows junctions and other reparse-point aliases before traversal
  or mutation. Boundary errors expose only package-relative paths.
  The standalone bootstrap now materializes the complete two-module updater
  runtime. Missing or corrupt local updater files fall back to the verified
  archive. Same-version drift reports `REPAIR_AVAILABLE`; auto mode preserves
  the confirmation gate, while an explicit apply repairs index-proven drift.
  The receipt detects stale or accidental sync drift; it is not an external
  signature against an attacker able to modify both the verifier and receipt.
- Made updater backup transaction IDs collision-resistant at sub-second speed,
  so immediate install/upgrade sequences cannot reuse the same backup folder.
- Canonicalized a requested install root against its already-resolved parent,
  so safe updater checks work under GitHub runner junctions and macOS `/var`
  aliases without weakening link/reparse-point containment.
- Hardened CI and tagged releases with architecture, documentation and
  reproducibility gates; a release tag must point at the exact remote `main`
  commit before GitHub assets can be published.
- Added one pinned Python media-runtime contract for Pillow, NumPy and headless
  OpenCV contrib/CSRT. CI and tagged releases now install and probe that same
  contract plus ffmpeg/ffprobe on every supported OS/Python matrix, with UTF-8
  process output enforced on Windows instead of crashing on valid CJK audit
  messages. macOS CJK probing now avoids reserved UI fonts that Pillow cannot
  render and fails safely when only an incompatible collection is present.
  Linux CI/release runners now install and probe Noto CJK explicitly instead
  of assuming a desktop image already contains a redistributable CJK font.

### Imagegen-first material system

- Upgraded the filter library to 38 reusable grade, temporal, transition and
  subject-matte presets, including material-backed torn paper, film burn, ink,
  prism, Xerox/halftone and Japanese washi treatments.
- Added a hard Imagegen gateway: a missing semantic bitmap, texture, matte,
  plate or fixed visual now emits `IMAGEGEN_REQUIRED`; generic icons,
  gradients, blobs and procedural noise may not impersonate premium artwork.
- Added an approval-gated material resolver. Newly generated assets are
  candidate previews only until creator review; production selection fails
  closed to a clean hold/cut instead of reusing an obsolete or ugly asset.
- Preserved the truth boundary: receipts, prices, addresses, real products,
  locations and other factual proof require verified source media and may not
  be synthesized.

## v0.22.0 (2026-08-21)

### Unified filter library

- Added one registry for 34 reusable grade, temporal, transition and
  subject-matte filters across long-form, Shorts and Reels.
- Added real frame-addressable renderers for torn-paper reveals, halftone rip,
  ink bleed, film burn, lens blur, chromatic whip and other motivated effects.
- Kept color at the source-before-graphics stage, prohibited LUT stacking and
  required an editor-verified matte for every subject-only filter.
- Added editor-style contact sheets, a labeled motion showcase, fail-closed
  transition evidence, quality-corpus regressions and clean-install tests.
- Added project/public knowledge path compatibility and a visual-style facade
  so the new system does not turn the top-level visual director into an
  architecture hotspot.

## v0.21.2 (2026-08-21)

### True-recut receipts and semantic overlays

- Added frozen editorial fingerprints for source ranges, shot order, captions,
  opening promise, visual language and effect decisions. A re-encode with no
  material editorial change now fails closed as `FAKE_RECUT_BLOCKED`.
- Added latest-runtime receipts so stale renderers, templates and masters cannot
  silently replace a current delivery.
- Retired the generic food frame and require every automatic overlay to declare
  a semantic target and functional contract. Informational location chips now
  keep their own safe-area style instead of being downgraded to body captions.
- Split Beyblade top authenticity from stadium/launcher authenticity: comparison
  content may honestly label replica tops, while unknown public-facing equipment
  stops at an explicit authenticity review gate.
- Added an immutable creator-withdrawal ledger. Withdrawn unpublished renders
  are excluded from discovery, audits and READY sync without deleting the media
  or falsely turning a gear-specific concern into a ban on replica-top content.
- Sanitized the public learning state to active generalized rules only; private
  review quotes, project names, analytics and contradiction evidence remain local.
- Expanded release-readiness navigation and exclusions so generated smoke-test
  copies are not mistaken for canonical source files.
- Actually version the cross-platform CI and tag-triggered release workflows.
  v0.21.1 documented them, but `.github/` was still ignored and the workflows
  never reached the remote repository; v0.21.2 corrects that false release claim.

## v0.21.1 (2026-08-20)

### Release automation repair

- Publish the previously local-only GitHub CI and release workflows so every
  tagged release is tested on Windows, macOS and Linux before assets are built.
- Keep FFmpeg, ffprobe, OpenCV, Pillow and browser/SVG standards as reusable
  low-level engines; the editing schema, timeline, components, adapters, routing,
  QA and migration layer remain self-authored.

## v0.21.0 (2026-08-20)

### Self-authored programmatic motion runtime

- Added a global integer-frame composition schema and compiler for Shorts,
  Reels and long-form projects across every topic route.
- Added self-authored component animation, browser seek and vector/SVG adapters;
  FFmpeg, OpenCV, Pillow and browser standards remain low-level engines only.
- Added evidence-gated tracked telemetry, photographed-object black-to-colour
  diagonal sheen and foreground/background parallax hard-cut routes.
- HyperFrames and Remotion remain capability benchmarks only: neither is an
  installed runtime dependency or a project source format.
- Split tracked-graphics validation and roto sequence construction into audited
  modules, removing the final severe source-health findings.

### Unattended fail-closed editing and one creator review queue

- Added reversible pre-render downgrades for effects, transitions, 3D routes and
  unknown input transforms that lack production evidence.
- Added machine-only coverage scoring with an explicit `CREATOR_REVIEW_REQUIRED`
  boundary; automation can never certify taste or authorize public publishing.
- Added an atomic, SHA-keyed and concurrent-writer-safe central review queue with
  idempotent reruns and superseded-revision history.
- Wired the standard into both Shorts and long-form delivery, system health,
  Quality-95 architecture acceptance and the managed public upgrade package.
- Preserved user media, profiles, outcomes, unknown files and creator-only review.

## v0.20.0 (2026-08-20)

### 千萬剪輯雙基準、盲測與可信效果證據

- Added one diagnostic compiler that combines MrBeast information craft with
  影視颶風 cinematic craft while keeping clarity, continuity and truth above spectacle.
- Added a fixed 24-project editorial-parity harness with calibration, regression,
  blind-holdout splits, per-artifact hashes and source-leakage checks.
- Hardened effect promotion: three real-footage shots across two domains now need
  hash-verified source/render/frame-QA/review artifacts, measured assertions and
  creator approval before `VERIFIED_AUTO`.
- Fixed root-level `**/` Cleanup exclusions and shipped the calibrated evaluator
  with the public kit; `--quiet` R&D output remains separately persisted.
- Preserved non-destructive upgrade, rollback and user-media protection contracts.

## v0.18.0 (2026-08-13)

### Evidence-backed MrBeast production source map

- Split observed results into editorial, motion graphics, tracking, roto,
  3D, VFX, colour and sound instead of treating every effect as an asset.
- Added a machine-readable source map with evidence tiers, honest capability
  states, per-shot requirements, fallbacks, QA and 26 source-production jobs.
- Rebuilt the Asset Workshop backlog around editable rigs, materials, emitters,
  UI shells, Blender scenes and licensed sound families; fixed PNG text and icon
  packs no longer count as production assets.
- Added the clarity-before-stimulation gate and locked expensive 3D/VFX work
  behind an approved animatic or wireframe.

## v0.17.0 (2026-08-13)

### Cleanup-first architecture and honest measurement

- Added a calibrated architecture gate with evaluator/config hashes, static import
  cycles, repository layer rules, forbidden dependencies and parse-error evidence.
- Split asset usage persistence and index migration beneath the registry, removed
  the registry/catalog/memory cycle and kept legacy imports behind a compatibility facade.
- Corrected project scoring to normalize against the current sum of possible points;
  adding a gate can no longer create a false 100/100 result.
- Made storage audit JSON machine-safe with one parseable document and preserved
  human display size as data.
- Added Cleanup-first R&D rules, bounded exception requirements and durable failure memory.
- Kept the 0.17 upgrade transactional: user media, profiles, outcomes and unknown files remain protected.

## v0.16.0 (2026-08-13)

### One publishing hub and downgrade-safe artifact governance

- Unified READY and PUBLISHED packages under `videos/_PUBLISH_HUB/` with one
  `START_HERE.md` entry point for long-form, Shorts and remix packages.
- Enforced exactly one delivery video per package, SHA-256 validation,
  `artifact_revision`, and fail-closed rejection of version-like delivery names.
- Added audited retirement for superseded package media and active `_out` render
  iterations while preserving raw footage and canonical source files.
- Added a complete downgrade-name inventory and exact-duplicate hard-link flow;
  user paths stay valid while identical bytes occupy one physical allocation.
- Fixed Windows CP950 console failures for multilingual publishing JSON.
- Upgraded the public architecture and managed auto-update window to 6.2 / 0.16.

## v0.15.0 (2026-08-13)

### Efficient templates and evidence-gated cinematic craft

- Added `template_compiler.py`: one-video style lock, intra-video layout variation,
  16:9/9:16 reflow, structural-only cache, fatigue control and compact render briefs.
- Wired the compiler into the visual director, long-form cards and vertical Shorts.
- Added `mediastorm_craft.py` and an auditable benchmark for shot grammar, camera,
  editing, sound, color, graphics/VFX and quality control.
- Expressive transitions now require shot-pair evidence. Missing action, direction,
  foreground occlusion or motion evidence automatically falls back to a clean cut.
- Production template renders hide internal labels such as `HOOK`, `LOWER THIRD`
  and style names unless explicit debug labels are requested.
- Upgraded the public architecture to 6.1 while preserving transactional, protected
  user data and compatible automatic updates.

## v0.13.1 (2026-08-12)

### Complete public architecture rebuild
- Published the private-safe architecture layer as redistributable source: context routing, asset
  intelligence, bounded knowledge, visual master, aesthetic/thumbnail scoring, tracking,
  Quality-95 review, publishing hub, storage lifecycle and outcome learning.
- Expanded the bundled `$video-autopilot` Skill with progressive reference routing and hard visual,
  editing, evidence, privacy and update contracts.
- Added deterministic allowlist sync, privacy fail-closed checks and `AUTOPILOT_MANIFEST.json`.
- Added procedural Bright Editorial and motion fallbacks. A clean clone works without the optional
  Motion Kit; installing it automatically upgrades the available visual assets.
- Rebuilt one-command health checks for the complete public architecture.
- Kept media, analytics, credentials, machine paths and user outcomes out of the release; runtime
  learning stays in protected local paths.
- Preserved the v0.13 compatibility window for transactional, non-destructive updates.

## v0.13.0 (2026-08-12)

### Complete open-source distribution and safe iteration
- Added `release-manifest.json` as the only public ownership boundary. The release is allowlisted;
  user media, profiles, credentials, analytics, local outcomes and unlicensed assets are protected
  and cannot enter a managed package.
- Added `src/release_manager.py`: deterministic release zip, archive + per-file SHA-256, stable
  release channel, semver/compatibility checks, legacy version detection, transactional backups,
  idempotent install state, automatic rollback and manual rollback.
- Compatible updates can run automatically, at most once per 24 hours. Major/incompatible updates
  and locally modified managed files return `CONFIRM_REQUIRED`; update-channel failure never blocks
  video work.
- Added standalone `install_or_upgrade.py` so copies older than the updater can bootstrap directly
  from the signed-by-hash release channel.
- Added a distributable `codex-skill/video-autopilot` with a managed-marker sync contract. Existing
  unowned skills are never silently adopted.
- `system_health.py` now includes release-manager behavior and release-system core files.
- Documented installation, safe automatic iteration, rollback and maintainer release steps in both
  Chinese and English.

## v0.12.0 (2026-08-06)

### Readability & truthfulness gates（實測校準三連發）
- **S-R reading-speed gate**: per-caption chars/sec — warn >5, **fail >7**.
  Field-tested: a 13-char two-line caption at 0.74s = 17.6 c/s is physically unreadable.
  Precedence: readability (S-R) **beats** caption density (S-O). Dwell must scale with text length.
- **S-P risky-claim lint (fail-level)**: captions containing absolute quantifiers (滿/都是/整X/每X),
  counts, material claims (原木/石條), dark-color claims (墨綠), superlatives (世界最/僅此一家)
  or promo claims (吃到飽) now **require an evidence entry** (`SPEC["evidence"][caption]`) or the
  build blocks. Derived from an adversarial audit that refuted 29 captions — 80% fell in these
  six machine-detectable classes. Not a word ban: "use it and show your receipt".
- **S-Q first-frame quality (warn)**: flags a chosen first frame whose sharpness is <60% of the
  best candidate in the material pool (free data from scan-time `_scan.json`), listing sharper
  alternatives. Content judgment can override (motion blur on waterfalls is legitimate).
- **S-A relaxed structurally**: the "what" line may now sit as seg1's first caption — fitting two
  captions inside a ≤2.0s first cut guarantees an S-R violation, so identity is carried by the
  place line + persistent address bar.
- `channel_tracker`: multi-platform `record_metrics()` / `platform_table()` (yt/ig/fb) with
  hard input validation; defensive against legacy action rows.
- New knowledge: `knowledge/genre-editing-craft.md` — six-genre editing grammar
  (gaming / unboxing / DIY / pets / education / general technique), 115 real sources,
  web-researched tier (below own-teardown tier; upgrade path documented).
- Plan skeleton: unified one-copy-for-all-platforms COPY block; evidence dict scaffold;
  S-R/S-P/S-Q rules embedded.

# Changelog

All notable changes to **video-autopilot-kit** are documented here.
Format loosely follows [Keep a Changelog](https://keepachangelog.com/).

## [0.11.0] — 2026-07-28

**A borrowed number wearing an authority label is worse than no number at all.** Four unrelated
parts of the kit turned out to be making the same mistake, so this release fixes it four times.
The Shorts gate shipped **one duration band for every platform** — but the dead zone inside it
was measured on *YouTube* Shorts, and a frame-by-frame teardown of a batch of IG/FB vertical
videos found normal-performing cuts sitting right inside that window; a rule like that doesn't
merely fail to help, it makes your cut worse, because you trust it. `script_gate` shipped a
**jargon whitelist derived from one creator's transcripts** — copy that and you are checking
*your* script against *somebody else's* audience: it waves through the words your viewers don't
know and blocks the ones they've known for years, and you believe it either way. The algorithm
playbook quoted **retention thresholds with no citable source** next to ones that had them. And
the new competitor-teardown tool's OCR reports 0.85-0.92 confidence *while being wrong*, so a
confidence threshold cannot save you from it.

So: the duration band is now **platform-aware**; the four audience word-lists now **ship empty**
with the recipe for building your own; unsourced thresholds are **flagged in place** and a
compliance knowledge base with 53 graded citations lands to enforce **no link, no number**; and
the OCR's boundaries are written into the tool itself rather than left to the reader's judgment.
The two findings that came out of that teardown ship as **a warning and a description, never a
block**, because the batch they came from was all successes with no failure control group —
uncertain knowledge reports numbers, it doesn't hand out verdicts. Nothing here removes a
capability. It removes borrowed certainty.

### Added

**Vertical-Shorts line — the band stops pretending YouTube is every platform**
- **`PLATFORM_RULES` in `src/longform_maker/shorts_gate.py`** — `yt_shorts` (13-25s, dead zone
  26-44s) / `ig_reels` / `fb_reels` (13-60s, no dead zone). Set `spec["platform"]`; omit it and
  you get `DEFAULT_PLATFORM = "yt_shorts"`, which is **byte-for-byte the v0.10 behavior**
  (`DEFAULT_RULES` is now expanded *from* that platform entry, so the table and the defaults
  cannot drift apart). The platform only supplies **defaults for the three duration keys** —
  `rules={...}` is applied afterwards and still wins per key, so you can name a platform and
  narrow its band in the same call. An unrecognized platform name is a **blocking S-B failure**,
  never a silent fallback; `merge_rules(rules, platform)` raises on it, exactly like a typo'd
  rule key. `report["platform"]` records which band was applied.
- **`S-O` caption-rhythm rule (warn level) in `shorts_gate.py`** — a median content-caption dwell
  above `cap_dwell_warn` (1.8s), or fewer than `cap_rate_warn` (30) caption changes per minute,
  produces a warning, and the report carries the two measurements (`cap_rate` / `cap_dwell`)
  whether or not it fires. Measured across the sample batch, **every single video changed
  captions faster than it changed shots** — one of them cut 5 times in 32 seconds while changing
  captions 40 times. The actionable form: when you're short on footage, let the captions carry
  the pace instead of forcing cuts. It **never blocks a build** — the batch was all successful
  videos with no failure control, and a rule that fires on every normal cut just gets ignored.
  New letter deliberately skips S-M / S-N, which the knowledge file already owns as
  human-judgment items (v0.10.0 had to fix an S-B / S-H collision caused by exactly this).
- **`knowledge/vertical-teardown-method.md`** — how to tear down a vertical video with `ffmpeg`
  alone, written so you can run it on your own competitors: scene-detection for cut rate,
  the same detector **cropped to the caption band** (at a much lower threshold) for caption-change
  rate, ASR for speech rate, and a dependency-free snippet that turns the timestamps into
  cuts/min + median gap + gap stdev + lines/min + median dwell. Includes the traps: `-v error`
  **swallows `showinfo` output** (it logs at info level on stderr, so you get an empty list and
  conclude the video has no cuts); every threshold must be hand-checked against a manually
  counted 10-second window before the numbers mean anything; and platform loudness normalization
  makes integrated-loudness readings say nothing about the author's choices. Then the findings:
  three rhythm archetypes separated by **cut-gap standard deviation** (beat-locked ≈0.03-0.32 vs
  narrative-arc ≈0.9 vs static/text-driven ≈1.5-3.4), font choice driven by **background
  busyness** rather than taste, prices as standalone display type, post skeletons (structure and
  sentence patterns only — no source text), and post length determined by where the CTA lives.
  Sample boundary stated up front: n=7, all successes, no failure control, front-of-house
  numbers only — so "coexists with success" is not "causes success".
- **`src/teardown.py` — one command turns a rival's vertical video into comparable numbers.**
  `python src/teardown.py <file-or-folder>` prints cuts/min, the cut-gap distribution
  (median + stdev + shortest), caption-change rate, the **captions÷cuts** verdict that says
  whether the clip is paced by editing or by text, and integrated loudness. **Dependency-tiered
  on purpose**: `ffmpeg`/`ffprobe` are required; `rapidocr-onnxruntime` (~25MB installed here,
  pulls in neither torch nor paddle) and `opencc-python-reimplemented` are **optional** — without
  them the tool skips caption extraction, prints the install command, and **still exits 0** with
  every rhythm number intact. ⚠️ The OCR's limits are written into the module docstring because
  they are easy to misuse: burnt-in captions read at 0.92-1.00, real-world signage at ≈ 0, and
  **a wrong read still reports 0.85-0.92 confidence**, so raising `min_conf` does not filter the
  failures. It exists to read *other people's* finished captions back out — never to generate the
  product names or prices in your own video.
- **`examples/06_teardown.py`** — three fabricated clips, no media, no `pip install`, no ffmpeg:
  two of them share an identical median cut gap and feel nothing alike (0.00 vs 1.15 stdev), and
  a 3-cut clip still reads fast because its captions carry the pace. It also prints whether the
  optional OCR packages are present and what you lose without them, so the degraded path is
  demonstrated rather than promised.
- **`IMPORT_SANITY` in `src/system_health.py`** — a third check class, listed and labelled
  separately from `TESTS` so it is never mistaken for one. Modules like `teardown` are analysis
  tools whose "correct" output cannot be asserted, so instead the health check imports them in a
  subprocess **with every optional package forced to `ImportError`** (a `sys.meta_path` blocker)
  and runs `--help`. That makes "missing optional packages degrade instead of crash" a mechanical
  guarantee rather than a claim in a docstring.

**Script line — the word-lists now ship empty, on purpose**
- **`load_vocab()` / `reset_vocab()` / `vocab_is_empty()` in `src/longform_maker/script_gate.py`,
  and `SPOKEN_OK` / `SUBSTITUTE` / `NEED_PAIR` / `HARD_BAN` now ship blank.** v0.9 shipped these
  four layers pre-filled from one creator's transcripts with a comment saying "replace these" —
  nobody replaces a list that already works. They now start empty and load from JSON:
  `load_vocab("your_audience_vocab.json")` (or a dict) returns per-layer counts, keys beginning
  with `_` are ignored so you can leave notes to yourself in the file, and matching is
  lower-cased. **An empty vocab does not block you**: term scanning is skipped and the gate
  returns a single `lang.no_vocab` warning, so the pipeline runs from day one and the table grows
  later. New words keep their lifecycle — `lang.unknown_term` warn → you grade it → it enters a
  layer.
- **`knowledge/script-retention-craft.md`** — pillars 2 and 3 of the three-pillar script model:
  how to build the four-layer vocab **from your own transcripts** (which is the only place it can
  come from), and the retention-rhythm craft the gate can't check — hook triple, open/close loop
  discipline, payoff density, the one-breath test, and saving your second-best opening for the
  end. Every number in it (60-90s, 45s, 35-40 chars, 20-25%) is labelled a **heuristic starting
  value, not a measured constant**, with the instruction to recalibrate against your own retention
  curve and to measure your real speaking rate before trusting the duration estimate at all.
- **`templates/style_profile.template.md` + `templates/audience_vocab.example.json`** — the
  cumulative counterpart to the 5-minute `voice_profile`. §5 of the template is a vocab audit
  worksheet whose output is the JSON `script_gate` eats; the JSON ships **blank by design** and
  says so in its own `_ship_state` field. The template's own rule for AI-assisted filling is the
  useful part: make the model cite which sample sentence each answer came from — **an answer with
  no citation is one it invented, delete it and ask again.**

**Algorithm line — sourced numbers only**
- **`knowledge/ai-content-compliance.md`** — 13 rules (R26-R38) plus a 10-item pre-publish
  checklist for creators who make content *with* AI: the realistic-media disclosure gate, the
  original-contribution requirement, anti-templating, **the three deepfake red lines (criminal
  liability, blocked at topic-selection time, which is where it's cheapest)**, voice cloning
  restricted to cloning yourself, no metadata laundering, and **R35: only cite numbers that have
  an official source**. Opens with an explicit validity/jurisdiction/disclaimer block — it is a
  2026-07 snapshot across four jurisdictions as *examples, not a list*, it is not legal advice,
  and commercial use warrants a local professional. Starts with a pipeline-exposure exercise
  (label each stage of *your* pipeline SAFE / WATCH / ACT) rather than rules, because the rules
  only mean something against a specific pipeline.
- **`knowledge/ai-content-compliance-sources.md`** — 53 graded citations behind those rules,
  tagged `[official]` (primary) / `[reported]` (press) / `[speculative]` (**no official source
  found — never goes into a script**), each with a stable `§xxx-NN` anchor a rule can point at.
  It's a verification appendix: `grep` the anchor when you need to check a claim, don't read it
  daily.
- **`youtube-algorithm-mastery.md` §2b — the two-machine model (recommendation vs. search).**
  The four traffic surfaces collapse into two machines because their curve shape, lifespan,
  diagnostic metrics and repair actions are all different, and reading both with one set of KPIs
  is what produces "my best-retention video got no views". Covers which machine a topic feeds,
  how to tell from the traffic mix which one picked a video up, the first keyword as the cluster
  steering wheel, and a **four-box checklist that was explicitly demoted from an equation** —
  none of its four variables was ever tested in isolation, its thresholds were regressed after
  the fact from one channel's own samples, and its effect sizes came from n=1 pairings. Every
  threshold is `<fill in>` with §2b-5 giving the SOP for deriving yours from 3-5 of your own
  videos.
- **`youtube-algorithm-mastery.md` §2 — "48h vs day-14", declared the kit's single source of
  truth for post-publish timing.** "48 hours decides everything" is retired (evaluation runs for
  weeks). The replacement is a table: day-0 feed the seed, **0-48h observe and change nothing**
  (swapping packaging inside the test window contaminates the Test & Compare sample you are
  running), day-14 run the decision tree. The one early-kill exception is the **seed-fail triad**
  — impressions stalled *and* CTR below your own ignition band *and* Browse share near zero, all
  three at once; one or two of them lit is what a slow-burning recommendation wave looks like.
  `youtube-algorithm-overview.md`, `youtube-algorithm-2026.md` R18 and `viral-playbook-framework.md`
  now all defer to this section instead of carrying three drifting copies of the deadline.

### Changed
- **`examples/04_shorts_gate.py`** — now runs the same 31s spec three ways: rejected by the
  shipped band, accepted under your own `rules=`, and accepted with **no overrides at all** by
  naming `platform="ig_reels"`. Reports print the platform, the measured caption rate/dwell, and
  gloss warnings the same way they gloss failures — so it's visible that `[WARN]` doesn't stop a
  build. Still no ffmpeg, no `pip install`, no media; still exits 0.
- **`src/shorts_autopilot.py` carries the platform end-to-end** — `scan --platform ig_reels` aims
  the auto-arranged segment lengths at that platform's band and writes `platform=` into the
  generated `_plan.py`, so `build` judges the cut by the same band the plan was designed for.
  (The two silent mismatches found while wiring this up are under **Fixed**.)
- **`knowledge/shorts-mastery-2026.md`** — S8 now carries the YouTube-only caveat and links to the
  measurements; S-B documents the platform layer; S-O added to the mechanical rules with its
  warn-only rationale; the S-A~S-O / S-M / S-N ownership note now spells out why new rules take a
  new letter.
- **`src/longform_maker/script_gate.py` self-test now runs on the shared `gate_core` shell** —
  same PASS/FAIL printing and exit code as every other gate, with the rules themselves staying in
  the file. New assertions cover the vocab lifecycle in both directions: empty vocab must scan
  nothing and emit exactly one `lang.no_vocab` warning, `load_vocab` must populate all four layers
  from a dict *and* a JSON path (ignoring `_`-prefixed keys), and **the shipped
  `audience_vocab.example.json` must both parse and still be blank** — a schema-drift guard that
  also fails loudly if anyone ever "helpfully" fills the example in.
- **`knowledge/script-style-framework.md`** — opens with a map of which of the three script
  pillars each file owns (tone here, audience language and rhythm in `script-retention-craft.md`,
  the mechanical subset in `script_gate.py`), because "sounds like me" and "keeps people watching"
  are different failures with different fixes. Sixth cheat-sheet rule added: **sounding like you
  is not the same as being ready to record.** Getting-started counts raised to ~5 samples to start
  and 10+ before the profile is stable, with the vocab audit as an explicit step.
- **`templates/voice_profile.template.md`** — relabelled the **5-minute minimum version** and
  pointed at `style_profile.template.md` as the cumulative one, so it's obvious which to reach for.
- **`knowledge/meta-lessons.md` M110** — now states *why* the four layers ship empty rather than
  just saying to build your own.
- **`knowledge/youtube-algorithm-overview.md`** — cheat sheet reordered around the two-machine
  question and the corrected timing; Mode E's swap window rewritten to defer to §2's decision
  tree; the file map now lists all six algorithm/compliance files instead of two.
- **`knowledge/youtube-algorithm-2026.md`** — R18 defers to the timing section instead of
  restating a deadline; the AI-enforcement passage is now an entry point to the compliance file
  and marks its own headline figures `[reported]`.
- **`knowledge/viral-playbook-framework.md`** — §3 expanded from a three-line grading scale into a
  runnable adversarial pass: **five attacks** to run against each of your own conclusions (sample,
  measurement window, confounds, causal direction, effect size), a fill-in grading table, and six
  common root causes. Two disciplines added — check a conclusion's grade before citing it, and
  **treat effect sizes as direction, not coefficients**. REFUTED conclusions are now explicitly
  *kept* with the data that killed them, because deleting one guarantees reinventing it.
- **`src/system_health.py`** — the new knowledge files joined `CORE_FILES`, and the report now
  prints three clearly separated classes (`TESTS` / `IMPORT_SANITY` / `CORE_FILES`) so a weaker
  guarantee never reads as a self-test.
- **`SETUP.md` / `SETUP.en.md`** — §3 gained the upgrade path from the 5-minute voice profile to
  the cumulative style profile and its vocab audit; §8 documents `platform=` as the way to pick a
  duration band without hand-writing overrides.
- **`README.md`, `README.en.md`, `knowledge/README.md`, `examples/README.md`** — module tables,
  index entries and the runnable-example list updated for the script line, the compliance files,
  the teardown tool and the platform-aware band.
- **Self-test coverage for both new Shorts rules is bidirectional** — the same 35.5s cut must be
  blocked on `yt_shorts` *and* pass on `ig_reels`/`fb_reels`; `rules=` must be able to re-narrow a
  wide platform *and* widen the default one; S-O must warn on a sparse cut *and* stay silent on a
  dense one, with each threshold overridable independently. Checking only that a rule fires cannot
  tell a working gate apart from one that blocks everything.

### Fixed

Both of these were caught before release, and both are the same shape: **a call convention that
was harmless until a new layer was inserted underneath it.** Pre-merging a rules dict was fine
while "defaults → your overrides" was the whole story; the moment `platform` slid in between the
two, handing a merged dict downstream started overwriting the very band the platform had just
chosen. Neither raised anything.

- **`shorts_autopilot.build()` would have judged every cut by the *default* platform's duration
  band, whatever `spec["platform"]` said.** It called `merge_rules()` itself and passed the result
  to `assert_shorts(spec, r)` — but the merge order is defaults → platform → your overrides, so an
  already-merged dict arrives in the *overrides* slot and clobbers the platform layer. Fixed by
  handing the caller's raw `rules=` straight through and letting the gate merge exactly once
  (`assert_shorts()` now forwards raw `rules=` too, so no caller can reintroduce it). **Why this
  class of bug is the dangerous one**: nothing crashes and nothing errors. A 35s Instagram Reel
  gets rejected for sitting in *YouTube's* dead zone, with a precise, confident, wrong explanation
  attached. A crash sends you hunting for the bug; a plausible wrong verdict sends you back to
  re-cut a video that was fine — and you never doubt the tool, because the tool never complained.
  Regression guard: a 35.5s `ig_reels` spec must survive **`assert_shorts`**, not merely
  `gate_shorts`. The original self-test only exercised the non-asserting path, which is precisely
  how a defect hides one function above the thing you tested.
- **`build()`'s post-gate QA and `REPORT.md` would have been measured against a different band
  than the gate used.** The thresholds reused after the gate were still merged *without* the
  platform, so the finished-file duration check and the generated report could quietly contradict
  the gate that had just passed the same cut — one document, two sets of numbers, no error
  anywhere. They now re-merge with `spec["platform"]`, so gate, QA and report are guaranteed to be
  quoting the same band.

### Removed

*(Removal notes name the **category** that left, never the value — a changelog that quotes the
number it just deleted becomes that number's last surviving publication.)*

- **The back-office-readout thresholds are gone from the algorithm line, and "relabelled" no
  longer counts as removed.** The weekly-KPI table in `youtube-algorithm-mastery.md` §TL;DR and
  the teaching-checkpoint retention table in §3 both shipped concrete values; the checkpoint set
  was additionally restated in `youtube-algorithm-overview.md`'s cheat sheet and in Modes B and D,
  so one edit could never have finished the job. Both tables are now `<fill in>` in all five
  places, with the regression procedure attached (split your published videos by "did the
  algorithm pick it up", read where the two groups separate). The reasoning, stated once so it
  doesn't have to be rediscovered: **CTR / AVP / retention / traffic-mix percentages are things
  only a channel's own Studio can see**, which means any specific threshold with no citable source
  *is by definition somebody's private readout, whatever label sits above it*. An earlier pass had
  left those tables in place under a "working thresholds, not public benchmarks" caption and
  treated that as sufficient — it wasn't. A weaker label on an unchanged number still gets copied.
  **Deliberately kept, and why**: §4's CTR grading band (2-4% / 4-6% / …) still prints ranges.
  It is a *scale*, not a target — it says what a number means, not what yours should be — and the
  two values you actually act on (your ignition band, your detonation band) sit right beneath it
  as `<fill in>`. It stays flagged as "direction only, no citable source"; if you find it being
  used as a pass/fail line anywhere in the kit, that's a bug — open an issue.
- **⚠️ Supersedes a claim made in 0.10.0.** That release's Removed section ends its
  `viral-playbook-framework.md` entry with "the four remaining bare numbers in §2 station 6 are
  now explicitly labelled as public 2025-2026 benchmarks rather than self-measured values."
  **Read that as a description of a bug, not of the current file.** The label was wrong — this
  repo never held a citable source for those four — and the numbers themselves were dropped, not
  relabelled; §2 station 6 now carries `<fill in>` plus the measurement recipe and says so in
  place. The 0.10.0 text is left unedited because rewriting history hides the mistake, but no
  reader should take it as the shipping state.
- **The four `script_gate` audience word-lists ship blank** (`SPOKEN_OK` / `SUBSTITUTE` /
  `NEED_PAIR` / `HARD_BAN`). What left was *one creator's* jargon grading, not the layering — the
  four-layer lifecycle is intact and `load_vocab()` fills it from your own transcripts. The
  shipped `templates/audience_vocab.example.json` is asserted blank by the self-test, so a
  well-meaning future fill-in fails loudly instead of quietly re-adopting somebody's vocabulary.
- **`youtube-algorithm-mastery.md` §2b-5 no longer ships the three-video comparison it was
  derived from** — that was a single channel's per-video analytics. The section is now the
  procedure for generating the equivalent table from 3-5 of your own videos.

## [0.10.0] — 2026-07-28

**Three isomorphic production lines.** Until now the kit answered one question: how do you
make *one long-form video* well? It now runs three lines — teaching long-form, vertical
Shorts, and an interview show — and they are deliberately built to the same shape:
**a knowledge layer (why the rules exist) → a mechanical gate (so nobody has to remember them)
→ a one-command driver**. Learn one line and you've learned all three; adding a fourth means
filling in the same three slots. The new lines also share their plumbing with the old one:
one gate shell, one set of A/V helpers, one health check.

### Added
- **`src/longform_maker/shorts_gate.py`** — vertical-Shorts mechanical gate, **pure Python**
  (no ffmpeg, no Pillow, no numpy). That is a property of *the file*, and it only survives if you
  import it flat — `sys.path` → `src/longform_maker/`, then `from shorts_gate import …`, which is
  what `examples/04_shorts_gate.py` does. `from longform_maker.shorts_gate import …` runs the
  package `__init__`, which eager-imports `fx_lib` and therefore needs numpy + Pillow; copying
  `shorts_gate.py` + `gate_core.py` out works too. Nine rules: opening identification (subject name +
  one line of "what this is"), duration band + dead zone, first-cut deadline, loop alignment
  (last segment must return to the first clip *and* land on its exact in-point), persistent
  info bar, captions bound to **segment indexes instead of hand-typed timecodes**, no caption
  on the loop segment, no caption spanning a cut, and a white-first color budget. Every number
  in `DEFAULT_RULES` is an **example calibration, not a universal law** — override per call with
  `rules={...}`; `merge_rules()` raises on an unknown key rather than silently keeping the default.
- **`src/shorts_autopilot.py`** — one-command vertical-Shorts flow that leaves exactly one
  human/AI judgment in the middle: *look at the frame and write what it says*. `scan` normalizes
  clips to 9:16, reads GPS, renders a contact sheet plus blow-ups of on-screen text, and writes a
  `_plan.py` skeleton with segments pre-ordered and the text left blank; `build` runs the gate,
  cuts the Short, then auto-QAs it (spec / duration / loudness / loop / caption-alignment frame
  grabs) into proof images and a `REPORT.md`. Needs **Pillow + numpy**; paths come from
  `VIDEO_KIT_SHORTS_INBOX` / `VIDEO_KIT_BGM_ROOT` / `VIDEO_KIT_PROJECT_ROOT`.
- **`src/interview_gate.py`** — interview planning gate (I-A…I-E): required guest fields;
  **every achievement must carry a source** — a guest with no verifiable numbers doesn't get
  booked; screenshot permissions must map to an actual achievement (otherwise the consent form
  can't describe them); at least one guest link; no `TODO` residue. Copy the file out on its own
  and it falls back to an embedded shell, so behavior is identical outside the repo.
- **`src/interview_autopilot.py`** — the interview line in three commands (`invite` → `plan` →
  `build`) and three copy-pastes. `plan` runs the guest gate *and* `plan_gate`, renders the
  seven deliverables (host script / question outline / guest prep kit / consent form / recording
  checklist / publish kit / Shorts cut list), and schedules the episode into `channel_tracker`
  (pre-call, record day, publish day, D2/D7/D28). **Compliance is deliberately not automated**:
  `plan` writes "pending review", the gate blocks on it, and you pass `--compliance-ok` yourself
  after walking your platform's AI-content policy checklist. Episode folders are generated
  **ASCII-only** so non-UTF-8 consoles don't break.
- **`templates/show_profile.template.md` + 11 templates in `templates/interview/`** — every word
  of every deliverable lives in a template; the code only substitutes `((fields))`. **Change the
  wording in the template, never in the code.** Two different safety nets, not one: a template
  field the code forgot to pass **raises** (`render()` asserts no `((field))` survives, so a
  half-rendered deliverable can't be written at all), while a *show-profile* field you simply
  haven't filled in yet renders as a visible brace-wrapped placeholder and prints a WARN naming
  it — never a plausible-looking invented value. Note the placeholder text is Chinese
  (`{你的節目名}` …); grep the output for a literal `{` rather than for an English word.
- **`knowledge/shorts-mastery-2026.md`** — the Shorts knowledge layer: duration bimodality, the
  ≤2s first cut, real loops, persistent identification, research baselines S1-S12, the twelve
  editing rules S-A…S-L (**the labels are owned by `shorts_gate.py`** — a gate message and the
  knowledge file always mean the same thing by the same letter) plus two human-judgment items
  S-M / S-N that have no assert, and how to read swipe-through rate (thresholds you calibrate
  yourself).
- **`knowledge/interview-show-playbook.md`** — the interview knowledge layer: invite → 7-doc kit
  → per-track recording → edit → packaging, six hard rules, and why the compliance stamp can only
  be applied by a human.
- **`src/longform_maker/gate_core.py`** — the shell every gate shares (`report()` /
  `make_assert()` / `selftest_runner()`): one return shape, one assert-message format, one
  self-test print style. **The rules themselves stay in each gate's own file** — not centralizing
  them is what keeps them from contaminating each other.
- **`src/av_util.py`** — the mechanical bits every autopilot needs (subprocess wrapper that
  survives non-ASCII output, utf-8 writes, ffprobe duration, frame grabs, contact-sheet tiling),
  in one place so two copies can't drift.
- **`capcut_helpers.check_caption_linebreaks()` + `word_captions.scan_line_quality()`** — M108
  as a delivery-side gate: dangling line ends, dangling line starts, split compounds and
  over-long lines are now caught in a finished `.ass` (including hand-edited or externally
  produced subtitles), using the **same constants** the generator side already enforces.
- **`capcut_helpers.check_bgm_coverage()`** — M79 as a check: finds windows where the music has
  actually stopped under the narration instead of trusting the build script.
- **`examples/04_shorts_gate.py`** — a broken cut blocked on three rules at once, the fixed cut
  passing with its caption times computed from segment indexes, then the same 31s cut accepted
  under *your own* thresholds. **No ffmpeg, no `pip install`, no media.**
- **`examples/05_interview_plan.py`** — the same fictional guest BLOCKED while one achievement
  has no source, then PASSING once it's filled in. Also no ffmpeg, no `pip install`, no media.

### Changed
- **`README.md` / `README.en.md`** — repositioned around the three production lines (each with
  its knowledge layer / gate / driver), new module-table rows for the Shorts and interview lines
  and the shared `gate_core` + `av_util` foundation, and a note that "lines" and "paths" are
  different axes: a line is *what kind of video*, a path is *how you make it*; all three lines
  run on Path 1.
- **`SETUP.md` / `SETUP.en.md`** — two new optional sections, both skippable if you don't run
  that line: **7️⃣ Interview show** (five questions: show name / host name / audience landing
  link / recording tool + fallback chain / word-for-word sign-off, plus the `CLUSTER` and
  `PLATFORMS` fields the consent form quotes verbatim) and **8️⃣ Shorts rule calibration** (which
  threshold each measurement feeds, and the two-step method — set thresholds from your best 3-5,
  then **confirm your worst 3 get blocked**; a threshold that skipped step 2 is decoration).
- **`examples/README.md`** — corrected the blanket "no `pip install` required" claim: 01 / 02 /
  04 / 05 need nothing, but `03_premium_fx.py` needs Pillow and `src/shorts_autopilot.py` needs
  Pillow + numpy; 03's ffmpeg requirement is now stated too, and 04 / 05 are marked as needing
  neither ffmpeg nor any media.
- **`src/system_health.py`** — now also runs the new self-tests (`gate_core`, `shorts_gate`,
  `av_util`, `interview_gate`, `interview_autopilot`), so a broken new line turns the single
  verdict RED like everything else.
- **`config.example.py`** — documented `VIDEO_KIT_SHORTS_INBOX` and `VIDEO_KIT_BGM_ROOT` (one
  BGM subfolder per mood, referenced from the spec so swapping the mood never touches code) plus
  `VIDEO_KIT_PLAN_ROOT` for the interview line, with the ASCII-folder-name warning.
- **`knowledge/meta-lessons.md`** — added M107 (**on-screen numbers must be real back-office
  screenshots; someone else's numbers never air without a screenshot they gave you**) and a new
  §Shorts section carrying S-A…S-L (plus the assert-free S-M / S-N), each written as symptom /
  root cause / permanent fix with the matching assert.
- **`knowledge/viral-playbook-framework.md`** — a Shorts column for the whole framework: first
  frame + first second replaces CTR (autoplay means there is no thumbnail to click and no second
  chance), swipe-through rate replaces AVP, loop rate is an **independent** dimension rather than
  a byproduct, and old Shorts hit a recommendation cliff around 28-30 days — so read KPIs inside
  that window, not after it.
- `knowledge/README.md` — indexed the two new knowledge files; `knowledge/capcut-automation-sop.md`
  and the craft/algorithm docs picked up matching cross-references.
- **Every self-claim in the repo was audited as an assertion, and the ones that no longer held
  were corrected** (a dedicated claims-only pass — see the new **M111**):
  - `README.md` / `README.en.md` — the banner said voice / strategy / community numbers are
    "all blank templates". Two thirds of that was true and the middle third was not: `knowledge/`
    **is** the author's methodology, shipped on purpose. The banner now says what is actually
    guaranteed (no account names, no analytics readouts, no personal profiles; word-lists and
    thresholds are blank or explicitly labelled examples) and states the exception out loud.
  - `knowledge/viral-short-playbook.md` — the reference channel was tagged "(illustrative)",
    which reads as *made up*. It is a real channel, deliberately unnamed. The header now says
    **anonymised, not fictional**, and the "why study it" section no longer characterises the
    channel's size in metric terms or presents its paraphrased interview quotes as citable.
  - `knowledge/shorts-mastery-2026.md` §2 — the S1-S12 table said "third-party consensus" but
    read like sourced benchmarks. It now states plainly that **this repo kept no clickable source
    for any of those numbers**, so they are hypotheses to calibrate against, not facts to quote.
  - `src/longform_maker/script_gate.py` — `SPOKEN_OK` called itself an audit of "an example
    channel"; it is one real channel's transcript audit, topic- and market-specific. Said so.
- **`knowledge/meta-lessons.md` — added M111**: sanitization *claims* need their own audit pass,
  because three failure modes survive a content scan — a removal note that quotes the thing it
  removed, a relabel passed off as a removal, and an absolute rule the file itself breaks.
  Companion to M100 (which covers scanning the content); M111 covers verifying the description.
  `M1-M110` → `M1-M111` across the docs.

### Removed
- **Author-nicknamed back-compat aliases dropped.** The keyword-map constants, the teaching
  preset keys, and the dual-tier caption helper each carried a second, author-nicknamed name
  kept for compatibility since 0.3.0. The neutral names (`EXAMPLE_BROLL_CONTENT_KEYWORDS`,
  `EXAMPLE_KEYWORD_MAP`, `PRESET_STYLES["teaching_primary"]` / `["teaching_secondary"]`,
  `apply_teaching_dual_tier`) have shipped alongside them for seven releases and are now the
  only names. If you pinned the old spelling, rename the import.
- **`subtitle_corrections.py`'s built-in dictionaries reduced to word scope.** The example
  entries were derived verbatim from one creator's own narration (including a personal sign-off
  line). The dictionaries were already **off by default** (`use_builtin_corrections=False`), so
  no default behavior changes; if you had opted in and relied on a specific entry, pass it via
  `extra_corrections={...}`.
  A later pass caught the leftovers: `CHINESE_HOMOPHONE_CORRECTIONS` still held whole *phrases*
  lifted from that same narration (a phrase-length entry reconstructs the speaker's sentence,
  not just a word), and `scan_potential_errors()` still flagged the matching patterns.
  A third pass corrected the description as much as the data: the module docstring had gone on
  listing the removed pairs in its "supported errors" bullets — **a doc line that quotes the
  entries the dict just dropped republishes them** — `PHRASE_CORRECTIONS` still carried one
  verbatim narration phrase behind an "example" comment, and the scanner still looked for the
  author's brand casing after the dict had stopped correcting it.
  **What the file now claims, precisely:** every remaining entry is **word-scoped** (no
  phrase-length entry, so nothing reconstructs a sentence) and the only phrase entry is
  synthetic; the brand / transliteration / abbreviation words are still **one speaker's real
  mishear tendencies kept as illustration**, not a neutral universal list — which is why they
  ship off by default and the docstring says so instead of calling them generic. Keep your own
  dictionary word-scoped for the same reason, and keep phrase entries in `extra_corrections`.
- **Speaker-specific vocabulary dropped from the example topic maps.** `EXAMPLE_KEYWORD_MAP`'s
  `topic_intro` shipped a real greeting/retention boilerplate as its keyword list, and two topics
  carried one product's feature vocabulary — i.e. someone's voice signature and product spec baked
  into a public constant. Replaced with neutral placeholders. Both maps are **off by default**
  (the zero-config path is filename↔caption token matching), so nothing changes unless you were
  explicitly passing `keyword_map=EXAMPLE_KEYWORD_MAP`; if you were, write your own from your
  own transcripts — that was always the intent.
- **Every per-account engagement figure dropped from `knowledge/ig-caption-patterns.md`.** The
  like / comment / share / save tables were rounded real measurements from other people's public
  Instagram accounts, carrying a disclaimer that called them synthetic — which was simply untrue.
  Both tables are gone; what remains is the ranking that actually carries the lesson (list-type
  and route-type captions out-save single-spot captions; menu+rating captions out-save everything)
  plus `<fill in>` columns for your own Insights. **The kit publishes no account's back-office
  readouts — not the author's, and least of all a third party's.** (Figures a third party has
  themselves made public, quoted with a working source link — e.g. the reference-channel row in
  `knowledge/teaching-niche-playbook.md` — are the one exception, and they stay citation-first:
  no link, no number.)
- **The ignition thresholds in `knowledge/viral-playbook-framework.md` are now `<fill in>`.**
  The two CTR bands, the AVP floor, the sub-conversion floor and the traffic-structure
  percentages read as industry benchmarks but were back-fitted from a single channel's readouts
  and carried no source. Each is replaced with the **procedure for regressing the threshold out
  of your own published videos** (split them by "did the algorithm pick it up", find where the
  two groups separate), plus a warning that a threshold derived from <5 videos is a checklist
  item, not a kill switch. The four remaining bare numbers in §2 station 6 are now explicitly
  labelled as public 2025-2026 benchmarks rather than self-measured values.
  **The old values are deliberately not restated here** — a changelog that quotes the numbers it
  just removed republishes them, and someone else's back-fitted threshold is worse than no
  threshold.
- **The IG caption "reference quotes" are now sentence-skeletons, not transcriptions.** An earlier
  pass placeholdered the *nouns* (venue, district, opening hours, floor layout) but left the
  surrounding sentences word-for-word from real posts on other people's accounts. That is the same
  leak with an extra step: **one full original sentence pasted into a search box finds the post,
  and the post carries the shop name, the address and the Plus Code.** Every hook line, closing
  line and verdict line across all three archetypes is now a `{句型}` placeholder, and the file
  states the rule explicitly so the sentences don't get filled back in. The series-title brand
  asset ("<name> in <region>"-style opening card) is likewise no longer a specific account's
  wording — pick your own; a series name *is* the account's identity.
- **The travel itinerary example in `knowledge/video-craft-playbook.md` is no longer a shooting
  list.** "N-day trip → these five kinds of spot" was a genericized copy of one real trip, and a
  fixed combination of spot types plus a trip length reads back as *where the author went*. It is
  now "one shot per point worth its own video", with a note that another person's itinerary has no
  transfer value anyway.
- **Region-pinning example platforms broadened.** The community questionnaire, the mobilization
  template and three knowledge files all named the same two chat platforms as *the* pair, which is
  a geographic tell (that pair is regionally specific) as well as one person's actual stack. They
  now read as roles — chat community / group chat / newsletter / social platforms — so an adopter
  in any market fills in their own. Same reason the country flag and the capital-city timezone
  were removed in earlier passes.
- **The reference channel behind `knowledge/viral-short-playbook.md` is no longer identifiable.**
  That file had been anonymized to "a large teaching channel (illustrative)", but the anonymization
  was only half applied: the beat table still carried the promo video's **subtitles transcribed
  word for word** plus the name of the product being sold, and `knowledge/autopilot-workflow.md`
  named the channel outright in the cheat-sheet line pointing at that same file — which un-anonymized
  everything. The caption column now describes **what each line does structurally** instead of
  quoting it, and the cross-reference is generic. Another creator's ad copy is theirs; the reusable
  part was always the beat structure, never the words.
- **The teaching-niche playbook no longer hands you someone else's signature pillars.** The
  "pick three core skills" SOP, the chapter-title list, the title-rewrite table and two hook
  examples all used the same three very specific software problems as their worked example —
  specific enough that searching one of them lands on a single channel. They are now fill-in-the-blank
  (`{功能名}怎麼開` / `修{那個常見錯誤}` / …), with a note that pillars and chapter names must come
  from **your own** search-terms report: copying another channel's pillar set means competing for
  that channel's audience with an imprecise version of their content. Same edit applied to the
  duplicate of that section in `knowledge/youtube-algorithm-2026.md`.
- **`asset_scanner.scan_bgm()` no longer classifies by one person's filename convention.** The
  BGM heuristic matched **the author's own Chinese filename prefixes** and emitted his private
  content-type labels — a rule that could only ever fire on his machine, and that produced
  category names matching nothing else in the kit. The prefix table is now the module-level
  `BGM_PREFIX_MAP` with neutral ASCII example keys, and the emitted `best_for_content_type`
  values are the **Registers the workflow actually documents** (`High-Demo` / `High-Reflective` /
  `High-Update` / `Low` / `Vlog`), so a scanned `index.json` lines up with
  `knowledge/autopilot-workflow.md`. Prefix matching is language-agnostic — put your own prefixes
  in the map. Unmatched files are no longer `"unknown"` with no trace: they get
  `content_type = "unclassified"` and the prefix itself as a tag, and `scan_all_assets()` still
  preserves whatever you edit in by hand. **If you were relying on the old CJK prefixes, add them
  as keys.**
- **`broll_audit._MAIN_PATH_HINTS` no longer carries a Chinese folder name.** One hint was a
  CJK word for "official site" — i.e. one creator's folder naming compiled into a public
  classifier, next to nine ASCII hints that no adopter's paths would miss. It is dropped
  (`website` / `product` / `demo` already cover the concept) and both the constant and M86 now
  state the actual contract: **the hints are ASCII; if your folders are named in your own
  language the segment falls to the conservative `generic` default — extend the tuple or, better,
  pass `is_main=True/False` explicitly.** Only paths containing that specific word change
  classification.
- **Internal shot IDs, asset filenames and per-video measurements pulled out of the lessons file.**
  M81 / M85 / M86 / M87 still described the bugs using the offending build's segment indexes,
  a stock clip's real filename, the raw source filename of a
  dropped asset, and that video's exact generic-vs-main second counts. Together those reconstruct
  one specific published video's b-roll layout, which is why the same class was removed from the
  Shorts lessons in an earlier pass. Each is now described by its **shape** ("the same stock clip
  placed in three different sections", "generic roughly 2:1 over main") — the rule and the fix are
  unchanged, and the mechanical checks that enforce them were never keyed to those values.
- **The last six numbers in `knowledge/viral-playbook-framework.md` §2 are gone too — and the
  label that was covering for them.** An earlier pass removed the CTR / AVP / sub-conversion
  thresholds but *kept* the seed-fail triad, the stranger-share-of-test-pool figure and four
  "other signals", **relabelled as public 2025-2026 benchmarks**. They were not: they are one
  channel's own regressed working thresholds, and this repo never carried a source link for a
  single one of them. **Relabelling private analytics as an industry benchmark is worse than
  leaving them unlabelled** — it launders a back-fitted number into something a stranger will
  trust enough to kill their own video with. All six are now `<fill in>` plus the procedure for
  regressing them out of your own published videos, and the file carries a three-class number
  policy at the top (readout-derived thresholds → `<fill in>`; relative multiples → written out,
  they're definitions not readouts; second-hand industry claims → marked "second-hand, no
  source") so the rule can be re-audited mechanically instead of trusted.
  **The removed values are deliberately not restated here**, for the same reason as above.

### Fixed
- **`final_delivery_qa()` could print `DELIVER OK` without checking anything.** Passing just
  `video` ran the picture-only checks and reported success — the audio gate, caption-sync gate
  and full-frame privacy scan had never executed. Added `profile='teaching_longform'`, which
  forces the audio / caption-sync / M108 / M79 checks on and treats a missing `voice`, `ass`, or
  `sheets_dir` as **BLOCKED** instead of green. **The signature is now keyword-only after
  `video`** — the old positional order silently bound `ass` to `contact_out` and `sheets_dir` to
  `audio`, leaving the real arguments `None`, which the profile then reported as missing: a call
  written straight from the docs would be **permanently BLOCKED, and a BLOCKED gate looks exactly
  like a gate doing its job**. Mis-calls now raise `TypeError` immediately.
- **`detect_flash()` flagged every fade-to-black transition as strobing.** The old rule ("two or
  more black segments, or any segment under 1s") meant a perfectly normal video with six
  section-boundary fades was reported as a strobe hazard → `deliver_ok=False` forever, with no
  way to tell why. `classify_flash()` now separates the two by time distribution: black segments
  closer together than `cluster_gap`, or shorter than `micro`, are real strobing and block;
  isolated dips are listed as transitions for eyeball confirmation and pass. **A false BLOCK is
  more expensive than a false pass — a gate that is always red teaches people to ignore the whole
  gate.**
- **Shorts duration guidance was self-contradicting.** The bands the craft docs used to
  recommend (20-45s / 40-55s / 15-30s) put roughly half their range inside what measurement shows
  to be a dead zone — too long to carry a gag's rhythm, too short to finish explaining anything.
  Duration is **bimodal, not one band**: `video-craft-playbook.md` and `video-craft-overview.md`
  are reconciled to 13-25s (gag / single surprise) or 45-60s (tutorial / demo) with 26-44s called
  out as dead, `shorts_gate` enforces it via `dur_min` / `dur_max` / `dur_deadzone`, and both now
  say plainly that these are **example values to recalibrate from your own videos**.

## [0.9.0] — 2026-07-25

**Ops autopilot + three-gate production line.** The kit now covers the *operations*
half of running a channel — not just making videos, but knowing what to do each day,
whether the system is healthy, and whether an idea deserves to be written at all.

### Added
- **`src/channel_tracker.py`** — hands-off ops state machine: per-video D2/D7/D28
  snapshot scheduling + owner/due pending-action tracking in a single
  `channel_state.json` (template: `examples/channel_state.example.json`).
  One command prints "what is due today". 11-check self-test.
- **`src/system_health.py`** — one-command kit health check: runs every module
  self-test + core-file existence, single GREEN/RED verdict, `--quick` mode skips
  ffmpeg-heavy tests. (Immediately paid for itself: caught a cp950 emoji crash in
  `invariants.py` during its first run.)
- **`src/longform_maker/plan_gate.py`** — planning-stage mechanical gate
  (packaging-first): frame tag, machine attribution (browse vs search), >=8
  title×thumbnail pairs (the "can't package it = you don't understand the idea yet"
  kill threshold), compliance mark, cluster keyword. FAIL = don't start writing.
- **`src/longform_maker/script_gate.py`** — pre-recording script gate v2:
  R24 cold-open rules + audience-language 4-tier vocab check (fail-level:
  hard-banned engineering jargon, English terms with native-language equivalents,
  jargon requiring a plain-language companion in the same beat) + retention-rhythm
  checks (open loop, beat length cap, momentum words, mid-video closing-tone ban,
  punch-line variance, and-then chain density). Vocab tiers are fill-in-your-own:
  derive the whitelist from your own transcripts.
- **`knowledge/viral-playbook-framework.md`** — define "viral" with your own data
  (machine-ignition binary judgment / trimmed-median Expected Views / CTR×AVP dual
  gate), the six-station hit-rate system, and the adversarial-verification
  methodology (CONFIRMED / PLAUSIBLE / REFUTED grading with a self-audit list of
  common analysis pathologies).
- **`knowledge/ops-automation.md`** — wiring guide: tracker + health + three gates
  + a daily scheduled AI patrol (with hard safety rules baked into the prompt).

### Fixed
- `capcut_helpers/invariants.py` self-test crashed on cp950 consoles (emoji in
  print) — ASCII markers now.

## [0.8.0] — 2026-07-10

**Two-path repositioning + cross-platform support.** Driven by adopter feedback: CapCut
version/encryption issues breaking draft automation, Mac users who couldn't run the
"primary" path at all, and a clear preference among adopters for the fully programmatic
pipeline. The kit now presents **two first-class paths** instead of "CapCut primary /
ffmpeg secondary".

### Added
- **`src/platform_compat.py`** — standalone Win / Mac / Linux compatibility layer
  (nothing in the kit imports *from* it circularly; `constants` / `paths` import it).
  CJK-font probing with per-platform candidate lists (Windows order preserved so
  resolution is identical to the old hardcodes; handles the macOS 15 Sequoia
  `PingFang.ttc` disappearance), CapCut/Jianying drafts-dir resolution per platform
  (`CAPCUT_USER_DATA` env override), returns `None` instead of raising so callers keep
  their own fallbacks.
- **`detect_draft_format()`** (`capcut_helpers`) — run before any draft-JSON edit:
  detects plaintext vs. AES-encrypted drafts (Jianying CN 6.0+), reports a version hint
  and whether the draft is directly editable, and accepts a project name / draft folder /
  JSON file path. `load_draft()` now raises a guided error on encrypted drafts.
- `TROUBLESHOOTING.md` — new **"CapCut version compatibility & Mac"** section: the
  per-version draft-format matrix (international 6.x-9.x plaintext, Jianying CN ≤5.9
  plaintext / 6.0+ encrypted with no official bypass), the three escape routes, Mac
  draft paths + the `draft_info.json` filename difference, Mac automation limits
  (no AppleScript dictionary → use the programmatic path), and a top-5 workflow-trap FAQ.

### Changed
- **`README.md` / `README.en.md` — two-path repositioning.** **Path 1 = Programmatic**
  (`longform_maker` + `silent_vlog_maker` + the `capcut_helpers` QA gates) is
  cross-platform (Win/Mac/Linux), CapCut-free, and the **recommended default for
  adopters**; **Path 2 = CapCut-assisted** (draft JSON + Computer Use) is Windows-first
  and version-sensitive — it's what the author personally uses, stated honestly as such.
  Added a "Which path should I use?" decision tree up top and a per-module platform
  support matrix.
- `SETUP.md` / `SETUP.en.md` — platform requirements aligned with the two-path model;
  the production section now asks which path you're on instead of assuming CapCut.

## [0.7.0] — 2026-07-09

**Premium motion engine + mechanized caption timing & screen-recording cleanup** (the biggest *visual*-quality jump in the kit so far — v0.6.0 fixed the sound, this one fixes the picture). Motivated by two shipped-video incidents (a recorder panel leaking into a delivered cut; captions drifting 2-3s from narration) plus a 6-lens research pass on what separates "clean" from "premium" motion design.

### Added
- `src/longform_maker/` — new module family for teaching long-form:
  - **`fx_lib.py`** — the premium-motion engine: easing library (`ease_out_expo`, `ease_out_quint`,
    `ease_out_back`, `smootherstep`…), stagger scheduler, per-frame film grain + vignette
    (`texture_pass`), **sub-pixel float Ken Burns** (`ken_burns_frame`, the anti-`zoompan` —
    integer-jitter-free push/pull on stills), **double-layer additive bloom** (tight 4px @60% +
    wide 16px @30%), 45° **light sweep**, and a fully **synthesized SFX kit**
    (whoosh / pop / tick / riser / hit — no audio assets needed). Real self-test.
  - **`word_captions.py`** (M105) — caption timing from **whisper word-timestamps**: auto line-break
    at real pauses (next-token onset), mishear fixes applied *before* line-breaking, dangler-aware
    wrapping, master-timeline conversion (M103 speed-aware), ASS output — plus optional
    **per-line single-keyword emphasis** (numbers-first, one hit per line, resets to white).
  - **`screen_clean.py`** (M104) — screen recordings are default-toxic: enforced **head ≥1s + tail
    trim** (recorder UI lives at *both* ends), chrome crop, blur-pad, mute, and **`blur_boxes`
    targeted blurs** for center-of-frame UI text that cropping can't save. Real ffmpeg self-test.
- `src/capcut_helpers/delivery_qa.py` — four new mechanical gates: **caption-sync spot-check**
  (whisper re-transcribe n sampled lines, char-overlap ≥0.5), **full-frame contact sheets**
  (dense ≤1.5s/frame scan — edge strips can't see center-frame floaters), **scene-pacing 3-band
  audit** (max visual-change gaps 7s/15s/30s by video section), and **dead-air detection**
  (freezedetect ∩ silencedetect; catches the classic "frozen tail + silence").
- `knowledge/meta-lessons.md`: **M104** (screen-recording cleanup, mechanized), **M105**
  (word-level caption timing, mechanized), **M106** (premium-motion wave-1: no static cards >5s,
  sub-pixel-only camera moves, counter triple — expo + fixed digit slots + landing pop with the
  **final frame asserted equal to the true value**, double bloom, SFX aligned to cuts ±50ms,
  split-tone finishing).
- `knowledge/premium-motion-fx.md` — the full wave-1/2/3 upgrade plan with exact parameters
  (easing formulas, 80ms stagger, bloom radii, adelay alignment, curves/colorbalance grade,
  ASS emphasis tags, 1.12x punch-in, chars-per-minute targets, thumbnail hard-gates) **plus a
  10-item "deliberately skipped" list** (zoompan, persistent chromatic aberration, glitch,
  luma flicker, rainbow captions, wall-to-wall overshoot…).
- `knowledge/youtube-algorithm-2026.md`: **R15-R25** — 2026 mechanics updates (Test & Compare now
  judges by watch-time-per-impression; auto-dubbing; Shorts/long-form decoupling; seed-impression
  day-0 playbook; satisfaction signals; tight-cluster browse matching; Communities posts;
  AI-carousel defense; Ask Studio retro questions; the 30s-retention gate; Hype globalization).
- `examples/03_premium_fx.py` — see the whole premium stack in ~3 seconds of output video,
  zero real media: count-up (final frame asserted true), bloom, light sweep, sub-pixel
  Ken Burns, grain/vignette, synthesized whoosh.

### Changed
- `README.md` / `README.en.md`: repo-structure table now lists `src/longform_maker/`.

## [0.6.0] — 2026-06-27

**Pro audio chain + narration-speed timeline sync** (knowledge + technique; the biggest audio-quality jump in the kit so far). Motivated by "the editing sounds amateur" + "you talk too slow" feedback — the fix is the audio, not the picture.

### Added
- `knowledge/meta-lessons.md`: **M103** — making teaching long-form narration sound *pro*:
  **acompressor** to flatten loud/soft swings (a real compressor, not a normalizer — the #1 amateur
  tell), **sidechain-ducked BGM** (voice as the key → music auto-ducks when you speak, floats back in
  the gaps; replaces a static `volume=` duck), **two-pass loudnorm** (`print_format=json` measure →
  `measured_*`+`linear=true` apply, for accurate −14 LUFS without pumping), and a continuous pink
  **room-tone bed** so the gaps aren't dead digital silence. Plus the **atempo speed-sync rule**: a
  single `speed` constant must flow through audio/visual/captions (write it to `offsets['_speed']`,
  consume as `/SP` downstream) or the timeline desyncs; and **tail-length alignment** (fade BGM/mix to
  the *actual video length*, not audio length, so `-shortest` doesn't hard-cut the BGM at ~−23 dB =
  outro click). Closes with **automated delivery gates** (M97): assert LUFS −14±1 / tail RMS<−40 dB /
  audio-vs-video stream |Δ|<0.4 s / last-caption-end ≤ duration — and extracting the chain into a
  reusable, ffmpeg-self-tested helper instead of copy-pasting it into every build script.
- `knowledge/programmatic-video-build.md`: §7 now shows the **pro mix** (voice acompressor +
  sidechain duck + two-pass loudnorm + tail-align) alongside the basic mix; §8 QA adds the
  `audio=True` / `ass=` gate call.

## [0.5.1] — 2026-06-25

**Two new field-lessons from a teaching long-form rebuild** (knowledge-only; no code change).

### Added
- `knowledge/meta-lessons.md`: **M101** — cleaning self-recorded screen footage used as b-roll.
  The reliable fix is to **re-record with the target app maximized** (covering the browser / AI
  panels / IDE beside it) and crop only the OS taskbar — not to post-crop, which clips panels and
  leaves blur bars (and the app's own UI isn't PII, so don't over-crop). Plus: the clean window can
  be in the **middle** (recorder/notification UI is often at *both* ends → dense per-second scan,
  bound extraction to the clean core); a "short" played inside a full browser page needs cropping to
  the **player rectangle** (bookmark bar + others'-videos sidebar leak otherwise); and a **low-res
  contact sheet hides chrome** — check each main-footage window at full resolution.
- `knowledge/meta-lessons.md`: **M102** — on Windows, when a build script's stdout is redirected to a
  file/pipe it defaults to **cp950**, so a `print()` containing `≤` / `✓` / emoji throws
  `UnicodeEncodeError` and kills the whole build — and only in background/scheduled runs, never
  interactively. Reconfigure stdout/stderr to UTF-8 at the top of every build script + pass
  `PYTHONIOENCODING=utf-8` to subprocesses; test once in redirect mode before shipping.
- `knowledge/programmatic-video-build.md`: §0 now carries the M101 screen-capture workflow and an
  M102 build-environment note.
- `M1-M100` → `M1-M102` across the docs (also fixed a couple of stale `M1-M99` references).

## [0.5.0] — 2026-06-23

**Getting started: runnable examples.** A new `examples/` folder with self-contained,
ffmpeg-synthesized demos, so a newcomer can watch the pipeline work end-to-end in ~60
seconds — no real footage and no CapCut required.

### Added
- `examples/01_vertical_short.py` — synthesizes two landscape test clips + a music track
  with ffmpeg, then runs the real pipeline (`normalize_to_portrait` → `build_one_short`
  with multi-color captions + BGM started at its highlight) to produce a finished
  1080x1920 MP4. Verified end-to-end.
- `examples/02_caption_broll_match.py` — pure-Python (no ffmpeg) demo of zero-config
  `auto_sequence_brolls`: name b-roll by content (`coffee.mp4`, `sunset.mov`) and each
  caption gets the matching clip, with filler for the gaps.
- `examples/README.md` + a "See it run in 60 seconds" section in both READMEs.

## [0.4.2] — 2026-06-23

- `_probe_dur()` in `delivery_qa.py` + `screen_rec_cleaner.py` now raise a clear
  `RuntimeError` on a bad/missing media file instead of an opaque `float("")` crash —
  closing the last unguarded duration probes.
- `knowledge/meta-lessons.md`: added **M100** — a single grep gate is necessary but NOT
  sufficient for public-release sanitization; you need adversarial multi-round,
  multi-angle scanning looped until a full round returns zero (distilled from the v0.4.1
  remediation). `M1-M99` → `M1-M100`.

## [0.4.1] — 2026-06-23

**Privacy hardening + the font fix that should've shipped.** A 7-agent audit of the
v0.4.0 drop found that the first sanitization pass missed a layer: hard identifiers AND
semantic-layer fingerprints survived in `knowledge/meta-lessons.md` and a few sibling docs,
and the same personal context lingered in some `src/` docstrings + the example keyword map.
All scrubbed; verified by **5 rounds of adversarial multi-agent re-scan** (hard-identifier /
semantic-fingerprint / triangulation-reconstruction / code-consistency angles) looped until a
full round returned zero, backed by a whole-repo mechanical grep gate.

### Fixed — privacy
- **`knowledge/meta-lessons.md`** — removed real identifiers that slipped through: a personal
  domain, a named real-world location + its giveaway selling-points, a real project name, real
  export filenames, an absolute user path, the author-named keyword map, a real game-project
  name, the channel's brand-keyword fingerprint, and a community-metric anecdote. Also restored
  two `#000000` hex values the prior sanitizer had corrupted (broke the caption-style spec).
- **Semantic-layer scrub** across `viral-short-playbook.md`, `ig-caption-patterns.md`,
  `teaching-niche-playbook.md`, `capcut-text-templates.md`, `agent-token-efficiency.md`,
  `capcut-agent-brief-template.md`, `capcut-automation-sop.md` — generalized author-specific
  signatures, paraphrased real posts, a personal sign-off, and one-off measured telemetry into
  neutral placeholders / clearly-labeled synthetic examples. Methodology preserved throughout.
- **`src/`** — neutralized `EXAMPLE_KEYWORD_MAP` (had real game/project/location keywords incl.
  a street address), genericized an outro-card docstring's shop+address, and removed a residual
  drive path. Author-nicknamed public symbols (the keyword-map constants, the dual-tier caption
  helper, and the teaching preset keys) renamed to neutral names (`EXAMPLE_KEYWORD_MAP`,
  `apply_teaching_dual_tier`, `teaching_*`) — back-compat aliases were kept at the time, so
  existing imports still worked. (Those aliases were dropped in 0.10.0; see below.)

### Fixed — Shorts captions ship at the right size
- **`shorts_vertical.py`** — the public kit was still shipping the *old* vertical-caption font
  (MAIN 82px / ADDR 46px), which gets cropped on a 1080-wide frame. Synced to the corrected
  values (MAIN **124px** / ADDR **58px** / heavier outline) that the private pipeline already
  used, plus the load-bearing "124px = WrapStyle=2 8-char line ceiling" note.

### Fixed — robustness + docs
- `_probe_dur()` now raises a clear error on a bad/missing media file instead of an opaque
  `could not convert string to float` (benefits `find_music_highlight` + `build_one_short`).
- `pick_bgm()` no longer silently returns a too-short track when every candidate is shorter
  than the video — it warns that the pick will loop.
- Broken cross-links repaired (`references/…` paths → flat filenames), README content table
  gains a `knowledge/` row (zh + en), `M1–M96` → `M1–M99`, duplicate `# Video Craft Playbook`
  H1 disambiguated.

## [0.4.0] — 2026-06-23

**Knowledge base drop.** The kit used to ship the *tools* (`src/` helpers) but not the
*know-how*. This release adds a `knowledge/` folder — 20 markdown docs distilling the
methodology behind the tools, with all personal data stripped (creator identity, community,
channel stats, real video titles/addresses, personal script voice → all removed). MIT.

### Added — `knowledge/`
- **`meta-lessons.md`** — M1–M99 "every mistake + permanent fix" canon (look-before-caption,
  no-fabrication, chrome/privacy leaks, image framing, strobing, dead-air, Shorts BGM
  highlight, loudness-swing compression, "self-tests that mock the external tool ship bugs"…).
- **YouTube algorithm** — overview, deep mastery (MrBeast tactics + retention engineering),
  2026 insights, teaching-niche playbook, launch-hype/community-mobilization SOP.
- **Cross-platform craft** — craft overview, playbook, IG caption patterns, viral-short
  structure, 2026 Shorts/Reels best practices.
- **CapCut automation SOP** — agent-ops SOP, brief template, text-template catalog, draft-JSON
  direct editing, Pro paywall map, pure-ffmpeg build pipeline, agent token-efficiency.
- **Script** — a framework for learning *your own* script style (you fill your own profile).

> Sanitized via a 20-agent parallel pass + a mechanical leak gate (grep) over the whole folder.

## [0.3.3] — 2026-06-23

Music intelligence for vertical Shorts — auto-pick the right track, start it at the
hook, and keep the volume even. Distilled from cutting a batch of food/travel Shorts
where ambient picks felt flat and dynamic tracks swung loud→quiet.

### Added
- **`find_music_highlight(bgm, dur)`** — Shorts BGM shouldn't start at the (boring) intro.
  Uses `ebur128` short-term loudness (S) as an energy proxy and returns the start second of
  the most energetic `dur`-length window, so the whole Short rides the chorus/drop. Wired
  into `build_one_short(bgm_start='auto')` (default). Note: do NOT add `metadata=1` to
  ebur128 — it suppresses the per-frame `t:/S:` lines this parses.
- **`beat_rate(bgm)`** — rhythmic-density proxy (ebur128 momentary-loudness peak count per
  second). Ambient tracks ~1/s, upbeat/quick-cut/vocal-chop ~2.5–3/s. Use to tell energetic
  tracks from mood pieces by measurement, not by filename guessing.
- **`pick_bgm(candidates, dur, prefer='energetic')`** — automatic track selection: from a
  list of same-theme tracks, pick the one that is **long enough (no loop)** AND **most
  energetic (highest beat_rate)**. `prefer='chill'` flips it for relaxed footage.

### Fixed
- **BGM volume "swings loud→quiet"** — `build_one_short` now compresses the BGM with
  `acompressor` so the chorus/breakdown dynamics even out (peaks pulled toward the quiet
  parts) while per-beat transients survive. `dynaudnorm`/`loudnorm` do NOT fix this
  (measured); a compressor does (≈8→4 dB loudness swing).
- **Short-track loop seam** — `build_one_short` warns when the BGM is shorter than the video
  (the `-stream_loop` seam jumps audibly = another "swing" source); use `pick_bgm` to avoid it.

## [0.3.2] — 2026-06-22

Patch: two Windows integration bugs in the v0.3.1 code that the string-only self-tests
(no real ffmpeg/ffprobe) didn't catch. Surfaced the first time the vertical-Shorts
pipeline was run end-to-end.

### Fixed
- **`build_one_short` caption burn** — the `ass=` filter value held a Windows drive-letter
  colon (`D:`), which libavfilter parses as an option separator (`original_size`), so
  caption burning always failed on a Windows absolute path. Now runs ffmpeg with `cwd` set
  to the output dir and a **relative** `ass=<basename>` (no colon). (The old first attempt
  used basenames but forgot to set cwd; the fallback used the full colon path — both broke.)
- **`_probe_wh` (M92 letterbox detection)** — `ffprobe -of csv=p=0:s=x` emits a trailing
  separator + CRLF on Windows (`1080x1920x\r`), so `split('x')` returned 3 parts and raised.
  Now parses with `re.findall(r'\d+', …)` (immune to trailing separators / CRLF).
- **self-test regression guard** — added the `1080x1920x\r` parse case to `delivery_qa`'s
  self-test.

> Lesson: a self-test that mocks out the external tool (ffmpeg/ffprobe) only exercises your
> string assembly, not whether the tool accepts the args. New pipelines need at least one
> real end-to-end run before shipping.

## [0.3.1] — 2026-06-20

Hardening + reach. Makes the v0.3.0 QA layer robust on Windows/CJK setups, adds
letterbox detection to the one-shot QA, and ships a new vertical-Shorts pipeline.

### Added
- **`detect_dead_borders(video)`** (M92) — `cropdetect` flags non-full-frame footage that
  was left with dead **letterbox/pillarbox** bars (i.e. a screenshot dropped in without the
  blurred-fill background). Wired into `final_delivery_qa` → `rep['border_flag']` + a
  `M92 border` line in the report, so the same QA pass that catches flash/dead-air now also
  catches un-filled bars. Pairs with `still_blurfill` (the fix).
- **`silent_vlog_maker/shorts_vertical.py`** (M96) — pure-ffmpeg vertical (9:16 1080×1920)
  food/travel Shorts pipeline: `normalize_to_portrait` (phone .MOV → upright 9:16, handles
  mixed −90/+90 rotation via autorotate), `build_multicolor_ass` (per-word multi-color
  emphasis captions, auto emoji-strip), `extract_gps` (read clip GPS for address lookup),
  `build_one_short` (silent footage + multi-color captions + BGM-as-lead-audio). Exported
  from `silent_vlog_maker`.

### Fixed
- **Windows cp950 crash on CJK paths** — `_run()` now forces `text=True, encoding="utf-8",
  errors="replace"` so ffmpeg/ffprobe stderr with Chinese paths no longer raises mid-QA.
- **Scientific-notation-safe ffmpeg parsers** — `silencedetect` / `blackdetect` (and the new
  `cropdetect`) timestamp regexes accept `1.2e-05`-style values (`[\d.eE+-]+`); previously a
  sci-notation timestamp silently fell through to a false `[OK]`.
- **`delivery_qa` self-test** (`python delivery_qa.py`) — regression-guards
  `build_keep_ranges` / `remap_time` / `trim_dead_air_ranges` + the sci-notation black-ts,
  silence, and cropdetect parsers. `shorts_vertical.py` ships its own ASS/emoji-strip self-test.
- **`COLOR_VARIETY` name-clash** — `silent_vlog_maker.COLOR_VARIETY` stays the constants
  7-color named palette; the vertical-Shorts BGR ASS map is reached via
  `from silent_vlog_maker.shorts_vertical import COLOR_VARIETY` (no package-level shadow).

## [0.3.0] — 2026-06-16

Ship-ready QA layer (canon M91–M95). New module `capcut_helpers/delivery_qa.py` —
**run it after every export, before you call the video done.** Distilled from an
8-round fix cycle on one teaching long-form video where each issue *should* have been
caught by the editor, not the viewer.

### Added
- **`final_delivery_qa(video, voice, contact_out)`** — one-shot pre-delivery QA:
  - **M93 flash detection** (`detect_flash`) — `blackdetect` flags footage that strobes
    (action-game combat / flashing effects) or hard brightness dips that read as flicker.
  - **M95 dead-air detection** (`detect_long_pauses`) — `silencedetect` flags 1.5s+
    inter-sentence pauses (recording dead air that drags pacing). Ignores lead-in/trailing.
  - **contact sheet** (`contact_sheet`) — one frame per ~6s, tiled — eyeball every cell for
    chrome leaks / caption-visual sync / image framing.
- **`still_blurfill(img, out, dur)`** (M92) — turn a non-full-frame image/screenshot into a
  clip: same image scaled-up + blurred as the background fill (NOT solid black bars), sharp
  image centered on top, **static** (no `zoompan` jitter).
- **M95 dead-air trim, 3-track synced** — `detect_long_pauses` → `trim_dead_air_ranges` →
  `cut_audio_segments` (voice) + `cut_video_segments` (visual) + `remap_time` (caption
  timestamps), all from the **same cut list** so audio / video / captions stay aligned.
  - ⚠️ Removing audio segments uses **`atrim`+`concat`**, NOT `aselect`+`asetpts`
    (`aselect` often doesn't actually drop audio frames — silent footgun).

### Lessons (see TROUBLESHOOTING.md → "Ship-ready QA")
- **M91** screen recordings/screenshots leak OS chrome — taskbars, file-manager sidebars
  (your drive layout!), browser tabs, **financial dashboards** — crop to the content area
  and frame-audit before using. A full-desktop recording is toxic-by-default.
- **M92** non-full-frame media → blurred-fill background (never solid bars) + static + crop.
- **M93** avoid strobing footage; run `blackdetect` before delivery.
- **M94** when narration names a concrete thing ("the timeline", "the raw files", a past
  video), show the **real** thing — beats generic stock for recognition + credibility.
- **M95** trim 3–4s recording pauses down to ~0.5s; pacing = control of silence.

## [0.2.2] — 2026-06-10

Adopter-readiness sweep (multi-agent, adversarially verified): fixed the remaining
"works on the author's machine, breaks for everyone else" landmines.

### Fixed
- **subtitle_corrections** — the author's personal mishear dict no longer force-applies.
  `use_builtin_corrections` defaults to **False** in the kit, so a stranger's legit
  "cloud computing" / "studio apartment" are NOT force-rewritten to some brand casing.
- **broll_audit.narration_broll_sync_report** — defaults keyword_map to `{}` (was a
  personal content taxonomy → strangers got a vacuous always-pass).
  Now warns loudly when content labels aren't in the map instead of silently passing.
- **caption_broll_matcher** — accepts `pathlib.Path` identifiers (the module's own
  docstring example crashed with AttributeError); Latin tokens now stem (-s/-ing/-ed) so
  "pour"↔"pouring", "sunset"↔"sunsets" align; removed the author's OBS filenames/brand.
- **broll_audit._MAIN_PATH_HINTS** — added generic English hints (main/hero/product/
  interview/tutorial/recording) so non-Chinese hero footage isn't all classified "generic"
  (which made M86 ratio falsely fail / strict-mode crash a valid edit).
- **asset_scanner** — resolves project root from `VIDEO_KIT_PROJECT_ROOT` env, lazily,
  and mkdir's the assets dir (was writing to drive root / crashing scan_all_assets on a
  fresh clone — the v0.2.0 fix only addressed import, not runtime).
- **post_export.add_outro_card** — `font_path` defaults to None → resolves a system CJK
  font at runtime (was hardcoded to the author's Windows Noto path; failed on mac/Linux
  and stock Windows).

### Docs
- TROUBLESHOOTING: `batch_normalize_broll_folder` import is from `silent_vlog_maker`
  (not capcut_helpers); the importable keyword-map constant is the one to warn against.
- SETUP: explicit `templates/` → `profiles/` rename table (stripping `.template` gave wrong
  names for 4 of 6 files).

## [0.2.1] — 2026-06-10

Fix from adopter feedback: "edited output's b-roll doesn't match the captions/audio."

### Fixed
- **Caption↔b-roll matching now works with ZERO config for any user/language.** The
  matcher previously defaulted to the original author's personal Chinese topic map, so
  a stranger's captions matched nothing → all b-roll fell to generic → nothing aligned
  with the narration. Now:
  - Functions default to **filename↔caption token overlap** (language-agnostic) — name
    your b-roll after its content (`coffee.mp4`, `studio.mp4`) and it aligns automatically.
  - `auto_sequence_brolls` tags unmatched captions by their best filename match so
    per-content clips don't collapse into one blob; short content-distinct clusters are
    no longer merged away.
  - Loud `RuntimeWarning` when most segments fail to match (tells you how to fix).
- Renamed the personal topic map to `EXAMPLE_KEYWORD_MAP` (with a back-compat alias) and
  removed the author's private OBS recording filenames / brand tokens from it.

### Added
- `TROUBLESHOOTING.md` — "why your b-roll doesn't align" + the input contract.

## [0.2.0] — 2026-06-10

Bug-fix wave from a full multi-agent pipeline audit (every fix verified with functional tests).

### Fixed
- `capcut_helpers/subtitle_corrections.py` — ASCII brand corrections now word-boundary
  matched ("clearly" no longer becomes "Claudely")
- `capcut_helpers/invariants.py` — internal `_prev_text_len` snapshot no longer leaks
  into draft JSON on the clean path
- `capcut_helpers/caption_broll_matcher.py` — auto-sequencer: inter-cluster gaps now
  filled (true no-gap coverage); consolidation no longer extends trims beyond the
  b-roll's real source duration; mismatch audit now picks the subtitle track by CJK
  character count (was: first track wins)
- `capcut_helpers/text_style.py` — CapCut SystemFont dir resolved at runtime across
  versions (was: hardcoded version dir that dangles after CapCut upgrades)
- `silent_vlog_maker/text_overlay.py` — drawtext fade alpha now uses overlay-relative
  time (overlays with t_start>0 were fully transparent)
- `silent_vlog_maker/effects.py` — kenburns_zoom_in honors portrait target_scale
  (was anamorphic-stretched); kenburns_pan_right actually pans right (expression was
  out of zoompan's valid range)
- `silent_vlog_maker/screen_rec_cleaner.py` — clean_voice_pauses wires min_silence_sec
  into silenceremove (was trimming ALL pauses); clean_screen_recording defaults now use
  the documented v3 crop values (200/80/zoom)
- `silent_vlog_maker/quality_check.py` — audio-leak check implements the documented
  LUFS rule via bgm_only flag, and loudnorm parse failures no longer report as leaks
- `silent_vlog_maker/frame_audit.py` — skips redundant ffprobe when caller already
  knows clip duration (−1 subprocess per clip)
- `silent_vlog_maker/asset_scanner.py` — project-root resolution no longer raises
  IndexError in shallow checkouts (import crashed for adopters)

### Added
- `silent_vlog_maker/shorts_captions.py` — multi-color/size Shorts captions, 3 levels,
  2026 research helpers (safe zone / chunking / active-word karaoke highlight)
- `silent_vlog_maker/shorts_template.py` — no-face viral Shorts template (niche presets,
  hook card renderer, 3 hook formulas)

## [0.1.1] — 2026-06-02

Onboarding + positioning fixes from early adopter feedback.

### Changed
- **CapCut is now correctly framed as the primary editing path; ffmpeg is secondary.**
  Requirements previously listed ffmpeg as required and CapCut as optional — inverted.
  `silent_vlog_maker` (ffmpeg) is now clearly labelled "silent vlogs + post-export only".
- **Computer Use is now documented as a hard requirement.** CapCut has no public API;
  `capcut_helpers` automation works by an AI assistant driving the CapCut GUI via Computer
  Use. README + SETUP now state this up front (it previously wasn't mentioned at all).
- **`SETUP.md` onboarding sped up.** Added a "5-minute minimum start" (3 ★required sections
  vs 3 ⭕optional), and made "let the AI interview you" the recommended low-effort path —
  so adopters can start without filling the entire questionnaire first.

### Fixed
- Removed a broken `docs/` reference in README (the folder doesn't exist).

## [0.1.0] — 2026-06-01

Initial public release — extracted + sanitized from a real, battle-tested personal
creator system into a reusable framework.

### Added
- **`src/capcut_helpers/`** — CapCut Desktop JSON automation library
  - draft I/O with 7-file sync, 4-level mute, text presets, effects swap
  - `post_export` ffmpeg helpers: voice-end trim, **BGM loop-fill (crossfade seam)**,
    player-safe re-encode, outro card
  - AI-subtitle correction dictionary
  - **b-roll audit** (`broll_audit`): generic-vs-main ratio + narration↔visual sync
  - caption↔b-roll matcher + auto-sequencer
- **`src/silent_vlog_maker/`** — ffmpeg-only pipeline utilities
  - 11-dimension raw-clip audit (GPS / capture-time / camera / audio)
  - scene clustering, hi-res frame audit, KenBurns + cinematic grade
  - screen-rec auto-cleanup, b-roll intake normalize, quality check
- **`SETUP.md`** — 6-section onboarding questionnaire (fill-your-own-data)
- **`templates/`** — voice / brand / algorithm / community / content-pipeline / context
- `config.example.py` — path config via env vars (auto-detects current user)

### Security / Privacy
- De-personalized: **no PII, no secrets, no business-sensitive data, no personal
  voice profiles**. `voice_profiles.json` ships as an empty skeleton.
- Paths auto-detect the current user (no hardcoded usernames).
- `.gitignore` excludes all media, `profiles/`, and `config.py`.

### Not included (by design)
- The original creator-specific orchestration layer (personal pipeline rules,
  brand, community config) — define your own via `templates/content_pipeline.template.md`.
## v0.14.0 (2026-08-12)

### Design DNA, subject-bound sheen and honest 3D
- Distilled 33 private visual references into a redistributable, anonymized ten-family design DNA;
  the original images and local paths remain private.
- Added a format-aware design compiler that selects composition, palette, typography, texture and
  motion by topic, role and energy instead of applying one generic template to every video.
- Rebuilt diagonal sheen as a tracked subject-matte effect for tops, cars, glass, plastic and other
  hero objects. Full-frame flashes and using the sheen as a transition are hard blockers.
- Added an evidence-gated MrBeast editing event system for promise opens, value labels, challenge
  ledgers, tracked callouts, scale ladders, proof freezes, money bursts and motivated transitions.
- Added an honest 2.5D/3D planner for depth cards, billboards, turntables, camera-solved composites,
  data spaces and extruded type; unavailable inputs now downgrade explicitly instead of faking 3D.
- Upgraded the public architecture to six planes: Control, Decision, Design, Asset, Execution and
  Evidence, with new Quality-95 blockers and regression cases.
- Preserved transactional upgrades, protected local data and the v0.3+ compatibility window.
# v0.19.0 — 2026-08-13

- Closed-world publishing contract: every completed Shorts `current.mp4` must have exactly one hash-matching publish package.
- Shorts Build now commits QA → storage → publishing registration → registry/index as one required delivery path.
- Added a root publishing shortcut, clickable video/copy links, and `publish open` support; no more hunting through per-job `_out` folders.
- Added non-destructive workspace schema v7 migration plus bounded startup auto-update/re-exec.
- Public upgrade fixtures now cover clean install, compatible upgrade, second-run idempotency, protected files, local modifications, and rollback.
## Unreleased

- Bundle Code Cleanup v0.22.1 with its complete 70-file public source inventory,
  upstream commit pin and hash-bound bundle manifest. Added dependency, tamper
  and fixture-boundary regressions.
- Keep one public workflow implementation in `src`; repository Skill adapters
  forward to it, and standalone Skill installation materializes all required
  modules. Validate the declared canonical source closure without importing it.
- Fix the clean bootstrap's missing archive dependency and make the workspace
  migration CLI use its explicit root consistently.
- Use bounded asset history and named geometry, timing and command boundaries.
  Retain private production evidence locally.
- Public distribution regression: 60 tests pass locally. Static length reviews,
  real Editkin rendering and external service acceptance remain separate gates;
  this source update does not create a new stable release or certify those claims.

