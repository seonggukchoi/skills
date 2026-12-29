# core: doing it in herdr-core with hc

For herdr-core, which runs every terminal and agent and is driven by the `hc` CLI. You are in it when
`$HC_TERMINAL_ID` is set; that value is your own address. `hc --skill` prints hc's own manual and
`hc <command> --help` gives exact arguments; the official `herdr` skill does not apply here. The full
map is [../INDEX.md](../INDEX.md).

**Everything here works with or without a Herdr window.** The Herdr app is one client that shows these
terminals; arranging what it shows is in [app/](../app/INDEX.md), and only an arrangement request needs
it.

**The judgment and the delegation contract do not change in herdr-core** (the
[common/](../common/INDEX.md) documents); only the address values (`tN`) and the commands that carry
the text differ. Each document here opens with the `common/` documents it carries out — read those
for the reasons. Measured behavior was observed with Claude Code agents; anything not measured is
marked as such.

| When you are | Read |
|---|---|
| Writing or reading a tag's addresses, a first request without `to`, or text wrapped in `<hc from>` | [addressing.md](addressing.md): `tN` not names, `to` on the first request, wrapping versus `reply` |
| Handing work to another terminal, starting a peer, or waiting for replies | [delegating.md](delegating.md): what hc already does, the carrier table, `hc wait --children any`, starting from a shell first, slash commands, dialogs |
| Replying to a `herdr` tag | [replying.md](replying.md): `hc send` without interrupting, `blocked` and `finished` refusals |
| Keeping a peer alive, or cleaning up terminals | [lifecycle.md](lifecycle.md): parent and child, `--outlive-parent` versus `--no-parent`, re-reading before ending, `hc kill`/`hc rm` |
| Asked to split, open a tab, or arrange panes | [app/INDEX.md](../app/INDEX.md): checking that there is a window layout, then `scripts/app/hc-layout` |
