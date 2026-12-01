---
name: skill-versioning
description: >-
  Keep an agent skill's version marker and per-version changelogs in step with
  its files, so sessions that already loaded the skill learn what changed and
  reread it. Use when creating a skill, editing any file of a skill (SKILL.md,
  references, scripts, assets), adding version tracking to an existing skill,
  or when a SKILL.md carries a "version:N" marker comment under its
  frontmatter. Covers the marker and changelog format, when to raise the
  version, and the skill-version script (init, bump, bump --manual, check).
---
<!-- version:1; if changed, read every changelogs/N.md newer than yours, all at once -->

# skill-versioning

A skill that splits its guidance into `references/` has a blind spot: edit only a reference and
`SKILL.md` stays the same, so a running session neither notices the change nor knows, if it reloads
the skill, which of the references it remembers are out of date. It keeps following the old text.

This skill fixes that inside the skill itself, with no harness hooks. `SKILL.md` carries a version
marker, and every version has a short changelog that says which files changed and how. Any edit to
the skill changes the marker, so a harness that rereads `SKILL.md` on change also catches reference
edits, and a session that sees a new number knows exactly which changelogs to read.

Use it whenever you create or edit a skill that has, or should have, the marker.

## Layout and format

```
example-skill/
├── SKILL.md
├── changelogs/
│   ├── 1.md
│   └── 2.md
└── references/      (optional)
```

The marker is the line right after the closing `---` of the frontmatter, exactly in this form:

```markdown
<!-- version:2; if changed, read every changelogs/N.md newer than yours, all at once -->
```

Only that line is the marker; marker-like text elsewhere in `SKILL.md`, such as an example like the
one above, is ignored. The version is a positive integer. A session only asks "same or different", so there are no
version semantics to compare. The rest of the line is the instruction a reloading session follows:
read every changelog newer than the version it knew, in one batch of parallel reads rather than one
turn per file, then reread the files those changelogs name.

`changelogs/N.md` describes version `N`. The file name is the version, so there is no heading. Write
one line per changed file, as `- path: what changed`, with the path relative to the skill directory:

```markdown
- references/protocol.md: Replies now carry a status field; read it before acting on a reply.
- SKILL.md: The load condition also covers pasted messages.
```

Write each line for a session that knows the previous version: say what is different and what it
should now do differently, not how the edit was made. Keep it to the change; the file itself holds
the full text.

## When to raise the version

| Change | Version |
| --- | --- |
| Any skill file changed (`SKILL.md`, `references/`, scripts, assets, anything outside `changelogs/`) | Raise |
| Only a typo or wording fix in an earlier changelog | Keep |
| An earlier changelog missed a change sessions need to know | Raise, and write it in the new version's changelog |

A missed change goes in a new version because a session already past the old version never opens
its changelog again. Mark where it was missed:

```markdown
- references/guide.md: Step 3 now also requires a review (missed in 4).
```

Raise the version once per piece of work. If the work already raised the version past the version
where it branched off the default branch, keep that number and extend the same changelog.

## The script

`scripts/skill-version` (in this skill's directory) does everything git can decide mechanically.
Pass the skill directory to every command:

```bash
scripts/skill-version init path/to/example-skill
scripts/skill-version bump path/to/example-skill
scripts/skill-version bump --manual path/to/example-skill
scripts/skill-version check path/to/example-skill
```

Call it by its path inside this skill's installed directory when you work on another skill.

| Command | What it does |
| --- | --- |
| `init` | Adds the `version:1` marker under the frontmatter and creates `changelogs/1.md` with `- Start version tracking.` Refuses a skill that already has a marker. |
| `bump` | Finds the skill files changed since the version was last recorded, raises the version, and writes `changelogs/N.md` with one `- path: <describe the change>` line per file. If this work already raised the version, it keeps the number and adds only files the changelog does not list yet. |
| `bump --manual` | Raises the version with no file change and writes a changelog with a single placeholder line, for recording a missed change. If this work already raised the version, it changes nothing and tells you to write it in that changelog. |
| `check` | Validates the marker, the current changelog (present, no placeholders, every line `- `), and the numbering (no gaps, nothing newer than the marker). Against git it reports skill files changed without a raise (error), changed files missing from this work's changelog (warning: possible omission), and edits to earlier changelogs (warning). Exits non-zero on errors. |

How `bump` and `check` read git:

- **The base** is where this work branched off the default branch: `origin/HEAD`, then `main`,
  `master`, `origin/main`, `origin/master`, or `--base <ref>`. Fetch first, or a stale
  remote-tracking branch moves the base back. If the marker is higher than the version at the base,
  the work has already raised it.
- **"Since the version was last recorded"** is the later of the last commit that changed the marker
  and the last commit that touched the current changelog. Changes committed together with a
  changelog update count as recorded, so a branch merged by fast-forward, rebase, merge commit, or
  squash does not show up as unrecorded on the default branch.
- `changelogs/` never counts as a skill change, and a `SKILL.md` edit that only changes the marker
  is ignored.
- Uncommitted and untracked files count. Deleted files are listed too.

`init` and the static part of `check` work outside git; `bump` and the history part of `check` need
a git work tree with at least one commit.

## Workflow

1. Edit the skill.
2. Run `bump`.
3. Replace every `<describe the change>` with what changed for a session that knows the previous
   version. Merge or drop lines as needed; one line per file is the default, not a rule.
4. Run `check`. Fix errors. For each warning, decide:
   - *Possible omission*: the file changed in this work but has no line. Add one, unless the change
     is invisible to a session (for example a test fixture), in which case leave it.
   - *Earlier changelog edited*: a typo or wording fix needs nothing. If the edit adds a change that
     was missing, move it to a new version: `bump --manual`, or this work's raised changelog.
5. Commit the skill files, the marker, and the changelog together.

For a new skill, run `init` after writing it; `1.md` needs no file list. To add tracking to an
existing skill, run `init` and commit.

## What is left to you

The script cannot tell what a change means. You decide:

- what each changelog line says,
- whether an edit to an earlier changelog is a wording fix or fills in a missed change,
- whether a reported possible omission really is one.

## Limits

- The marker only helps when a session sees `SKILL.md` again: on reload, or when a harness rereads
  it on change. A session that never looks again still runs on what it read.
- A session that falls far behind reads many changelogs at once.
- `bump` and `check` need git history; a skill copied without it can only use `init` and the static
  checks.

## Tests

`tests/skill-version.test.sh` runs the script through init, bump, bump --manual, and check
scenarios in throwaway git repositories, including fast-forward, merge-commit, and squash merges.
Run it after changing the script.
