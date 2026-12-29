# Arranging panes in the Herdr window: `scripts/app/hc-layout`

Which direction the person meant and verifying it are in
[common/layout-direction.md](../common/layout-direction.md); several panes, sizes, focus, and
reporting what cannot be built are in [common/layout-arranging.md](../common/layout-arranging.md).
This file is how to carry them out in the Herdr window.

hc runs terminals; it does not arrange windows. **`scripts/app/hc-layout` does every arrangement this
skill needs, from any machine, without moving focus.** Use it instead of rebuilding the steps. It
lives in this skill's own directory (the base directory shown when the skill loads), wherever the
skill was installed. How it reaches the layout — the app's commands or the layout document — is in
[layout-routes.md](layout-routes.md).

## Commands

```bash
L=<this skill's directory>/scripts/app/hc-layout
"$L" --help      # every command, with open --new-tab-in, adopt, move-tab and tree
"$L" where "$HC_TERMINAL_ID"                       # your own space, tab and pane
"$L" open --anchor "$HC_TERMINAL_ID" --direction left --cwd <dir>    # a shell to your left
"$L" place <terminal> --anchor <pane|terminal> --direction down      # a running terminal there
"$L" resize <pane|terminal|group> --ratio 1:1:1    # that node and its siblings, in tree order
```

- Read ids from `tree`. In labels on another machine's terminals, write the bare ids without the
  `machine/` prefix.
- **`--direction` takes all four directions.** Translate the person's words first
  ([common/layout-direction.md](../common/layout-direction.md)); left and up need no extra step here.
- `--cwd` on `open` sets the directory in all four directions and for a new tab.
- `--ratio` on `open`/`place` is anchor:new and splits the share the two held, so other siblings keep
  theirs. For several equal panes, open them all, then set the whole split once with `resize`.
- Every command prints JSON with the route it took (`via`); `place` and `open` also report
  `verified` from reading the tree back. The tree can lag behind the app, so the script waits until
  the two agree, and sets `--ratio` only after the position is confirmed. **Read `verified`**:
  `false`, with exit code 1, means the pane is not confirmed where asked; check with `tree` and fix
  it before handing back to a person.
- **A failed `open` still prints that JSON when it had started a terminal.** The terminal keeps
  running: take `terminal` from it and finish with `place`, or end it. Do not run `open` again, which
  starts a second one.
- **A failed `place` or `move-tab` stops partway.** Its placeholders are removed, but a terminal it
  had already labelled stays where the label put it, not where asked, and `move-tab` leaves the tab
  split between the two spaces (measured). Read `tree`, then finish with `place` or `resize`.
- Check membership after opening several with `tree`
  ([common/targeting.md](../common/targeting.md)).

## Start a child in your own tab

Do this only when the person should see the child; a background worker needs no labels. `hc run` with
the labels `herdr.space` and `herdr.tab` puts the new terminal in your tab without moving focus. It
joins at the end of the outermost split (with one pane there, a half to the right) and stays your
child, unlike `open`. When the person named a direction, use `open` or `place` instead.

```bash
L=<this skill's directory>/scripts/app/hc-layout
field() { python3 -c 'import sys, json; print(json.load(sys.stdin)[sys.argv[1]])' "$1"; }
where_json=$("$L" where "$HC_TERMINAL_ID") &&
  space_id=$(printf '%s' "$where_json" | field space) &&
  tab_id=$(printf '%s' "$where_json" | field tab) &&
  hc run --bg --outlive-parent --name <name> --cwd <dir> \
    --label herdr.space="$space_id" --label herdr.tab="$tab_id"   # no program: the shell starts
```

- **Take the ids from `where`, not from your own terminal's labels**: a terminal can sit in a tab
  without carrying a `herdr.tab` label.
- When `where` fails, `hc run` is skipped, so stop there; if it says you are in no tab, there is none
  to join, so start the terminal without the two labels or ask where it should go.
- Leave `herdr.tab` out only when the person asked for a new tab.
- **Do not use the app's `terminal.open` with `place`**: it splits the focused pane, not yours.

Drop `--outlive-parent` when the child should end with you
([core/lifecycle.md](../core/lifecycle.md)). Starting an agent in that shell and handing it its first
request are in [core/delegating.md](../core/delegating.md).

## Terminals this script starts and removes

- **`open` starts terminals with `--no-parent --keep`**, like the app's own: they outlive the agent
  that asked.
- The script removes its own placeholders (`sh -c 'while :; do sleep 3600; done'`, which `place`,
  `open` to the left or up or with `--cwd`, and `move-tab` split on the app route). When the command
  ends, whether it succeeded or failed, each one it made is closed, `hc kill`ed and `hc rm`ed by its
  own address; one already gone counts as removed. It never closes a pane it did not create. If one
  cannot be removed, the error names its address: `hc kill` and `hc rm` that address only. Measured:
  `pane.close` ends the placeholder, and `hc kill` also takes its pane away.

Ending a terminal you started is in [core/lifecycle.md](../core/lifecycle.md).

## Limits that hold on either route

- **A terminal belongs to its machine.** No tab or pane moves between machines; the script refuses.
- **Labels place only a terminal without a pane.** Relabelling a pane's terminal moves nothing
  (measured); moving one is `place` or `move-tab`.
- **A machine without the app has no `herdr-app --skill` to read**, so the labels in short:
  `herdr.space=<id>` puts a terminal in that space, `herdr.tab=<id>` at the end of that tab's outermost
  split (without it, in a new tab), and no label keeps it out of the window. With no app running and no
  `doc` write, it appears only when an app next starts.
- Judge sizes from `tree`, not from the columns and rows hc reports: a terminal without a pane has
  hc's default headless size, which says nothing about the slot it will get. Tabs out of view reported
  sizes that fit the window (measured).
- Weights are relative within one split; a missing weight counts as `1` (consistent with every
  measurement).

Anything beyond these, report as [common/layout-arranging.md](../common/layout-arranging.md)
describes rather than working around it.
