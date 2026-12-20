# Delegating with hc

Whether to delegate, choosing and wording, and the rule that the text you send makes it a delegation
are in [common/delegation.md](../common/delegation.md). The tag is in
[common/protocol-tag.md](../common/protocol-tag.md) and the `tN` addresses in
[addressing.md](addressing.md); waiting is in
[common/protocol-waiting.md](../common/protocol-waiting.md). This file is how hc carries them. `hc
--skill` holds the syntax, and `hc <command> --help` gives exact arguments.

## What hc already does: use it, do not rebuild it

| hc gives you | So in hc mode |
|---|---|
| **Parent and child.** Terminals you `hc run` are your children | They end when you end, unless started with `--outlive-parent` (below) |
| **Notes about children.** hc types a note into the parent when a child blocks, hits an error, or exits, e.g. `<hc>t9 cg exited (exit 3). Read: hc read t9</hc>` | Read that child's screen and decide about its work. Do not ask children to report "I am stuck on a dialog"; hc reports that. **hc sends no note when a child ends its turn without replying**, which includes a child stopped by an automated permission denial (it ends the turn without a dialog, so the child never shows as `blocked`); your wait's limit catches that ([below](#waiting-with-a-limit)) |
| **Blocked protection.** `hc send` to a `blocked` terminal is refused unless forced | Never force it. A blocked agent is waiting on a person, as in the TUI |
| **`hc wait --children`.** Returns on a child's news, or when a message reaches you | Use it instead of sleeping or polling (below) |

Use `hc ls` and `hc get` to build the roster and read status, and drop `$HC_TERMINAL_ID` from the
roster, since `hc ls` lists every live terminal including you.

hc's manual says children do not start agents unless explicitly assigned. Keep that alongside `hop`:
re-delegating to a new agent needs the request to allow it.

## Same contract, different carrier

Each row keeps what the TUI rule protects; only the means of carrying it changes. The TUI side is in
[tui/delegating.md](../tui/delegating.md) and [tui/replying.md](../tui/replying.md).

| What the contract requires | TUI carrier | hc carrier | Why hc differs |
|---|---|---|---|
| **A new peer's first work arrives as a tagged request**, never as an untagged line of work | Start with nothing in the `agent start` arguments, then send the tag with `agent prompt` | **Put the tagged request in the `hc run` argument**, without `to` ([addressing.md](addressing.md)); when you start the agent from a shell, `hc send` it once the agent is `idle` (below) | hc's manual says a send to a booting agent can be dropped. The argument reaches the agent intact, angle brackets and newlines included (measured), so the tag fits. Only a template launch reports whether the first message was sent; without a template the response carries no such field, so read the screen if you are unsure, and do not resend blindly |
| **Waiting for replies must not shut out a person or other requests, and has a limit** | End the turn after arranging to come back at the limit; no `agent prompt --wait`, no `agent wait` | **`hc wait --children any --timeout <seconds>`** when the next step needs the replies, or end the turn ([below](#waiting-with-a-limit)) | `hc wait` returns when a message reaches you, so nobody is shut out. A timeout is a check-in, not a failure. Never sleep-and-poll |
| **A reply must reach a requester who is busy** | Cut the requester's turn with `esc`, then `agent prompt`, marking `interrupted` | **`hc send` the reply**; no `esc`, no `hc interrupt`, no `interrupted` attribute ([replying.md](replying.md)) | Measured with Claude Code: a message sent while it was `working` was queued and fed into the running turn at the next tool-call boundary. Other agents were not measured |
| **A peer meant to stay outlives the work that started it** | Panes stay until closed | **Start it with `--outlive-parent`** ([lifecycle.md](lifecycle.md)) | Without it a child ends when its parent's program ends (measured) |

## Waiting with a limit

The limit and what to do when it passes are in
[common/protocol-waiting.md](../common/protocol-waiting.md). In hc mode the natural way to keep it is
`hc wait --children any --timeout <seconds>`. Per `hc wait --help`, it returns on the parent's
unseen news about a child (a turn ended, it blocked, it hit an error, it exited) or on a message
typed into you, and `--timeout` is in seconds (default: the config's `wait_timeout`, else 180).
Read each return against your limit:

- **A message**: handle it. If it is the reply, that wait is over.
- **A child's turn ended and no reply came**: do not wait for the limit. `hc read <tN>` its screen
  and act as the table there says for `idle` with no reply.
- **A timeout**: a check-in. Before the limit, wait again; once it has passed, `hc get <tN>` and
  `hc read <tN>`, then act on the table.

Keep each `--timeout` under your agent's own limit on how long one command may run, and wait again
rather than raising it past that. A receiver that is not your child (a peer you reached with
`hc send`) is outside `--children`; `hc wait <tN> --timeout <seconds>` waits until that terminal
stops working. If you end the turn instead, nothing wakes you at the limit but a message or a note,
so arrange the limit as the common document says. Not measured: the return for a child whose turn
ended without a reply, and `hc wait <tN>` on a peer; both come from `hc wait --help`.

## Starting the agent from a shell first

`hc run ... -- <agent>` runs the program directly, without the user's interactive shell setup. What
the user's rc files add — `PATH` entries, aliases, shell functions, environment variables — is
missing, so an agent command that is really a shell function or alias fails with `spawn_failed`, and
one found under a different `PATH` or environment can behave differently (measured). The terminal
also ends when the agent ends. Wrapping it as `<shell> -ic "<agent>"` fixes the first problem but
not the second.

When either matters, **start the terminal with no program, so it runs the machine's shell, and then
start the agent by sending its command line to that shell.**

```bash
self_json=$(hc get "$HC_TERMINAL_ID" --json)
space_id=$(printf '%s' "$self_json" | python3 -c 'import sys, json; print(json.load(sys.stdin)["labels"]["herdr.space"])')
tab_id=$(printf '%s' "$self_json" | python3 -c 'import sys, json; print(json.load(sys.stdin)["labels"]["herdr.tab"])')
hc run --bg --outlive-parent --name <name> --cwd <dir> \
  --label herdr.space="$space_id" --label herdr.tab="$tab_id"   # no program: the shell starts
new_id=<tN from the hc run response>
hc read "$new_id"                       # wait until the shell prompt shows
hc send "$new_id" "<agent command line>"
hc wait "$new_id" --timeout 30          # ready when the status is idle
```

- **The shell reports no agent status**, so `hc wait` on it ends in `timeout`. Judge that the shell is
  ready from its prompt in `hc read`. Text `hc send` puts into a shell is not wrapped in `<hc>`; it
  runs as a command line (measured).
- **The first request then cannot ride in `hc run`.** The contract still holds: the agent's first
  work must arrive as a tagged request. Leave work out of the command line you send to the shell
  (anything after the agent's name there is a launch argument, and a line of work in it is an
  untagged delegation). Once the agent reports `idle`, `hc send` the tagged request; its `tN` is known
  by then, so the tag carries `to` as usual ([addressing.md](addressing.md)). Do not send it while
  the agent is still booting: hc's manual says such a send can be dropped.
- **A startup dialog shows as `blocked` in current hc.** Measured with Claude Code's folder trust
  dialog on an untrusted directory: `hc get` reports `status` `blocked` with kind `permission` and a
  message naming the dialog, `hc ls` lists it as `blocked`, `hc wait` returns at once with
  `reason: status` and status `blocked`, and `hc send` is refused with `kind: blocked`. Older hc
  versions left the status empty, so `hc wait` ended in `reason: timeout` with `status` `null` and
  the blocked protection did not stop a send; if your hc still behaves that way, `hc read` the
  screen before sending anything. Either way `blocked` only says a dialog is up, not which one:
  `hc read` the screen before deciding, since text sent into a dialog can confirm whatever option is
  highlighted. The dialog itself is handled as "A dialog on someone else's screen" below says.
- The `herdr.space` and `herdr.tab` labels, read from your own terminal, put the new terminal in your
  tab without moving focus ([layout.md](layout.md)). Leave `herdr.tab` out only when the person asked
  for a new tab.

## Slash commands go in with `hc keys`

`hc send` from an agent wraps the text in `<hc from="...">...</hc>`, so a slash command sent that way
reaches the model as conversation instead of running as a command. Send a slash command one key at a
time with `hc keys`, e.g. `hc keys <tN> / r e n a m e space n e w - n a m e enter` for a rename.
Keys sent this way are typed into the input box as they are, so look at the screen first, as for any
key you send.

## A dialog on someone else's screen

**A dialog on someone else's screen is a question to a person**
([common/reading-screens.md](../common/reading-screens.md)). hc's manual mentions answering a trust
dialog with keys; do that only when the person told you to. Otherwise report what the screen shows.
