#!/usr/bin/env bash
# Scenario tests for scripts/skill-version. Each test builds a throwaway git repository.
# Usage: tests/skill-version.test.sh
set -euo pipefail

SCRIPT="$(cd "$(dirname "$0")/.." && pwd)/scripts/skill-version"
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

passed=0
failed=0

ok() {
  passed=$((passed + 1))
  printf 'ok   %s\n' "$1"
}
not_ok() {
  failed=$((failed + 1))
  printf 'FAIL %s\n' "$1"
  [ -z "${2:-}" ] || printf '%s\n' "$2" | sed 's/^/     /'
}

# expect <name> <expected exit> <pattern or ""> -- command...
expect() {
  local name=$1 want=$2 pattern=$3 output code
  shift 4
  set +e
  output=$("$@" 2>&1)
  code=$?
  set -e
  if [ "$code" -ne "$want" ]; then
    not_ok "$name (exit $code, wanted $want)" "$output"
  elif [ -n "$pattern" ] && ! printf '%s\n' "$output" | grep -qF -- "$pattern"; then
    not_ok "$name (output lacks: $pattern)" "$output"
  else
    ok "$name"
  fi
}

assert_file_has() {
  if grep -qF -- "$3" "$2"; then ok "$1"; else not_ok "$1" "$(cat "$2")"; fi
}
assert_file_lacks() {
  if grep -qF -- "$3" "$2"; then not_ok "$1" "$(cat "$2")"; else ok "$1"; fi
}
assert_eq() {
  if [ "$2" = "$3" ]; then ok "$1"; else not_ok "$1" "got: $2 / wanted: $3"; fi
}

sv() {
  "$SCRIPT" "$@"
}

new_repo() {
  repo="$WORK/$1"
  mkdir -p "$repo/skills/example-skill/references"
  git -C "$repo" init -q -b main
  git -C "$repo" config user.name 'John Doe'
  git -C "$repo" config user.email 'johndoe@example.com'
  git -C "$repo" config commit.gpgsign false
  skill="$repo/skills/example-skill"
  cat >"$skill/SKILL.md" <<'EOF'
---
name: example-skill
description: An example skill.
---

# Example skill

Read references/guide.md. The marker looks like this:

<!-- version:7; if changed, read every changelogs/N.md newer than yours, all at once -->
EOF
  printf 'Guide v1\n' >"$skill/references/guide.md"
  printf 'Notes v1\n' >"$skill/references/notes.md"
}

commit_all() {
  git -C "$repo" add -A
  git -C "$repo" commit -q -m "$1"
}

marker_line() {
  sed -n 5p "$skill/SKILL.md"
}

MARKER_TAIL='; if changed, read every changelogs/N.md newer than yours, all at once -->'

# --- init ---
new_repo init
git -C "$repo" commit -q --allow-empty -m 'empty start'
expect 'init adds version 1' 0 'version 1' -- sv init "$skill"
assert_eq 'marker sits right after the frontmatter' "$(marker_line)" "<!-- version:1$MARKER_TAIL"
assert_file_has 'changelogs/1.md is created' "$skill/changelogs/1.md" '- Start version tracking.'
expect 'init refuses a second run' 1 'already has a version marker' -- sv init "$skill"
expect 'check passes on a fresh version 1' 0 'check passed at version 1' -- sv check "$skill"
expect 'bump on an uncommitted first version keeps 1' 0 'first version in this work' -- sv bump "$skill"
commit_all 'add example-skill'

mkdir -p "$WORK/nofm"
printf '# No frontmatter\n' >"$WORK/nofm/SKILL.md"
expect 'init needs frontmatter' 1 'no frontmatter' -- sv init "$WORK/nofm"

