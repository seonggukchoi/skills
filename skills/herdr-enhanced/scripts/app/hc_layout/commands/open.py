"""`open`: start a terminal beside an anchor pane, or as a new tab in a space."""

import json

from ..app import app, doc_with, route
from ..base import Fail
from ..doc import doc_change, doc_get
from ..ids import one_machine, qualify, split_id
from ..steps import relabel, start_terminal
from ..tree import find_space, new_id
from .place import find_anchor, place_beside


def cmd_open(a):
    r = route(a)
    argv = a.cmd[1:] if a.cmd and a.cmd[0] == "--" else a.cmd
    if bool(a.anchor) == bool(a.new_tab_in):
        raise Fail("give either --anchor with --direction, or --new-tab-in")
    if a.anchor:
        if not a.direction:
            raise Fail("--anchor needs --direction")
        machine = one_machine(a.anchor)
        anchor = find_anchor(r, machine, a.anchor)
        # `pane.split` takes no folder, so with --cwd the terminal is started first and then placed.
        if r == "app" and a.direction in ("right", "down") and not a.cwd:
            res = app("pane.split", direction=a.direction,
                      pane=qualify(machine, anchor["node"]["id"]), argv=argv or None)
            place_beside(r, machine, split_id(res["terminal"])[1], anchor, a.direction, a.ratio,
                         already_split=True)
            return
        term_local = start_terminal(machine, a.cwd, argv)
        place_beside(r, machine, term_local, anchor, a.direction, a.ratio)
        return
    machine = one_machine(a.new_tab_in)
    _, space_local = split_id(a.new_tab_in)
    space = find_space(doc_with(r, machine, space_local), space_local)
    if not space:
        raise Fail(f"space {a.new_tab_in} not found")
    if r == "app":
        res = app("tab.new", space=qualify(machine, space["id"]), name=a.name, folder=a.cwd,
                  argv=argv or None, focus=False)
        print(json.dumps({"via": r, **res}, indent=1))
        return
    tab_id = new_id("tb")
    term_local = start_terminal(machine, a.cwd, argv)
    result = {"via": r, "space": qualify(machine, space["id"]), "tab": None,
              "terminal": qualify(machine, term_local)}

    def mutate(doc):
        sp = find_space(doc, space["id"])
        if not sp:
            raise Fail("the space went away")
        sp["tabs"].append({"id": tab_id, "name": a.name or "",
                           "root": {"children": [{"content": {"terminal": term_local},
                                                  "id": new_id("p"), "type": "block"}],
                                    "id": tab_id, "type": "row"}})
    try:
        doc_change(machine, mutate)
        result["tab"] = qualify(machine, tab_id)
        relabel(machine, doc_get(machine), {tab_id})
    finally:
        print(json.dumps(result, indent=1))
