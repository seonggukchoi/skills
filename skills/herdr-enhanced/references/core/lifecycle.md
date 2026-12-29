# Lifetimes and cleanup in hc mode

The principles — close only what you created, do not resurrect what is gone, the working directory is
fixed at start — are in [common/lifecycle.md](../common/lifecycle.md). This file is how hc terminal
lifetimes work and how to clean up.

## Who outlives whom

- **A terminal you start with `hc run` is your child.** It ends when your program ends (measured).
- **Add `--outlive-parent` when it should stay after you end** — a peer meant to keep its context.
  With it, the child still sends notes to the parent while the parent lives, and keeps the ended
  parent's address afterwards; sends to that address are refused as `finished` (measured).
- **Add `--no-parent` instead when it should not be yours at all** — a session the person asked for
  that lives on its own terms. It has no parent, so you get no notes about it and
  `hc wait --children any` (or `all`) does not cover it. Choose `--outlive-parent` for a peer you
  still want to hear from, `--no-parent` for one that belongs to the person.
- **`scripts/app/hc-layout open` starts terminals with `--no-parent --keep`**, like the app's own:
  they outlive the agent that asked ([layout.md](../app/layout.md)).

## Clean up only what you started

- On terminals you launched: `hc kill`, then `hc rm`. Name each address exactly; never clear by name
  pattern.
- **Re-read a terminal right before you end it**, even one you started, when it was handed to a
  person or another agent. Run `hc get <tN> --json` then, not earlier: if its `turn` has grown since
  you started it, labels have been added that you did not set, or it has started terminals of its
  own, someone is using it. Ask the person instead of ending it. A state you read earlier is no
  evidence; an ended terminal's labels and address cannot be restored, and replies to work it handed
  out are cut off.
- `hc-layout` removes its own placeholders (`sh -c 'while :; do sleep 3600; done'`, which `place`,
  `open` to the left or up or with `--cwd`, and `move-tab` split on the app route). When the command
  ends, whether it succeeded or failed, each one it made is closed, `hc kill`ed and `hc rm`ed by its own address; one
  already gone counts as removed. It never closes a pane it did not create. If one cannot be removed,
  the error names its address: `hc kill` and `hc rm` that address only. Measured: `pane.close` ends the placeholder, `hc kill` also takes its pane
  away, and `hc kill` on a finished terminal is a no-op.
- A terminal that is gone is gone: treat the goal as met, as
  [common/lifecycle.md](../common/lifecycle.md) says.
