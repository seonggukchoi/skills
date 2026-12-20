# Waiting for replies

The tag format is in [protocol-tag.md](protocol-tag.md). This file covers the requester's side after
sending: not blocking, putting a limit on the wait, and not concluding before every reply is in.

How each CLI waits:
[tui/delegating.md](../tui/delegating.md) (end the turn; no `agent prompt --wait`, no `agent wait`;
coming back at the limit) ·
[app/delegating.md](../app/delegating.md) (end the turn, or `hc wait --children`; checking at the
limit).

## Do not hold your turn, but give the wait a limit

Once you have sent a request, **do not poll while waiting for the reply.** Leave one line about what
you are waiting on and until when, and end the turn (or, in hc mode, wait with `hc wait --children`).
The reply arrives later as a new message, and why you asked is still right there in the
conversation.

**Blocking stops the person's instructions and other sides' requests along with it.** So any wait
that holds your turn until a reply comes back is out. In hc mode `hc wait --children` is the
exception, because it also returns when a message reaches you and so shuts nobody out; never
sleep-and-poll in either mode.

**A wait with no limit can last forever.** A receiver that ends its turn without replying sends
nothing, and the multiplexer does not tell you: hc notes a child only when it blocks, hits an error,
or exits, and an automated permission denial ends the receiver's turn without a dialog, so it never
shows as `blocked`. Two sides each waiting on the other this way stalled for hours. So every wait
has a limit:

- **Set an expected time when you send**, and write it in the request, so the receiver knows when a
  `partial` is due. A `partial` that brings a new expected time replaces yours.
- **Arrange to be back when it passes** before you end the turn. If you end the turn, use your
  agent's own way of waking itself at a set time where it has one; where it has none, put the limit
  in the line you leave, so the person sees when to look, and check it first in every later turn.
  The details per mode are in [tui/delegating.md](../tui/delegating.md) and
  [app/delegating.md](../app/delegating.md).
- **When it passes with no reply, look instead of waiting on.** Read the receiver's status and
  screen, then act on what you find:

| Receiver at the limit | What to do |
|---|---|
| `working` | Still on it. Set a new limit, and tell the person if it runs well past what was expected |
| `idle` or `done`, with no reply | It ended its turn without replying. Read the screen for the result or the reason it stopped, then ask for its status with a tagged request carrying the original `id`. A denial or a question left on that screen goes to the person |
| `blocked` | Waiting on a person. Tell the person what the screen asks ([reading-screens.md](reading-screens.md)) |
| Gone, or exited with an error | Tell the person what was delegated and what is lost |

**Every other wait carries a limit too**: an external job (a build, CI, a deploy), a reply to a
supporting query you sent ([protocol-chains.md](protocol-chains.md)). Next to what you are waiting
on, write down the limit and what you will do once it passes.

The same holds when spreading work to several places at once. They will not arrive in order, but `id`
tells you which request each answers.

## Do not synthesize before every reply is in

It is better **not to start work that a late reply would overturn.**

When spreading work, carry the branch count as `fanout` in the request tag, and the receiving side
echoes that value back in its reply. herdr keeps no central record of who is waiting on what (hc
tracks parents and children, not which request a reply answers), so
**the requester's own conversation context is the only ledger.** The branch count in the tag supports
that ledger.

When one reply arrives:

| Situation | What to do |
|---|---|
| Fewer replies received than the `fanout` value | **Do not start synthesis, judgment, or implementation.** Note what arrived in one line, write down what you are still waiting on and its limit, and end the turn |
| This is the last reply | Combine what you have and proceed |
| In the TUI, it carries `interrupted="1"`, or a tool call just above it shows as rejected or interrupted | The sender cut your turn to deliver it; do not stop. What to rerun is in [tui/replying.md](../tui/replying.md) ("When a reply cut your turn") |

Work unrelated to the replies is fine while waiting. All that is blocked is settling **a judgment that
hangs on the replies** ahead of time.
