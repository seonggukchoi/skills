# app: arranging the Herdr window

For the window the Herdr app draws over herdr-core: spaces, tabs, and panes. This is not a separate
environment. You are in herdr-core ([core/](../core/INDEX.md)), and addresses, delegating, replying,
and cleanup are the same with or without a window. **Read these documents only when the work is about
arranging panes**, or about starting a terminal where the person can see it. `herdr-app --skill` holds
the app's own syntax. The full map is [../INDEX.md](../INDEX.md).

## Check that there is a layout to arrange

Check when an arrangement is asked for, not at every start.

```bash
L=<this skill's directory>/scripts/app/hc-layout
"$L" tree          # prints the layout: go on with layout.md
```

- **`tree` prints a layout**: arrange with the script. It works on the computer with the window and on
  a remote machine whose terminals a window elsewhere shows, and picks the route itself.
- **`tree` fails with "no spaces list"**: no Herdr app has stored a layout for this machine, so there
  is nothing to arrange. Say that the arrangement cannot be done here; terminals still start and work
  with `hc run` in the background.
- **`tree` fails any other way**: report the message ([layout-routes.md](layout-routes.md) covers an
  unknown document shape).
- Do not decide from your terminal's `herdr.*` labels, which can be missing inside a tab, and never
  run `herdr-app` without arguments to check: that opens the window.

## What to read

| When you are | Read |
|---|---|
| Splitting, opening a tab, starting a child in your own tab, bringing a background terminal into a tab, setting ratios, or moving a tab, on any machine | [layout.md](layout.md): `scripts/app/hc-layout` commands, `verified`, labels, what the script starts and removes, limits |
| The script reports `"via": "doc"`, refuses an unknown document shape, or you consider `--via` | [layout-routes.md](layout-routes.md): app route versus doc route, writing the document only through the script |

The judgment is in [common/layout-direction.md](../common/layout-direction.md) and
[common/layout-arranging.md](../common/layout-arranging.md).