# --- bump on the default branch ---
expect 'bump with nothing changed refuses' 1 'no skill file changed' -- sv bump "$skill"
printf 'Guide v2\n' >"$skill/references/guide.md"
printf 'new\n' >"$skill/references/extra.md"
rm "$skill/references/notes.md"
expect 'check flags changed files without a bump' 1 'version was not raised' -- sv check "$skill"
expect 'bump raises 1 -> 2' 0 'version 1 -> 2' -- sv bump "$skill"
assert_eq 'marker now says 2' "$(marker_line)" "<!-- version:2$MARKER_TAIL"
assert_file_has 'modified file listed' "$skill/changelogs/2.md" '- references/guide.md: <describe the change>'
assert_file_has 'untracked file listed' "$skill/changelogs/2.md" '- references/extra.md:'
assert_file_has 'deleted file listed' "$skill/changelogs/2.md" '- references/notes.md:'
assert_file_lacks 'marker-only SKILL.md change not listed' "$skill/changelogs/2.md" '- SKILL.md:'
expect 'check rejects placeholders' 1 'still has' -- sv check "$skill"
expect 'second bump in the same work keeps 2' 0 'lists every changed file' -- sv bump "$skill"
assert_eq 'marker still 2' "$(marker_line)" "<!-- version:2$MARKER_TAIL"
cat >"$skill/changelogs/2.md" <<'EOF'
- references/guide.md: Rewrite the guide.
- references/extra.md: Add extra rules.
- references/notes.md: Remove; its rules moved into references/guide.md.
EOF
expect 'check passes once described' 0 'check passed at version 2' -- sv check "$skill"
commit_all 'example-skill: version 2'
expect 'check passes after commit' 0 'check passed at version 2' -- sv check "$skill"

# --- changelogs/ is not a skill change ---
printf -- '- references/guide.md: Rewrite the guide (typo fixed).\n- references/extra.md: Add extra rules.\n- references/notes.md: Removed.\n' >"$skill/changelogs/2.md"
expect 'editing an old changelog only warns' 0 'changelogs/2.md was edited' -- sv check "$skill"
expect 'bump ignores changelogs/' 1 'no skill file changed' -- sv bump "$skill"
commit_all 'fix changelog wording'

# --- a feature branch raises once ---
git -C "$repo" switch -q -c feature
printf 'Guide v3\n' >"$skill/references/guide.md"
expect 'bump on the branch raises 2 -> 3' 0 'version 2 -> 3' -- sv bump "$skill"
printf -- '- references/guide.md: Clarify step 3.\n' >"$skill/changelogs/3.md"
commit_all 'example-skill: guide step 3'
printf 'Body edit\n' >>"$skill/SKILL.md"
expect 'later bump on the same branch keeps 3' 0 'added 1 file(s) to changelogs/3.md' -- sv bump "$skill"
assert_eq 'marker still 3' "$(marker_line)" "<!-- version:3$MARKER_TAIL"
assert_file_has 'SKILL.md body edit appended' "$skill/changelogs/3.md" '- SKILL.md: <describe the change>'
assert_file_has 'earlier entry kept' "$skill/changelogs/3.md" '- references/guide.md: Clarify step 3.'
printf -- '- references/guide.md: Clarify step 3.\n' >"$skill/changelogs/3.md"
expect 'check warns about an unlisted change on the branch' 0 'possible omission: SKILL.md' -- sv check "$skill"
printf -- '- references/guide.md: Clarify step 3.\n- SKILL.md: Add a closing line.\n' >"$skill/changelogs/3.md"
expect 'check passes on the branch' 0 'check passed at version 3 (0 warning(s))' -- sv check "$skill"
expect 'bump --manual on a raised branch keeps 3' 0 'already raised the version to 3' -- sv bump --manual "$skill"
assert_eq 'marker still 3 after --manual' "$(marker_line)" "<!-- version:3$MARKER_TAIL"
commit_all 'example-skill: closing line'

# --- --base overrides the default branch ---
expect '--base HEAD treats the branch tip as the base' 1 'no skill file changed since version 3' -- sv bump --base HEAD "$skill"

# --- bump --manual on the default branch ---
git -C "$repo" switch -q main
git -C "$repo" merge -q --no-ff -m 'merge feature' feature
expect 'check passes on main after a merge commit' 0 'check passed at version 3' -- sv check "$skill"
expect 'bump --manual raises 3 -> 4' 0 'version 3 -> 4' -- sv bump --manual "$skill"
assert_file_has 'manual changelog has a placeholder' "$skill/changelogs/4.md" '- <describe the change>'
printf -- '- references/guide.md: Step 3 now also requires a review (missed in 3).\n' >"$skill/changelogs/4.md"
expect 'check passes after a manual bump' 0 'check passed at version 4' -- sv check "$skill"
commit_all 'example-skill: record a change missed in 3'

