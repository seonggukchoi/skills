"""`place`: put a running terminal beside an anchor pane, then read the tree back."""

import json

from ..app import Placeholders, bring_into, confirm, locate_settled, route, swap_panes
from ..base import Fail
from ..doc import doc_change, doc_get
from ..edits import detach, insert_beside
from ..ids import one_machine, qualify, split_id
from ..steps import apply_ratio, ensure_running, relabel
from ..tree import beside, locate, new_id, terminal_of


def cmd_place(a):
    r = route(a)
    machine = one_machine(a.terminal, a.anchor)
    _, term_local = split_id(a.terminal)
    anchor = find_anchor(r, machine, a.anchor)
    if terminal_of(anchor["node"]) == term_local:
        raise Fail("the terminal and the anchor are the same pane")
    place_beside(r, machine, term_local, anchor, a.direction, a.ratio)


def find_anchor(r, machine, ident):
    anchor = locate_settled(r, machine, split_id(ident)[1])
    if not anchor or anchor["node"]["type"] != "block":
        raise Fail(f"anchor {ident} is not a pane in any tab")
    return anchor


def place_beside(r, machine, term_local, anchor, direction, ratio, already_split=False):
    """Place, check and print the result. It is printed on failure too, so the caller always has
    the terminal's address. `already_split`: the app was asked to start it there, so move it only
    when that did not hold."""
    anchor_id, tab_local = anchor["node"]["id"], anchor["tab"]["id"]
    result = {"via": r, "terminal": qualify(machine, term_local), "pane": None,
              "beside": qualify(machine, anchor_id), "direction": direction, "verified": False}

    def look(doc):
        return beside(doc, term_local, anchor_id, direction)
    try:
        hit = confirm(machine, tab_local, look) if already_split else None
        if not hit:
            ensure_running(machine, term_local)
            if r == "app":
                place_app(machine, term_local, anchor, direction)
                hit = confirm(machine, tab_local, look)
            else:
                place_doc(machine, term_local, anchor_id, direction)
                hit = look(doc_get(machine))
        if not hit:
            raise Fail("placed, but the tree does not show it where asked; check with `tree`")
        result.update(pane=qualify(machine, hit[0]["node"]["id"]), verified=True)
        if ratio:
            apply_ratio(r, machine, *hit, direction, ratio)
    finally:
        print(json.dumps(result, indent=1))


def place_app(machine, term_local, anchor, direction):
    anchor_id, tab_local = anchor["node"]["id"], anchor["tab"]["id"]
    with Placeholders() as ph:
        ph_terminal = ph.split(machine, tab_local, anchor_id,
                               "right" if direction in ("right", "left") else "down")
        if direction in ("left", "up"):
            swap_panes(machine, tab_local, anchor_id, split_id(ph_terminal)[1])
        bring_into(qualify(machine, term_local), machine, anchor["space"]["id"], tab_local, ph,
                   ph_terminal)


def place_doc(machine, term_local, anchor_id, direction):
    def mutate(doc):
        old = locate(doc, term_local)
        block = old["node"] if old else {"content": {"terminal": term_local},
                                         "id": new_id("p"), "type": "block"}
        if old:
            detach(doc, old["node"]["id"])
            block.pop("size", None)
        _, tb = insert_beside(doc, anchor_id, block, direction)
        return tb["id"]
    tab_id = doc_change(machine, mutate)
    relabel(machine, doc_get(machine), {tab_id})
