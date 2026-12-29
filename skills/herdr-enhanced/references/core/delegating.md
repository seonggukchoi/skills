# Delegating with hc

Whether to delegate, choosing and wording, and the rule that the text you send makes it a delegation
are in [common/delegation.md](../common/delegation.md). The tag is in
[common/protocol-tag.md](../common/protocol-tag.md) and the `tN` addresses in
[addressing.md](addressing.md); waiting is in
[common/protocol-waiting.md](../common/protocol-waiting.md). This file is how hc carries them. The
syntax, and what hc does with children, notes, statuses, and waits, is in `hc --skill`.

## What hc already does: use it, do not rebuild it

- **Do not ask children to report "I am stuck on a dialog".** When a child blocks, hits an error, or
  exits, hc types a note into you, e.g. `<hc>t9 cg exited (exit 3). Read: hc read t9</hc>`. Read that
  child's screen and decide about its work.
- **Drop `$HC_TERMINAL_ID` from the roster** you build with `hc ls`, since it lists you too.

## Same contract, different carrier

Each row keeps what the TUI rule protects; only the means of carrying it changes. The TUI side is in
[tui/delegating.md](../tui/delegating.md) and [tui/replying.md](../tui/replying.md).

| What the contract requires | TUI carrier | hc carrier | Why hc differs |
|---|---|---|---|
| **A new peer's first work arrives as a tagged request**, never as an untagged line of work | Start with nothing in the `agent start` arguments, then send the tag with `agent prompt` | **Put the tagged request in the `hc run` argument**, without `to` ([addressing.md](addressing.md)); when you start the agent from a shell, `hc send` it once the agent is `idle` (below) | A send to a booting agent can be dropped, while the argument reaches it intact, angle brackets and newlines included (measured). Without a template the launch response does not say whether the first message was sent, so read the screen if you are unsure |
| **Waiting for replies must not shut out a person or other requests** | End the turn; no `agent prompt --wait`, no `agent wait` | **End the turn, or `hc wait --children any`** when the next step needs the replies | `hc wait` returns when a message reaches you, so nobody is shut out |
| **A reply must reach a requester who is busy** | Cut the requester's turn with `esc`, then `agent prompt`, marking `interrupted` | **`hc send` the reply**; no `esc`, no `hc interrupt`, no `interrupted` attribute ([replying.md](replying.md)) | Measured with Claude Code: a message sent while it was `working` was queued and fed into the running turn at the next tool-call boundary. Other agents were not measured |
| **A peer meant to stay outlives the work that started it** | Panes stay until closed | **Start it with `--outlive-parent`** ([lifecycle.md](lifecycle.md)) | Without it a child ends when its parent's program ends (measured) |

## Starting the agent from a shell first

`hc run ... -- <agent>` runs the program directly, without the user's interactive shell setup. What
the user's rc files add (`PATH` entries, aliases, shell functions, environment variables) is missing,
so an agent command that is really a shell function or alias fails with `spawn_failed`, and one found
under a different `PATH` or environment can behave differently (measured). The terminal also ends when
the agent ends. Wrapping it as `<shell> -ic "<agent>"` fixes the first problem but not the second.

When either matters, **start the terminal with no program, so it runs the machine's shell, and then
start the agent by sending its command line to that shell.**

```bash
hc run --bg --outlive-parent --name <name> --cwd <dir>   # no program: the shell starts
new_id=<tN from the hc run response>
hc read "$new_id"                       # wait until the shell prompt shows
hc send "$new_id" "<agent command line>"
hc wait "$new_id" --timeout 30          # ready when the status is idle
```

- **`hc wait` cannot tell you the shell is ready**, since a shell reports no agent status; it ends in
  `timeout`. Judge that from the prompt in `hc read`. Text `hc send` puts into a shell is not wrapped
  in `<hc>`; it runs as a command line (measured).
- **The first request then cannot ride in `hc run`.** The contract still holds: the agent's first
  work must arrive as a tagged request. Leave work out of the command line you send to the shell
  (anything after the agent's name there is a launch argument, and a line of work in it is an
  untagged delegation). Once the agent reports `idle`, and not while it is still booting, `hc send`
  the tagged request; its `tN` is known by then, so the tag carries `to` as usual
  ([addressing.md](addressing.md)).
- **A startup dialog shows as `blocked`** (measured with Claude Code's folder trust dialog). `hc read`
  the screen before deciding, since text sent into a dialog can confirm whatever option is
  highlighted, and handle it as "A dialog on someone else's screen" below says.
- **Started this way, the terminal runs in the background and no window shows it.** Only when the
  person should see it, and you sit in a tab of a Herdr window, start it in that tab instead: use the
  `hc run` in [app/layout.md](../app/layout.md) ("Start a child in your own tab") for that line, and
  keep the rest of the steps.

## Slash commands go in with `hc keys`

`hc send` from an agent wraps the text in `<hc from="...">...</hc>`, so a slash command sent that way
reaches the model as conversation instead of running as a command. Send a slash command one key at a
time with `hc keys`, e.g. `hc keys <tN> / r e n a m e space n e w - n a m e enter` for a rename.
Keys sent this way are typed into the input box as they are, so look at the screen first, as for any
key you send.

## A dialog on someone else's screen

It is a question to a person ([common/reading-screens.md](../common/reading-screens.md)). Answer it
with `hc keys`, a trust dialog included, only when the person told you to; otherwise report what the
screen shows.