# --- other merge styles leave no false report on the default branch ---
git -C "$repo" switch -q -c fast-forward
printf 'Guide v5\n' >"$skill/references/guide.md"
sv bump "$skill" >/dev/null
printf -- '- references/guide.md: Add step 5.\n' >"$skill/changelogs/5.md"
commit_all 'example-skill: step 5'
printf 'Notes v5\n' >"$skill/references/extra.md"
sv bump "$skill" >/dev/null
printf -- '- references/guide.md: Add step 5.\n- references/extra.md: Note step 5.\n' >"$skill/changelogs/5.md"
commit_all 'example-skill: note step 5'
git -C "$repo" switch -q main
git -C "$repo" merge -q --ff-only fast-forward
expect 'check passes on main after a fast-forward' 0 'check passed at version 5' -- sv check "$skill"

git -C "$repo" switch -q -c squash
printf 'Guide v6\n' >"$skill/references/guide.md"
sv bump "$skill" >/dev/null
printf -- '- references/guide.md: Add step 6.\n' >"$skill/changelogs/6.md"
commit_all 'example-skill: step 6'
git -C "$repo" switch -q main
git -C "$repo" merge -q --squash squash >/dev/null
git -C "$repo" commit -q -m 'example-skill: step 6 (squashed)'
expect 'check passes on main after a squash' 0 'check passed at version 6' -- sv check "$skill"
printf 'Guide v6 edited\n' >"$skill/references/guide.md"
commit_all 'example-skill: edit without a bump'
expect 'check flags a committed change made without a bump' 1 'version was not raised' -- sv check "$skill"
git -C "$repo" reset -q --hard HEAD~1

# --- marker-like text in the body is not the marker ---
sed -i.bak 's/^<!-- version:7;/<!-- version:8;/' "$skill/SKILL.md" && rm "$skill/SKILL.md.bak"
assert_eq 'body example edit leaves the marker alone' "$(marker_line)" "<!-- version:6$MARKER_TAIL"
expect 'body example edit counts as a change' 1 'Changed: SKILL.md' -- sv check "$skill"
expect 'bump lists SKILL.md for a body example edit' 0 'version 6 -> 7' -- sv bump "$skill"
assert_file_has 'SKILL.md listed' "$skill/changelogs/7.md" '- SKILL.md:'
git -C "$repo" checkout -q -- skills/example-skill/SKILL.md
rm "$skill/changelogs/7.md"

# --- check catches broken structure ---
printf -- '- stray\n' >"$skill/changelogs/9.md"
expect 'check rejects a changelog newer than the marker' 1 'changelogs/9.md is newer' -- sv check "$skill"
rm "$skill/changelogs/9.md"
mv "$skill/changelogs/2.md" "$WORK/2.md.bak"
expect 'check rejects a missing number' 1 'changelogs/2.md is missing' -- sv check "$skill"
mv "$WORK/2.md.bak" "$skill/changelogs/2.md"
printf 'notes\n' >"$skill/changelogs/README.txt"
expect 'check rejects a misnamed changelog file' 1 'is not named <version>.md' -- sv check "$skill"
rm "$skill/changelogs/README.txt"
sed -i.bak 's/^<!-- version:6;.*/<!-- version:6 -->/' "$skill/SKILL.md" && rm "$skill/SKILL.md.bak"
expect 'check rejects a malformed marker' 1 'malformed' -- sv check "$skill"
git -C "$repo" checkout -q -- skills/example-skill/SKILL.md

# --- outside git ---
mkdir -p "$WORK/plain/example-skill"
printf -- '---\nname: example-skill\ndescription: x\n---\nbody\n' >"$WORK/plain/example-skill/SKILL.md"
sv init "$WORK/plain/example-skill" >/dev/null
expect 'check outside git skips history' 0 'skipped the history checks' -- sv check "$WORK/plain/example-skill"
expect 'bump outside git refuses' 1 'needs the skill inside a git work tree' -- sv bump "$WORK/plain/example-skill"

# --- usage ---
expect 'unknown command' 2 'unknown command' -- sv frobnicate "$skill"
expect 'missing argument' 2 'Usage' -- sv check

printf '\n%d passed, %d failed\n' "$passed" "$failed"
[ "$failed" -eq 0 ]
