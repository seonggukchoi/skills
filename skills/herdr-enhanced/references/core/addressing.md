# Addresses and tags in herdr-core

The tag and its attributes are in [common/protocol-tag.md](../common/protocol-tag.md), and the
targeting principles in [common/targeting.md](../common/targeting.md). **The contract does not change
in herdr-core**; this file covers only the address values and how hc wraps the text.

## Addresses are `tN`

Write hc addresses wherever the contract puts one (`to`, `from`, `reply`): `tN`, or `<machine>/tN` for
a terminal on another machine. Your own is `$HC_TERMINAL_ID`. How hc hands them out is in
`hc --skill`.

**Never use a name as an address.** Once a name's owner ends, a send by that name is refused, and as
soon as another terminal takes the name, the send lands there (measured). Addresses were not reused
within a session (measured).

**Reply only to the tag's `reply`**, as in the TUI. Handover, re-delegation, and `hop` work exactly as
[common/protocol-chains.md](../common/protocol-chains.md) describes.

## A first request in the `hc run` argument leaves out `to`

A new peer's first request rides in the `hc run` argument ([delegating.md](delegating.md)), and its
`tN` does not exist until `hc run` returns. So **that one tag leaves `to` out.** Never fill it with a
guessed `tN` or a name: a wrong `to` is worse than none, because the receiver passes it on when
re-delegating. Every other tag, including later requests to the same peer with `hc send`, carries `to`
as usual.

```
<herdr id="r7f3a2" from="t4" reply="t4" hop="1" fanout="3">
Review the changes in the current working tree and tell me only what actually needs fixing.
</herdr>
```

**When a tag you receive has no `to`, read it as your own `$HC_TERMINAL_ID`.** `to` always means
the reader's own address, so the reader can always supply it. Use that value wherever the contract
uses `to`. It changes nothing about replying: the reply still goes to `reply` and to nothing else.

## The `<hc>` tag is wrapping, not an address

Text another agent sends with `hc send` arrives inside hc's own tag, on the same line as the `herdr`
tag: `<hc from="t4 lead"><herdr id=…>` … `</herdr></hc>` (measured). Text from a terminal that reports
no agent status, such as a plain shell, and a first task given as the `hc run` argument arrive without
it (measured). A first task given through a template is wrapped, with the template's instructions ahead
of the `herdr` tag (measured).

That wrapping says who pushed the text in, not who is waiting for the answer. **If the `<hc from>`
address and the `herdr` tag's `reply` differ, follow the `herdr` tag.** A handover is exactly that
case.
